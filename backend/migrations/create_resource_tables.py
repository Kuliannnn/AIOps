"""
数据库迁移脚本：创建资源管理表

执行方式：
    cd backend
    python migrations/create_resource_tables.py
"""
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from app.core.config import settings
from datetime import datetime
import psutil


def migrate():
    """执行数据库迁移"""
    engine = create_engine(str(settings.DATABASE_URL))

    with engine.connect() as conn:
        print("开始数据库迁移：创建资源管理表...")

        # 检查表是否已存在
        result = conn.execute(text("SHOW TABLES LIKE 't_resource_node'"))
        if result.fetchone():
            print("⚠️  表 't_resource_node' 已存在，跳过创建")
            return

        # 创建资源节点表
        try:
            conn.execute(text("""
                CREATE TABLE t_resource_node (
                    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '节点ID',
                    name VARCHAR(100) UNIQUE NOT NULL COMMENT '节点名称',
                    node_type VARCHAR(50) NOT NULL DEFAULT 'local' COMMENT '节点类型',
                    hostname VARCHAR(255) COMMENT '主机名',
                    ip_address VARCHAR(50) COMMENT 'IP地址',
                    cpu_total INT NOT NULL DEFAULT 0 COMMENT 'CPU核心总数',
                    cpu_used INT NOT NULL DEFAULT 0 COMMENT '已使用CPU核心数',
                    memory_total INT NOT NULL DEFAULT 0 COMMENT '内存总量（GB）',
                    memory_used INT NOT NULL DEFAULT 0 COMMENT '已使用内存（GB）',
                    disk_total INT NOT NULL DEFAULT 0 COMMENT '磁盘总量（GB）',
                    disk_used INT NOT NULL DEFAULT 0 COMMENT '已使用磁盘（GB）',
                    gpu_count INT NOT NULL DEFAULT 0 COMMENT 'GPU数量',
                    gpu_used INT NOT NULL DEFAULT 0 COMMENT '已使用GPU数量',
                    status VARCHAR(20) NOT NULL DEFAULT 'active' COMMENT '节点状态',
                    load_average FLOAT COMMENT '系统负载平均值',
                    cpu_usage_percent FLOAT COMMENT 'CPU使用率（%）',
                    memory_usage_percent FLOAT COMMENT '内存使用率（%）',
                    disk_usage_percent FLOAT COMMENT '磁盘使用率（%）',
                    description TEXT COMMENT '节点描述',
                    tags VARCHAR(500) COMMENT '标签',
                    last_heartbeat_at DATETIME COMMENT '最后心跳时间',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                    INDEX idx_name (name),
                    INDEX idx_status (status),
                    INDEX idx_node_type (node_type)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='资源节点表'
            """))
            print("✅ 创建表: t_resource_node")

            # 创建资源配额表
            conn.execute(text("""
                CREATE TABLE t_resource_quota (
                    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '配额ID',
                    user_id INT NOT NULL UNIQUE COMMENT '用户ID',
                    project_id INT COMMENT '项目ID',
                    max_cpu_hours INT NOT NULL DEFAULT 100 COMMENT '最大CPU小时数',
                    used_cpu_hours INT NOT NULL DEFAULT 0 COMMENT '已使用CPU小时数',
                    max_memory_gb INT NOT NULL DEFAULT 32 COMMENT '最大内存（GB）',
                    used_memory_gb INT NOT NULL DEFAULT 0 COMMENT '已使用内存（GB）',
                    max_gpu_hours INT NOT NULL DEFAULT 50 COMMENT '最大GPU小时数',
                    used_gpu_hours INT NOT NULL DEFAULT 0 COMMENT '已使用GPU小时数',
                    max_concurrent_tasks INT NOT NULL DEFAULT 5 COMMENT '最大并发任务数',
                    running_tasks_count INT NOT NULL DEFAULT 0 COMMENT '当前运行任务数',
                    max_storage_gb INT NOT NULL DEFAULT 500 COMMENT '最大存储（GB）',
                    used_storage_gb INT NOT NULL DEFAULT 0 COMMENT '已使用存储（GB）',
                    is_active INT NOT NULL DEFAULT 1 COMMENT '是否激活',
                    quota_exceeded INT NOT NULL DEFAULT 0 COMMENT '配额是否超限',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                    INDEX idx_user_id (user_id),
                    INDEX idx_project_id (project_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='资源配额表'
            """))
            print("✅ 创建表: t_resource_quota")

            # 创建资源使用历史表
            conn.execute(text("""
                CREATE TABLE t_resource_usage_history (
                    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '记录ID',
                    node_id INT NOT NULL COMMENT '节点ID',
                    cpu_usage_percent FLOAT COMMENT 'CPU使用率',
                    memory_usage_percent FLOAT COMMENT '内存使用率',
                    disk_usage_percent FLOAT COMMENT '磁盘使用率',
                    load_average FLOAT COMMENT '系统负载',
                    running_tasks INT NOT NULL DEFAULT 0 COMMENT '运行中任务数',
                    pending_tasks INT NOT NULL DEFAULT 0 COMMENT '等待中任务数',
                    completed_tasks INT NOT NULL DEFAULT 0 COMMENT '已完成任务数',
                    recorded_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '记录时间',
                    INDEX idx_node_id (node_id),
                    INDEX idx_recorded_at (recorded_at)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='资源使用历史表'
            """))
            print("✅ 创建表: t_resource_usage_history")

            conn.commit()
            print("\n✅ 数据库迁移完成！")

            # 创建默认本地节点
            create_default_local_node(conn)

        except Exception as e:
            conn.rollback()
            print(f"\n❌ 迁移失败: {e}")
            raise


def create_default_local_node(conn):
    """创建默认本地计算节点"""
    try:
        # 获取系统信息
        cpu_count = psutil.cpu_count()
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')

        cpu_total = cpu_count if cpu_count else 8
        memory_total = round(memory.total / (1024**3))  # 转换为GB
        disk_total = round(disk.total / (1024**3))  # 转换为GB

        # 插入本地节点
        conn.execute(text("""
            INSERT INTO t_resource_node (
                name, node_type, hostname, ip_address,
                cpu_total, memory_total, disk_total,
                status, description
            ) VALUES (
                :name, :node_type, :hostname, :ip_address,
                :cpu_total, :memory_total, :disk_total,
                :status, :description
            )
        """), {
            "name": "local-mac",
            "node_type": "local",
            "hostname": psutil.os.uname().nodename,
            "ip_address": "127.0.0.1",
            "cpu_total": cpu_total,
            "memory_total": memory_total,
            "disk_total": disk_total,
            "status": "active",
            "description": "本地Mac开发机"
        })

        conn.commit()
        print("\n✅ 默认本地节点创建成功！")
        print(f"   节点名称: local-mac")
        print(f"   CPU核心: {cpu_total}")
        print(f"   内存: {memory_total} GB")
        print(f"   磁盘: {disk_total} GB")

    except Exception as e:
        conn.rollback()
        print(f"\n❌ 创建默认节点失败: {e}")


if __name__ == "__main__":
    migrate()
