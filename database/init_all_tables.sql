-- ==========================================
-- 医保AI平台 - 完整数据库初始化脚本 (SQLite版本)
-- 创建时间: 2026-01-07
-- 说明: 创建所有必需的数据库表
-- ==========================================

-- 1. 用户表
CREATE TABLE IF NOT EXISTS t_user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    email TEXT,
    role TEXT DEFAULT 'user',
    is_active INTEGER DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 2. 模型信息表
CREATE TABLE IF NOT EXISTS t_model_info (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_name TEXT NOT NULL,
    model_type INTEGER NOT NULL, -- 1=GPT 2=BERT 3=传统深度学习
    model_version TEXT NOT NULL UNIQUE,
    base_model_id INTEGER,
    parameters TEXT, -- JSON
    model_size_mb INTEGER,
    parameter_count INTEGER,
    framework TEXT, -- pytorch, tensorflow, paddle
    task_type TEXT, -- text_classification, ner, qa
    description TEXT,
    file_path TEXT,
    file_hash TEXT,
    is_public INTEGER DEFAULT 0,
    is_active INTEGER DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_by INTEGER,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_by INTEGER,
    is_deleted INTEGER DEFAULT 0,
    remark TEXT
);

CREATE INDEX IF NOT EXISTS idx_model_name ON t_model_info(model_name);
CREATE INDEX IF NOT EXISTS idx_model_type ON t_model_info(model_type);
CREATE INDEX IF NOT EXISTS idx_model_created_by ON t_model_info(created_by);

