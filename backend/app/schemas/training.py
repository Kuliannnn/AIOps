"""训练任务 Pydantic Schemas"""
from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class TrainingTaskBase(BaseModel):
    task_name: str = Field(..., min_length=1, max_length=64)
    model_id: int
    dataset_id: int
    algorithm: str = Field(
        ...,
        description="训练算法",
        pattern='^(full|lora|qlora|adapter|prefix|prompt|adalora|ia3|boft|multi|freeze)$'
    )

    # 新增字段
    model_type: Optional[str] = Field(None, description="模型类型: text_generation, text_classification等")
    framework: Optional[str] = Field(None, description="训练框架: pytorch, tensorflow, keras等")
    data_format: Optional[str] = Field(None, description="数据格式: jsonl, json, csv等")
    device_type: Optional[str] = Field("gpu", description="训练设备: gpu, cpu, mps")

    hyperparameters: Optional[Dict[str, Any]] = None
    gpu_config: Optional[Dict[str, Any]] = None
    estimated_duration: Optional[int] = None
    remark: Optional[str] = Field(None, max_length=500)


class TrainingTaskCreate(TrainingTaskBase):
    pass


class TrainingTaskUpdate(BaseModel):
    task_name: Optional[str] = Field(None, min_length=1, max_length=64)
    hyperparameters: Optional[Dict[str, Any]] = None
    gpu_config: Optional[Dict[str, Any]] = None
    remark: Optional[str] = None


class TrainingTaskResponse(TrainingTaskBase):
    id: int
    training_status: int
    training_progress: float
    loss_curve: Optional[str] = None  # 改为字符串类型，数据库中是JSON字符串
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    final_loss: Optional[float] = None
    accuracy: Optional[float] = None
    output_model_id: Optional[int] = None
    checkpoint_path: Optional[str] = None
    error_message: Optional[str] = None
    log_path: Optional[str] = None
    created_at: datetime
    created_by: Optional[int] = None
    updated_at: datetime

    class Config:
        from_attributes = True
