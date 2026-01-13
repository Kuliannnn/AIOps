"""
数据库迁移脚本：创建用户表

执行方式：
    cd backend
    python migrations/create_user_table.py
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
        print("开始数据库迁移：创建用户表...")

        # 检查表是否已存在
        result = conn.execute(text("SHOW TABLES LIKE 't_user'"))
        if result.fetchone():
            print("⚠️  表 't_user' 已存在，跳过创建")
            # 创建管理员账户
            create_admin_user(conn)
            return

        # 创建用户表
        try:
            conn.execute(text("""
                CREATE TABLE t_user (
                    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '用户ID',
                    username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名',
                    password_hash VARCHAR(255) NOT NULL COMMENT '密码哈希',
                    email VARCHAR(100) UNIQUE COMMENT '邮箱',
                    full_name VARCHAR(100) COMMENT '全名',
                    role VARCHAR(20) NOT NULL DEFAULT 'user' COMMENT '角色',
                    is_active INT DEFAULT 1 COMMENT '是否激活',
                    is_deleted INT DEFAULT 0 COMMENT '是否删除',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                    last_login_at DATETIME COMMENT '最后登录时间',
                    INDEX idx_username (username),
                    INDEX idx_email (email),
                    INDEX idx_role (role)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表'
            """))
            print("✅ 创建表: t_user")

            conn.commit()
            print("\n✅ 数据库迁移完成！")

            # 创建默认管理员账户
            create_admin_user(conn)

        except Exception as e:
            conn.rollback()
            print(f"\n❌ 迁移失败: {e}")
            raise

def create_admin_user(conn):
    """创建默认管理员账户"""
    from passlib.context import CryptContext

    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    # 检查是否已有管理员
    result = conn.execute(text("SELECT COUNT(*) as count FROM t_user WHERE role = 'admin'"))
    admin_count = result.fetchone()[0]

    if admin_count > 0:
        print("✅ 管理员账户已存在")
        return

    # 创建默认管理员
    try:
        # 默认密码：admin123
        default_password = "admin123"
        password_hash = pwd_context.hash(default_password)

        conn.execute(text("""
            INSERT INTO t_user (username, password_hash, email, full_name, role)
            VALUES (:username, :password_hash, :email, :full_name, :role)
        """), {
            "username": "admin",
            "password_hash": password_hash,
            "email": "admin@example.com",
            "full_name": "系统管理员",
            "role": "admin"
        })

        conn.commit()
        print("\n✅ 默认管理员账户创建成功！")
        print(f"   用户名: admin")
        print(f"   密码: {default_password}")
        print(f"   ⚠️  请在生产环境中及时修改默认密码！")

    except Exception as e:
        conn.rollback()
        print(f"\n❌ 创建管理员账户失败: {e}")
        raise

if __name__ == "__main__":
    migrate()
