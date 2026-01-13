-- 创建任务队列相关表
-- 创建时间: 2026-01-07
-- 说明: 支持多节点任务调度和简单任务队列

-- 1. 任务队列表
CREATE TABLE IF NOT EXISTS t_task_queue (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '任务ID',
    task_type VARCHAR(50) NOT NULL COMMENT '任务类型: training/evaluation/deployment',
    task_name VARCHAR(200) NOT NULL COMMENT '任务名称',
    task_config TEXT COMMENT '任务配置(JSON)',
    priority VARCHAR(20) NOT NULL DEFAULT 'medium' COMMENT '优先级: low/medium/high/urgent',
    status VARCHAR(20) NOT NULL DEFAULT 'pending' COMMENT '状态: pending/scheduled/running/completed/failed/cancelled',
    required_cpu_cores INT NOT NULL DEFAULT 2 COMMENT '所需CPU核心数',
    required_memory_gb INT NOT NULL DEFAULT 4 COMMENT '所需内存(GB)',
    required_gpu_count INT NOT NULL DEFAULT 0 COMMENT '所需GPU数量',
    estimated_duration_minutes INT COMMENT '预计耗时(分钟)',
    assigned_node_id INT COMMENT '分配的节点ID',
    assigned_node_name VARCHAR(100) COMMENT '分配的节点名称',
    assigned_at DATETIME COMMENT '分配时间',
    started_at DATETIME COMMENT '开始时间',
    completed_at DATETIME COMMENT '完成时间',
    error_message TEXT COMMENT '错误信息',
    user_id INT NOT NULL COMMENT '创建用户ID',
    username VARCHAR(100) COMMENT '创建用户名',
    retry_count INT NOT NULL DEFAULT 0 COMMENT '重试次数',
    max_retries INT NOT NULL DEFAULT 3 COMMENT '最大重试次数',
    tags VARCHAR(500) COMMENT '标签(JSON)',
    metadata TEXT COMMENT '元数据(JSON)',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_status (status),
    INDEX idx_priority (priority),
    INDEX idx_user_id (user_id),
    INDEX idx_assigned_node (assigned_node_id),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='任务队列表';

-- 2. 节点资源分配表
CREATE TABLE IF NOT EXISTS t_node_allocation (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '分配ID',
    node_id INT NOT NULL COMMENT '节点ID',
    node_name VARCHAR(100) NOT NULL COMMENT '节点名称',
    task_id INT NOT NULL COMMENT '任务ID',
    task_type VARCHAR(50) NOT NULL COMMENT '任务类型',
    task_name VARCHAR(200) NOT NULL COMMENT '任务名称',
    allocated_cpu_cores INT NOT NULL COMMENT '分配的CPU核心数',
    allocated_memory_gb INT NOT NULL COMMENT '分配的内存(GB)',
    allocated_gpu_count INT NOT NULL DEFAULT 0 COMMENT '分配的GPU数量',
    status VARCHAR(20) NOT NULL DEFAULT 'active' COMMENT '状态: active/released',
    allocated_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '分配时间',
    released_at DATETIME COMMENT '释放时间',
    INDEX idx_node_id (node_id),
    INDEX idx_task_id (task_id),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='节点资源分配表';

-- 查看表结构
DESC t_task_queue;
DESC t_node_allocation;
