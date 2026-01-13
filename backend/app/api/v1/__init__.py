"""API v1 路由"""
from fastapi import APIRouter
from app.api.v1 import users, models, datasets, training, evaluation, deployment, resources, alerts, task_queue, batch_evaluation, manual_evaluation

router = APIRouter()

# 注册路由
router.include_router(users.router, tags=["users"])
router.include_router(models.router, prefix="/models", tags=["models"])
router.include_router(datasets.router, prefix="/datasets", tags=["datasets"])
router.include_router(training.router, prefix="/training", tags=["training"])
router.include_router(evaluation.router, prefix="/evaluation", tags=["evaluation"])
router.include_router(deployment.router, prefix="/deployment", tags=["deployment"])
router.include_router(resources.router, prefix="/resources", tags=["resources"])
router.include_router(alerts.router, prefix="/alerts", tags=["alerts"])
router.include_router(task_queue.router, prefix="/tasks", tags=["任务队列"])
router.include_router(batch_evaluation.router, tags=["批量评估"])
router.include_router(manual_evaluation.router, prefix="/manual-evaluation", tags=["手动评估"])

# 导入notebooks路由
from app.api.v1.endpoints import notebooks
router.include_router(notebooks.router, prefix="/notebooks", tags=["训练脚本"])

