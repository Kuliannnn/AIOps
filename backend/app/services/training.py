"""
训练任务服务层
"""
import logging
from typing import Optional, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models.training import TrainingTask
from app.schemas.training import TrainingTaskCreate, TrainingTaskUpdate

logger = logging.getLogger(__name__)


class TrainingService:
    """训练任务服务类"""

    def __init__(self, db: Session):
        self.db = db

    def create(self, data: TrainingTaskCreate, user_id: int) -> TrainingTask:
        """创建训练任务"""
        try:
            logger.info(f"创建训练任务: {data.task_name}")

            task = TrainingTask(
                task_name=data.task_name,
                model_id=data.model_id,
                dataset_id=data.dataset_id,
                algorithm=data.algorithm,
                hyperparameters=data.hyperparameters,
                gpu_config=data.gpu_config,
                estimated_duration=data.estimated_duration,
                remark=data.remark,
                created_by=user_id,
                updated_by=user_id
            )

            self.db.add(task)
            self.db.commit()
            self.db.refresh(task)

            logger.info(f"训练任务创建成功: id={task.id}")
            return task

        except Exception as e:
            logger.error(f"创建训练任务失败: {e}")
            self.db.rollback()
            raise

    def get_by_id(self, task_id: int) -> Optional[TrainingTask]:
        """根据ID获取训练任务"""
        try:
            task = self.db.query(TrainingTask).filter(
                and_(
                    TrainingTask.id == task_id,
                    TrainingTask.is_deleted == 0
                )
            ).first()
            return task
        except Exception as e:
            logger.error(f"查询训练任务失败: task_id={task_id}, error={e}")
            raise

    def list(self, user_id: Optional[int] = None, status: Optional[int] = None, page: int = 1, page_size: int = 20) -> Dict[str, Any]:
        """获取训练任务列表"""
        try:
            query = self.db.query(TrainingTask).filter(TrainingTask.is_deleted == 0)

            if status:
                query = query.filter(TrainingTask.training_status == status)

            total = query.count()
            offset = (page - 1) * page_size
            items = query.order_by(TrainingTask.created_at.desc()).offset(offset).limit(page_size).all()

            return {
                'items': items,
                'total': total,
                'page': page,
                'page_size': page_size
            }

        except Exception as e:
            logger.error(f"查询训练任务列表失败: {e}")
            raise

    def start_training(self, task_id: int, user_id: int) -> TrainingTask:
        """启动训练"""
        try:
            task = self.get_by_id(task_id)
            if not task:
                raise ValueError(f"训练任务不存在: id={task_id}")

            if task.training_status != 1:
                raise ValueError("只能启动状态为'待训练'的任务")

            # 更新状态为训练中
            task.training_status = 2
            task.start_time = datetime.now()
            task.updated_by = user_id

            self.db.commit()
            self.db.refresh(task)

            logger.info(f"训练任务已启动: id={task_id}")

            # TODO: 调用实际的训练服务
            # self._execute_training(task)

            return task

        except Exception as e:
            logger.error(f"启动训练失败: task_id={task_id}, error={e}")
            self.db.rollback()
            raise

    def stop_training(self, task_id: int, user_id: int) -> TrainingTask:
        """停止训练"""
        try:
            task = self.get_by_id(task_id)
            if not task:
                raise ValueError(f"训练任务不存在: id={task_id}")

            if task.training_status != 2:
                raise ValueError("只能停止状态为'训练中'的任务")

            # 更新状态为已取消
            task.training_status = 5
            task.end_time = datetime.now()
            task.updated_by = user_id

            self.db.commit()
            self.db.refresh(task)

            logger.info(f"训练任务已停止: id={task_id}")

            # TODO: 调用停止训练的服务
            # self._stop_training_process(task)

            return task

        except Exception as e:
            logger.error(f"停止训练失败: task_id={task_id}, error={e}")
            self.db.rollback()
            raise

    def update_progress(self, task_id: int, progress: float, loss: Optional[float] = None, loss_curve: Optional[Dict] = None) -> bool:
        """更新训练进度"""
        try:
            task = self.get_by_id(task_id)
            if not task:
                return False

            task.training_progress = progress
            if loss is not None:
                task.final_loss = loss
            if loss_curve is not None:
                task.loss_curve = loss_curve

            self.db.commit()
            return True

        except Exception as e:
            logger.error(f"更新训练进度失败: task_id={task_id}, error={e}")
            return False

    def delete(self, task_id: int, user_id: int) -> bool:
        """删除训练任务（逻辑删除）"""
        try:
            task = self.get_by_id(task_id)
            if not task:
                raise ValueError(f"训练任务不存在: id={task_id}")

            # 修改 task_name 以释放名称占用
            # 格式: 原名称_deleted_任务ID_时间戳
            original_name = task.task_name
            task.task_name = f"{original_name}_deleted_{task_id}_{int(datetime.now().timestamp())}"
            task.is_deleted = 1
            task.updated_by = user_id
            self.db.commit()

            logger.info(f"训练任务已删除: id={task_id}, 原名称: {original_name}")
            return True

        except Exception as e:
            logger.error(f"删除训练任务失败: task_id={task_id}, error={e}")
            self.db.rollback()
            raise
