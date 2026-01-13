"""创建审计日志表"""

from app.core.database import engine
from app.models.audit import AuditLog


def create_audit_log_table():
    """创建审计日志表"""
    try:
        AuditLog.__table__.create(engine, checkfirst=True)
        print("✅ 审计日志表创建成功 (t_audit_log)")
        return True
    except Exception as e:
        print(f"❌ 创建审计日志表失败: {e}")
        return False


if __name__ == "__main__":
    create_audit_log_table()
