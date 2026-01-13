"""
训练任务API路由 - 集成执行器
"""
import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.auth import get_current_user
from app.schemas.training import TrainingTaskCreate, TrainingTaskUpdate, TrainingTaskResponse
from app.services.training import TrainingService
from app.services.training_executor import training_executor

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/training", tags=["训练任务"])


@router.post("", response_model=TrainingTaskResponse, status_code=status.HTTP_201_CREATED)
async def create_training_task(
    data: TrainingTaskCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """创建训练任务"""
    try:
        logger.info(f"用户 {1} 创建训练任务: {data.task_name}")
        service = TrainingService(db)
        task = service.create(data, user_id=1)
        return TrainingTaskResponse.model_validate(task)
    except Exception as e:
        logger.error(f"创建训练任务失败: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="创建失败")


@router.get("", response_model=list)
async def list_training_tasks(
    status: Optional[int] = None,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """获取训练任务列表"""
    try:
        service = TrainingService(db)
        result = service.list(status=status, page=page, page_size=page_size)
        return [TrainingTaskResponse.model_validate(t) for t in result['items']]
    except Exception as e:
        logger.error(f"查询训练任务列表失败: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="查询失败")


@router.get("/{task_id}", response_model=TrainingTaskResponse)
async def get_training_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """获取训练任务详情"""
    try:
        service = TrainingService(db)
        task = service.get_by_id(task_id)
        if not task:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="训练任务不存在")
        return TrainingTaskResponse.model_validate(task)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"查询训练任务详情失败: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="查询失败")


@router.post("/{task_id}/start", response_model=TrainingTaskResponse)
async def start_training(
    task_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """启动训练"""
    try:
        service = TrainingService(db)
        task = service.start_training(task_id, user_id=1)

        # 启动后台训练任务
        background_tasks.add_task(training_executor.execute_training, task_id)

        return TrainingTaskResponse.model_validate(task)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"启动训练失败: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="启动失败")


@router.post("/{task_id}/stop", response_model=TrainingTaskResponse)
async def stop_training(
    task_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """停止训练"""
    try:
        # 停止执行器
        training_executor.stop_task(task_id)

        service = TrainingService(db)
        task = service.stop_training(task_id, user_id=1)
        return TrainingTaskResponse.model_validate(task)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"停止训练失败: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="停止失败")


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_training_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """删除训练任务"""
    try:
        service = TrainingService(db)
        service.delete(task_id, user_id=1)
        return None
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"删除训练任务失败: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="删除失败")
