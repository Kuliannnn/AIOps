"""
训练服务集成 - 集成执行器
"""
from app.services.training_executor import training_executor


def start_training_executor(task_id: int):
    """启动训练执行器"""
    training_executor.start_task(task_id)


def stop_training_executor(task_id: int):
    """停止训练执行器"""
    training_executor.stop_task(task_id)
