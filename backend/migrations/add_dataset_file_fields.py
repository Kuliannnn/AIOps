"""
数据库迁移脚本：为数据集表添加文件管理字段

执行方式：
    cd backend
    python migrations/add_dataset_file_fields.py
"""
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from app.core.config import settings

def migrate():
    """执行数据库迁移"""
    engine = create_engine(str(settings.DATABASE_URL))

    with engine.connect() as conn:
        print("开始数据库迁移：添加数据集文件管理字段...")

        # 检查字段是否已存在
        result = conn.execute(text("SHOW COLUMNS FROM t_dataset LIKE 'version'"))
        if result.fetchone():
            print("⚠️  字段 'version' 已存在，跳过迁移")
            return

        # 添加新字段
        try:
            # 添加版本号字段
            conn.execute(text("""
                ALTER TABLE t_dataset
                ADD COLUMN version INT DEFAULT 1 COMMENT '版本号'
            """))
            print("✅ 添加字段: version")

            # 添加文件哈希字段
            conn.execute(text("""
                ALTER TABLE t_dataset
                ADD COLUMN file_hash VARCHAR(64) COMMENT '文件哈希值'
            """))
            print("✅ 添加字段: file_hash")

            # 添加文件大小字段
            conn.execute(text("""
                ALTER TABLE t_dataset
                ADD COLUMN file_size BIGINT COMMENT '文件大小（字节）'
            """))
            print("✅ 添加字段: file_size")

            conn.commit()
            print("\n✅ 数据库迁移完成！")

        except Exception as e:
            conn.rollback()
            print(f"\n❌ 迁移失败: {e}")
            raise

if __name__ == "__main__":
    migrate()
