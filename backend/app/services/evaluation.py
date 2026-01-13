"""评测任务服务层"""
from datetime import datetime
import logging
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models.evaluation import EvaluationTask
from app.schemas.evaluation import EvaluationTaskCreate

logger = logging.getLogger(__name__)


class EvaluationService:
    """评测任务服务类"""

    def __init__(self, db: Session):
        self.db = db

    def create(self, data: EvaluationTaskCreate, user_id: int) -> EvaluationTask:
        """创建评测任务"""
        try:
            logger.info(f"创建评测任务: {data.task_name}")

            task = EvaluationTask(
                task_name=data.task_name,
                model_id=data.model_id,
                dataset_id=data.dataset_id,
                evaluation_mode=data.evaluation_mode,
                test_dataset_path=data.test_dataset_path,
                remark=data.remark,
                created_by=user_id,
                updated_by=user_id
            )

            self.db.add(task)
            self.db.commit()
            self.db.refresh(task)

            logger.info(f"评测任务创建成功: id={task.id}")
            return task

        except Exception as e:
            logger.error(f"创建评测任务失败: {e}")
            self.db.rollback()
            raise

    def get_by_id(self, task_id: int) -> Optional[EvaluationTask]:
        """根据ID获取评测任务"""
        try:
            task = self.db.query(EvaluationTask).filter(
                and_(
                    EvaluationTask.id == task_id,
                    EvaluationTask.is_deleted == 0
                )
            ).first()
            return task
        except Exception as e:
            logger.error(f"查询评测任务失败: task_id={task_id}, error={e}")
            raise

    def list(self, page: int = 1, page_size: int = 20) -> Dict[str, Any]:
        """获取评测任务列表"""
        try:
            query = self.db.query(EvaluationTask).filter(EvaluationTask.is_deleted == 0)

            total = query.count()
            offset = (page - 1) * page_size
            items = query.order_by(EvaluationTask.created_at.desc()).offset(offset).limit(page_size).all()

            return {
                'items': items,
                'total': total,
                'page': page,
                'page_size': page_size
            }

        except Exception as e:
            logger.error(f"查询评测任务列表失败: {e}")
            raise

    def run_evaluation(self, task_id: int, user_id: int) -> EvaluationTask:
        """运行评测"""
        try:
            task = self.get_by_id(task_id)
            if not task:
                raise ValueError(f"评测任务不存在: id={task_id}")

            task.eval_status = 1  # 评测中
            task.start_time = datetime.now()
            task.updated_by = user_id

            self.db.commit()
            self.db.refresh(task)

            logger.info(f"评测任务已启动: id={task_id}")

            # TODO: 调用实际的评测服务
            # result = self._execute_evaluation(task)

            return task

        except Exception as e:
            logger.error(f"运行评测失败: task_id={task_id}, error={e}")
            self.db.rollback()
            raise

    def start_evaluation(self, task_id: int, user_id: int) -> EvaluationTask:
        """启动评测"""
        return self.run_evaluation(task_id, user_id)

    def stop_evaluation(self, task_id: int, user_id: int) -> EvaluationTask:
        """停止评测"""
        try:
            task = self.get_by_id(task_id)
            if not task:
                raise ValueError(f"评测任务不存在: id={task_id}")

            task.eval_status = 4  # 已取消
            task.end_time = datetime.now()
            task.updated_by = user_id

            self.db.commit()
            self.db.refresh(task)

            logger.info(f"评测任务已停止: id={task_id}")
            return task

        except Exception as e:
            logger.error(f"停止评测失败: task_id={task_id}, error={e}")
            self.db.rollback()
            raise

    def delete(self, task_id: int, user_id: int) -> bool:
        """删除评测任务（逻辑删除）"""
        try:
            task = self.get_by_id(task_id)
            if not task:
                raise ValueError(f"评测任务不存在: id={task_id}")

            task.is_deleted = 1
            task.updated_by = user_id
            self.db.commit()

            logger.info(f"评测任务已删除: id={task_id}")
            return True

        except Exception as e:
            logger.error(f"删除评测任务失败: task_id={task_id}, error={e}")
            self.db.rollback()
            raise
