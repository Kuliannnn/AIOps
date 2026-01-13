"""训练任务数据模型"""
from datetime import datetime
from sqlalchemy import Column, BigInteger, String, Integer, DateTime, Text, JSON, SmallInteger, Numeric
from app.core.database import Base


class TrainingTask(Base):
    """训练任务表"""
    __tablename__ = 't_training_task'

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    task_name = Column(String(64), nullable=False, comment='训练任务名称')
    model_id = Column(BigInteger, nullable=False, comment='基础模型ID')
    dataset_id = Column(BigInteger, nullable=False, comment='数据集ID')
    training_status = Column(SmallInteger, default=1, comment='训练状态')
    algorithm = Column(String(64), nullable=False, comment='训练算法')

    # 新增字段
    model_type = Column(String(50), nullable=True, comment='模型类型')
    framework = Column(String(50), nullable=True, comment='训练框架')
    data_format = Column(String(20), nullable=True, comment='数据格式')
    device_type = Column(String(20), nullable=True, default='gpu', comment='训练设备')

    training_progress = Column(Numeric(5, 2), default=0.00, comment='训练进度')
    loss_curve = Column(JSON, nullable=True, comment='损失曲线')
    hyperparameters = Column(JSON, nullable=True, comment='超参数')
    gpu_config = Column(JSON, nullable=True, comment='GPU配置')
    start_time = Column(DateTime, nullable=True, comment='开始时间')
    end_time = Column(DateTime, nullable=True, comment='结束时间')
    estimated_duration = Column(Integer, nullable=True, comment='预计时长')
    final_loss = Column(Numeric(10, 6), nullable=True, comment='最终损失')
    accuracy = Column(Numeric(5, 4), nullable=True, comment='准确率')
    output_model_id = Column(BigInteger, nullable=True, comment='输出模型ID')
    checkpoint_path = Column(String(255), nullable=True, comment='检查点路径')
    error_message = Column(Text, nullable=True, comment='错误信息')
    log_path = Column(String(255), nullable=True, comment='日志路径')

    created_at = Column(DateTime, default=datetime.now, comment='创建时间')
    created_by = Column(BigInteger, nullable=True, comment='创建人ID')
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')
    updated_by = Column(BigInteger, nullable=True, comment='更新人ID')
    is_deleted = Column(SmallInteger, default=0, comment='逻辑删除')
    remark = Column(String(500), nullable=True, comment='备注')
