"""模型部署 Pydantic Schemas"""
from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class DeploymentBase(BaseModel):
    deployment_name: str = Field(..., min_length=1, max_length=64)
    model_id: int
    replica_count: int = Field(default=1, ge=1, le=10)
    gpu_config: Optional[Dict[str, Any]] = None
    cpu_limit: Optional[str] = None
    memory_limit: Optional[str] = None
    deployment_strategy: Optional[str] = None
    remark: Optional[str] = Field(None, max_length=500)


class DeploymentCreate(DeploymentBase):
    pass


class DeploymentUpdate(BaseModel):
    replica_count: Optional[int] = Field(None, ge=1, le=10)
    cpu_limit: Optional[str] = None
    memory_limit: Optional[str] = None
    remark: Optional[str] = None


class DeploymentResponse(DeploymentBase):
    id: int
    deploy_status: int
    endpoint_url: Optional[str] = None
    total_requests: int
    success_requests: int
    failed_requests: int
    avg_response_time: Optional[int] = None
    uptime_percentage: float
    deployed_at: Optional[datetime] = None
    last_heartbeat: Optional[datetime] = None
    created_at: datetime
    created_by: Optional[int] = None

    class Config:
        from_attributes = True
