"""
任务队列管理API
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

from app.core.database import get_db
from app.core.auth import get_current_user, require_roles
from app.models.user import User as UserModel
from app.services.task_scheduler import TaskScheduler

router = APIRouter()


# ============================
# Pydantic模型
# ============================

class TaskSubmitRequest(BaseModel):
    """任务提交请求"""
    task_type: str = Field(..., description="任务类型: training/evaluation/deployment")
    task_name: str = Field(..., min_length=1, max_length=200, description="任务名称")
    task_config: dict = Field(..., description="任务配置")
    required_cpu_cores: int = Field(default=2, ge=1, le=16, description="所需CPU核心数")
    required_memory_gb: int = Field(default=4, ge=1, le=64, description="所需内存(GB)")
    required_gpu_count: int = Field(default=0, ge=0, le=8, description="所需GPU数量")
    estimated_duration_minutes: int = Field(default=60, ge=1, description="预计耗时(分钟)")
    priority: str = Field(default="medium", description="优先级: low/medium/high/urgent")


class TaskQueueResponse(BaseModel):
    """任务队列响应"""
    id: int
    task_type: str
    task_name: str
    priority: str
    status: str
    required_cpu_cores: int
    required_memory_gb: int
    required_gpu_count: int
    estimated_duration_minutes: Optional[int]
    assigned_node_id: Optional[int]
    assigned_node_name: Optional[str]
    assigned_at: Optional[datetime]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    error_message: Optional[str]
    user_id: int
    username: Optional[str]
    retry_count: int
    max_retries: int
    created_at: Optional[datetime]
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


class QueueStatusResponse(BaseModel):
    """队列状态响应"""
    pending: int
    scheduled: int
    running: int
    total_waiting: int


# ============================
# API端点
# ============================

@router.post("/queue/submit", tags=["任务队列"])
async def submit_task_to_queue(
    task_data: TaskSubmitRequest,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    提交任务到队列

    需要登录权限

    任务会自动调度到合适的节点执行
    """
    try:
        task = TaskScheduler.submit_task(
            db=db,
            task_type=task_data.task_type,
            task_name=task_data.task_name,
            task_config=task_data.task_config,
            user_id=current_user.id,
            username=current_user.username,
            required_cpu_cores=task_data.required_cpu_cores,
            required_memory_gb=task_data.required_memory_gb,
            required_gpu_count=task_data.required_gpu_count,
            estimated_duration_minutes=task_data.estimated_duration_minutes,
            priority=task_data.priority
        )

        return {
            "message": "任务已提交到队列",
            "task_id": task.id,
            "status": task.status,
            "priority": task.priority
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"提交任务失败: {str(e)}"
        )


@router.get("/queue/my", response_model=List[TaskQueueResponse], tags=["任务队列"])
async def get_my_queued_tasks(
    status: Optional[str] = None,
    limit: int = 50,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取我的任务队列

    需要登录权限
    """
    tasks = TaskScheduler.get_user_tasks(
        db=db,
        user_id=current_user.id,
        status=status,
        limit=limit
    )

    return [TaskQueueResponse.model_validate(task, from_attributes=True) for task in tasks]


@router.get("/queue/status", response_model=QueueStatusResponse, tags=["任务队列"])
async def get_queue_status(
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取队列状态统计

    需要登录权限
    """
    status_info = TaskScheduler.get_queue_status(db)
    return QueueStatusResponse(**status_info)


@router.post("/queue/{task_id}/cancel", tags=["任务队列"])
async def cancel_queued_task(
    task_id: int,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    取消队列中的任务

    需要登录权限

    只能取消自己提交的pending或scheduled状态的任务
    """
    success = TaskScheduler.cancel_task(db, task_id, current_user.id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="取消任务失败: 任务不存在、不属于您或已开始执行"
        )

    return {"message": "任务已取消", "task_id": task_id}


@router.post("/queue/schedule", tags=["任务队列"])
async def trigger_schedule(
    current_user: UserModel = Depends(require_roles("admin")),
    db: Session = Depends(get_db)
):
    """
    手动触发任务调度 (仅管理员)

    需要管理员权限

    尝试调度队列中等待的任务
    """
    try:
        scheduled_count = TaskScheduler.schedule_pending_tasks(db)

        return {
            "message": "调度完成",
            "scheduled_count": scheduled_count
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"调度失败: {str(e)}"
        )


@router.get("/queue/all", response_model=List[TaskQueueResponse], tags=["任务队列"])
async def get_all_queued_tasks(
    status: Optional[str] = None,
    limit: int = 100,
    current_user: UserModel = Depends(require_roles("admin")),
    db: Session = Depends(get_db)
):
    """
    获取所有任务队列 (仅管理员)

    需要管理员权限
    """
    from app.models.task_queue import TaskQueue

    query = db.query(TaskQueue)

    if status:
        query = query.filter(TaskQueue.status == status)

    tasks = query.order_by(TaskQueue.created_at.desc()).limit(limit).all()

    return [TaskQueueResponse.model_validate(task, from_attributes=True) for task in tasks]


@router.get("/nodes/{node_id}/workload", tags=["任务队列"])
async def get_node_workload(
    node_id: int,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取节点工作负载

    需要登录权限
    """
    workload = TaskScheduler.get_node_workload(db, node_id)

    if not workload:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="节点不存在"
        )

    return workload
