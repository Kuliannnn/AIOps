"""
手动评估数据模型
支持人工标注和审核
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Float
from sqlalchemy.sql import func
from app.core.database import Base


class ManualEvaluationTask(Base):
    """
    手动评估任务
    用于人工标注和审核模型预测结果
    """
    __tablename__ = "t_manual_evaluation_tasks"

    id = Column(Integer, primary_key=True, index=True, comment="任务ID")
    evaluation_task_id = Column(Integer, nullable=False, comment="关联的评估任务ID")

    # 任务状态: 0-pending, 1-in_progress, 2-completed, 3-cancelled
    status = Column(Integer, default=0, nullable=False, comment="任务状态: 0-待处理, 1-进行中, 2-已完成, 3-已取消")

    # 样本信息
    sample_size = Column(Integer, default=100, nullable=False, comment="需要标注的样本数量")
    annotated_count = Column(Integer, default=0, nullable=False, comment="已标注的样本数量")
    sampling_method = Column(String(50), default="random", comment="采样方法: random-随机, stratified-分层, uncertain-不确定性")

    # 分配信息
    assignee_id = Column(Integer, comment="分配给的用户ID")
    due_date = Column(DateTime, comment="截止日期")

    # 时间戳
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    started_at = Column(DateTime, comment="开始时间")
    completed_at = Column(DateTime, comment="完成时间")

    # 备注
    notes = Column(Text, comment="备注说明")

    # 关系 - 暂不使用ORM关系（由于缺少外键约束）
    # annotations = relationship("ManualAnnotation", back_populates="task", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<ManualEvaluationTask(id={self.id}, status={self.status}, sample_size={self.sample_size})>"


class ManualAnnotation(Base):
    """
    手动标注记录
    存储人工标注的单个样本数据
    """
    __tablename__ = "t_manual_annotations"

    id = Column(Integer, primary_key=True, index=True, comment="标注ID")
    task_id = Column(Integer, nullable=False, comment="所属手动评估任务ID")

    # 样本数据
    text = Column(Text, nullable=False, comment="原文文本")
    preprocessed_text = Column(Text, comment="预处理后的文本")

    # 标签信息
    true_label = Column(String(50), comment="真实标签（人工标注）")
    pred_label = Column(String(50), comment="预测标签（模型预测）")
    model_confidence = Column(Float, comment="模型预测置信度")

    # 标注结果
    is_correct = Column(Integer, comment="预测是否正确: 1-正确, 0-错误, -1-未标注")
    confidence_score = Column(Integer, comment="标注者置信度: 1-低, 2-中, 3-高")

    # 标注者信息
    annotator_id = Column(Integer, comment="标注者ID")
    annotated_at = Column(DateTime, server_default=func.now(), comment="标注时间")
    reviewed_by = Column(Integer, comment="审核者ID")
    reviewed_at = Column(DateTime, comment="审核时间")

    # 扩展信息
    notes = Column(Text, comment="标注备注")
    extra_metadata = Column(JSON, comment="额外元数据（JSON格式）")

    # 关系 - 暂不使用ORM关系（由于缺少外键约束）
    # task = relationship("ManualEvaluationTask", back_populates="annotations")

    def __repr__(self):
        return f"<ManualAnnotation(id={self.id}, true_label={self.true_label}, pred_label={self.pred_label})>"


class AnnotationGuideline(Base):
    """
    标注指南
    定义标注规则和示例
    """
    __tablename__ = "t_annotation_guidelines"

    id = Column(Integer, primary_key=True, index=True, comment="指南ID")
    name = Column(String(200), nullable=False, comment="指南名称")
    description = Column(Text, comment="指南描述")

    # 标签定义
    labels = Column(JSON, nullable=False, comment="标签列表定义，格式: [{'name': '正面', 'description': '...'}, ...]")

    # 标注规则
    guidelines = Column(Text, comment="标注规则说明")
    examples = Column(JSON, comment="标注示例，格式: [{'text': '...', 'label': '正面', 'reason': '...'}, ...]")

    # 版本信息
    version = Column(String(20), default="1.0", comment="版本号")
    is_active = Column(Integer, default=1, comment="是否启用: 1-启用, 0-禁用")

    # 时间戳
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")

    # 创建者
    created_by = Column(Integer, comment="创建者ID")

    def __repr__(self):
        return f"<AnnotationGuideline(id={self.id}, name={self.name}, version={self.version})>"
