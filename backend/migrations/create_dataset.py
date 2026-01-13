"""
创建数据集表
"""
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Float
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class Dataset(Base):
    """数据集表"""
    __tablename__ = 't_dataset'

    id = Column(Integer, primary_key=True, autoincrement=True, comment='数据集ID')
    dataset_name = Column(String(100), nullable=False, unique=True, comment='数据集名称')
    dataset_type = Column(Integer, nullable=False, comment='数据集类型: 1-训练集 2-验证集 3-测试集')
    data_size = Column(Integer, comment='数据量')
    file_path = Column(String(500), comment='文件路径')
    description = Column(Text, comment='描述')
    tags = Column(String(500), comment='标签')
    is_public = Column(Integer, default=0, comment='是否公开: 0-私有 1-公开')
    is_active = Column(Integer, default=1, comment='是否激活: 0-未激活 1-激活')
    created_by = Column(Integer, comment='创建人')
    updated_by = Column(Integer, comment='更新人')
    created_at = Column(DateTime, default=datetime.now, comment='创建时间')
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')
    is_deleted = Column(Integer, default=0, comment='是否删除: 0-未删除 1-已删除')


if __name__ == '__main__':
    from app.core.config import settings

    engine = create_engine(settings.DATABASE_URL)
    Base.metadata.create_all(engine)
    print("数据集表创建成功")
