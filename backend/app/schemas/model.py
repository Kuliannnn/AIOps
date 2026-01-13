"""
模型信息 Pydantic Schemas
"""
from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, validator


class ModelParameters(BaseModel):
    """模型参数配置"""
    layers: Optional[int] = Field(None, description='网络层数')
    hidden_size: Optional[int] = Field(None, description='隐藏层大小')
    attention_heads: Optional[int] = Field(None, description='注意力头数')
    vocab_size: Optional[int] = Field(None, description='词表大小')
    max_position_embeddings: Optional[int] = Field(None, description='最大位置编码')


class ModelBase(BaseModel):
    """模型基础Schema"""
    model_name: str = Field(..., min_length=1, max_length=64, description='模型名称')
    model_type: int = Field(..., ge=1, le=3, description='模型类型：1=GPT大模型 2=BERT模型 3=传统深度学习模型')
    model_version: str = Field(..., min_length=1, max_length=32, description='模型版本号')
    base_model_id: Optional[int] = Field(None, description='基础模型ID')
    parameters: Optional[Dict[str, Any]] = Field(None, description='模型参数配置')
    framework: Optional[str] = Field(None, max_length=32, description='训练框架')
    task_type: Optional[str] = Field(None, max_length=64, description='任务类型')
    description: Optional[str] = Field(None, max_length=500, description='模型描述')
    is_public: bool = Field(False, description='是否公开')
    is_active: bool = Field(True, description='是否激活')
    remark: Optional[str] = Field(None, max_length=500, description='备注')


class ModelCreate(ModelBase):
    """创建模型Schema"""
    file_path: Optional[str] = Field(None, max_length=255, description='模型文件路径')
    file_hash: Optional[str] = Field(None, max_length=64, description='文件哈希值')

    @validator('model_version')
    def validate_version(cls, v):
        """验证版本号格式"""
        if not v:
            raise ValueError('模型版本号不能为空')
        # 简单的 semver 验证
        parts = v.split('.')
        if len(parts) < 2:
            raise ValueError('版本号格式错误，应为 x.y.z 格式')
        return v


class ModelUpdate(BaseModel):
    """更新模型Schema"""
    model_name: Optional[str] = Field(None, min_length=1, max_length=64)
    description: Optional[str] = Field(None, max_length=500)
    is_public: Optional[bool] = None
    is_active: Optional[bool] = None
    remark: Optional[str] = Field(None, max_length=500)


class ModelResponse(ModelBase):
    """模型响应Schema"""
    id: int
    model_size_mb: Optional[int] = None
    parameter_count: Optional[int] = None
    file_path: Optional[str] = None
    file_hash: Optional[str] = None
    created_at: datetime
    created_by: Optional[int] = None
    updated_at: datetime
    updated_by: Optional[int] = None

    class Config:
        from_attributes = True


class ModelListResponse(BaseModel):
    """模型列表响应"""
    items: list[ModelResponse]
    total: int
    page: int
    page_size: int


class ModelQueryParams(BaseModel):
    """模型查询参数"""
    page: int = Field(1, ge=1, description='页码')
    page_size: int = Field(20, ge=1, le=100, description='每页数量')
    model_type: Optional[int] = Field(None, ge=1, le=3, description='模型类型筛选')
    is_public: Optional[bool] = Field(None, description='是否公开')
    is_active: Optional[bool] = Field(None, description='是否激活')
    keyword: Optional[str] = Field(None, max_length=64, description='搜索关键词')
    sort_by: str = Field('created_at', description='排序字段')
    sort_order: str = Field('desc', pattern='^(asc|desc)$', description='排序方向')
