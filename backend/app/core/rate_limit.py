"""API限流配置"""

from slowapi import Limiter
from slowapi.util import get_remote_address
from fastapi import Request

# 创建限流器实例
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["200/minute", "1000/hour"]  # 默认限制
)

# 不同的限流策略
def get_user_id(request: Request) -> str:
    """基于用户ID的限流"""
    # 尝试从JWT token中获取用户ID
    try:
        from app.core.auth import decode_access_token
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]
            payload = decode_access_token(token)
            if payload:
                return f"user:{payload.get('sub', 'anonymous')}"
    except:
        pass
    return f"ip:{get_remote_address(request)}"

# 用户级别限流
user_limiter = Limiter(
    key_func=get_user_id,
    default_limits=["100/minute", "500/hour"]
)
