-- 更新告警规则阈值为生产级别值
-- 修复时间: 2026-01-06
-- 说明: 将测试用的0.1%阈值更新为合理的生产阈值(90%)

-- 查看当前规则
-- SELECT id, name, metric_name, threshold_value, duration, severity FROM t_alert_rule;

-- 更新CPU告警规则阈值: 0.1% → 90%
UPDATE t_alert_rule
SET threshold_value = 90.0,
    description = 'CPU使用率超过90%持续5分钟触发告警',
    updated_at = NOW()
WHERE rule_type = 'cpu' AND threshold_value < 1.0;

-- 更新内存告警规则阈值: 0.1% → 90%
UPDATE t_alert_rule
SET threshold_value = 90.0,
    description = '内存使用率超过90%持续5分钟触发告警',
    updated_at = NOW()
WHERE rule_type = 'memory' AND threshold_value < 1.0;

-- 更新磁盘告警规则阈值: 0.1% → 85%
UPDATE t_alert_rule
SET threshold_value = 85.0,
    description = '磁盘使用率超过85%持续10分钟触发告警',
    updated_at = NOW()
WHERE rule_type = 'disk' AND threshold_value < 1.0;

-- 查看更新后的规则
SELECT id, name, rule_type, metric_name,
       threshold_value, threshold_type, duration,
       severity, is_active, description,
       updated_at
FROM t_alert_rule
ORDER BY rule_type, id;
