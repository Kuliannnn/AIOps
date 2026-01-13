"""认证和授权"""
import os
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from app.models.user import User as UserModel
from app.core.database import get_db

# 配置
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
EXPIRATION_HOURS = int(os.getenv("JWT_EXPIRATION_HOURS", "24"))

# ============================================
# 测试模式开关
# ============================================
# False: 启用认证（生产环境）
# True: 禁用认证（测试环境）
TEST_MODE = False
# ============================================

# 密码加密上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# HTTP Bearer认证（auto_error=False允许无token访问）
security = HTTPBearer(auto_error=False)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """获取密码哈希"""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """创建访问令牌"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(hours=EXPIRATION_HOURS)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> dict:
    """解码访问令牌"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """获取当前用户（从数据库）"""

    if TEST_MODE:
        # 测试模式：返回管理员用户
        user = db.query(UserModel).filter(UserModel.username == "admin").first()
        if user:
            return user
        # 如果数据库没有用户，返回模拟管理员
        return type('User', (), {
            'id': 1,
            'username': 'test_user',
            'role': 'admin',
            'get_permissions': lambda: ['*'],
            'has_permission': lambda x: True
        })()

    # 生产模式：验证JWT Token
    if not credentials or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="未提供认证凭据",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    payload = decode_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭据",
            headers={"WWW-Authenticate": "Bearer"},
        )

    username: str = payload.get("sub")
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token格式错误",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 从数据库获取用户
    user = db.query(UserModel).filter(
        UserModel.username == username,
        UserModel.is_deleted == 0,
        UserModel.is_active == 1
    ).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在或已被禁用"
        )

    # 更新最后登录时间
    user.last_login_at = datetime.now()
    db.commit()

    return user


def require_permission(permission: str):
    """权限检查装饰器工厂"""
    async def permission_checker(current_user: UserModel = Depends(get_current_user)):
        if TEST_MODE:
            # 测试模式：跳过权限检查
            return None

        # 检查权限
        if not current_user.has_permission(permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"权限不足：需要 {permission} 权限"
            )

        return None
    return permission_checker


def require_roles(*roles: str):
    """角色检查装饰器工厂"""
    async def role_checker(current_user: UserModel = Depends(get_current_user)):
        if TEST_MODE:
            # 测试模式：跳过角色检查
            return None

        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"权限不足：需要 {', '.join(roles)} 角色"
            )

        return None
    return role_checker
