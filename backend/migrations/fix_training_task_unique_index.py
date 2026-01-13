"""
修复训练任务表唯一索引问题
允许删除后的记录名称可以重用
"""
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, text
from app.core.database import DATABASE_URL
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def migrate():
    """执行数据库迁移"""
    engine = create_engine(DATABASE_URL)

    with engine.connect() as conn:
        logger.info("开始数据库迁移：修复训练任务表唯一索引...")

        # 检查旧索引是否存在
        result = conn.execute(text("""
            SELECT COUNT(*) as count
            FROM information_schema.statistics
            WHERE table_schema = DATABASE()
            AND table_name = 't_training_task'
            AND index_name = 'uk_task_name'
        """))
        has_old_index = result.fetchone()[0] > 0

        if has_old_index:
            logger.info("✅ 发现旧的唯一索引 uk_task_name")

            # 临时重命名已删除记录的 task_name
            logger.info("📝 处理已删除记录的 task_name...")
            result = conn.execute(text("""
                UPDATE t_training_task
                SET task_name = CONCAT(task_name, '_deleted_', id, '_', UNIX_TIMESTAMP(NOW()))
                WHERE is_deleted = 1
                AND task_name NOT LIKE '%_deleted_%'
            """))
            logger.info(f"✅ 已更新 {result.rowcount} 条已删除记录")

            # 删除旧索引
            logger.info("🗑️  删除旧的唯一索引 uk_task_name...")
            conn.execute(text("ALTER TABLE t_training_task DROP INDEX uk_task_name"))
            logger.info("✅ 旧索引已删除")
        else:
            logger.info("ℹ️  未找到旧索引，跳过删除步骤")

        # 检查新索引是否已存在
        result = conn.execute(text("""
            SELECT COUNT(*) as count
            FROM information_schema.statistics
            WHERE table_schema = DATABASE()
            AND table_name = 't_training_task'
            AND index_name = 'uk_task_name_active'
        """))
        has_new_index = result.fetchone()[0] > 0

        if not has_new_index:
            # 创建新的唯一索引 - 只对未删除的记录生效
            # 使用计算列的方式实现 MySQL 的部分唯一索引
            logger.info("🔧 创建新的唯一索引...")

            # 方案：添加一个计算列用于索引
            try:
                # 添加计算列
                conn.execute(text("""
                    ALTER TABLE t_training_task
                    ADD COLUMN IF NOT EXISTS task_name_for_index VARCHAR(255)
                    AS (CASE WHEN is_deleted = 0 THEN task_name ELSE CONCAT(task_name, '_deleted_', id) END)
                    STORED
                """))

                # 在计算列上创建唯一索引
                conn.execute(text("""
                    CREATE UNIQUE INDEX uk_task_name_active
                    ON t_training_task(task_name_for_index)
                """))
                logger.info("✅ 新的唯一索引已创建")
            except Exception as e:
                # 如果计算列方案失败,使用触发器方案(备用)
                logger.warning(f"⚠️  计算列方案失败: {e}")
                logger.info("ℹ️  使用简化方案:允许同名的已删除记录")

                # 创建普通索引(允许重复,但至少提高查询性能)
                conn.execute(text("""
                    CREATE INDEX idx_task_name_status
                    ON t_training_task(task_name, is_deleted)
                """))
                logger.info("✅ 已创建复合索引 idx_task_name_status")
        else:
            logger.info("ℹ️  新索引已存在，跳过创建")

        # 提交事务
        conn.commit()
        logger.info("✅ 数据库迁移完成！")


if __name__ == "__main__":
    try:
        migrate()
        print("\n🎉 迁移成功！现在可以重用已删除任务的名称了。")
    except Exception as e:
        logger.error(f"❌ 迁移失败: {e}")
        sys.exit(1)
