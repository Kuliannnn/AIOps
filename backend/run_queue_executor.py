#!/usr/bin/env python3
"""
队列执行器守护进程

持续监控队列并执行已调度的任务
"""
import asyncio
import time
from app.core.database import SessionLocal, get_db
from app.services.queue_executor import queue_executor
from app.models.task_queue import TaskQueue, TaskStatus
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def monitor_and_execute():
    """监控并执行队列中的任务"""

    logger.info("🚀 队列执行器启动")
    logger.info("📋 监控队列并执行已调度的任务...")

    while True:
        try:
            # 获取数据库会话
            db = SessionLocal()

            try:
                # 启动所有已调度的任务
                await queue_executor.start_scheduled_tasks(db)

                # 查看当前队列状态
                pending = db.query(TaskQueue).filter(
                    TaskQueue.status == TaskStatus.PENDING.value
                ).count()

                scheduled = db.query(TaskQueue).filter(
                    TaskQueue.status == TaskStatus.SCHEDULED.value
                ).count()

                running = db.query(TaskQueue).filter(
                    TaskQueue.status == TaskStatus.RUNNING.value
                ).count()

                if pending + scheduled + running > 0:
                    logger.info(
                        f"📊 队列状态: "
                        f"pending={pending}, scheduled={scheduled}, running={running}"
                    )

            finally:
                db.close()

            # 每5秒检查一次
            await asyncio.sleep(5)

        except Exception as e:
            logger.error(f"❌ 执行器错误: {e}")
            await asyncio.sleep(10)  # 出错后等待10秒


if __name__ == "__main__":
    try:
        asyncio.run(monitor_and_execute())
    except KeyboardInterrupt:
        logger.info("🛑 队列执行器已停止")
