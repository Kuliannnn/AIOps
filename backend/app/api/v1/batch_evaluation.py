"""
批量评估API - 支持通过队列系统提交多个评估任务
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.core.database import get_db
from app.services.task_scheduler import TaskScheduler
from app.core.auth import get_current_user
from app.models.user import User as UserModel

router = APIRouter(prefix="/batch-evaluation", tags=["批量评估"])


class BatchEvaluationRequest(BaseModel):
    """批量评估请求"""
    model_ids: List[int] = Field(..., description="要评估的模型ID列表")
    dataset_id: int = Field(..., description="数据集ID")
    priority: str = Field(default="medium", description="优先级: low/medium/high/urgent")
    required_cpu_cores: int = Field(default=2, description="所需CPU核心数", ge=1, le=16)
    required_memory_gb: int = Field(default=4, description="所需内存(GB)", ge=2, le=32)
    required_gpu_count: int = Field(default=0, description="所需GPU数量", ge=0, le=4)
    estimated_duration_minutes: int = Field(default=30, description="预估时长(分钟)", ge=5)
    evaluation_mode: int = Field(default=1, description="评估模式: 1=自动 2=人工")


class BatchEvaluationResponse(BaseModel):
    """批量评估响应"""
    success: bool
    message: str
    submitted_count: int
    task_ids: List[int]
    queue_status: Dict[str, int]


@router.post("/submit", response_model=BatchEvaluationResponse)
async def submit_batch_evaluation(
    request: BatchEvaluationRequest,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    """
    批量提交评估任务到队列

    功能:
    - 一次性提交多个模型的评估任务
    - 自动分配到队列系统
    - 支持资源管理和优先级
    - 异步执行，不阻塞API

    参数:
    - model_ids: 模型ID列表
    - dataset_id: 数据集ID
    - priority: 优先级 (low/medium/high/urgent)
    - required_cpu_cores: CPU核心数
    - required_memory_gb: 内存大小(GB)
    - required_gpu_count: GPU数量
    - estimated_duration_minutes: 预估时长
    - evaluation_mode: 评估模式
    """
    try:
        tasks = []

        for model_id in request.model_ids:
            # 提交每个模型的评估任务到队列
            task = TaskScheduler.submit_task(
                db=db,
                task_type="evaluation",
                task_name=f"Batch Evaluate Model {model_id}",
                task_config={
                    "model_id": model_id,
                    "dataset_id": request.dataset_id,
                    "evaluation_mode": request.evaluation_mode
                },
                user_id=current_user.id,
                username=current_user.username,
                required_cpu_cores=request.required_cpu_cores,
                required_memory_gb=request.required_memory_gb,
                required_gpu_count=request.required_gpu_count,
                estimated_duration_minutes=request.estimated_duration_minutes,
                priority=request.priority
            )
            tasks.append(task)

        # 获取队列状态
        from app.models.task_queue import TaskQueue
        from sqlalchemy import func

        queue_stats = {
            "pending": db.query(TaskQueue).filter(TaskQueue.status == "pending").count(),
            "scheduled": db.query(TaskQueue).filter(TaskQueue.status == "scheduled").count(),
            "running": db.query(TaskQueue).filter(TaskQueue.status == "running").count(),
        }

        return BatchEvaluationResponse(
            success=True,
            message=f"成功提交 {len(tasks)} 个评估任务到队列",
            submitted_count=len(tasks),
            task_ids=[t.id for t in tasks],
            queue_status=queue_stats
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"批量评估提交失败: {str(e)}")


@router.get("/status/{batch_id}")
async def get_batch_evaluation_status(
    batch_id: str,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    """
    获取批量评估任务的状态

    参数:
    - batch_id: 批量任务ID

    返回:
    - 每个任务的执行状态
    - 完成进度
    - 预估剩余时间
    """
    # TODO: 实现批量任务状态跟踪
    # 需要一个批量任务表来跟踪批次信息
    return {
        "batch_id": batch_id,
        "status": "running",
        "total_tasks": 0,
        "completed_tasks": 0,
        "failed_tasks": 0,
        "progress": 0.0,
        "tasks": []
    }


@router.post("/cancel/{batch_id}")
async def cancel_batch_evaluation(
    batch_id: str,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    """
    取消批量评估任务

    参数:
    - batch_id: 批量任务ID

    返回:
    - 取消结果
    """
    # TODO: 实现批量任务取消
    return {
        "success": True,
        "message": f"批量任务 {batch_id} 已取消",
        "cancelled_count": 0
    }


@router.get("/queue/stats")
async def get_evaluation_queue_stats(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    """
    获取评估队列统计信息

    返回:
    - pending: 待处理任务数
    - scheduled: 已调度任务数
    - running: 运行中任务数
    - completed: 已完成任务数
    - failed: 失败任务数
    """
    from app.models.task_queue import TaskQueue

    stats = {
        "pending": db.query(TaskQueue).filter(
            TaskQueue.status == "pending",
            TaskQueue.task_type == "evaluation"
        ).count(),
        "scheduled": db.query(TaskQueue).filter(
            TaskQueue.status == "scheduled",
            TaskQueue.task_type == "evaluation"
        ).count(),
        "running": db.query(TaskQueue).filter(
            TaskQueue.status == "running",
            TaskQueue.task_type == "evaluation"
        ).count(),
        "completed": db.query(TaskQueue).filter(
            TaskQueue.status == "completed",
            TaskQueue.task_type == "evaluation"
        ).count(),
        "failed": db.query(TaskQueue).filter(
            TaskQueue.status == "failed",
            TaskQueue.task_type == "evaluation"
        ).count(),
    }

    return stats


@router.get("/history")
async def get_evaluation_history(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    """
    获取评估历史记录

    参数:
    - skip: 跳过记录数
    - limit: 返回记录数

    返回:
    - 评估历史列表
    """
    from app.models.task_queue import TaskQueue
    from app.models.evaluation import EvaluationTask

    # 获取已完成的评估队列任务
    queue_tasks = db.query(TaskQueue).filter(
        TaskQueue.task_type == "evaluation",
        TaskQueue.user_id == current_user.id
    ).order_by(TaskQueue.created_at.desc()).offset(skip).limit(limit).all()

    # 获取对应的评估任务详情
    result = []
    for qt in queue_tasks:
        import json
        task_config = json.loads(qt.task_config) if qt.task_config else {}
        model_id = task_config.get("model_id")
        dataset_id = task_config.get("dataset_id")

        result.append({
            "queue_task_id": qt.id,
            "task_name": qt.task_name,
            "status": qt.status,
            "model_id": model_id,
            "dataset_id": dataset_id,
            "created_at": qt.created_at,
            "started_at": qt.started_at,
            "completed_at": qt.completed_at,
            "error_message": qt.error_message
        })

    return {
        "total": len(result),
        "items": result
    }
