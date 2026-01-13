"""
资源节点数据模型
"""
from sqlalchemy import Column, Integer, String, DateTime, Float, Text
from sqlalchemy.sql import func
from app.core.database import Base


class ResourceNode(Base):
    """计算节点表"""
    __tablename__ = 't_resource_node'

    id = Column(Integer, primary_key=True, autoincrement=True, comment='节点ID')
    name = Column(String(100), unique=True, nullable=False, comment='节点名称')
    node_type = Column(String(50), nullable=False, default='local', comment='节点类型（local/gpu/cpu）')
    hostname = Column(String(255), comment='主机名')
    ip_address = Column(String(50), comment='IP地址')

    # 资源配置
    cpu_total = Column(Integer, nullable=False, default=0, comment='CPU核心总数')
    cpu_used = Column(Integer, nullable=False, default=0, comment='已使用CPU核心数')
    memory_total = Column(Integer, nullable=False, default=0, comment='内存总量（GB）')
    memory_used = Column(Integer, nullable=False, default=0, comment='已使用内存（GB）')
    disk_total = Column(Integer, nullable=False, default=0, comment='磁盘总量（GB）')
    disk_used = Column(Integer, nullable=False, default=0, comment='已使用磁盘（GB）')
    gpu_count = Column(Integer, nullable=False, default=0, comment='GPU数量')
    gpu_used = Column(Integer, nullable=False, default=0, comment='已使用GPU数量')

    # 状态
    status = Column(String(20), nullable=False, default='active', comment='节点状态（active/maintenance/offline）')
    load_average = Column(Float, comment='系统负载平均值')
    cpu_usage_percent = Column(Float, comment='CPU使用率（%）')
    memory_usage_percent = Column(Float, comment='内存使用率（%）')
    disk_usage_percent = Column(Float, comment='磁盘使用率（%）')

    # 元数据
    description = Column(Text, comment='节点描述')
    tags = Column(String(500), comment='标签（JSON格式）')

    # 时间戳
    last_heartbeat_at = Column(DateTime, comment='最后心跳时间')
    created_at = Column(DateTime, server_default=func.now(), comment='创建时间')
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment='更新时间')

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'node_type': self.node_type,
            'hostname': self.hostname,
            'ip_address': self.ip_address,
            'cpu_total': self.cpu_total,
            'cpu_used': self.cpu_used,
            'memory_total': self.memory_total,
            'memory_used': self.memory_used,
            'disk_total': self.disk_total,
            'disk_used': self.disk_used,
            'gpu_count': self.gpu_count,
            'gpu_used': self.gpu_used,
            'status': self.status,
            'load_average': self.load_average,
            'cpu_usage_percent': self.cpu_usage_percent,
            'memory_usage_percent': self.memory_usage_percent,
            'disk_usage_percent': self.disk_usage_percent,
            'description': self.description,
            'last_heartbeat_at': self.last_heartbeat_at.isoformat() if self.last_heartbeat_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }


class ResourceQuota(Base):
    """用户资源配额表"""
    __tablename__ = 't_resource_quota'

    id = Column(Integer, primary_key=True, autoincrement=True, comment='配额ID')
    user_id = Column(Integer, nullable=False, unique=True, comment='用户ID')
    project_id = Column(Integer, comment='项目ID（可选）')

    # CPU配额
    max_cpu_hours = Column(Integer, nullable=False, default=100, comment='最大CPU小时数')
    used_cpu_hours = Column(Integer, nullable=False, default=0, comment='已使用CPU小时数')

    # 内存配额
    max_memory_gb = Column(Integer, nullable=False, default=32, comment='最大内存（GB）')
    used_memory_gb = Column(Integer, nullable=False, default=0, comment='已使用内存（GB）')

    # GPU配额
    max_gpu_hours = Column(Integer, nullable=False, default=50, comment='最大GPU小时数')
    used_gpu_hours = Column(Integer, nullable=False, default=0, comment='已使用GPU小时数')

    # 任务配额
    max_concurrent_tasks = Column(Integer, nullable=False, default=5, comment='最大并发任务数')
    running_tasks_count = Column(Integer, nullable=False, default=0, comment='当前运行任务数')

    # 存储配额
    max_storage_gb = Column(Integer, nullable=False, default=500, comment='最大存储（GB）')
    used_storage_gb = Column(Integer, nullable=False, default=0, comment='已使用存储（GB）')

    # 状态
    is_active = Column(Integer, nullable=False, default=1, comment='是否激活')
    quota_exceeded = Column(Integer, nullable=False, default=0, comment='配额是否超限')

    # 时间戳
    created_at = Column(DateTime, server_default=func.now(), comment='创建时间')
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment='更新时间')

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'project_id': self.project_id,
            'max_cpu_hours': self.max_cpu_hours,
            'used_cpu_hours': self.used_cpu_hours,
            'cpu_usage_percent': round(self.used_cpu_hours / self.max_cpu_hours * 100, 2) if self.max_cpu_hours > 0 else 0,
            'max_memory_gb': self.max_memory_gb,
            'used_memory_gb': self.used_memory_gb,
            'memory_usage_percent': round(self.used_memory_gb / self.max_memory_gb * 100, 2) if self.max_memory_gb > 0 else 0,
            'max_gpu_hours': self.max_gpu_hours,
            'used_gpu_hours': self.used_gpu_hours,
            'gpu_usage_percent': round(self.used_gpu_hours / self.max_gpu_hours * 100, 2) if self.max_gpu_hours > 0 else 0,
            'max_concurrent_tasks': self.max_concurrent_tasks,
            'running_tasks_count': self.running_tasks_count,
            'max_storage_gb': self.max_storage_gb,
            'used_storage_gb': self.used_storage_gb,
            'storage_usage_percent': round(self.used_storage_gb / self.max_storage_gb * 100, 2) if self.max_storage_gb > 0 else 0,
            'is_active': self.is_active,
            'quota_exceeded': self.quota_exceeded,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }


class ResourceUsageHistory(Base):
    """资源使用历史表"""
    __tablename__ = 't_resource_usage_history'

    id = Column(Integer, primary_key=True, autoincrement=True, comment='记录ID')
    node_id = Column(Integer, nullable=False, comment='节点ID')

    # 快照数据
    cpu_usage_percent = Column(Float, comment='CPU使用率（%）')
    memory_usage_percent = Column(Float, comment='内存使用率（%）')
    disk_usage_percent = Column(Float, comment='磁盘使用率（%）')
    load_average = Column(Float, comment='系统负载')

    # 任务统计
    running_tasks = Column(Integer, nullable=False, default=0, comment='运行中任务数')
    pending_tasks = Column(Integer, nullable=False, default=0, comment='等待中任务数')
    completed_tasks = Column(Integer, nullable=False, default=0, comment='已完成任务数')

    # 时间戳
    recorded_at = Column(DateTime, server_default=func.now(), comment='记录时间')

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'node_id': self.node_id,
            'cpu_usage_percent': self.cpu_usage_percent,
            'memory_usage_percent': self.memory_usage_percent,
            'disk_usage_percent': self.disk_usage_percent,
            'load_average': self.load_average,
            'running_tasks': self.running_tasks,
            'pending_tasks': self.pending_tasks,
            'completed_tasks': self.completed_tasks,
            'recorded_at': self.recorded_at.isoformat() if self.recorded_at else None,
        }