-- 3. 数据集表
CREATE TABLE IF NOT EXISTS t_dataset (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_name TEXT NOT NULL,
    dataset_type TEXT NOT NULL, -- text, image, audio
    version TEXT NOT NULL,
    file_path TEXT,
    file_size_mb INTEGER,
    sample_count INTEGER,
    description TEXT,
    is_public INTEGER DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_by INTEGER,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_by INTEGER,
    is_deleted INTEGER DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_dataset_name ON t_dataset(dataset_name);
CREATE INDEX IF NOT EXISTS idx_dataset_created_by ON t_dataset(created_by);

-- 4. 训练任务表
CREATE TABLE IF NOT EXISTS t_training_task (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_name TEXT NOT NULL,
    model_id INTEGER,
    dataset_id INTEGER,
    epochs INTEGER DEFAULT 3,
    batch_size INTEGER DEFAULT 4,
    learning_rate REAL DEFAULT 0.0001,
    use_gpu INTEGER DEFAULT 0,
    training_status INTEGER DEFAULT 1, -- 1=未开始 2=运行中 3=已完成 4=失败 5=已取消
    training_progress REAL DEFAULT 0,
    final_loss REAL,
    loss_curve TEXT, -- JSON
    start_time DATETIME,
    end_time DATETIME,
    error_message TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_by INTEGER,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    is_deleted INTEGER DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_training_status ON t_training_task(training_status);
CREATE INDEX IF NOT EXISTS idx_training_created_by ON t_training_task(created_by);

-- 5. 评估任务表
CREATE TABLE IF NOT EXISTS t_evaluation_task (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_name TEXT NOT NULL,
    model_id INTEGER,
    dataset_id INTEGER,
    evaluation_metrics TEXT, -- JSON
    evaluation_status INTEGER DEFAULT 1, -- 1=未开始 2=运行中 3=已完成 4=失败
    result_summary TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_by INTEGER,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    is_deleted INTEGER DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_evaluation_status ON t_evaluation_task(evaluation_status);
CREATE INDEX IF NOT EXISTS idx_evaluation_created_by ON t_evaluation_task(created_by);

-- 6. 模型部署表
CREATE TABLE IF NOT EXISTS t_model_deployment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    deployment_name TEXT NOT NULL,
    model_id INTEGER,
    deployment_url TEXT,
    deployment_status TEXT DEFAULT 'inactive', -- active, inactive, error
    cpu_cores INTEGER,
    memory_gb INTEGER,
    gpu_count INTEGER DEFAULT 0,
    endpoint_config TEXT, -- JSON
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_by INTEGER,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    is_deleted INTEGER DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_deployment_status ON t_model_deployment(deployment_status);
CREATE INDEX IF NOT EXISTS idx_deployment_model_id ON t_model_deployment(model_id);

-- 7. 资源节点表
CREATE TABLE IF NOT EXISTS t_resource_node (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    node_name TEXT NOT NULL UNIQUE,
    node_type TEXT DEFAULT 'physical', -- physical, virtual
    ip_address TEXT,
    port INTEGER,
    cpu_total INTEGER DEFAULT 8,
    cpu_used REAL DEFAULT 0,
    memory_total INTEGER DEFAULT 16,
    memory_used REAL DEFAULT 0,
    gpu_count INTEGER DEFAULT 0,
    gpu_used INTEGER DEFAULT 0,
    status TEXT DEFAULT 'active', -- active, inactive, error
    last_heartbeat DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_node_status ON t_resource_node(status);

-- 8. 用户资源配额表
CREATE TABLE IF NOT EXISTS t_resource_quota (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    cpu_hours_limit REAL DEFAULT 100,
    cpu_hours_used REAL DEFAULT 0,
    memory_gb_limit REAL DEFAULT 500,
    memory_gb_used REAL DEFAULT 0,
    gpu_hours_limit REAL DEFAULT 50,
    gpu_hours_used REAL DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_quota_user_id ON t_resource_quota(user_id);

-- 9. 告警规则表
CREATE TABLE IF NOT EXISTS t_alert_rule (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    rule_name TEXT NOT NULL,
    metric_type TEXT NOT NULL, -- cpu, memory, disk, gpu
    condition_type TEXT NOT NULL, -- greater_than, less_than
    threshold REAL NOT NULL,
    duration_seconds INTEGER DEFAULT 300,
    severity TEXT DEFAULT 'warning', -- info, warning, critical
    is_enabled INTEGER DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_alert_rule_enabled ON t_alert_rule(is_enabled);

-- 10. 告警历史表
CREATE TABLE IF NOT EXISTS t_alert_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    rule_id INTEGER,
    node_id INTEGER,
    metric_type TEXT NOT NULL,
    current_value REAL NOT NULL,
    threshold_value REAL NOT NULL,
    severity TEXT,
    status TEXT DEFAULT 'firing', -- firing, resolved
    fired_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    resolved_at DATETIME,
    duration_seconds INTEGER DEFAULT 0,
    message TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_alert_status ON t_alert_history(status);
CREATE INDEX IF NOT EXISTS idx_alert_node_id ON t_alert_history(node_id);
CREATE INDEX IF NOT EXISTS idx_alert_fired_at ON t_alert_history(fired_at);

-- 11. 任务队列表
CREATE TABLE IF NOT EXISTS t_task_queue (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_type TEXT NOT NULL, -- training/evaluation/deployment
    task_name TEXT NOT NULL,
    task_config TEXT, -- JSON
    priority TEXT NOT NULL DEFAULT 'medium', -- low/medium/high/urgent
    status TEXT NOT NULL DEFAULT 'pending', -- pending/scheduled/running/completed/failed/cancelled
    required_cpu_cores INTEGER NOT NULL DEFAULT 2,
    required_memory_gb INTEGER NOT NULL DEFAULT 4,
    required_gpu_count INTEGER NOT NULL DEFAULT 0,
    estimated_duration_minutes INTEGER,
    assigned_node_id INTEGER,
    assigned_node_name TEXT,
    assigned_at DATETIME,
    started_at DATETIME,
    completed_at DATETIME,
    error_message TEXT,
    user_id INTEGER NOT NULL,
    username TEXT,
    retry_count INTEGER NOT NULL DEFAULT 0,
    max_retries INTEGER NOT NULL DEFAULT 3,
    tags TEXT, -- JSON
    meta_data TEXT, -- JSON (改名避免SQLAlchemy保留字冲突)
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_task_queue_status ON t_task_queue(status);
CREATE INDEX IF NOT EXISTS idx_task_queue_priority ON t_task_queue(priority);
CREATE INDEX IF NOT EXISTS idx_task_queue_user_id ON t_task_queue(user_id);
CREATE INDEX IF NOT EXISTS idx_task_queue_assigned_node ON t_task_queue(assigned_node_id);
CREATE INDEX IF NOT EXISTS idx_task_queue_created_at ON t_task_queue(created_at);

-- 12. 节点资源分配表
CREATE TABLE IF NOT EXISTS t_node_allocation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    node_id INTEGER NOT NULL,
    node_name TEXT NOT NULL,
    task_id INTEGER NOT NULL,
    task_type TEXT NOT NULL,
    task_name TEXT NOT NULL,
    allocated_cpu_cores INTEGER NOT NULL,
    allocated_memory_gb INTEGER NOT NULL,
    allocated_gpu_count INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'active', -- active/released
    allocated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    released_at DATETIME
);

CREATE INDEX IF NOT EXISTS idx_node_allocation_node_id ON t_node_allocation(node_id);
CREATE INDEX IF NOT EXISTS idx_node_allocation_task_id ON t_node_allocation(task_id);
CREATE INDEX IF NOT EXISTS idx_node_allocation_status ON t_node_allocation(status);

-- 插入初始数据
INSERT OR IGNORE INTO t_user (username, password, email, role) VALUES
('admin', 'admin123', 'admin@example.com', 'admin'),
('user', 'user123', 'user@example.com', 'user');

INSERT OR IGNORE INTO t_resource_node (node_name, node_type, ip_address, cpu_total, memory_total, gpu_count, status) VALUES
('node-1', 'physical', '127.0.0.1', 8, 16, 1, 'active'),
('node-2', 'physical', '127.0.0.2', 8, 16, 0, 'active');

INSERT OR IGNORE INTO t_alert_rule (rule_name, metric_type, condition_type, threshold, duration_seconds, severity) VALUES
('CPU告警', 'cpu', 'greater_than', 90.0, 300, 'warning'),
('内存告警', 'memory', 'greater_than', 90.0, 300, 'warning'),
('磁盘告警', 'disk', 'greater_than', 85.0, 300, 'critical');

-- 检查表创建结果
SELECT 'Tables created successfully!' as message;
SELECT COUNT(*) as user_count FROM t_user;
SELECT COUNT(*) as node_count FROM t_resource_node;
SELECT COUNT(*) as alert_rule_count FROM t_alert_rule;
