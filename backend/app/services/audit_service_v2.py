"""审计日志服务 - 完整版"""

import json
import logging
from datetime import datetime
from typing import Optional, Dict, List
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.audit import AuditLog

logger = logging.getLogger(__name__)


class AuditService:
    """审计日志服务类"""

    @staticmethod
    async def log_action(
        db: Session,
        user_id: int,
        username: str,
        action: str,
        resource_type: Optional[str] = None,
        resource_id: Optional[int] = None,
        details: Optional[Dict] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        status: str = "success",
        error_message: Optional[str] = None
    ):
        """记录操作日志"""
        try:
            log = AuditLog(
                user_id=user_id,
                username=username,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                details=json.dumps(details, ensure_ascii=False) if details else None,
                ip_address=ip_address,
                user_agent=user_agent,
                status=status,
                error_message=error_message
            )
            db.add(log)
            db.commit()
            logger.info(f"审计日志记录成功: {username} - {action} - {resource_type}")
        except Exception as e:
            db.rollback()
            logger.error(f"审计日志记录失败: {e}")

    @staticmethod
    async def log_login(
        db: Session,
        user_id: int,
        username: str,
        success: bool,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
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
            user_agent=user_agent,
            details={"success": success}
        )

    @staticmethod
    async def log_model_operation(
        db: Session,
        user_id: int,
        username: str,
        action: str,  # create, read, update, delete, upload, download
        model_id: Optional[int] = None,
        details: Optional[Dict] = None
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

    @staticmethod
    async def log_training_operation(
        db: Session,
        user_id: int,
        username: str,
        action: str,  # create, start, stop, delete
        task_id: Optional[int] = None,
        details: Optional[Dict] = None
    ):
        """记录训练任务操作日志"""
        await AuditService.log_action(
            db=db,
            user_id=user_id,
            username=username,
            action=f"training_{action}",
            resource_type="training",
            resource_id=task_id,
            details=details
        )

    @staticmethod
    async def log_evaluation_operation(
        db: Session,
        user_id: int,
        username: str,
        action: str,  # create, start, stop, delete
        task_id: Optional[int] = None,
        details: Optional[Dict] = None
    ):
        """记录评估任务操作日志"""
        await AuditService.log_action(
            db=db,
            user_id=user_id,
            username=username,
            action=f"evaluation_{action}",
            resource_type="evaluation",
            resource_id=task_id,
            details=details
        )

    @staticmethod
    async def log_deployment_operation(
        db: Session,
        user_id: int,
        username: str,
        action: str,  # create, start, stop, delete, scale, restart
        task_id: Optional[int] = None,
        details: Optional[Dict] = None
    ):
        """记录部署任务操作日志"""
        await AuditService.log_action(
            db=db,
            user_id=user_id,
            username=username,
            action=f"deployment_{action}",
            resource_type="deployment",
            resource_id=task_id,
            details=details
        )

    @staticmethod
    async def log_dataset_operation(
        db: Session,
        user_id: int,
        username: str,
        action: str,  # create, update, delete, upload, download, preview
        dataset_id: Optional[int] = None,
        details: Optional[Dict] = None
    ):
        """记录数据集操作日志"""
        await AuditService.log_action(
            db=db,
            user_id=user_id,
            username=username,
            action=f"dataset_{action}",
            resource_type="dataset",
            resource_id=dataset_id,
            details=details
        )

    @staticmethod
    def get_audit_logs(
        db: Session,
        user_id: Optional[int] = None,
        action: Optional[str] = None,
        resource_type: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> Dict:
        """查询审计日志"""
        try:
            query = db.query(AuditLog)

            if user_id:
                query = query.filter(AuditLog.user_id == user_id)
            if action:
                query = query.filter(AuditLog.action == action)
            if resource_type:
                query = query.filter(AuditLog.resource_type == resource_type)

            total = query.count()
            logs = query.order_by(AuditLog.created_at.desc()).offset(skip).limit(limit).all()

            return {
                "total": total,
                "items": [log.to_dict() for log in logs]
            }
        except Exception as e:
            logger.error(f"查询审计日志失败: {e}")
            return {"total": 0, "items": []}

    @staticmethod
    def get_statistics(
        db: Session,
        days: int = 7
    ) -> Dict:
        """获取审计日志统计"""
        try:
            from datetime import timedelta
            from sqlalchemy import func

            since = datetime.now() - timedelta(days=days)

            # 总操作数
            total = db.query(AuditLog).filter(
                AuditLog.created_at >= since
            ).count()

            # 按操作类型统计
            action_stats = db.query(
                AuditLog.action,
                func.count(AuditLog.id)
            ).filter(
                AuditLog.created_at >= since
            ).group_by(AuditLog.action).all()

            # 按用户统计
            user_stats = db.query(
                AuditLog.username,
                func.count(AuditLog.id)
            ).filter(
                AuditLog.created_at >= since
            ).group_by(AuditLog.username).limit(10).all()

            # 失败操作统计
            failed = db.query(AuditLog).filter(
                AuditLog.created_at >= since,
                AuditLog.status == "failed"
            ).count()

            return {
                "period_days": days,
                "total_operations": total,
                "failed_operations": failed,
                "success_rate": f"{((total - failed) / total * 100):.2f}%" if total > 0 else "100%",
                "by_action": [{"action": a, "count": c} for a, c in action_stats],
                "top_users": [{"username": u, "count": c} for u, c in user_stats]
            }
        except Exception as e:
            logger.error(f"获取审计日志统计失败: {e}")
            return {}
