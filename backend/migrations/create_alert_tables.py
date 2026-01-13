"""
创建告警相关表
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from sqlalchemy import create_engine, text
from app.core.config import settings


def migrate():
    """执行数据库迁移"""
    engine = create_engine(str(settings.DATABASE_URL))

    with engine.connect() as conn:
        # 创建告警规则表
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS t_alert_rule (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL COMMENT '规则名称',
                rule_type VARCHAR(50) NOT NULL COMMENT '规则类型: cpu/memory/disk/gpu',
                metric_name VARCHAR(100) NOT NULL COMMENT '监控指标名称',
                threshold_type VARCHAR(20) NOT NULL DEFAULT 'greater' COMMENT '阈值类型: greater/less/equal',
                threshold_value FLOAT NOT NULL COMMENT '阈值',
                duration INT DEFAULT 60 COMMENT '持续时间（秒）',
                severity VARCHAR(20) NOT NULL DEFAULT 'warning' COMMENT '告警级别: info/warning/critical',
                notification_enabled INT NOT NULL DEFAULT 1 COMMENT '是否启用通知',
                notification_channels VARCHAR(200) COMMENT '通知渠道',
                is_active INT NOT NULL DEFAULT 1 COMMENT '是否启用',
                description TEXT COMMENT '规则描述',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                INDEX idx_rule_type (rule_type),
                INDEX idx_is_active (is_active)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='告警规则表';
        """))
        print("✅ 创建表: t_alert_rule")

        # 创建告警历史表
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS t_alert_history (
                id INT AUTO_INCREMENT PRIMARY KEY,
                rule_id INT NOT NULL COMMENT '规则ID',
                rule_name VARCHAR(100) NOT NULL COMMENT '规则名称',
                alert_type VARCHAR(50) NOT NULL COMMENT '告警类型',
                severity VARCHAR(20) NOT NULL COMMENT '告警级别',
                metric_name VARCHAR(100) NOT NULL COMMENT '监控指标',
                current_value FLOAT COMMENT '当前值',
                threshold_value FLOAT COMMENT '阈值',
                status VARCHAR(20) NOT NULL DEFAULT 'firing' COMMENT '告警状态',
                node_id INT COMMENT '节点ID',
                node_name VARCHAR(100) COMMENT '节点名称',
                message TEXT COMMENT '告警消息',
                fired_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '触发时间',
                resolved_at DATETIME COMMENT '恢复时间',
                duration_seconds INT COMMENT '持续时间',
                notification_sent INT NOT NULL DEFAULT 0 COMMENT '是否已发送通知',
                notification_result TEXT COMMENT '通知结果',
                INDEX idx_status (status),
                INDEX idx_severity (severity),
                INDEX idx_fired_at (fired_at),
                INDEX idx_rule_id (rule_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='告警历史表';
        """))
        print("✅ 创建表: t_alert_history")

        # 创建默认告警规则
        create_default_alert_rules(conn)

        conn.commit()
        print("\n✅ 告警表迁移完成！")


def create_default_alert_rules(conn):
    """创建默认告警规则"""
    default_rules = [
        {
            'name': 'CPU使用率告警',
            'rule_type': 'cpu',
            'metric_name': 'cpu_usage_percent',
            'threshold_type': 'greater',
            'threshold_value': 80.0,
            'duration': 300,
            'severity': 'warning',
            'description': '当CPU使用率超过80%持续5分钟时触发告警'
        },
        {
            'name': '内存使用率告警',
            'rule_type': 'memory',
            'metric_name': 'memory_usage_percent',
            'threshold_type': 'greater',
            'threshold_value': 85.0,
            'duration': 300,
            'severity': 'warning',
            'description': '当内存使用率超过85%持续5分钟时触发告警'
        },
        {
            'name': '磁盘使用率告警',
            'rule_type': 'disk',
            'metric_name': 'disk_usage_percent',
            'threshold_type': 'greater',
            'threshold_value': 90.0,
            'duration': 600,
            'severity': 'critical',
            'description': '当磁盘使用率超过90%持续10分钟时触发严重告警'
        }
    ]

    for rule in default_rules:
        # 检查是否已存在
        result = conn.execute(text(
            "SELECT id FROM t_alert_rule WHERE name = :name"
        ), {"name": rule['name']})

        if result.fetchone() is None:
            conn.execute(text("""
                INSERT INTO t_alert_rule
                (name, rule_type, metric_name, threshold_type, threshold_value, duration, severity, description)
                VALUES (:name, :rule_type, :metric_name, :threshold_type, :threshold_value, :duration, :severity, :description)
            """), rule)
            print(f"  ✅ 创建默认规则: {rule['name']}")


if __name__ == "__main__":
    migrate()
