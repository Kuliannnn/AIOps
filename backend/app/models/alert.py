"""
告警模型
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean
from sqlalchemy.sql import func
from app.core.database import Base
from datetime import datetime


class AlertRule(Base):
    """告警规则表"""
    __tablename__ = 't_alert_rule'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment='规则名称')
    rule_type = Column(String(50), nullable=False, comment='规则类型: cpu/memory/disk/gpu')
    metric_name = Column(String(100), nullable=False, comment='监控指标名称')

    # 阈值配置
    threshold_type = Column(String(20), nullable=False, default='greater', comment='阈值类型: greater/less/equal')
    threshold_value = Column(Float, nullable=False, comment='阈值')
    duration = Column(Integer, default=60, comment='持续时间（秒），默认60秒')

    # 告警级别
    severity = Column(String(20), nullable=False, default='warning', comment='告警级别: info/warning/critical')

    # 通知配置
    notification_enabled = Column(Integer, nullable=False, default=1, comment='是否启用通知: 0-否 1-是')
    notification_channels = Column(String(200), comment='通知渠道: system/email/dingding')

    # 状态
    is_active = Column(Integer, nullable=False, default=1, comment='是否启用: 0-禁用 1-启用')
    description = Column(Text, comment='规则描述')

    # 元数据
    created_at = Column(DateTime, server_default=func.now(), comment='创建时间')
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment='更新时间')

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'rule_type': self.rule_type,
            'metric_name': self.metric_name,
            'threshold_type': self.threshold_type,
            'threshold_value': self.threshold_value,
            'duration': self.duration,
            'severity': self.severity,
            'notification_enabled': bool(self.notification_enabled),
            'notification_channels': self.notification_channels,
            'is_active': bool(self.is_active),
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class AlertHistory(Base):
    """告警历史表"""
    __tablename__ = 't_alert_history'

    id = Column(Integer, primary_key=True, autoincrement=True)
    rule_id = Column(Integer, nullable=False, comment='规则ID')
    rule_name = Column(String(100), nullable=False, comment='规则名称')

    # 告警内容
    alert_type = Column(String(50), nullable=False, comment='告警类型')
    severity = Column(String(20), nullable=False, comment='告警级别')
    metric_name = Column(String(100), nullable=False, comment='监控指标')
    current_value = Column(Float, comment='当前值')
    threshold_value = Column(Float, comment='阈值')

    # 告警状态
    status = Column(String(20), nullable=False, default='firing', comment='告警状态: firing/resolved')

    # 关联信息
    node_id = Column(Integer, comment='节点ID')
    node_name = Column(String(100), comment='节点名称')
    message = Column(Text, comment='告警消息')

    # 时间
    fired_at = Column(DateTime, server_default=func.now(), comment='触发时间')
    resolved_at = Column(DateTime, comment='恢复时间')
    duration_seconds = Column(Integer, comment='持续时间（秒）')

    # 通知状态
    notification_sent = Column(Integer, nullable=False, default=0, comment='是否已发送通知: 0-否 1-是')
    notification_result = Column(Text, comment='通知结果')

    def to_dict(self):
        """转换为字典"""
        # 动态计算持续时间
        if self.status == 'firing' and self.fired_at:
            # 触发中的告警,动态计算持续时间
            duration_seconds = int((datetime.now() - self.fired_at).total_seconds())
        else:
            # 已恢复的告警,使用数据库存储的值
            duration_seconds = self.duration_seconds or 0

        return {
            'id': self.id,
            'rule_id': self.rule_id,
            'rule_name': self.rule_name,
            'alert_type': self.alert_type,
            'severity': self.severity,
            'metric_name': self.metric_name,
            'current_value': self.current_value,
            'threshold_value': self.threshold_value,
            'status': self.status,
            'node_id': self.node_id,
            'node_name': self.node_name,
            'message': self.message,
            'fired_at': self.fired_at.isoformat() if self.fired_at else None,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None,
            'duration_seconds': duration_seconds,  # 使用计算值
            'notification_sent': bool(self.notification_sent),
            'notification_result': self.notification_result
        }
