-- 创建任务队列相关表 (SQLite版本)
-- 创建时间: 2026-01-07
-- 说明: 支持多节点任务调度和简单任务队列

-- 1. 任务队列表
CREATE TABLE IF NOT EXISTS t_task_queue (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_type TEXT NOT NULL, -- 任务类型: training/evaluation/deployment
    task_name TEXT NOT NULL, -- 任务名称
    task_config TEXT, -- 任务配置(JSON)
    priority TEXT NOT NULL DEFAULT 'medium', -- 优先级: low/medium/high/urgent
    status TEXT NOT NULL DEFAULT 'pending', -- 状态: pending/scheduled/running/completed/failed/cancelled
    required_cpu_cores INTEGER NOT NULL DEFAULT 2, -- 所需CPU核心数
    required_memory_gb INTEGER NOT NULL DEFAULT 4, -- 所需内存(GB)
    required_gpu_count INTEGER NOT NULL DEFAULT 0, -- 所需GPU数量
    estimated_duration_minutes INTEGER, -- 预计耗时(分钟)
    assigned_node_id INTEGER, -- 分配的节点ID
    assigned_node_name TEXT, -- 分配的节点名称
    assigned_at DATETIME, -- 分配时间
    started_at DATETIME, -- 开始时间
    completed_at DATETIME, -- 完成时间
    error_message TEXT, -- 错误信息
    user_id INTEGER NOT NULL, -- 创建用户ID
    username TEXT, -- 创建用户名
    retry_count INTEGER NOT NULL DEFAULT 0, -- 重试次数
    max_retries INTEGER NOT NULL DEFAULT 3, -- 最大重试次数
    tags TEXT, -- 标签(JSON)
    metadata TEXT, -- 元数据(JSON)
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP, -- 创建时间
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP -- 更新时间
);

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_task_queue_status ON t_task_queue(status);
CREATE INDEX IF NOT EXISTS idx_task_queue_priority ON t_task_queue(priority);
CREATE INDEX IF NOT EXISTS idx_task_queue_user_id ON t_task_queue(user_id);
CREATE INDEX IF NOT EXISTS idx_task_queue_assigned_node ON t_task_queue(assigned_node_id);
CREATE INDEX IF NOT EXISTS idx_task_queue_created_at ON t_task_queue(created_at);

-- 2. 节点资源分配表
CREATE TABLE IF NOT EXISTS t_node_allocation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    node_id INTEGER NOT NULL, -- 节点ID
    node_name TEXT NOT NULL, -- 节点名称
    task_id INTEGER NOT NULL, -- 任务ID
    task_type TEXT NOT NULL, -- 任务类型
    task_name TEXT NOT NULL, -- 任务名称
    allocated_cpu_cores INTEGER NOT NULL, -- 分配的CPU核心数
    allocated_memory_gb INTEGER NOT NULL, -- 分配的内存(GB)
    allocated_gpu_count INTEGER NOT NULL DEFAULT 0, -- 分配的GPU数量
    status TEXT NOT NULL DEFAULT 'active', -- 状态: active/released
    allocated_at DATETIME DEFAULT CURRENT_TIMESTAMP, -- 分配时间
    released_at DATETIME -- 释放时间
);

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_node_allocation_node_id ON t_node_allocation(node_id);
CREATE INDEX IF NOT EXISTS idx_node_allocation_task_id ON t_node_allocation(task_id);
CREATE INDEX IF NOT EXISTS idx_node_allocation_status ON t_node_allocation(status);
