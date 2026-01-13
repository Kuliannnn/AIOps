-- ==========================================
-- 表名：t_evaluation_task
-- 表说明：模型评测任务表，用于管理模型评测
-- ==========================================

CREATE TABLE t_evaluation_task (
    -- 主键
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID',

    -- 业务字段
    evaluation_name VARCHAR(64) NOT NULL COMMENT '评测任务名称',
    model_id BIGINT UNSIGNED NOT NULL COMMENT '待评测模型ID',
    dataset_id BIGINT UNSIGNED NOT NULL COMMENT '评测数据集ID',
    evaluation_type TINYINT DEFAULT 1 COMMENT '评测类型：1=自动化 2=人工',
    evaluation_status TINYINT DEFAULT 1 COMMENT '评测状态：1=待评测 2=评测中 3=已完成 4=失败',

    -- 评测指标
    overall_score DECIMAL(5,2) DEFAULT NULL COMMENT '综合评分（0-100）',
    knowledge_accuracy DECIMAL(5,2) DEFAULT NULL COMMENT '医保知识准确率',
    business_score DECIMAL(5,2) DEFAULT NULL COMMENT '业务场景得分',
    general_score DECIMAL(5,2) DEFAULT NULL COMMENT '通用能力得分',
    safety_score DECIMAL(5,2) DEFAULT NULL COMMENT '安全伦理得分',

    -- 详细指标（JSON）
    metrics_detail JSON DEFAULT NULL COMMENT '详细评测指标：{"f1": 0.85, "precision": 0.87, "recall": 0.83}',
    strengths TEXT DEFAULT NULL COMMENT '优势分析',
    weaknesses TEXT DEFAULT NULL COMMENT '不足分析',
    recommendations TEXT DEFAULT NULL COMMENT '改进建议',

    -- 时间字段
    start_time DATETIME DEFAULT NULL COMMENT '开始时间',
    end_time DATETIME DEFAULT NULL COMMENT '结束时间',

    -- 报告
    report_path VARCHAR(255) DEFAULT NULL COMMENT '评测报告路径',
    report_format VARCHAR(32) DEFAULT NULL COMMENT '报告格式：pdf/html/json',

    -- 通用字段
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    created_by BIGINT UNSIGNED DEFAULT NULL COMMENT '创建人ID',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    updated_by BIGINT UNSIGNED DEFAULT NULL COMMENT '更新人ID',
    is_deleted TINYINT DEFAULT 0 COMMENT '逻辑删除',
    remark VARCHAR(500) DEFAULT NULL COMMENT '备注',

    PRIMARY KEY (id),
    INDEX idx_model_id (model_id),
    INDEX idx_dataset_id (dataset_id),
    INDEX idx_evaluation_status (evaluation_status),
    INDEX idx_evaluation_type (evaluation_type),
    INDEX idx_overall_score (overall_score)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='模型评测任务表';
