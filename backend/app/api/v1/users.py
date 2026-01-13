"""
用户管理API
"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.auth import (
    create_access_token,
    verify_password,
    get_password_hash,
    get_current_user,
    require_roles,
    EXPIRATION_HOURS
)
from app.models.user import User as UserModel
from app.services.audit_service_v2 import AuditService

router = APIRouter()


# ============================
# Pydantic模型
# ============================

class UserLogin(BaseModel):
    """用户登录请求"""
    username: str
    password: str


class UserCreate(BaseModel):
    """创建用户请求"""
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)
    email: Optional[str] = None
    full_name: Optional[str] = None
    role: str = "user"


class UserRegister(BaseModel):
    """用户注册请求（公开）"""
    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    password: str = Field(..., min_length=6, max_length=50, description="密码（至少6位）")
    confirm_password: str = Field(..., description="确认密码")
    email: Optional[str] = Field(None, description="邮箱")
    full_name: Optional[str] = Field(None, description="全名")


class UserUpdate(BaseModel):
    """更新用户请求"""
    email: Optional[str] = None
    full_name: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[int] = None


class UserResponse(BaseModel):
    """用户响应"""
    id: int
    username: str
    email: Optional[str] = None
    full_name: Optional[str] = None
    role: str
    is_active: int
    created_at: datetime
    last_login_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    """Token响应"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse


# ============================
# API端点
# ============================

@router.post("/auth/login", response_model=TokenResponse, tags=["认证"])
async def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    用户登录

    使用OAuth2PasswordRequestForm标准格式
    """
    # 获取客户端信息
    client_ip = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")

    # 查找用户
    user = db.query(UserModel).filter(
        UserModel.username == form_data.username,
        UserModel.is_deleted == 0
    ).first()

    if not user:
        # 记录登录失败
        await AuditService.log_login(
            db=db,
            user_id=0,
            username=form_data.username,
            success=False,
            ip_address=client_ip,
            user_agent=user_agent
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )

    # 验证密码
    if not verify_password(form_data.password, user.password_hash):
        # 记录登录失败
        await AuditService.log_login(
            db=db,
            user_id=user.id,
            username=user.username,
            success=False,
            ip_address=client_ip,
            user_agent=user_agent
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )

    # 检查用户状态
    if user.is_active == 0:
        # 记录登录失败（账户被禁用）
        await AuditService.log_login(
            db=db,
            user_id=user.id,
            username=user.username,
            success=False,
            ip_address=client_ip,
            user_agent=user_agent
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="账户已被禁用"
        )

    # 更新最后登录时间
    user.last_login_at = datetime.now()
    db.commit()

    # 记录登录成功
    await AuditService.log_login(
        db=db,
        user_id=user.id,
        username=user.username,
        success=True,
        ip_address=client_ip,
        user_agent=user_agent
    )

    # 生成token
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=timedelta(hours=EXPIRATION_HOURS)
    )

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=EXPIRATION_HOURS * 3600,
        user=UserResponse.model_validate(user)
    )


@router.get("/auth/me", response_model=UserResponse, tags=["认证"])
async def get_current_user_info(current_user: UserModel = Depends(get_current_user)):
    """获取当前用户信息"""
    return UserResponse.model_validate(current_user)


@router.post("/auth/register", response_model=UserResponse, tags=["认证"])
async def register(
    user_data: UserRegister,
    db: Session = Depends(get_db)
):
    """
    用户注册（公开接口）

    允许新用户自行注册，默认角色为'user'
    """
    # 验证密码
    if user_data.password != user_data.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="两次输入的密码不一致"
        )

    # 检查用户名是否已存在
    existing_user = db.query(UserModel).filter(
        UserModel.username == user_data.username
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )

    # 如果提供了邮箱，检查邮箱是否已存在
    if user_data.email:
        existing_email = db.query(UserModel).filter(
            UserModel.email == user_data.email
        ).first()

        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邮箱已被使用"
            )

    # 创建新用户（默认角色为'user'）
    new_user = UserModel(
        username=user_data.username,
        password_hash=get_password_hash(user_data.password),
        email=user_data.email,
        full_name=user_data.full_name or user_data.username,
        role="user",  # 注册用户默认为普通用户
        is_active=1
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return UserResponse.model_validate(new_user)


@router.get("/users", response_model=List[UserResponse], tags=["用户管理"])
async def list_users(
    skip: int = 0,
    limit: int = 100,
    current_user: UserModel = Depends(require_roles("admin")),
    db: Session = Depends(get_db)
):
    """
    获取用户列表（仅管理员）
    """
    users = db.query(UserModel).filter(
        UserModel.is_deleted == 0
    ).offset(skip).limit(limit).all()

    return [UserResponse.model_validate(user) for user in users]


@router.post("/users", response_model=UserResponse, tags=["用户管理"])
async def create_user(
    user_data: UserCreate,
    current_user: UserModel = Depends(require_roles("admin")),
    db: Session = Depends(get_db)
):
    """
    创建用户（仅管理员）
    """
    # 检查用户名是否已存在
    existing_user = db.query(UserModel).filter(
        UserModel.username == user_data.username
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )

    # 验证角色
    if user_data.role not in UserModel.ROLE_PERMISSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"无效的角色，可选值: {', '.join(UserModel.ROLE_PERMISSIONS.keys())}"
        )

    # 创建新用户
    new_user = UserModel(
        username=user_data.username,
        password_hash=get_password_hash(user_data.password),
        email=user_data.email,
        full_name=user_data.full_name,
        role=user_data.role
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return UserResponse.model_validate(new_user)


@router.put("/users/{user_id}", response_model=UserResponse, tags=["用户管理"])
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    current_user: UserModel = Depends(require_roles("admin")),
    db: Session = Depends(get_db)
):
    """
    更新用户（仅管理员）
    """
    user = db.query(UserModel).filter(
        UserModel.id == user_id,
        UserModel.is_deleted == 0
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    # 更新字段
    if user_data.email is not None:
        user.email = user_data.email
    if user_data.full_name is not None:
        user.full_name = user_data.full_name
    if user_data.role is not None:
        if user_data.role not in UserModel.ROLE_PERMISSIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"无效的角色"
            )
        user.role = user_data.role
    if user_data.is_active is not None:
        user.is_active = user_data.is_active

    db.commit()
    db.refresh(user)

    return UserResponse.model_validate(user)


@router.delete("/users/{user_id}", tags=["用户管理"])
async def delete_user(
    user_id: int,
    current_user: UserModel = Depends(require_roles("admin")),
    db: Session = Depends(get_db)
):
    """
    删除用户（软删除，仅管理员）
    """
    # 不允许删除自己
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能删除自己的账户"
        )

    user = db.query(UserModel).filter(
        UserModel.id == user_id,
        UserModel.is_deleted == 0
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    # 软删除
    user.is_deleted = 1
    db.commit()

    return {"message": "用户已删除"}
