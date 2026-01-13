"""
任务调度服务 - 轻量级多节点任务调度器
"""
import json
from typing import List, Optional, Dict
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.models.task_queue import TaskQueue, TaskStatus, TaskPriority, NodeAllocation
from app.models.resource_node import ResourceNode
from app.models.training import TrainingTask


class TaskScheduler:
    """任务调度器 - 轻量级实现"""

    @staticmethod
    def submit_task(
        db: Session,
        task_type: str,
        task_name: str,
        task_config: dict,
        user_id: int,
        username: str,
        required_cpu_cores: int = 2,
        required_memory_gb: int = 4,
        required_gpu_count: int = 0,
        estimated_duration_minutes: int = 60,
        priority: str = TaskPriority.MEDIUM.value
    ) -> TaskQueue:
        """
        提交任务到队列

        Args:
            db: 数据库会话
            task_type: 任务类型 (training/evaluation/deployment)
            task_name: 任务名称
            task_config: 任务配置 (字典)
            user_id: 用户ID
            username: 用户名
            required_cpu_cores: 所需CPU核心数
            required_memory_gb: 所需内存(GB)
            required_gpu_count: 所需GPU数量
            estimated_duration_minutes: 预计耗时(分钟)
            priority: 优先级

        Returns:
            创建的任务队列对象
        """
        task = TaskQueue(
            task_type=task_type,
            task_name=task_name,
            task_config=json.dumps(task_config, ensure_ascii=False),
            priority=priority,
            status=TaskStatus.PENDING.value,
            required_cpu_cores=required_cpu_cores,
            required_memory_gb=required_memory_gb,
            required_gpu_count=required_gpu_count,
            estimated_duration_minutes=estimated_duration_minutes,
            user_id=user_id,
            username=username
        )

        db.add(task)
        db.commit()
        db.refresh(task)

        # 尝试立即调度
        TaskScheduler.schedule_pending_tasks(db)

        return task

    @staticmethod
    def get_available_nodes(db: Session) -> List[ResourceNode]:
        """
        获取可用节点列表

        Args:
            db: 数据库会话

        Returns:
            可用节点列表
        """
        # 获取所有active状态的节点
        nodes = db.query(ResourceNode).filter(
            ResourceNode.status == 'active'
        ).all()

        available_nodes = []
        for node in nodes:
            # 计算可用资源
            available_cpu = node.cpu_total - node.cpu_used
            available_memory = node.memory_total - node.memory_used
            available_gpu = node.gpu_count - node.gpu_used

            # 节点可用条件: 至少有一些剩余资源
            if available_cpu > 0 and available_memory > 0:
                available_nodes.append({
                    'node': node,
                    'available_cpu': available_cpu,
                    'available_memory': available_memory,
                    'available_gpu': available_gpu
                })

        return available_nodes

    @staticmethod
    def select_node(
        required_cpu_cores: int,
        required_memory_gb: int,
        required_gpu_count: int,
        available_nodes: List[Dict]
    ) -> Optional[ResourceNode]:
        """
        选择最优节点 - 简单的负载均衡策略

        策略:
        1. 过滤掉资源不足的节点
        2. 选择资源使用率最低的节点 (负载均衡)

        Args:
            required_cpu_cores: 所需CPU核心数
            required_memory_gb: 所需内存(GB)
            required_gpu_count: 所需GPU数量
            available_nodes: 可用节点列表

        Returns:
            选中的节点,如果没有合适的返回None
        """
        # 过滤: 只保留资源充足的节点
        suitable_nodes = []
        for node_info in available_nodes:
            node = node_info['node']
            if (node_info['available_cpu'] >= required_cpu_cores and
                node_info['available_memory'] >= required_memory_gb and
                node_info['available_gpu'] >= required_gpu_count):
                suitable_nodes.append(node_info)

        if not suitable_nodes:
            return None

        # 选择: 负载最低的节点
        # 计算节点总负载率
        def calculate_load(node_info):
            node = node_info['node']
            cpu_load = node.cpu_used / node.cpu_total if node.cpu_total > 0 else 0
            memory_load = node.memory_used / node.memory_total if node.memory_total > 0 else 0
            gpu_load = node.gpu_used / node.gpu_count if node.gpu_count > 0 else 0
            return (cpu_load + memory_load + gpu_load) / 3

        best_node_info = min(suitable_nodes, key=calculate_load)
        return best_node_info['node']

    @staticmethod
    def schedule_pending_tasks(db: Session) -> int:
        """
        调度等待中的任务

        Args:
            db: 数据库会话

        Returns:
            成功调度的任务数量
        """
        # 获取所有等待中的任务,按优先级排序
        # 优先级顺序: urgent > high > medium > low
        priority_order = {
            TaskPriority.URGENT.value: 0,
            TaskPriority.HIGH.value: 1,
            TaskPriority.MEDIUM.value: 2,
            TaskPriority.LOW.value: 3
        }

        pending_tasks = db.query(TaskQueue).filter(
            TaskQueue.status == TaskStatus.PENDING.value
        ).order_by(TaskQueue.created_at).all()

        # 按优先级排序
        pending_tasks.sort(key=lambda t: priority_order.get(t.priority, 999))

        scheduled_count = 0

        for task in pending_tasks:
            # 获取可用节点
            available_nodes = TaskScheduler.get_available_nodes(db)

            if not available_nodes:
                # 没有可用节点,跳过
                break

            # 选择节点
            selected_node = TaskScheduler.select_node(
                required_cpu_cores=task.required_cpu_cores,
                required_memory_gb=task.required_memory_gb,
                required_gpu_count=task.required_gpu_count,
                available_nodes=available_nodes
            )

            if not selected_node:
                # 没有合适的节点,跳过
                continue

            # 分配节点
            TaskScheduler._allocate_node(db, task, selected_node)
            scheduled_count += 1

        return scheduled_count

    @staticmethod
    def _allocate_node(db: Session, task: TaskQueue, node: ResourceNode):
        """
        为任务分配节点

        Args:
            db: 数据库会话
            task: 任务对象
            node: 节点对象
        """
        import uuid

        # 更新任务状态
        task.status = TaskStatus.SCHEDULED.value
        task.assigned_node_id = node.id
        task.assigned_node_name = node.name
        task.assigned_at = datetime.now()

        # 创建资源分配记录
        allocation = NodeAllocation(
            node_id=node.id,
            node_name=node.name,
            task_id=task.id,
            task_type=task.task_type,
            task_name=task.task_name,
            allocated_cpu_cores=task.required_cpu_cores,
            allocated_memory_gb=task.required_memory_gb,
            allocated_gpu_count=task.required_gpu_count,
            status='active'
        )

        db.add(allocation)

        # 更新节点资源使用 (临时占用)
        # 注意: 这里是预留资源,实际使用在任务启动时更新
        node.cpu_used += task.required_cpu_cores
        node.memory_used += task.required_memory_gb
        node.gpu_used += task.required_gpu_count

        db.commit()

    @staticmethod
    def release_task_resources(db: Session, task_id: int):
        """
        释放任务占用的资源

        Args:
            db: 数据库会话
            task_id: 任务ID
        """
        # 获取任务
        task = db.query(TaskQueue).filter(TaskQueue.id == task_id).first()
        if not task:
            return

        # 查找资源分配记录
        allocations = db.query(NodeAllocation).filter(
            and_(
                NodeAllocation.task_id == task_id,
                NodeAllocation.status == 'active'
            )
        ).all()

        for allocation in allocations:
            # 释放节点资源
            node = db.query(ResourceNode).filter(
                ResourceNode.id == allocation.node_id
            ).first()

            if node:
                node.cpu_used -= allocation.allocated_cpu_cores
                node.memory_used -= allocation.allocated_memory_gb
                node.gpu_used -= allocation.allocated_gpu_count

            # 标记分配记录为已释放
            allocation.status = 'released'
            allocation.released_at = datetime.now()

        db.commit()

    @staticmethod
    def get_queue_status(db: Session) -> dict:
        """
        获取队列状态统计

        Args:
            db: 数据库会话

        Returns:
            队列状态字典
        """
        total_pending = db.query(TaskQueue).filter(
            TaskQueue.status == TaskStatus.PENDING.value
        ).count()

        total_scheduled = db.query(TaskQueue).filter(
            TaskQueue.status == TaskStatus.SCHEDULED.value
        ).count()

        total_running = db.query(TaskQueue).filter(
            TaskQueue.status == TaskStatus.RUNNING.value
        ).count()

        return {
            'pending': total_pending,
            'scheduled': total_scheduled,
            'running': total_running,
            'total_waiting': total_pending + total_scheduled
        }

    @staticmethod
    def get_user_tasks(
        db: Session,
        user_id: int,
        status: Optional[str] = None,
        limit: int = 50
    ) -> List[TaskQueue]:
        """
        获取用户的任务列表

        Args:
            db: 数据库会话
            user_id: 用户ID
            status: 任务状态过滤
            limit: 返回数量限制

        Returns:
            任务列表
        """
        query = db.query(TaskQueue).filter(TaskQueue.user_id == user_id)

        if status:
            query = query.filter(TaskQueue.status == status)

        return query.order_by(TaskQueue.created_at.desc()).limit(limit).all()

    @staticmethod
    def cancel_task(db: Session, task_id: int, user_id: int) -> bool:
        """
        取消任务

        Args:
            db: 数据库会话
            task_id: 任务ID
            user_id: 用户ID

        Returns:
            是否成功
        """
        task = db.query(TaskQueue).filter(
            and_(
                TaskQueue.id == task_id,
                TaskQueue.user_id == user_id
            )
        ).first()

        if not task:
            return False

        # 只能取消pending或scheduled的任务
        if task.status not in [TaskStatus.PENDING.value, TaskStatus.SCHEDULED.value]:
            return False

        # 释放资源
        TaskScheduler.release_task_resources(db, task_id)

        # 更新状态
        task.status = TaskStatus.CANCELLED.value

        db.commit()
        return True

    @staticmethod
    def get_node_workload(db: Session, node_id: int) -> dict:
        """
        获取节点工作负载

        Args:
            db: 数据库会话
            node_id: 节点ID

        Returns:
            工作负载信息
        """
        # 获取节点上所有active状态的分配
        allocations = db.query(NodeAllocation).filter(
            and_(
                NodeAllocation.node_id == node_id,
                NodeAllocation.status == 'active'
            )
        ).all()

        total_allocated_cpu = sum(a.allocated_cpu_cores for a in allocations)
        total_allocated_memory = sum(a.allocated_memory_gb for a in allocations)
        total_allocated_gpu = sum(a.allocated_gpu_count for a in allocations)

        return {
            'node_id': node_id,
            'active_allocations': len(allocations),
            'allocated_cpu_cores': total_allocated_cpu,
            'allocated_memory_gb': total_allocated_memory,
            'allocated_gpu_count': total_allocated_gpu,
            'tasks': [
                {
                    'task_id': a.task_id,
                    'task_type': a.task_type,
                    'task_name': a.task_name
                }
                for a in allocations
            ]
        }
