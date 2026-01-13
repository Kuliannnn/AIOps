"""
数据库迁移脚本：添加用户敏感字段加密支持

执行方式:
    cd backend
    python migrations/add_user_encrypted_fields.py

功能:
    - 为 t_user 表添加敏感字段(id_card, medical_card, phone, address)
    - 更新 email 字段长度以支持加密数据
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
        print("开始数据库迁移：添加用户敏感字段加密支持...")

        # 检查表是否存在
        result = conn.execute(text("SHOW TABLES LIKE 't_user'"))
        if not result.fetchone():
            print("❌ 表 't_user' 不存在，请先运行 create_user_table.py")
            return

        # 检查是否已经迁移过
        result = conn.execute(text("""
            SELECT COLUMN_NAME
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
            AND TABLE_NAME = 't_user'
            AND COLUMN_NAME = 'id_card'
        """))

        if result.fetchone():
            print("⚠️  敏感字段已存在，跳过迁移")
            return

        # 添加敏感字段
        try:
            # 1. 修改 email 字段长度(加密后约88字符)
            conn.execute(text("""
                ALTER TABLE t_user
                MODIFY COLUMN email VARCHAR(255) UNIQUE COMMENT '邮箱(加密)'
            """))
            print("✅ 更新字段: email (VARCHAR(100) -> VARCHAR(255))")

            # 2. 修改 full_name 字段长度
            conn.execute(text("""
                ALTER TABLE t_user
                MODIFY COLUMN full_name VARCHAR(255) COMMENT '真实姓名(可选加密)'
            """))
            print("✅ 更新字段: full_name (VARCHAR(100) -> VARCHAR(255))")

            # 3. 添加 id_card 字段
            conn.execute(text("""
                ALTER TABLE t_user
                ADD COLUMN id_card VARCHAR(255) COMMENT '身份证号(加密)' AFTER full_name
            """))
            print("✅ 添加字段: id_card")

            # 4. 添加 medical_card 字段
            conn.execute(text("""
                ALTER TABLE t_user
                ADD COLUMN medical_card VARCHAR(255) COMMENT '医保卡号(加密)' AFTER id_card
            """))
            print("✅ 添加字段: medical_card")

            # 5. 添加 phone 字段
            conn.execute(text("""
                ALTER TABLE t_user
                ADD COLUMN phone VARCHAR(255) COMMENT '手机号(加密)' AFTER medical_card
            """))
            print("✅ 添加字段: phone")

            # 6. 添加 address 字段
            conn.execute(text("""
                ALTER TABLE t_user
                ADD COLUMN address VARCHAR(500) COMMENT '地址(加密)' AFTER phone
            """))
            print("✅ 添加字段: address")

            conn.commit()
            print("\n✅ 数据库迁移完成！")
            print("\n新增字段说明:")
            print("  - id_card:        身份证号(加密存储)")
            print("  - medical_card:   医保卡号(加密存储)")
            print("  - phone:          手机号(加密存储)")
            print("  - address:        地址(加密存储)")
            print("  - email:          邮箱(已扩展长度支持加密)")
            print("\n使用方式:")
            print("  user.id_card_plain = '110101199001011234'  # 自动加密存储")
            print("  print(user.id_card_plain)                  # 自动解密读取")
            print("  user_dict = user.to_dict()                 # 默认脱敏显示")
            print("  user_dict = user.to_dict(include_sensitive=True)  # 明文显示")

        except Exception as e:
            conn.rollback()
            print(f"\n❌ 迁移失败: {e}")
            raise


if __name__ == "__main__":
    migrate()
