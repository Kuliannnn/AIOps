"""评测任务数据模型"""
from datetime import datetime
from sqlalchemy import Column, BigInteger, String, Integer, DateTime, Text, JSON, SmallInteger, Numeric
from sqlalchemy.orm import relationship
from app.core.database import Base


class EvaluationTask(Base):
    """评测任务表"""
    __tablename__ = 't_evaluation_task'

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    task_name = Column(String(64), nullable=False, comment='评估任务名称')
    model_id = Column(BigInteger, nullable=False, comment='待评测模型ID')
    dataset_id = Column(BigInteger, nullable=True, comment='评测数据集ID')
    evaluation_mode = Column(SmallInteger, default=1, comment='评估模式：1=自动化 2=人工')
    test_dataset_path = Column(String(255), nullable=True, comment='测试数据集路径')
    eval_status = Column(SmallInteger, default=0, comment='评估状态: 0-pending, 1-running, 2-completed, 3-failed, 4-cancelled')
    metrics_extended = Column(JSON, nullable=True, comment='扩展评估指标（混淆矩阵、ROC/AUC、PR曲线、Kappa等）')

    # 评分字段
    overall_score = Column(Numeric(5, 2), nullable=True, comment='综合评分')
    knowledge_accuracy = Column(Numeric(5, 2), nullable=True, comment='知识准确率')
    business_score = Column(Numeric(5, 2), nullable=True, comment='业务得分')
    general_score = Column(Numeric(5, 2), nullable=True, comment='通用能力得分')
    safety_score = Column(Numeric(5, 2), nullable=True, comment='安全伦理得分')

    # 详细分析
    metrics_detail = Column(JSON, nullable=True, comment='详细指标')
    strengths = Column(Text, nullable=True, comment='优势分析')
    weaknesses = Column(Text, nullable=True, comment='不足分析')
    recommendations = Column(Text, nullable=True, comment='改进建议')

    # 时间字段
    start_time = Column(DateTime, nullable=True, comment='开始时间')
    end_time = Column(DateTime, nullable=True, comment='结束时间')

    # 报告
    report_path = Column(String(255), nullable=True, comment='报告路径')
    report_format = Column(String(32), nullable=True, comment='报告格式')

    # 通用字段
    created_at = Column(DateTime, default=datetime.now, comment='创建时间')
    created_by = Column(BigInteger, nullable=True, comment='创建人ID')
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')
    updated_by = Column(BigInteger, nullable=True, comment='更新人ID')
    is_deleted = Column(SmallInteger, default=0, comment='逻辑删除')
    remark = Column(String(500), nullable=True, comment='备注')

    # 关系 - 暂不使用ORM关系，通过evaluation_task_id手动查询
    # manual_evaluations = relationship("ManualEvaluationTask", ...)
