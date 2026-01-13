"""审计日志服务"""

from datetime import datetime
from sqlalchemy.orm import Session
from app.database import get_db
from migrations.create_audit_log import AuditLog

class AuditService:
    """审计日志服务类"""

    @staticmethod
    async def log_action(
        db: Session,
        user_id: int,
        username: str,
        action: str,
        resource_type: str = None,
        resource_id: int = None,
        details: dict = None,
        ip_address: str = None,
        user_agent: str = None,
        status: str = "success",
        error_message: str = None
    ):
        """记录操作日志"""
        try:
            log = AuditLog(
                user_id=user_id,
                username=username,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                details=json.dumps(details) if details else None,
                ip_address=ip_address,
                user_agent=user_agent,
                status=status,
                error_message=error_message
            )
            db.add(log)
            db.commit()
        except Exception as e:
            db.rollback()
            print(f"审计日志记录失败: {e}")

    @staticmethod
    async def log_login(
        db: Session,
        user_id: int,
        username: str,
        success: bool,
        ip_address: str = None,
        user_agent: str = None
    ):
        """记录登录日志"""
        await AuditService.log_action(
            db=db,
            user_id=user_id,
            username=username,
            action="login",
            resource_type="auth",
            status="success" if success else "failed",
            ip_address=ip_address,
            user_agent=user_agent
        )

    @staticmethod
    async def log_model_operation(
        db: Session,
        user_id: int,
        username: str,
        action: str,  # create, read, update, delete
        model_id: int = None,
        details: dict = None
    ):
        """记录模型操作日志"""
        await AuditService.log_action(
            db=db,
            user_id=user_id,
            username=username,
            action=f"model_{action}",
            resource_type="model",
            resource_id=model_id,
            details=details
        )
