"""
模型信息数据模型
"""
from datetime import datetime
from sqlalchemy import Column, BigInteger, String, Integer, DateTime, Text, JSON, SmallInteger
from sqlalchemy.orm import relationship
from app.core.database import Base


class ModelInfo(Base):
    """模型信息表"""
    __tablename__ = 't_model_info'

    # 主键
    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')

    # 业务字段
    model_name = Column(String(64), nullable=False, comment='模型名称')
    model_type = Column(SmallInteger, nullable=False, comment='模型类型：1=GPT大模型 2=BERT模型 3=传统深度学习模型')
    model_version = Column(String(32), nullable=False, comment='模型版本号')
    base_model_id = Column(BigInteger, nullable=True, comment='基础模型ID')
    parameters = Column(JSON, nullable=True, comment='模型参数配置')
    model_size_mb = Column(BigInteger, nullable=True, comment='模型文件大小（MB）')
    parameter_count = Column(BigInteger, nullable=True, comment='模型参数量')
    framework = Column(String(32), nullable=True, comment='训练框架')
    task_type = Column(String(64), nullable=True, comment='任务类型')
    description = Column(String(500), nullable=True, comment='模型描述')
    file_path = Column(String(255), nullable=True, comment='模型文件存储路径')
    file_hash = Column(String(64), nullable=True, comment='模型文件哈希值')

    # 状态字段
    is_public = Column(SmallInteger, default=0, comment='是否公开：0=私有 1=公开')
    is_active = Column(SmallInteger, default=1, comment='是否激活：0=未激活 1=已激活')

    # 通用字段
    created_at = Column(DateTime, default=datetime.now, comment='创建时间')
    created_by = Column(BigInteger, nullable=True, comment='创建人ID')
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')
    updated_by = Column(BigInteger, nullable=True, comment='更新人ID')
    is_deleted = Column(SmallInteger, default=0, comment='逻辑删除：0=正常 1=已删除')
    remark = Column(String(500), nullable=True, comment='备注')

    # 关系
    base_model = relationship(
        'ModelInfo',
        remote_side=[id],
        foreign_keys=[base_model_id],
        primaryjoin="ModelInfo.base_model_id == ModelInfo.id"
    )

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'model_name': self.model_name,
            'model_type': self.model_type,
            'model_version': self.model_version,
            'base_model_id': self.base_model_id,
            'parameters': self.parameters,
            'model_size_mb': self.model_size_mb,
            'parameter_count': self.parameter_count,
            'framework': self.framework,
            'task_type': self.task_type,
            'description': self.description,
            'is_public': self.is_public,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'created_by': self.created_by,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'remark': self.remark
        }
