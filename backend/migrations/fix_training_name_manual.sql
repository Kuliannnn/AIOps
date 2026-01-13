-- 修复训练任务唯一索引问题的SQL脚本
-- 请在MySQL客户端中执行这些命令

-- 步骤1: 查看当前的索引
SHOW INDEX FROM t_training_task WHERE Key_name = 'uk_task_name';

-- 步骤2: 备份已删除记录的原始名称(可选)
-- SELECT id, task_name INTO OUTFILE '/tmp/deleted_tasks_backup.csv'
-- FROM t_training_task WHERE is_deleted = 1;

-- 步骤3: 修改已删除记录的 task_name,释放名称占用
UPDATE t_training_task
SET task_name = CONCAT(task_name, '_deleted_', id, '_', UNIX_TIMESTAMP(NOW()))
WHERE is_deleted = 1
AND task_name NOT LIKE '%_deleted_%';

-- 步骤4: 删除旧的唯一索引
ALTER TABLE t_training_task DROP INDEX uk_task_name;

-- 步骤5: 创建新的唯一索引(只在task_name未重复时生效)
-- 注意:由于MySQL不支持部分索引,我们使用函数索引(MySQL 8.0.13+)
-- 如果是MySQL 5.7,请跳过这一步,使用步骤6

-- MySQL 8.0.13+ 版本:
-- CREATE UNIQUE INDEX uk_task_name_active ON t_training_task((CASE WHEN is_deleted = 0 THEN task_name ELSE NULL END));

-- MySQL 5.7 或其他版本,创建普通复合索引来优化查询:
CREATE INDEX idx_task_name_status ON t_training_task(task_name, is_deleted);

-- 步骤6: 验证修复结果
SELECT id, task_name, is_deleted FROM t_training_task WHERE task_name LIKE '%_deleted_%' LIMIT 10;

-- 完成!
-- 现在您可以:
-- 1. 删除任务时,task_name会被自动修改为"原名称_deleted_ID_时间戳"
-- 2. 创建任务时可以使用之前已删除任务的名称
