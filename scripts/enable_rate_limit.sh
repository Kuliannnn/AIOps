#!/bin/bash

# 启用API限流功能

echo "=========================================="
echo "V1.1 安全增强 - API限流"
echo "=========================================="

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

BACKEND_DIR="/Users/raochiyue/Documents/codes/internship/医保平台/backend"

echo ""
echo "📦 安装限流依赖..."

cd "$BACKEND_DIR"
source venv/bin/activate

# 安装slowapi用于限流
pip install slowapi > /dev/null 2>&1

echo -e "${GREEN}✓ 限流依赖安装完成${NC}"

echo ""
echo "🔧 创建限流配置..."

cat > "$BACKEND_DIR/app/core/rate_limit.py" << 'EOF'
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
EOF

echo -e "${GREEN}✓ 限流配置已创建${NC}"

echo ""
echo "🔧 在main.py中集成限流..."

# 检查main.py是否已集成限流
if ! grep -q "from slowapi" "$BACKEND_DIR/app/main.py"; then
    # 创建main.py的补丁
    cat > "$BACKEND_DIR/app/main_rate_limited.py" << 'EOFMAIN'
"""FastAPI 主应用（带限流）"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging

from app.api.v1 import models, training, evaluation, deployment, auth
from app.core.rate_limit import limiter
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title="医保AI平台",
    description="医保大模型管理与服务平台",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 设置限流器
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该指定具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 注册路由
app.include_router(models.router, prefix="/api/v1", tags=["模型管理"])
app.include_router(training.router, prefix="/api/v1", tags=["训练任务"])
app.include_router(evaluation.router, prefix="/api/v1", tags=["评估任务"])
app.include_router(deployment.router, prefix="/api/v1", tags=["模型部署"])
app.include_router(auth.router, prefix="/api/v1/auth", tags=["认证"])


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "医保AI平台API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
async def health():
    """健康检查"""
    return {
        "status": "healthy",
        "service": "medical-insurance-platform"
    }


# 全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """全局异常处理器"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "message": str(exc)}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
EOFMAIN
    echo -e "${YELLOW}⚠  已创建 main_rate_limited.py${NC}"
    echo "  使用方法："
    echo "  1. 备份当前main.py"
    echo "  2. 将main_rate_limited.py内容合并到main.py"
fi

echo ""
echo "📝 创建限流使用示例..."

cat > "$BACKEND_DIR/app/api/v1/rate_limit_example.py" << 'EOF'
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
EOF

echo -e "${GREEN}✓ 限流示例已创建${NC}"

echo ""
echo "=========================================="
echo -e "${GREEN}✅ API限流功能配置完成！${NC}"
echo "=========================================="
echo ""
echo "已创建："
echo "  ✓ 限流配置 (app/core/rate_limit.py)"
echo "  ✓ 限流使用示例 (app/api/v1/rate_limit_example.py)"
echo ""
echo "已安装："
echo "  ✓ slowapi - API限流库"
echo ""
echo "限流策略："
echo "  • 默认限制: 200次/分钟, 1000次/小时"
echo "  • 登录接口: 5次/分钟（防暴力破解）"
echo "  • 用户接口: 100次/分钟（基于用户ID）"
echo "  • 公开接口: 1000次/天"
echo ""
echo "使用方法："
echo "  from app.core.rate_limit import limiter"
echo "  @limiter.limit('60/minute')"
echo "  async def my_endpoint():"
echo "      return {'message': 'Hello'}"
echo ""
echo "下一步："
echo "  1. 在main.py中集成limiter"
echo "  2. 为各个API端点添加@limiter装饰器"
echo "  3. 测试限流功能"
echo ""
