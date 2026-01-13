"""
训练任务API路由
"""
import logging
import os
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.auth import get_current_user
from app.schemas.training import TrainingTaskCreate, TrainingTaskUpdate, TrainingTaskResponse
from app.services.training import TrainingService
from app.services.training_executor import training_executor
from app.services.task_scheduler import TaskScheduler

logger = logging.getLogger(__name__)

# MPS真实训练执行器（可选）
USE_MPS_TRAINING = os.getenv("USE_MPS_TRAINING", "false").lower() == "true"
if USE_MPS_TRAINING:
    try:
        from app.services.mps_training_executor import MPSTrainingExecutor
        mps_executor = MPSTrainingExecutor
        logger.info("✅ MPS真实训练已启用")
    except ImportError as e:
        logger.warning(f"⚠️ MPS训练器导入失败，使用模拟训练: {e}")
        mps_executor = None
else:
    mps_executor = None
    logger.info("ℹ️ 使用模拟训练模式")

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


@router.get("/{task_id}", response_model=dict)
async def get_training_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """获取训练任务详情(包含模型和数据集信息)"""
    try:
        service = TrainingService(db)
        task = service.get_by_id(task_id)
        if not task:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="训练任务不存在")

        # 查询模型信息
        from app.models.model import ModelInfo
        model = db.query(ModelInfo).filter(ModelInfo.id == task.model_id).first()

        # 查询数据集信息
        from app.models.dataset import Dataset
        dataset = db.query(Dataset).filter(Dataset.id == task.dataset_id).first()

        # 构建返回数据
        result = TrainingTaskResponse.model_validate(task).dict()
        result['model_name'] = model.model_name if model else None
        result['model_file_path'] = model.file_path if model else None
        result['dataset_name'] = dataset.dataset_name if dataset else None
        result['dataset_file_path'] = dataset.file_path if dataset else None
        result['dataset_size'] = dataset.data_size if dataset else None

        return result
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
    """启动训练 - 提交到任务队列"""
    try:
        service = TrainingService(db)
        task = service.get_by_id(task_id)

        if not task:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="训练任务不存在")

        # 提交到任务队列
        # 从hyperparameters中提取训练参数
        hyperparams = task.hyperparameters or {}
        queued_task = TaskScheduler.submit_task(
            db=db,
            task_type="training",
            task_name=f"训练-{task.task_name}",
            task_config={
                "training_task_id": task_id,
                "model_id": task.model_id,
                "dataset_id": task.dataset_id,
                "epochs": hyperparams.get("epochs", 3),
                "batch_size": hyperparams.get("batch_size", 8),
                "learning_rate": hyperparams.get("learning_rate", 0.001)
            },
            user_id=current_user.id if hasattr(current_user, 'id') else 1,
            username=current_user.username if hasattr(current_user, 'username') else "admin",
            required_cpu_cores=4,
            required_memory_gb=8,
            required_gpu_count=1 if task.device_type == 'gpu' else 0,
            estimated_duration_minutes=task.estimated_duration or 120,
            priority="medium"
        )

        logger.info(f"✅ 训练任务已提交到队列: task_id={task_id}, queue_id={queued_task.id}, status={queued_task.status}")

        # 尝试自动调度任务（如果有可用节点）
        try:
            scheduled_count = TaskScheduler.schedule_pending_tasks(db)
            if scheduled_count > 0:
                db.refresh(queued_task)
                logger.info(f"✅ 自动调度成功，队列任务状态: {queued_task.status}")
        except Exception as e:
            logger.warning(f"⚠️ 自动调度失败: {e}")

        # 直接启动训练（无论是否调度，都启动训练）
        if USE_MPS_TRAINING and mps_executor:
            # 使用MPS真实训练
            executor = mps_executor(db)
            background_tasks.add_task(executor.execute_training, task_id)
            logger.info(f"🚀 启动MPS真实训练: {task.task_name}")
        else:
            # 使用训练执行器
            training_executor.start_task(task_id)
            logger.info(f"🚀 启动训练任务: {task.task_name}")

        # 更新训练任务状态
        task.training_status = 2  # 运行中
        db.commit()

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

        # 查找并取消队列任务
        from app.models.task_queue import TaskQueue
        queue_task = db.query(TaskQueue).filter(
            TaskQueue.task_config.like(f'%"training_task_id": {task_id}%'),
            TaskQueue.status.in_(['pending', 'scheduled', 'running'])
        ).first()

        if queue_task:
            TaskScheduler.cancel_task(db, queue_task.id, current_user.id if hasattr(current_user, 'id') else 1)
            logger.info(f"已取消队列任务: queue_id={queue_task.id}")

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
