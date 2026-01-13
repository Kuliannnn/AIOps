-- ==========================================
-- 表名：t_model_info
-- 表说明：模型信息表，用于存储医保AI模型的基础信息
-- 作者：Claude Code (smart_module_creator)
-- 创建时间：2024-12-30
-- ==========================================

CREATE TABLE t_model_info (
    -- 主键
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID',

    -- 业务字段
    model_name VARCHAR(64) NOT NULL COMMENT '模型名称',
    model_type TINYINT NOT NULL COMMENT '模型类型：1=GPT大模型 2=BERT模型 3=传统深度学习模型',
    model_version VARCHAR(32) NOT NULL COMMENT '模型版本号（符合semver规范）',
    base_model_id BIGINT UNSIGNED DEFAULT NULL COMMENT '基础模型ID（用于微调模型）',
    parameters JSON DEFAULT NULL COMMENT '模型参数配置：{"layers": 12, "hidden_size": 768, "vocab_size": 30522}',
    model_size_mb BIGINT DEFAULT NULL COMMENT '模型文件大小（MB）',
    parameter_count BIGINT DEFAULT NULL COMMENT '模型参数量',
    framework VARCHAR(32) DEFAULT NULL COMMENT '训练框架：pytorch, tensorflow, paddle',
    task_type VARCHAR(64) DEFAULT NULL COMMENT '任务类型：text_classification, ner, qa等',
    description VARCHAR(500) DEFAULT NULL COMMENT '模型描述',
    file_path VARCHAR(255) DEFAULT NULL COMMENT '模型文件存储路径（加密）',
    file_hash VARCHAR(64) DEFAULT NULL COMMENT '模型文件哈希值（SHA-256）',

    -- 状态字段
    is_public TINYINT DEFAULT 0 COMMENT '是否公开：0=私有 1=公开',
    is_active TINYINT DEFAULT 1 COMMENT '是否激活：0=未激活 1=已激活',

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
    UNIQUE KEY uk_model_version (model_version),

    -- 普通索引
    INDEX idx_model_name (model_name),
    INDEX idx_model_type (model_type),
    INDEX idx_created_by (created_by),
    INDEX idx_base_model_id (base_model_id),
    INDEX idx_is_public (is_public),
    INDEX idx_is_active (is_active),
    INDEX idx_created_at (created_at),
    INDEX idx_is_deleted (is_deleted),

    -- 联合索引（用于常见查询）
    INDEX idx_type_created (model_type, created_at),
    INDEX idx_user_deleted (created_by, is_deleted)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='模型信息表';

-- 外键约束（可选，根据实际需求）
-- ALTER TABLE t_model_info
-- ADD CONSTRAINT fk_base_model FOREIGN KEY (base_model_id) REFERENCES t_model_info(id) ON DELETE SET NULL;
-- ALTER TABLE t_model_info
-- ADD CONSTRAINT fk_creator FOREIGN KEY (created_by) REFERENCES t_user(id) ON DELETE SET NULL;
