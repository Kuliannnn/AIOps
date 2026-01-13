"""
告警管理API
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional, List

from app.core.database import get_db
from app.core.auth import get_current_user, require_roles
from app.models.user import User as UserModel
from app.models.alert import AlertRule, AlertHistory
from app.services.alert_service import AlertService

router = APIRouter()


# ============================
# Pydantic模型
# ============================

class AlertRuleCreate(BaseModel):
    """创建告警规则请求"""
    name: str = Field(..., min_length=1, max_length=100, description="规则名称")
    rule_type: str = Field(..., description="规则类型: cpu/memory/disk/gpu")
    metric_name: str = Field(..., description="监控指标名称")
    threshold_type: str = Field(default="greater", description="阈值类型: greater/less/equal")
    threshold_value: float = Field(..., description="阈值")
    duration: int = Field(default=60, description="持续时间（秒）")
    severity: str = Field(default="warning", description="告警级别: info/warning/critical")
    notification_enabled: bool = Field(default=True, description="是否启用通知")
    notification_channels: str = Field(default="system", description="通知渠道")
    description: str = Field(None, description="规则描述")


class AlertRuleUpdate(BaseModel):
    """更新告警规则请求"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    threshold_type: Optional[str] = None
    threshold_value: Optional[float] = None
    duration: Optional[int] = None
    severity: Optional[str] = None
    notification_enabled: Optional[bool] = None
    notification_channels: Optional[str] = None
    is_active: Optional[bool] = None
    description: Optional[str] = None


class AlertRuleResponse(BaseModel):
    """告警规则响应"""
    id: int
    name: str
    rule_type: str
    metric_name: str
    threshold_type: str
    threshold_value: float
    duration: int
    severity: str
    notification_enabled: bool
    notification_channels: Optional[str]
    is_active: bool
    description: Optional[str]
    created_at: Optional[str]
    updated_at: Optional[str]

    class Config:
        from_attributes = True


# ============================
# API端点
# ============================

@router.get("/alerts/rules", tags=["告警管理"])
async def list_alert_rules(
    rule_type: str = None,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取告警规则列表

    需要登录权限
    """
    rules = AlertService.get_active_rules(db, rule_type)
    return [rule.to_dict() for rule in rules]


@router.post("/alerts/rules", tags=["告警管理"])
async def create_alert_rule(
    rule_data: AlertRuleCreate,
    current_user: UserModel = Depends(require_roles("admin")),
    db: Session = Depends(get_db)
):
    """
    创建告警规则

    需要管理员权限
    """
    try:
        rule = AlertService.create_alert_rule(
            db=db,
            name=rule_data.name,
            rule_type=rule_data.rule_type,
            metric_name=rule_data.metric_name,
            threshold_type=rule_data.threshold_type,
            threshold_value=rule_data.threshold_value,
            duration=rule_data.duration,
            severity=rule_data.severity,
            notification_enabled=rule_data.notification_enabled,
            notification_channels=rule_data.notification_channels,
            description=rule_data.description
        )
        return rule.to_dict()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建告警规则失败: {str(e)}"
        )


@router.put("/alerts/rules/{rule_id}", tags=["告警管理"])
async def update_alert_rule(
    rule_id: int,
    rule_data: AlertRuleUpdate,
    current_user: UserModel = Depends(require_roles("admin")),
    db: Session = Depends(get_db)
):
    """
    更新告警规则

    需要管理员权限
    """
    # 过滤None值
    update_data = {k: v for k, v in rule_data.model_dump().items() if v is not None}

    rule = AlertService.update_alert_rule(db, rule_id, **update_data)

    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="告警规则不存在"
        )

    return rule.to_dict()


@router.delete("/alerts/rules/{rule_id}", tags=["告警管理"])
async def delete_alert_rule(
    rule_id: int,
    current_user: UserModel = Depends(require_roles("admin")),
    db: Session = Depends(get_db)
):
    """
    删除告警规则

    需要管理员权限
    """
    success = AlertService.delete_alert_rule(db, rule_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="告警规则不存在"
        )

    return {"message": "告警规则已删除"}


@router.get("/alerts/history", tags=["告警管理"])
async def get_alert_history(
    skip: int = 0,
    limit: int = 100,
    status: str = None,
    severity: str = None,
    hours: int = 24,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取告警历史

    需要登录权限

    参数:
        skip: 跳过记录数
        limit: 返回记录数
        status: 告警状态（firing/resolved）
        severity: 告警级别（info/warning/critical）
        hours: 查询最近多少小时的数据
    """
    result = AlertService.get_alert_history(
        db=db,
        skip=skip,
        limit=limit,
        status=status,
        severity=severity,
        hours=hours
    )
    return result


@router.get("/alerts/statistics", tags=["告警管理"])
async def get_alert_statistics(
    hours: int = 24,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取告警统计信息

    需要登录权限

    参数:
        hours: 统计最近多少小时
    """
    stats = AlertService.get_alert_statistics(db, hours)
    return stats


@router.post("/alerts/test", tags=["告警管理"])
async def test_alert(
    node_id: int,
    current_user: UserModel = Depends(require_roles("admin")),
    db: Session = Depends(get_db)
):
    """
    测试告警（手动触发一次告警检测）

    需要管理员权限
    """
    from app.services.resource_monitor import ResourceMonitorService
    from app.models.resource_node import ResourceNode

    # 更新节点状态
    success = ResourceMonitorService.update_node_status(node_id, db)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="更新节点状态失败"
        )

    # 获取节点最新数据
    node = db.query(ResourceNode).filter(ResourceNode.id == node_id).first()

    if not node:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="节点不存在"
        )

    # 构造监控指标
    metrics = {
        'cpu_usage_percent': node.cpu_usage_percent or 0,
        'memory_usage_percent': node.memory_usage_percent or 0,
        'disk_usage_percent': node.disk_usage_percent or 0
    }

    # 检查并触发告警
    AlertService.check_and_trigger_alerts(db, node_id, metrics)

    return {
        "message": "告警检测完成",
        "node_id": node_id,
        "metrics_checked": list(metrics.keys())
    }
