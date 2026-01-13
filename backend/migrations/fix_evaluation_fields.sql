-- ============================================
-- 评估任务字段修复迁移脚本
--
-- 功能:
-- 1. 统一字段命名: evaluation_status → eval_status
-- 2. 修正默认值: default=1 → default=0
-- 3. 添加扩展指标字段: metrics_extended
--
-- 注意: 执行前请备份数据库!
-- ============================================

-- 步骤 1: 添加新字段 eval_status（如果不存在）
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name='t_evaluation_task' AND column_name='eval_status'
    ) THEN
        ALTER TABLE t_evaluation_task ADD COLUMN eval_status SMALLINT;
    END IF;
END $$;

-- 步骤 2: 迁移数据（从旧字段到新字段）
UPDATE t_evaluation_task SET eval_status = evaluation_status WHERE eval_status IS NULL;

-- 步骤 3: 设置新字段的默认值为 0
ALTER TABLE t_evaluation_task ALTER COLUMN eval_status SET DEFAULT 0;

-- 步骤 4: 添加字段注释
COMMENT ON COLUMN t_evaluation_task.eval_status IS '评估状态: 0-pending, 1-running, 2-completed, 3-failed, 4-cancelled';

-- 步骤 5: 修正现有状态数据
-- 假设旧数据中: 1表示已完成, 0表示未完成
-- 需要映射到新状态码: 0-pending, 1-running, 2-completed, 3-failed
UPDATE t_evaluation_task SET eval_status = 2 WHERE eval_status = 1;  -- 已完成 → completed
-- 已有的 0 保持不变 (pending)

-- 步骤 6: 添加扩展指标字段（如果不存在）
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name='t_evaluation_task' AND column_name='metrics_extended'
    ) THEN
        ALTER TABLE t_evaluation_task ADD COLUMN metrics_extended JSON;
    END IF;
END $$;

-- 步骤 7: 添加扩展指标字段注释
COMMENT ON COLUMN t_evaluation_task.metrics_extended IS '扩展评估指标JSON，包含混淆矩阵、ROC/AUC、PR曲线、Kappa等';

-- 步骤 8: 验证迁移结果
SELECT
    '迁移验证' AS step,
    COUNT(*) AS total_records,
    SUM(CASE WHEN eval_status IS NOT NULL THEN 1 ELSE 0 END) AS with_status,
    SUM(CASE WHEN eval_status = 0 THEN 1 ELSE 0 END) AS pending,
    SUM(CASE WHEN eval_status = 1 THEN 1 ELSE 0 END) AS running,
    SUM(CASE WHEN eval_status = 2 THEN 1 ELSE 0 END) AS completed,
    SUM(CASE WHEN eval_status = 3 THEN 1 ELSE 0 END) AS failed
FROM t_evaluation_task;

-- ============================================
-- 回滚脚本（如果需要回滚，请执行以下语句）
-- ============================================
/*
-- 回滚步骤 1: 恢复旧字段（如果还有数据）
ALTER TABLE t_evaluation_task ADD COLUMN IF NOT EXISTS evaluation_status SMALLINT;
UPDATE t_evaluation_task SET evaluation_status = eval_status WHERE evaluation_status IS NULL;

-- 回滚步骤 2: 删除新字段
ALTER TABLE t_evaluation_task DROP COLUMN IF EXISTS eval_status;
ALTER TABLE t_evaluation_task DROP COLUMN IF EXISTS metrics_extended;
*/

-- ============================================
-- 清理旧字段（确认迁移成功后执行）
-- ============================================
-- 注意: 删除前请确认所有代码已更新为使用 eval_status
-- ALTER TABLE t_evaluation_task DROP COLUMN IF EXISTS evaluation_status;

-- 迁移完成提示
SELECT '✅ 评估任务字段迁移完成！' AS status;
