"""审计日志模型"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, func
from app.core.database import Base


class AuditLog(Base):
    """审计日志表"""
    __tablename__ = "t_audit_log"

    id = Column(Integer, primary_key=True, index=True, comment="日志ID")
    user_id = Column(Integer, nullable=False, index=True, comment="用户ID")
    username = Column(String(50), nullable=False, index=True, comment="用户名")
    action = Column(String(50), nullable=False, index=True, comment="操作类型")
    resource_type = Column(String(50), index=True, comment="资源类型")
    resource_id = Column(Integer, comment="资源ID")
    details = Column(Text, comment="操作详情JSON")
    ip_address = Column(String(50), comment="IP地址")
    user_agent = Column(String(500), comment="用户代理")
    status = Column(String(20), comment="操作状态: success/failed")
    error_message = Column(Text, comment="错误信息")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")

    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "username": self.username,
            "action": self.action,
            "resource_type": self.resource_type,
            "resource_id": self.resource_id,
            "details": self.details,
            "ip_address": self.ip_address,
            "user_agent": self.user_agent,
            "status": self.status,
            "error_message": self.error_message,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
