"""
任务队列模型
"""
from sqlalchemy import Column, Integer, String, DateTime, Text, Float, Enum as SQLEnum
from sqlalchemy.sql import func
from app.core.database import Base
from datetime import datetime
import enum


class TaskPriority(str, enum.Enum):
    """任务优先级"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class TaskStatus(str, enum.Enum):
    """任务状态"""
    PENDING = "pending"       # 等待中
    SCHEDULED = "scheduled"   # 已调度
    RUNNING = "running"       # 运行中
    COMPLETED = "completed"   # 已完成
    FAILED = "failed"         # 失败
    CANCELLED = "cancelled"   # 已取消


class TaskQueue(Base):
    """任务队列表"""
    __tablename__ = 't_task_queue'

    id = Column(Integer, primary_key=True, autoincrement=True, comment='任务ID')

    # 任务信息
    task_type = Column(String(50), nullable=False, comment='任务类型: training/evaluation/deployment')
    task_name = Column(String(200), nullable=False, comment='任务名称')
    task_config = Column(Text, comment='任务配置(JSON)')

    # 调度信息
    priority = Column(String(20), nullable=False, default=TaskPriority.MEDIUM.value, comment='优先级')
    status = Column(String(20), nullable=False, default=TaskStatus.PENDING.value, comment='状态')

    # 资源需求
    required_cpu_cores = Column(Integer, nullable=False, default=2, comment='所需CPU核心数')
    required_memory_gb = Column(Integer, nullable=False, default=4, comment='所需内存(GB)')
    required_gpu_count = Column(Integer, nullable=False, default=0, comment='所需GPU数量')
    estimated_duration_minutes = Column(Integer, comment='预计耗时(分钟)')

    # 分配信息
    assigned_node_id = Column(Integer, comment='分配的节点ID')
    assigned_node_name = Column(String(100), comment='分配的节点名称')
    assigned_at = Column(DateTime, comment='分配时间')

    # 执行信息
    started_at = Column(DateTime, comment='开始时间')
    completed_at = Column(DateTime, comment='完成时间')
    error_message = Column(Text, comment='错误信息')

    # 用户信息
    user_id = Column(Integer, nullable=False, comment='创建用户ID')
    username = Column(String(100), comment='创建用户名')

    # 重试信息
    retry_count = Column(Integer, nullable=False, default=0, comment='重试次数')
    max_retries = Column(Integer, nullable=False, default=3, comment='最大重试次数')

    # 元数据
    tags = Column(String(500), comment='标签(JSON)')
    meta_data = Column(Text, comment='元数据(JSON)')  # 改名避免SQLAlchemy保留字冲突

    # 时间戳
    created_at = Column(DateTime, server_default=func.now(), comment='创建时间')
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment='更新时间')

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'task_type': self.task_type,
            'task_name': self.task_name,
            'task_config': self.task_config,
            'priority': self.priority,
            'status': self.status,
            'required_cpu_cores': self.required_cpu_cores,
            'required_memory_gb': self.required_memory_gb,
            'required_gpu_count': self.required_gpu_count,
            'estimated_duration_minutes': self.estimated_duration_minutes,
            'assigned_node_id': self.assigned_node_id,
            'assigned_node_name': self.assigned_node_name,
            'assigned_at': self.assigned_at.isoformat() if self.assigned_at else None,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'error_message': self.error_message,
            'user_id': self.user_id,
            'username': self.username,
            'retry_count': self.retry_count,
            'max_retries': self.max_retries,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }


class NodeAllocation(Base):
    """节点资源分配表"""
    __tablename__ = 't_node_allocation'

    id = Column(Integer, primary_key=True, autoincrement=True, comment='分配ID')

    # 节点信息
    node_id = Column(Integer, nullable=False, comment='节点ID')
    node_name = Column(String(100), nullable=False, comment='节点名称')

    # 任务信息
    task_id = Column(Integer, nullable=False, comment='任务ID')
    task_type = Column(String(50), nullable=False, comment='任务类型')
    task_name = Column(String(200), nullable=False, comment='任务名称')

    # 资源占用
    allocated_cpu_cores = Column(Integer, nullable=False, comment='分配的CPU核心数')
    allocated_memory_gb = Column(Integer, nullable=False, comment='分配的内存(GB)')
    allocated_gpu_count = Column(Integer, nullable=False, default=0, comment='分配的GPU数量')

    # 状态
    status = Column(String(20), nullable=False, default='active', comment='状态: active/released')

    # 时间戳
    allocated_at = Column(DateTime, server_default=func.now(), comment='分配时间')
    released_at = Column(DateTime, comment='释放时间')

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'node_id': self.node_id,
            'node_name': self.node_name,
            'task_id': self.task_id,
            'task_type': self.task_type,
            'task_name': self.task_name,
            'allocated_cpu_cores': self.allocated_cpu_cores,
            'allocated_memory_gb': self.allocated_memory_gb,
            'allocated_gpu_count': self.allocated_gpu_count,
            'status': self.status,
            'allocated_at': self.allocated_at.isoformat() if self.allocated_at else None,
            'released_at': self.released_at.isoformat() if self.released_at else None,
        }
