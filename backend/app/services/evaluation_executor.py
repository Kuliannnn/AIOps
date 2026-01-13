"""
评估任务执行器 - 异步执行评估任务
"""
import asyncio
import logging
import json
from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from app.models.evaluation import EvaluationTask
from app.core.database import SessionLocal

logger = logging.getLogger(__name__)


class EvalStatus:
    """评估任务状态码常量"""
    PENDING = 0       # 待评估
    RUNNING = 1       # 评估中
    COMPLETED = 2     # 已完成
    FAILED = 3        # 失败
    CANCELLED = 4     # 已取消


class EvaluationExecutor:
    """评估执行器类"""

    def __init__(self):
        self.running_tasks: Dict[int, asyncio.Task] = {}

    async def execute_evaluation(self, task_id: int):
        """执行评估任务"""
        db = SessionLocal()
        task = None
        try:
            task = db.query(EvaluationTask).filter(EvaluationTask.id == task_id).first()
            if not task:
                logger.error(f"评估任务不存在: {task_id}")
                return

            logger.info(f"开始执行评估任务: {task.task_name} (id={task_id})")

            # 模拟评估过程
            total_steps = 50
            metrics_history = []

            for step in range(total_steps):
                # 检查任务是否被取消
                db.refresh(task)
                if task.eval_status == EvalStatus.CANCELLED:  # 已取消
                    logger.info(f"评估任务被取消: {task.task_name}")
                    return

                # 更新进度
                progress = (step + 1) / total_steps * 100

                # 模拟指标计算
                accuracy = 0.85 + (step / total_steps) * 0.10
                precision = 0.82 + (step / total_steps) * 0.12
                recall = 0.80 + (step / total_steps) * 0.15
                f1_score = 2 * (precision * recall) / (precision + recall)

                metrics = {
                    "accuracy": accuracy,
                    "precision": precision,
                    "recall": recall,
                    "f1_score": f1_score
                }
                metrics_history.append(metrics)

                task.evaluation_progress = progress
                task.evaluation_metrics = json.dumps(metrics)
                task.updated_at = datetime.now()

                db.commit()

                # 模拟评估耗时
                await asyncio.sleep(0.1)

            # 评估完成
            task.eval_status = EvalStatus.COMPLETED  # 已完成
            task.end_time = datetime.now()
            task.evaluation_progress = 100.0
            task.evaluation_report = json.dumps({
                "final_metrics": metrics_history[-1],
                "all_metrics": metrics_history
            })
            db.commit()

            logger.info(f"评估任务完成: {task.task_name} (id={task_id})")

        except Exception as e:
            logger.error(f"评估任务执行失败: {e}")
            if task:
                task.eval_status = EvalStatus.FAILED  # 失败
                task.end_time = datetime.now()
                db.commit()
        finally:
            db.close()
            if task_id in self.running_tasks:
                del self.running_tasks[task_id]

    def start_task(self, task_id: int):
        """启动评估任务"""
        if task_id in self.running_tasks:
            logger.warning(f"任务 {task_id} 已在运行中")
            return

        task = asyncio.create_task(self.execute_evaluation(task_id))
        self.running_tasks[task_id] = task
        logger.info(f"评估任务已加入执行队列: {task_id}")

    def stop_task(self, task_id: int):
        """停止评估任务"""
        if task_id in self.running_tasks:
            task = self.running_tasks[task_id]
            task.cancel()
            del self.running_tasks[task_id]
            logger.info(f"评估任务已停止: {task_id}")


# 全局执行器实例
evaluation_executor = EvaluationExecutor()
