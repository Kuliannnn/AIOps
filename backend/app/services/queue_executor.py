"""
队列任务执行器 - 真正执行队列中的任务

这个组件将任务队列系统与训练执行系统连接起来
"""
import asyncio
import logging
from typing import Dict
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.task_queue import TaskQueue, TaskStatus
from app.services.training_executor import training_executor

logger = logging.getLogger(__name__)


class QueueExecutor:
    """队列执行器 - 执行已调度的任务"""

    def __init__(self):
        self.running_tasks: Dict[int, asyncio.Task] = {}

    async def start_scheduled_tasks(self, db: Session):
        """
        启动所有已调度但未运行的任务

        Args:
            db: 数据库会话
        """
        # 查询所有 scheduled 状态的任务
        scheduled_tasks = db.query(TaskQueue).filter(
            TaskQueue.status == TaskStatus.SCHEDULED.value
        ).all()

        logger.info(f"🔍 找到 {len(scheduled_tasks)} 个已调度的任务")

        for task in scheduled_tasks:
            # 如果任务已经在运行，跳过
            if task.id in self.running_tasks:
                continue

            # 启动任务
            logger.info(f"🚀 启动任务: {task.task_name} (ID: {task.id})")
            await self._execute_task(db, task)

    async def _execute_task(self, db: Session, task: TaskQueue):
        """
        执行单个任务

        Args:
            db: 数据库会话
            task: 任务对象
        """
        try:
            # 1. 更新状态为运行中
            task.status = TaskStatus.RUNNING.value
            task.started_at = datetime.now()
            db.commit()

            logger.info(f"✅ 任务 {task.id} 状态更新为: running")

            # 2. 根据任务类型执行
            if task.task_type == "training":
                await self._execute_training_task(db, task)
            elif task.task_type == "evaluation":
                await self._execute_evaluation_task(db, task)
            elif task.task_type == "deployment":
                await self._execute_deployment_task(db, task)
            else:
                raise ValueError(f"不支持的任务类型: {task.task_type}")

            # 3. 任务完成
            task.status = TaskStatus.COMPLETED.value
            task.completed_at = datetime.now()
            db.commit()

            logger.info(f"✅ 任务 {task.id} 完成")

        except Exception as e:
            logger.error(f"❌ 任务 {task.id} 执行失败: {e}")

            # 4. 任务失败
            task.status = TaskStatus.FAILED.value
            task.error_message = str(e)
            task.completed_at = datetime.now()

            # 检查是否需要重试
            if task.retry_count < task.max_retries:
                task.retry_count += 1
                task.status = TaskStatus.PENDING.value  # 重新排队
                logger.info(f"🔄 任务 {task.id} 将重试 ({task.retry_count}/{task.max_retries})")

            db.commit()

        finally:
            # 5. 释放资源
            from app.services.task_scheduler import TaskScheduler
            TaskScheduler.release_task_resources(db, task.id)

            # 从运行列表移除
            if task.id in self.running_tasks:
                del self.running_tasks[task.id]

    async def _execute_training_task(self, db: Session, task: TaskQueue):
        """执行训练任务"""
        import json

        # 解析任务配置
        task_config = json.loads(task.task_config)

        # 创建对应的 training_task 记录
        from app.services.training import TrainingService
        from app.schemas.training import TrainingTaskCreate

        service = TrainingService(db)

        # 构建训练任务数据
        training_data = TrainingTaskCreate(
            task_name=task.task_name,
            model_id=task_config.get("model_id", 1),
            dataset_id=task_config.get("dataset_id", 1),
            algorithm=task_config.get("algorithm", "lora"),
            epochs=task_config.get("epochs", 3),
            batch_size=task_config.get("batch_size", 8),
            learning_rate=task_config.get("learning_rate", 0.001),
            device_type=task_config.get("device_type", "cpu"),
            framework=task_config.get("framework", "transformers")
        )

        # 创建训练任务
        training_task = service.create(training_data, user_id=task.user_id)

        # 启动训练
        logger.info(f"🎯 开始训练任务 {training_task.id}")
        training_executor.start_task(training_task.id)

        # 等待训练完成
        while True:
            await asyncio.sleep(5)

            # 刷新任务状态
            db.refresh(training_task)

            if training_task.training_status == 3:  # completed
                logger.info(f"✅ 训练任务 {training_task.id} 完成")
                break
            elif training_task.training_status == 4:  # failed
                raise Exception(f"训练任务失败: {training_task.error_message}")
            elif training_task.training_status == 5:  # cancelled
                raise Exception("训练任务已取消")

    async def _execute_evaluation_task(self, db: Session, task: TaskQueue):
        """执行评估任务"""
        import json

        # 解析任务配置
        task_config = json.loads(task.task_config)

        # 创建对应的 evaluation_task 记录
        from app.services.evaluation import EvaluationService
        from app.schemas.evaluation import EvaluationTaskCreate

        service = EvaluationService(db)

        # 构建评估任务数据
        evaluation_data = EvaluationTaskCreate(
            task_name=task.task_name,
            model_id=task_config.get("model_id"),
            dataset_id=task_config.get("dataset_id"),
            evaluation_mode=task_config.get("evaluation_mode", 1),  # 1=自动评估
            test_dataset_path=task_config.get("test_dataset_path")
        )

        # 创建评估任务
        eval_task = service.create(evaluation_data, user_id=task.user_id)

        # 启动评估（使用MPS评估执行器）
        logger.info(f"🎯 开始评估任务 {eval_task.id}")
        from app.services.mps_evaluation_executor import MPSEvaluationExecutor

        executor = MPSEvaluationExecutor(db)
        await executor.execute_evaluation(eval_task.id)

        # 等待评估完成
        while True:
            await asyncio.sleep(5)

            # 刷新任务状态
            db.refresh(eval_task)

            if eval_task.eval_status == 2:  # completed
                logger.info(f"✅ 评估任务 {eval_task.id} 完成")
                break
            elif eval_task.eval_status == 3:  # failed
                raise Exception(f"评估任务失败: {eval_task.error_message or '未知错误'}")
            elif eval_task.eval_status == 4:  # cancelled
                raise Exception("评估任务已取消")

    async def _execute_deployment_task(self, db: Session, task: TaskQueue):
        """执行部署任务"""
        # TODO: 实现部署任务执行逻辑
        logger.warning(f"⚠️ 部署任务尚未实现: {task.task_name}")
        await asyncio.sleep(1)  # 模拟执行


# 全局执行器实例
queue_executor = QueueExecutor()
