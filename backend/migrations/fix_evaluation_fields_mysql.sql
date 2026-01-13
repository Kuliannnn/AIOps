-- ============================================
-- 评估任务字段修复迁移脚本 (MySQL版本)
--
-- 功能:
-- 1. 统一字段命名: evaluation_status → eval_status
-- 2. 修正默认值: default=1 → default=0
-- 3. 添加扩展指标字段: metrics_extended
--
-- 注意: 执行前请备份数据库!
-- ============================================

-- 步骤 1: 添加新字段 eval_status（如果不存在）
ALTER TABLE t_evaluation_task
ADD COLUMN IF NOT EXISTS eval_status SMALLINT DEFAULT 0 COMMENT '评估状态: 0-pending, 1-running, 2-completed, 3-failed, 4-cancelled';

-- 步骤 2: 迁移数据（从旧字段到新字段，如果有旧字段）
-- 注意：如果表中有 evaluation_status 字段，执行下面的迁移
UPDATE t_evaluation_task SET eval_status = evaluation_status WHERE eval_status IS NULL;

-- 步骤 3: 添加扩展指标字段（如果不存在）
ALTER TABLE t_evaluation_task
ADD COLUMN IF NOT EXISTS metrics_extended JSON COMMENT '扩展评估指标JSON，包含混淆矩阵、ROC/AUC、PR曲线、Kappa等';

-- 步骤 4: 修正现有状态数据
-- 假设旧数据中: 1表示已完成, 0表示未完成
-- 需要映射到新状态码: 0-pending, 1-running, 2-completed, 3-failed
-- 将所有的1(running/completed)改为2(completed)
UPDATE t_evaluation_task SET eval_status = 2 WHERE eval_status = 1;

-- 步骤 5: 验证迁移结果
SELECT
    '迁移验证' AS step,
    COUNT(*) AS total_records,
    SUM(CASE WHEN eval_status IS NOT NULL THEN 1 ELSE 0 END) AS with_status,
    SUM(CASE WHEN eval_status = 0 THEN 1 ELSE 0 END) AS pending,
    SUM(CASE WHEN eval_status = 1 THEN 1 ELSE 0 END) AS running,
    SUM(CASE WHEN eval_status = 2 THEN 1 ELSE 0 END) AS completed,
    SUM(CASE WHEN eval_status = 3 THEN 1 ELSE 0 END) AS failed
FROM t_evaluation_task;

-- 步骤 6: 查看表结构确认
DESCRIBE t_evaluation_task;

-- 迁移完成提示
SELECT '✅ 评估任务字段迁移完成！' AS status;
