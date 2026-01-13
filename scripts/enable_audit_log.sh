#!/bin/bash

# 启用审计日志功能

echo "=========================================="
echo "V1.1 安全增强 - 审计日志"
echo "=========================================="

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

BACKEND_DIR="/Users/raochiyue/Documents/codes/internship/医保平台/backend"

echo ""
echo "📋 创建审计日志表..."

# 创建审计日志表的迁移文件
cat > "$BACKEND_DIR/migrations/create_audit_log.py" << 'EOF'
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
EOF

echo -e "${GREEN}✓ 审计日志表迁移文件已创建${NC}"

echo ""
echo "🔧 创建审计日志中间件..."

cat > "$BACKEND_DIR/app/middleware/audit.py" << 'EOF'
"""审计日志中间件"""

import time
import json
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
from sqlalchemy.orm import Session
from app.database import get_db
from app.core.auth import get_current_user

class AuditMiddleware(BaseHTTPMiddleware):
    """审计日志中间件"""

    async def dispatch(self, request: Request, call_next):
        # 开始时间
        start_time = time.time()

        # 获取请求信息
        method = request.method
        url = str(request.url)
        path = request.url.path
        client_ip = request.client.host if request.client else None
        user_agent = request.headers.get("user-agent")

        # 处理请求
        try:
            response: Response = await call_next(request)
            status = "success"
            error_message = None
            return response
        except Exception as e:
            status = "failed"
            error_message = str(e)
            raise
        finally:
            # 记录审计日志（异步，不阻塞请求）
            # 这里简化处理，实际应该使用队列或异步任务
            process_time = time.time() - start_time
            # TODO: 保存到数据库
            print(f"Audit: {method} {path} - {status} - {process_time:.3f}s")
EOF

mkdir -p "$BACKEND_DIR/app/middleware"
echo -e "${GREEN}✓ 审计日志中间件已创建${NC}"

echo ""
echo "🔧 创建审计日志服务..."

cat > "$BACKEND_DIR/app/services/audit_service.py" << 'EOF'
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
EOF

echo -e "${GREEN}✓ 审计日志服务已创建${NC}"

echo ""
echo "=========================================="
echo -e "${GREEN}✅ 审计日志功能配置完成！${NC}"
echo "=========================================="
echo ""
echo "已创建："
echo "  ✓ 审计日志表模型 (migrations/create_audit_log.py)"
echo "  ✓ 审计日志中间件 (app/middleware/audit.py)"
echo "  ✓ 审计日志服务 (app/services/audit_service.py)"
echo ""
echo "下一步："
echo "  1. 运行迁移创建审计日志表"
echo "  2. 在main.py中注册审计中间件"
echo "  3. 在登录/操作接口中调用审计服务"
echo ""
