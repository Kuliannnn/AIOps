-- 清理使用旧阈值触发的告警记录
-- 修复时间: 2026-01-06
-- 说明: 将0.1%阈值触发的误报标记为已恢复

-- 查看需要处理的告警
-- SELECT id, rule_name, status, current_value, threshold_value, fired_at
-- FROM t_alert_history
-- WHERE threshold_value <= 1.0 AND status = 'firing';

-- 方案1: 将所有使用旧阈值的触发中告警标记为已恢复
UPDATE t_alert_history
SET status = 'resolved',
    resolved_at = NOW(),
    duration_seconds = TIMESTAMPDIFF(SECOND, fired_at, NOW())
WHERE threshold_value <= 1.0
  AND status = 'firing';

-- 方案2: 删除所有使用旧阈值的告警记录(慎用)
-- DELETE FROM t_alert_history WHERE threshold_value <= 1.0;

-- 验证更新结果
SELECT
    id,
    rule_name,
    status,
    current_value,
    threshold_value,
    fired_at,
    resolved_at,
    duration_seconds
FROM t_alert_history
ORDER BY fired_at DESC
LIMIT 10;
