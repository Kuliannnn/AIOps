-- ==========================================
-- 表名：t_training_task
-- 表说明：训练任务表，用于管理模型训练任务
-- ==========================================

CREATE TABLE t_training_task (
    -- 主键
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID',

    -- 业务字段
    task_name VARCHAR(64) NOT NULL COMMENT '训练任务名称',
    model_id BIGINT UNSIGNED NOT NULL COMMENT '基础模型ID',
    dataset_id BIGINT UNSIGNED NOT NULL COMMENT '数据集ID',
    training_status TINYINT DEFAULT 1 COMMENT '训练状态：1=待训练 2=训练中 3=已完成 4=已失败 5=已取消',
    algorithm VARCHAR(64) NOT NULL COMMENT '训练算法：full=全量微调 lora=LoRA qlora=QLoRA',
    training_progress DECIMAL(5,2) DEFAULT 0.00 COMMENT '训练进度（百分比）',
    loss_curve JSON DEFAULT NULL COMMENT '损失曲线数据：{"epoch1": 0.5, "epoch2": 0.3}',
    hyperparameters JSON DEFAULT NULL COMMENT '超参数配置：{"learning_rate": 0.001, "batch_size": 32}',
    gpu_config JSON DEFAULT NULL COMMENT 'GPU配置：{"gpu_count": 4, "gpu_type": "A100"}',

    -- 时间字段
    start_time DATETIME DEFAULT NULL COMMENT '开始时间',
    end_time DATETIME DEFAULT NULL COMMENT '结束时间',
    estimated_duration INT DEFAULT NULL COMMENT '预计时长（分钟）',

    -- 结果字段
    final_loss DECIMAL(10,6) DEFAULT NULL COMMENT '最终损失值',
    accuracy DECIMAL(5,4) DEFAULT NULL COMMENT '准确率',
    output_model_id BIGINT UNSIGNED DEFAULT NULL COMMENT '输出模型ID',
    checkpoint_path VARCHAR(255) DEFAULT NULL COMMENT '检查点路径',

    -- 错误信息
    error_message TEXT DEFAULT NULL COMMENT '错误信息',
    log_path VARCHAR(255) DEFAULT NULL COMMENT '日志文件路径',

    -- 通用字段
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    created_by BIGINT UNSIGNED DEFAULT NULL COMMENT '创建人ID',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    updated_by BIGINT UNSIGNED DEFAULT NULL COMMENT '更新人ID',
    is_deleted TINYINT DEFAULT 0 COMMENT '逻辑删除：0=正常 1=已删除',
    remark VARCHAR(500) DEFAULT NULL COMMENT '备注',

    -- 主键约束
    PRIMARY KEY (id),

    -- 唯一索引
    UNIQUE KEY uk_task_name (task_name),

    -- 普通索引
    INDEX idx_model_id (model_id),
    INDEX idx_dataset_id (dataset_id),
    INDEX idx_training_status (training_status),
    INDEX idx_created_by (created_by),
    INDEX idx_output_model_id (output_model_id),
    INDEX idx_created_at (created_at),
    INDEX idx_status_created (training_status, created_at)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='训练任务表';
