"""
资源管理API
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.auth import get_current_user, require_roles
from app.models.user import User as UserModel
from app.models.resource_node import ResourceNode, ResourceQuota, ResourceUsageHistory
from app.services.resource_monitor import ResourceMonitorService

router = APIRouter()


# ============================
# Pydantic模型
# ============================

class ResourceNodeResponse(BaseModel):
    """资源节点响应"""
    id: int
    name: str
    node_type: str
    hostname: Optional[str] = None
    ip_address: Optional[str] = None
    cpu_total: int
    cpu_used: int
    memory_total: int
    memory_used: int
    disk_total: int
    disk_used: int
    gpu_count: int
    gpu_used: int
    status: str
    load_average: Optional[float] = None
    cpu_usage_percent: Optional[float] = None
    memory_usage_percent: Optional[float] = None
    disk_usage_percent: Optional[float] = None
    description: Optional[str] = None
    last_heartbeat_at: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    class Config:
        from_attributes = True


class ResourceQuotaResponse(BaseModel):
    """资源配额响应"""
    id: int
    user_id: int
    project_id: Optional[int] = None
    max_cpu_hours: int
    used_cpu_hours: int
    cpu_usage_percent: float
    max_memory_gb: int
    used_memory_gb: int
    memory_usage_percent: float
    max_gpu_hours: int
    used_gpu_hours: int
    gpu_usage_percent: float
    max_concurrent_tasks: int
    running_tasks_count: int
    max_storage_gb: int
    used_storage_gb: int
    storage_usage_percent: float
    is_active: int
    quota_exceeded: int
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    class Config:
        from_attributes = True


class ResourceQuotaUpdate(BaseModel):
    """配额更新请求"""
    max_cpu_hours: Optional[int] = None
    max_memory_gb: Optional[int] = None
    max_gpu_hours: Optional[int] = None
    max_concurrent_tasks: Optional[int] = None
    max_storage_gb: Optional[int] = None
    is_active: Optional[int] = None


class SystemInfoResponse(BaseModel):
    """系统信息响应"""
    hostname: str
    platform: str
    cpu_count: int
    cpu_percent: float
    memory_total: int
    memory_used: int
    memory_percent: float
    disk_total: int
    disk_used: int
    disk_percent: float
    load_average_1min: float
    load_average_5min: float
    load_average_15min: float
    boot_time: str
    timestamp: str


class QuotaCheckResponse(BaseModel):
    """配额检查响应"""
    exceeded: bool
    warnings: List[str]
    quota: Optional[ResourceQuotaResponse] = None


# ============================
# API端点
# ============================

@router.get("/resources/system", tags=["资源管理"])
async def get_system_info(
    current_user: UserModel = Depends(get_current_user)
):
    """
    获取系统信息（实时）

    需要登录权限
    """
    try:
        system_info = ResourceMonitorService.get_system_info()

        if not system_info:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="无法获取系统信息"
            )

        # 转换datetime为ISO格式字符串
        system_info['boot_time'] = system_info['boot_time'].isoformat()
        system_info['timestamp'] = system_info['timestamp'].isoformat()

        return system_info

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取系统信息失败: {str(e)}"
        )


@router.get("/resources/nodes", tags=["资源管理"])
async def list_nodes(
    skip: int = 0,
    limit: int = 100,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取计算节点列表

    需要登录权限
    """
    nodes = db.query(ResourceNode).offset(skip).limit(limit).all()
    return [node.to_dict() for node in nodes]


@router.get("/resources/nodes/{node_id}", tags=["资源管理"])
async def get_node(
    node_id: int,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取节点详情

    需要登录权限
    """
    node = db.query(ResourceNode).filter(ResourceNode.id == node_id).first()

    if not node:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="节点不存在"
        )

    return node.to_dict()


@router.post("/resources/nodes/{node_id}/refresh", tags=["资源管理"])
async def refresh_node_status(
    node_id: int,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    刷新节点状态（更新实时数据）

    需要登录权限
    """
    success = ResourceMonitorService.update_node_status(node_id, db)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="刷新节点状态失败"
        )

    # 同时记录历史
    ResourceMonitorService.record_usage_history(node_id, db)

    return {"message": "节点状态已刷新", "node_id": node_id}


