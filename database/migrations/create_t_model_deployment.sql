-- ==========================================
-- 表名：t_model_deployment
-- 表说明：模型部署表，用于管理模型服务部署
-- ==========================================

CREATE TABLE t_model_deployment (
    -- 主键
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID',

    -- 业务字段
    deployment_name VARCHAR(64) NOT NULL COMMENT '部署名称',
    model_id BIGINT UNSIGNED NOT NULL COMMENT '模型ID',
    deploy_status TINYINT DEFAULT 1 COMMENT '部署状态：1=已部署 2=已下线 3=部署中 4=部署失败',
    endpoint_url VARCHAR(255) DEFAULT NULL COMMENT '服务端点URL',
    replica_count INT DEFAULT 1 COMMENT '副本数量',

    -- 资源配置
    gpu_config JSON DEFAULT NULL COMMENT 'GPU配置：{"gpu_count": 2, "gpu_type": "A100", "memory": "40G"}',
    cpu_limit VARCHAR(32) DEFAULT NULL COMMENT 'CPU限制',
    memory_limit VARCHAR(32) DEFAULT NULL COMMENT '内存限制',

    -- 部署策略
    deployment_strategy VARCHAR(32) DEFAULT NULL COMMENT '部署策略：rolling=滚动更新 blue_green=蓝绿部署 canary=灰度发布',

    -- 监控指标
    total_requests BIGINT DEFAULT 0 COMMENT '总请求数',
    success_requests BIGINT DEFAULT 0 COMMENT '成功请求数',
    failed_requests BIGINT DEFAULT 0 COMMENT '失败请求数',
    avg_response_time INT DEFAULT NULL COMMENT '平均响应时间（毫秒）',
    uptime_percentage DECIMAL(5,2) DEFAULT 100.00 COMMENT '可用性百分比',

    -- 时间字段
    deployed_at DATETIME DEFAULT NULL COMMENT '部署时间',
    last_heartbeat DATETIME DEFAULT NULL COMMENT '最后心跳时间',

    -- 通用字段
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    created_by BIGINT UNSIGNED DEFAULT NULL COMMENT '创建人ID',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    updated_by BIGINT UNSIGNED DEFAULT NULL COMMENT '更新人ID',
    is_deleted TINYINT DEFAULT 0 COMMENT '逻辑删除',
    remark VARCHAR(500) DEFAULT NULL COMMENT '备注',

    PRIMARY KEY (id),
    UNIQUE KEY uk_deployment_name (deployment_name),
    UNIQUE KEY uk_endpoint_url (endpoint_url),
    INDEX idx_model_id (model_id),
    INDEX idx_deploy_status (deploy_status),
    INDEX idx_deployed_at (deployed_at)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='模型部署表';
