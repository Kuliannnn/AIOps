"""
评估任务API路由
"""
import logging
import os
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status as http_status, BackgroundTasks
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.auth import get_current_user
from app.schemas.evaluation import EvaluationTaskCreate, EvaluationTaskResponse
from app.services.evaluation import EvaluationService
from app.services.evaluation_executor import evaluation_executor

logger = logging.getLogger(__name__)

# MPS真实评估执行器（默认启用）
USE_MPS_TRAINING = os.getenv("USE_MPS_TRAINING", "true").lower() == "true"
if USE_MPS_TRAINING:
    try:
        import torch
        # 检查MPS是否可用
        mps_available = torch.backends.mps.is_available() if hasattr(torch.backends, 'mps') else False
        if mps_available:
            from app.services.mps_evaluation_executor import MPSEvaluationExecutor
            mps_executor = MPSEvaluationExecutor
            logger.info("✅ MPS真实评估已启用（Apple Silicon GPU加速）")
        else:
            mps_executor = None
            logger.warning("⚠️ MPS不可用，将使用模拟评估")
    except ImportError as e:
        logger.warning(f"⚠️ PyTorch未安装，使用模拟评估: {e}")
        mps_executor = None
else:
    mps_executor = None
    logger.info("ℹ️ 使用模拟评估模式（可通过环境变量USE_MPS_TRAINING=true启用真实评估）")

router = APIRouter(prefix="/evaluation", tags=["评估任务"])


@router.post("", response_model=EvaluationTaskResponse, status_code=http_status.HTTP_201_CREATED)
async def create_evaluation_task(
    data: EvaluationTaskCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """创建评估任务"""
    try:
        service = EvaluationService(db)
        task = service.create(data, user_id=1)
        return EvaluationTaskResponse.model_validate(task)
    except Exception as e:
        logger.error(f"创建评估任务失败: {e}")
        raise HTTPException(status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR, detail="创建失败")


@router.get("")
async def list_evaluation_tasks(
    eval_status: Optional[int] = None,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """获取评估任务列表"""
    try:
        service = EvaluationService(db)
        result = service.list(page=page, page_size=page_size)
        return result
    except Exception as e:
        logger.error(f"查询评估任务列表失败: {e}")
        raise HTTPException(status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR, detail="查询失败")


@router.get("/{task_id}")
async def get_evaluation_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """获取评估任务详情"""
    try:
        service = EvaluationService(db)
        task = service.get_by_id(task_id)
        if not task:
            raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="评估任务不存在")
        return task
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"查询评估任务详情失败: {e}")
        raise HTTPException(status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR, detail="查询失败")


@router.post("/{task_id}/start")
async def start_evaluation(
    task_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """启动评估"""
    try:
        service = EvaluationService(db)
        task = service.start_evaluation(task_id, user_id=1)

        # 选择执行器
        if USE_MPS_TRAINING and mps_executor:
            # 使用MPS真实评估
            executor = mps_executor(db)
            background_tasks.add_task(executor.execute_evaluation, task_id)
            logger.info(f"🚀 启动MPS真实评估: {task.task_name}")
        else:
            # 使用模拟评估
            background_tasks.add_task(evaluation_executor.execute_evaluation, task_id)
            logger.info(f"ℹ️ 启动模拟评估: {task.task_name}")

        return task
    except ValueError as e:
        raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"启动评估失败: {e}")
        raise HTTPException(status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR, detail="启动失败")


@router.post("/{task_id}/stop")
async def stop_evaluation(
    task_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """停止评估"""
    try:
        # 停止执行器
        evaluation_executor.stop_task(task_id)

        service = EvaluationService(db)
        task = service.stop_evaluation(task_id, user_id=1)
        return task
    except ValueError as e:
        raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"停止评估失败: {e}")
        raise HTTPException(status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR, detail="停止失败")


@router.delete("/{task_id}", status_code=http_status.HTTP_204_NO_CONTENT)
async def delete_evaluation_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """删除评估任务"""
    try:
        service = EvaluationService(db)
        service.delete(task_id, user_id=1)
        return None
    except ValueError as e:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"删除评估任务失败: {e}")
        raise HTTPException(status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR, detail="删除失败")
