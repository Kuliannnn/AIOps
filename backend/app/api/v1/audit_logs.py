"""审计日志API路由"""

import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.auth import get_current_user, require_roles
from app.models.user import User as UserModel
from app.services.audit_service_v2 import AuditService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/audit-logs", tags=["审计日志"])


@router.get("")
async def get_audit_logs(
    skip: int = 0,
    limit: int = 100,
    action: Optional[str] = None,
    resource_type: Optional[str] = None,
    current_user: UserModel = Depends(require_roles("admin")),
    db: Session = Depends(get_db)
):
    """
    获取审计日志列表（仅管理员）

    需要管理员权限
    """
    try:
        result = AuditService.get_audit_logs(
            db=db,
            user_id=None,
            action=action,
            resource_type=resource_type,
            skip=skip,
            limit=limit
        )
        return result
    except Exception as e:
        logger.error(f"查询审计日志失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="查询失败"
        )


@router.get("/my")
async def get_my_audit_logs(
    skip: int = 0,
    limit: int = 100,
    action: Optional[str] = None,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取当前用户的审计日志

    需要登录权限
    """
    try:
        result = AuditService.get_audit_logs(
            db=db,
            user_id=current_user.id,
            action=action,
            resource_type=None,
            skip=skip,
            limit=limit
        )
        return result
    except Exception as e:
        logger.error(f"查询审计日志失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="查询失败"
        )


@router.get("/statistics")
async def get_audit_statistics(
    days: int = 7,
    current_user: UserModel = Depends(require_roles("admin")),
    db: Session = Depends(get_db)
):
    """
    获取审计日志统计（仅管理员）

    需要管理员权限

    参数:
        days: 统计最近多少天（默认7天）
    """
    try:
        stats = AuditService.get_statistics(db=db, days=days)
        return stats
    except Exception as e:
        logger.error(f"获取审计日志统计失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="查询失败"
        )
