"""
训练任务执行器 - 异步执行训练任务
"""
import asyncio
import logging
import json
from datetime import datetime
from typing import Optional, Dict, Any
from pathlib import Path
from sqlalchemy.orm import Session
from app.models.training import TrainingTask
from app.models.model import ModelInfo
from app.models.dataset import Dataset
from app.models.task_queue import TaskQueue
from app.core.database import SessionLocal
from app.services.task_scheduler import TaskScheduler
from app.services.notebook_executor import notebook_executor

logger = logging.getLogger(__name__)


class TrainingExecutor:
    """训练执行器类"""

    def __init__(self):
        self.running_tasks: Dict[int, asyncio.Task] = {}

    async def execute_training(self, task_id: int):
        """执行训练任务"""
        db = SessionLocal()
        task = None
        queue_task = None
        notebook_path = None

        try:
            task = db.query(TrainingTask).filter(TrainingTask.id == task_id).first()
            if not task:
                logger.error(f"训练任务不存在: {task_id}")
                return

            # 查找对应的队列任务
            queue_task = db.query(TaskQueue).filter(
                TaskQueue.task_config.like(f'%"training_task_id": {task_id}%')
            ).first()

            logger.info(f"开始执行训练任务: {task.task_name} (id={task_id})")

            # 如果队列任务存在，更新状态为running
            if queue_task:
                queue_task.status = "running"
                queue_task.started_at = datetime.now()

            task.training_status = 2  # 训练中(1=待训练, 2=训练中, 3=已完成, 4=失败, 5=已取消)
            task.start_time = datetime.now()
            task.training_progress = 0.0
            db.commit()

            # 获取模型和数据集信息
            model = db.query(ModelInfo).filter(ModelInfo.id == task.model_id).first()
            if not model:
                raise ValueError(f"模型不存在: id={task.model_id}")

            dataset = db.query(Dataset).filter(Dataset.id == task.dataset_id).first()
            if not dataset:
                raise ValueError(f"数据集不存在: id={task.dataset_id}")

            # 检查是否有自定义的训练脚本
            custom_notebook_path = None
            if task.checkpoint_path and Path(task.checkpoint_path).exists():
                # 使用用户上传的训练脚本
                custom_notebook_path = task.checkpoint_path
                logger.info(f"使用自定义训练脚本: {custom_notebook_path}")

            if custom_notebook_path:
                # 使用自定义脚本
                notebook_path = custom_notebook_path
            else:
                # 自动生成训练脚本
                notebook_path = notebook_executor.create_training_notebook(task, model, dataset)

            # 执行Notebook
            logger.info(f"执行训练脚本: {notebook_path}")
            result = await notebook_executor.execute_notebook(
                notebook_path=notebook_path,
                task_id=task_id,
                db=db,
                timeout=7200  # 2小时超时
            )

            # 解析训练结果
            if result["status"] == "success" and "output_path" in result:
                training_results = notebook_executor.parse_notebook_output(result["output_path"])

                # 更新训练结果
                task.training_progress = 100.0
                task.final_loss = training_results.get("final_loss")
                task.accuracy = training_results.get("accuracy")
                task.checkpoint_path = training_results.get("checkpoint_path")

                # 保存loss曲线
                if training_results.get("loss_curve"):
                    task.loss_curve = json.dumps(training_results["loss_curve"])

                # 保存输出路径
                task.log_path = result["output_path"]

                # 训练完成
                task.training_status = 3  # 已完成(1=待训练, 2=训练中, 3=已完成, 4=失败, 5=已取消)
                task.end_time = datetime.now()

                if queue_task:
                    queue_task.status = "completed"
                    queue_task.completed_at = datetime.now()

                db.commit()
                logger.info(f"训练任务完成: {task.task_name}, loss={task.final_loss}")

            else:
                # 训练失败
                raise Exception(result.get("error", "未知错误"))

        except asyncio.CancelledError:
            logger.info(f"训练任务被取消: {task.task_name if task else task_id}")
            if task:
                task.training_status = 5  # 已取消(1=待训练, 2=训练中, 3=已完成, 4=失败, 5=已取消)
                task.end_time = datetime.now()

                if queue_task:
                    queue_task.status = "cancelled"
                    queue_task.completed_at = datetime.now()

                db.commit()
        except Exception as e:
            logger.error(f"训练任务执行失败: {e}", exc_info=True)
            if task:
                task.training_status = 4  # 失败
                task.end_time = datetime.now()

            # 更新队列任务状态
            if queue_task:
                queue_task.status = "failed"
                queue_task.error_message = str(e)
                queue_task.completed_at = datetime.now()

            db.commit()
        finally:
            # 释放队列任务资源
            if queue_task:
                try:
                    TaskScheduler.release_task_resources(db, queue_task.id)
                    logger.info(f"已释放队列任务资源: queue_id={queue_task.id}")
                except Exception as e:
                    logger.error(f"释放资源失败: {e}")

            db.close()
            if task_id in self.running_tasks:
                del self.running_tasks[task_id]

    def start_task(self, task_id: int):
        """启动训练任务"""
        if task_id in self.running_tasks:
            logger.warning(f"任务 {task_id} 已在运行中")
            return

        task = asyncio.create_task(self.execute_training(task_id))
        self.running_tasks[task_id] = task
        logger.info(f"训练任务已加入执行队列: {task_id}")

    def stop_task(self, task_id: int):
        """停止训练任务"""
        if task_id in self.running_tasks:
            task = self.running_tasks[task_id]
            task.cancel()
            del self.running_tasks[task_id]
            logger.info(f"训练任务已停止: {task_id}")


# 全局执行器实例
training_executor = TrainingExecutor()
