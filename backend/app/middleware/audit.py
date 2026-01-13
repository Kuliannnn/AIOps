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
