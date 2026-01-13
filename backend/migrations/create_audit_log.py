"""创建审计日志表"""

from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base

class AuditLog(Base):
    """审计日志表"""
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True, comment="日志ID")
    user_id = Column(Integer, nullable=False, index=True, comment="用户ID")
    username = Column(String(50), nullable=False, comment="用户名")
    action = Column(String(50), nullable=False, index=True, comment="操作类型")
    resource_type = Column(String(50), comment="资源类型")
    resource_id = Column(Integer, comment="资源ID")
    details = Column(Text, comment="操作详情")
    ip_address = Column(String(50), comment="IP地址")
    user_agent = Column(String(255), comment="用户代理")
    status = Column(String(20), comment="操作状态: success/failed")
    error_message = Column(Text, comment="错误信息")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")

def create_audit_log_table():
    """创建审计日志表"""
    from app.database import engine
    Base.metadata.create_all(engine)
    print("✓ 审计日志表创建成功")

if __name__ == "__main__":
    create_audit_log_table()
