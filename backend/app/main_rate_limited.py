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
