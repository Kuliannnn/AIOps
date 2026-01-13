"""评测任务 Pydantic Schemas"""
from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class EvaluationTaskBase(BaseModel):
    task_name: str = Field(..., min_length=1, max_length=64, description='评估任务名称')
    model_id: int
    dataset_id: Optional[int] = None
    evaluation_mode: int = Field(default=1, ge=1, le=2, description='评估模式：1=自动化 2=人工')
    test_dataset_path: Optional[str] = Field(None, max_length=255, description='测试数据集路径')
    remark: Optional[str] = Field(None, max_length=500)


class EvaluationTaskCreate(EvaluationTaskBase):
    pass


class EvaluationTaskResponse(EvaluationTaskBase):
    id: int
    eval_status: int
    overall_score: Optional[float] = None
    knowledge_accuracy: Optional[float] = None
    business_score: Optional[float] = None
    general_score: Optional[float] = None
    safety_score: Optional[float] = None
    metrics_detail: Optional[Dict[str, Any]] = None
    strengths: Optional[str] = None
    weaknesses: Optional[str] = None
    recommendations: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    report_path: Optional[str] = None
    report_format: Optional[str] = None
    created_at: datetime
    created_by: Optional[int] = None

    class Config:
        from_attributes = True