@router.get("/resources/nodes/{node_id}/summary", tags=["资源管理"])
async def get_node_summary(
    node_id: int,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取节点摘要（包含统计信息）

    需要登录权限
    """
    summary = ResourceMonitorService.get_node_summary(node_id, db)

    if not summary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="节点不存在"
        )

    return summary


@router.get("/resources/quota", tags=["资源管理"])
async def get_my_quota(
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取当前用户的资源配额

    需要登录权限
    """
    quota = db.query(ResourceQuota).filter(ResourceQuota.user_id == current_user.id).first()

    if not quota:
        # 如果没有配额，创建默认配额
        quota = ResourceQuota(
            user_id=current_user.id,
            max_cpu_hours=100,
            max_memory_gb=32,
            max_gpu_hours=50,
            max_concurrent_tasks=5,
            max_storage_gb=500
        )
        db.add(quota)
        db.commit()
        db.refresh(quota)

    return quota.to_dict()


@router.get("/resources/quota/check", tags=["资源管理"])
async def check_quota(
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    检查配额是否超限

    需要登录权限
    """
    result = ResourceMonitorService.check_quota_exceeded(current_user.id, db)

    return result


@router.put("/resources/quota/{quota_id}", response_model=ResourceQuotaResponse, tags=["资源管理"])
async def update_quota(
    quota_id: int,
    quota_data: ResourceQuotaUpdate,
    current_user: UserModel = Depends(require_roles("admin")),
    db: Session = Depends(get_db)
):
    """
    更新用户配额（仅管理员）

    需要管理员权限
    """
    quota = db.query(ResourceQuota).filter(ResourceQuota.id == quota_id).first()

    if not quota:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="配额不存在"
        )

    # 更新字段
    if quota_data.max_cpu_hours is not None:
        quota.max_cpu_hours = quota_data.max_cpu_hours
    if quota_data.max_memory_gb is not None:
        quota.max_memory_gb = quota_data.max_memory_gb
    if quota_data.max_gpu_hours is not None:
        quota.max_gpu_hours = quota_data.max_gpu_hours
    if quota_data.max_concurrent_tasks is not None:
        quota.max_concurrent_tasks = quota_data.max_concurrent_tasks
    if quota_data.max_storage_gb is not None:
        quota.max_storage_gb = quota_data.max_storage_gb
    if quota_data.is_active is not None:
        quota.is_active = quota_data.is_active

    db.commit()
    db.refresh(quota)

    return ResourceQuotaResponse.model_validate(quota)


@router.get("/resources/nodes/{node_id}/history", tags=["资源管理"])
async def get_node_history(
    node_id: int,
    hours: int = 24,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取节点历史使用数据

    需要登录权限

    参数:
        hours: 查询最近多少小时的数据（默认24小时）
    """
    # 检查节点是否存在
    node = db.query(ResourceNode).filter(ResourceNode.id == node_id).first()
    if not node:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="节点不存在"
        )

    # 查询历史数据
    since = datetime.now() - timedelta(hours=hours)
    history = db.query(ResourceUsageHistory).filter(
        ResourceUsageHistory.node_id == node_id,
        ResourceUsageHistory.recorded_at >= since
    ).order_by(ResourceUsageHistory.recorded_at.desc()).limit(100).all()

    return {
        "node_id": node_id,
        "hours": hours,
        "data_points": len(history),
        "history": [h.to_dict() for h in history]
    }


@router.post("/resources/heartbeat/{node_id}", tags=["资源管理"])
async def node_heartbeat(
    node_id: int,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    节点心跳（更新节点状态并记录历史）

    需要登录权限
    """
    # 更新节点状态
    success = ResourceMonitorService.update_node_status(node_id, db)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="心跳失败"
        )

    # 记录历史
    ResourceMonitorService.record_usage_history(node_id, db)

    return {
        "message": "心跳成功",
        "node_id": node_id,
        "timestamp": datetime.now().isoformat()
    }
