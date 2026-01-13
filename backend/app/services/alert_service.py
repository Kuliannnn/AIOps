"""
告警服务
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from app.models.alert import AlertRule, AlertHistory
from app.models.resource_node import ResourceNode


class AlertService:
    """告警服务类"""

    @staticmethod
    def create_alert_rule(
        db: Session,
        name: str,
        rule_type: str,
        metric_name: str,
        threshold_type: str,
        threshold_value: float,
        duration: int = 60,
        severity: str = 'warning',
        notification_enabled: bool = True,
        notification_channels: str = 'system',
        description: str = None
    ) -> AlertRule:
        """
        创建告警规则

        Args:
            db: 数据库会话
            name: 规则名称
            rule_type: 规则类型（cpu/memory/disk/gpu）
            metric_name: 监控指标名称
            threshold_type: 阈值类型（greater/less/equal）
            threshold_value: 阈值
            duration: 持续时间（秒）
            severity: 告警级别（info/warning/critical）
            notification_enabled: 是否启用通知
            notification_channels: 通知渠道
            description: 规则描述

        Returns:
            创建的告警规则
        """
        rule = AlertRule(
            name=name,
            rule_type=rule_type,
            metric_name=metric_name,
            threshold_type=threshold_type,
            threshold_value=threshold_value,
            duration=duration,
            severity=severity,
            notification_enabled=1 if notification_enabled else 0,
            notification_channels=notification_channels,
            is_active=1,
            description=description
        )
        db.add(rule)
        db.commit()
        db.refresh(rule)
        return rule

    @staticmethod
    def get_active_rules(db: Session, rule_type: str = None) -> List[AlertRule]:
        """
        获取启用的告警规则

        Args:
            db: 数据库会话
            rule_type: 规则类型（可选）

        Returns:
            告警规则列表
        """
        query = db.query(AlertRule).filter(AlertRule.is_active == 1)

        if rule_type:
            query = query.filter(AlertRule.rule_type == rule_type)

        return query.all()

    @staticmethod
    def check_and_trigger_alerts(db: Session, node_id: int, metrics: Dict[str, float]):
        """
        检查并触发告警

        Args:
            db: 数据库会话
            node_id: 节点ID
            metrics: 监控指标字典，格式: {'cpu_usage_percent': 75.5, 'memory_usage_percent': 80.0, ...}
        """
        # 获取节点信息
        node = db.query(ResourceNode).filter(ResourceNode.id == node_id).first()
        if not node:
            return

        # 获取所有启用的规则
        rules = AlertService.get_active_rules(db)

        for rule in rules:
            # 检查指标是否在当前监控数据中
            if rule.metric_name not in metrics:
                continue

            current_value = metrics[rule.metric_name]
            threshold_value = rule.threshold_value

            # 判断是否触发告警
            should_alert = False

            if rule.threshold_type == 'greater' and current_value > threshold_value:
                should_alert = True
            elif rule.threshold_type == 'less' and current_value < threshold_value:
                should_alert = True
            elif rule.threshold_type == 'equal' and current_value == threshold_value:
                should_alert = True

            if should_alert:
                # 检查是否已有未解决的相同告警
                existing_alert = db.query(AlertHistory).filter(
                    and_(
                        AlertHistory.rule_id == rule.id,
                        AlertHistory.node_id == node_id,
                        AlertHistory.status == 'firing'
                    )
                ).first()

                if not existing_alert:
                    # 创建新的告警
                    AlertService._create_alert(
                        db=db,
                        rule=rule,
                        node=node,
                        current_value=current_value,
                        threshold_value=threshold_value
                    )
                else:
                    # 更新现有告警的当前值
                    existing_alert.current_value = current_value
                    existing_alert.duration_seconds = int(
                        (datetime.now() - existing_alert.fired_at).total_seconds()
                    )
                    db.commit()
            else:
                # 检查是否有需要恢复的告警
                resolved_alerts = db.query(AlertHistory).filter(
                    and_(
                        AlertHistory.rule_id == rule.id,
                        AlertHistory.node_id == node_id,
                        AlertHistory.status == 'firing'
                    )
                ).all()

                for alert in resolved_alerts:
                    alert.status = 'resolved'
                    alert.resolved_at = datetime.now()
                    alert.duration_seconds = int(
                        (alert.resolved_at - alert.fired_at).total_seconds()
                    )
                    db.commit()

    @staticmethod
    def _create_alert(
        db: Session,
        rule: AlertRule,
        node: ResourceNode,
        current_value: float,
        threshold_value: float
    ):
        """
        创建告警记录

        Args:
            db: 数据库会话
            rule: 告警规则
            node: 节点对象
            current_value: 当前值
            threshold_value: 阈值
        """
        # 生成告警消息
        message = f"{node.name} {rule.name}: 当前值 {current_value:.2f}%, 阈值 {threshold_value:.2f}%"

        alert = AlertHistory(
            rule_id=rule.id,
            rule_name=rule.name,
            alert_type=rule.rule_type,
            severity=rule.severity,
            metric_name=rule.metric_name,
            current_value=current_value,
            threshold_value=threshold_value,
            status='firing',
            node_id=node.id,
            node_name=node.name,
            message=message
        )

        db.add(alert)
        db.commit()

        # 发送通知
        if rule.notification_enabled:
            AlertService._send_notification(db, alert, rule)

    @staticmethod
    def _send_notification(db: Session, alert: AlertHistory, rule: AlertRule):
        """
        发送告警通知

        Args:
            db: 数据库会话
            alert: 告警记录
            rule: 告警规则
        """
        try:
            # 目前只实现系统内通知
            # 后续可扩展邮件、钉钉、企微等通知方式
            channels = rule.notification_channels.split(',') if rule.notification_channels else ['system']

            notification_results = []

            for channel in channels:
                channel = channel.strip()

                if channel == 'system':
                    # 系统内通知，直接标记为已发送
                    notification_results.append('system:success')
                elif channel == 'email':
                    # TODO: 实现邮件通知
                    notification_results.append('email:not_implemented')
                elif channel == 'dingding':
                    # TODO: 实现钉钉通知
                    notification_results.append('dingding:not_implemented')

            # 更新通知状态
            alert.notification_sent = 1
            alert.notification_result = ','.join(notification_results)
            db.commit()

        except Exception as e:
            alert.notification_result = f'error:{str(e)}'
            db.commit()

    @staticmethod
    def get_alert_history(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        status: str = None,
        severity: str = None,
        hours: int = 24
    ) -> Dict:
        """
        获取告警历史

        Args:
            db: 数据库会话
            skip: 跳过记录数
            limit: 返回记录数
            status: 告警状态（可选）
            severity: 告警级别（可选）
            hours: 查询最近多少小时的数据

        Returns:
            告警历史数据
        """
        query = db.query(AlertHistory)

        # 时间过滤
        if hours:
            since = datetime.now() - timedelta(hours=hours)
            query = query.filter(AlertHistory.fired_at >= since)

        # 状态过滤
        if status:
            query = query.filter(AlertHistory.status == status)

        # 级别过滤
        if severity:
            query = query.filter(AlertHistory.severity == severity)

        # 排序和分页
        total = query.count()
        alerts = query.order_by(desc(AlertHistory.fired_at)).offset(skip).limit(limit).all()

        return {
            'total': total,
            'alerts': [alert.to_dict() for alert in alerts]
        }

    @staticmethod
    def get_alert_statistics(db: Session, hours: int = 24) -> Dict:
        """
        获取告警统计信息

        Args:
            db: 数据库会话
            hours: 统计最近多少小时

        Returns:
            统计信息
        """
        since = datetime.now() - timedelta(hours=hours)

        # 总告警数
        total_alerts = db.query(AlertHistory).filter(
            AlertHistory.fired_at >= since
        ).count()

        # 按状态统计
        firing_count = db.query(AlertHistory).filter(
            and_(
                AlertHistory.fired_at >= since,
                AlertHistory.status == 'firing'
            )
        ).count()

        resolved_count = db.query(AlertHistory).filter(
            and_(
                AlertHistory.fired_at >= since,
                AlertHistory.status == 'resolved'
            )
        ).count()

        # 按级别统计
        critical_count = db.query(AlertHistory).filter(
            and_(
                AlertHistory.fired_at >= since,
                AlertHistory.severity == 'critical'
            )
        ).count()

        warning_count = db.query(AlertHistory).filter(
            and_(
                AlertHistory.fired_at >= since,
                AlertHistory.severity == 'warning'
            )
        ).count()

        return {
            'total_alerts': total_alerts,
            'firing_count': firing_count,
            'resolved_count': resolved_count,
            'critical_count': critical_count,
            'warning_count': warning_count,
            'hours': hours
        }

    @staticmethod
    def update_alert_rule(
        db: Session,
        rule_id: int,
        **kwargs
    ) -> Optional[AlertRule]:
        """
        更新告警规则

        Args:
            db: 数据库会话
            rule_id: 规则ID
            **kwargs: 要更新的字段

        Returns:
            更新后的规则或None
        """
        rule = db.query(AlertRule).filter(AlertRule.id == rule_id).first()

        if not rule:
            return None

        # 更新字段
        for key, value in kwargs.items():
            if hasattr(rule, key):
                if key == 'notification_enabled' and isinstance(value, bool):
                    setattr(rule, key, 1 if value else 0)
                elif key == 'is_active' and isinstance(value, bool):
                    setattr(rule, key, 1 if value else 0)
                else:
                    setattr(rule, key, value)

        db.commit()
        db.refresh(rule)
        return rule

    @staticmethod
    def delete_alert_rule(db: Session, rule_id: int) -> bool:
        """
        删除告警规则

        Args:
            db: 数据库会话
            rule_id: 规则ID

        Returns:
            是否删除成功
        """
        rule = db.query(AlertRule).filter(AlertRule.id == rule_id).first()

        if not rule:
            return False

        db.delete(rule)
        db.commit()
        return True
