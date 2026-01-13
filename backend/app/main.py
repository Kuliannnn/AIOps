"""FastAPI 主应用"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
import logging

from app.api.v1 import models, training, evaluation, deployment, datasets, users, resources, alerts, task_queue
from app.api.v1 import model_files, audit_logs, batch_evaluation, manual_evaluation
from app.api.v1.endpoints import notebooks

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class CharSetMiddleware(BaseHTTPMiddleware):
    """强制设置UTF-8字符集"""

    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        # 确保JSON响应使用UTF-8编码
        if 'application/json' in response.headers.get('content-type', ''):
            response.headers['content-type'] = 'application/json; charset=utf-8'
        return response


# 创建FastAPI应用
app = FastAPI(
    title="医保AI平台",
    description="医保大模型管理与服务平台",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    default_response_class=JSONResponse
)

# 添加字符集中间件
app.add_middleware(CharSetMiddleware)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该指定具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 注册路由
app.include_router(users.router, prefix="/api/v1", tags=["用户管理"])
app.include_router(models.router, prefix="/api/v1", tags=["模型管理"])
app.include_router(training.router, prefix="/api/v1", tags=["训练任务"])
app.include_router(evaluation.router, prefix="/api/v1", tags=["评估任务"])
app.include_router(deployment.router, prefix="/api/v1", tags=["模型部署"])
app.include_router(datasets.router, prefix="/api/v1", tags=["数据集管理"])
app.include_router(model_files.router, prefix="/api/v1", tags=["模型文件"])
app.include_router(resources.router, prefix="/api/v1", tags=["资源管理"])
app.include_router(alerts.router, prefix="/api/v1", tags=["告警管理"])
app.include_router(task_queue.router, prefix="/api/v1/tasks", tags=["任务队列"])
app.include_router(audit_logs.router, prefix="/api/v1", tags=["审计日志"])
app.include_router(notebooks.router, prefix="/api/v1/notebooks", tags=["训练脚本"])
app.include_router(batch_evaluation.router, prefix="/api/v1/batch", tags=["批量评估"])
app.include_router(manual_evaluation.router, prefix="/api/v1/manual-evaluation", tags=["手动评估"])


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
async def global_exception_handler(request, exc):
    """全局异常处理器"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "message": str(exc)}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
