"""模型部署数据模型"""
from datetime import datetime
from sqlalchemy import Column, BigInteger, String, Integer, DateTime, Text, JSON, SmallInteger, Numeric
from app.core.database import Base


class ModelDeployment(Base):
    """模型部署表"""
    __tablename__ = 't_model_deployment'

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    deployment_name = Column(String(64), nullable=False, comment='部署名称')
    model_id = Column(BigInteger, nullable=False, comment='模型ID')
    deploy_status = Column(SmallInteger, default=1, comment='部署状态')
    endpoint_url = Column(String(255), nullable=True, comment='服务端点URL')
    replica_count = Column(Integer, default=1, comment='副本数量')

    # 资源配置
    gpu_config = Column(JSON, nullable=True, comment='GPU配置')
    cpu_limit = Column(String(32), nullable=True, comment='CPU限制')
    memory_limit = Column(String(32), nullable=True, comment='内存限制')
    deployment_strategy = Column(String(32), nullable=True, comment='部署策略')

    # 监控指标
    total_requests = Column(BigInteger, default=0, comment='总请求数')
    success_requests = Column(BigInteger, default=0, comment='成功请求数')
    failed_requests = Column(BigInteger, default=0, comment='失败请求数')
    avg_response_time = Column(Integer, nullable=True, comment='平均响应时间')
    uptime_percentage = Column(Numeric(5, 2), default=100.00, comment='可用性')

    # 时间字段
    deployed_at = Column(DateTime, nullable=True, comment='部署时间')
    last_heartbeat = Column(DateTime, nullable=True, comment='最后心跳')

    # 通用字段
    created_at = Column(DateTime, default=datetime.now, comment='创建时间')
    created_by = Column(BigInteger, nullable=True, comment='创建人ID')
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')
    updated_by = Column(BigInteger, nullable=True, comment='更新人ID')
    is_deleted = Column(SmallInteger, default=0, comment='逻辑删除')
    remark = Column(String(500), nullable=True, comment='备注')
