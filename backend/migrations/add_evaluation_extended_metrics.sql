-- ============================================
-- 添加扩展评估指标字段
--
-- 功能: 为 t_evaluation_task 表添加 metrics_extended 字段
-- 用于存储高级评估指标（混淆矩阵、ROC/AUC、PR曲线、Kappa等）
-- ============================================

-- 添加扩展指标JSONB字段
ALTER TABLE t_evaluation_task ADD COLUMN IF NOT EXISTS metrics_extended JSON;

-- 添加字段注释
COMMENT ON COLUMN t_evaluation_task.metrics_extended IS '扩展评估指标JSON，包含混淆矩阵、ROC/AUC、PR曲线、Kappa等';

-- 验证字段已添加
SELECT
    column_name,
    data_type,
    is_nullable,
    column_default
FROM information_schema.columns
WHERE table_name = 't_evaluation_task'
  AND column_name = 'metrics_extended';

-- 迁移完成提示
SELECT '✅ 扩展评估指标字段添加完成！' AS status;
