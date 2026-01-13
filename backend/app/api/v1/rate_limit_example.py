"""API限流使用示例"""

from fastapi import APIRouter, HTTPException
from slowapi import Limiter
from slowapi.util import get_remote_address
from app.core.rate_limit import limiter

router = APIRouter()

# 示例1: 使用默认限流
@router.get("/api/v1/default")
@limiter.limit("60/minute")  # 每分钟60次
async def default_limited_endpoint():
    """使用默认限流的端点"""
    return {"message": "This endpoint has default rate limit"}

# 示例2: 更严格的限流
@router.post("/api/v1/auth/login")
@limiter.limit("5/minute")  # 登录接口限制每分钟5次
async def login_endpoint():
    """登录接口 - 严格限流"""
    return {"message": "Login endpoint with strict rate limit"}

# 示例3: 基于用户的限流
@router.get("/api/v1/user/data")
@limiter.limit("100/minute")  # 每用户每分钟100次
async def user_data_endpoint():
    """用户数据接口 - 基于用户限流"""
    return {"message": "User data endpoint with per-user rate limit"}

# 示例4: 不同等级的限流
@router.get("/api/v1/public/data")
@limiter.limit("1000/day")  # 公开数据接口限制每天1000次
async def public_data_endpoint():
    """公开数据接口 - 低频限流"""
    return {"message": "Public data endpoint with daily rate limit"}
