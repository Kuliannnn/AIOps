-- ============================================
-- 手动评估功能 - MySQL数据库迁移脚本
-- 创建时间: 2026-01-09
-- ============================================

-- 步骤 1: 创建手动评估任务表
CREATE TABLE IF NOT EXISTS t_manual_evaluation_tasks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    evaluation_task_id BIGINT UNSIGNED NOT NULL COMMENT '关联的评估任务ID',
    status INT DEFAULT 0 NOT NULL COMMENT '任务状态: 0-pending, 1-in_progress, 2-completed, 3-cancelled',
    sample_size INT DEFAULT 100 NOT NULL COMMENT '需要标注的样本数量',
    annotated_count INT DEFAULT 0 NOT NULL COMMENT '已标注的样本数量',
    sampling_method VARCHAR(50) DEFAULT 'random' COMMENT '采样方法: random-随机, stratified-分层, uncertain-不确定性',
    assignee_id INT UNSIGNED NULL COMMENT '分配给的用户ID',
    due_date DATETIME NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    started_at TIMESTAMP NULL,
    completed_at TIMESTAMP NULL,
    notes TEXT,
    FOREIGN KEY (evaluation_task_id) REFERENCES t_evaluation_task(id) ON DELETE CASCADE,
    FOREIGN KEY (assignee_id) REFERENCES t_user(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='手动评估任务表';

-- 步骤 2: 创建手动标注记录表
CREATE TABLE IF NOT EXISTS t_manual_annotations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    task_id INT NOT NULL,
    text TEXT NOT NULL COMMENT '原文文本',
    preprocessed_text TEXT COMMENT '预处理后的文本',
    true_label VARCHAR(50) COMMENT '真实标签（人工标注）',
    pred_label VARCHAR(50) COMMENT '预测标签（模型预测）',
    model_confidence FLOAT COMMENT '模型预测置信度',
    is_correct INT COMMENT '预测是否正确: 1-正确, 0-错误, -1-未标注',
    confidence_score INT COMMENT '标注者置信度: 1-低, 2-中, 3-高',
    annotator_id INT COMMENT '标注者ID',
    annotated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reviewed_by INT COMMENT '审核者ID',
    reviewed_at TIMESTAMP NULL,
    notes TEXT COMMENT '标注备注',
    extra_metadata JSON COMMENT '额外元数据',
    FOREIGN KEY (task_id) REFERENCES t_manual_evaluation_tasks(id) ON DELETE CASCADE,
    FOREIGN KEY (annotator_id) REFERENCES t_user(id),
    FOREIGN KEY (reviewed_by) REFERENCES t_user(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='手动标注记录表';

-- 步骤 3: 创建标注指南表
CREATE TABLE IF NOT EXISTS t_annotation_guidelines (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(200) NOT NULL COMMENT '指南名称',
    description TEXT COMMENT '指南描述',
    labels JSON NOT NULL COMMENT '标签列表定义',
    guidelines TEXT COMMENT '标注规则说明',
    examples JSON COMMENT '标注示例',
    version VARCHAR(20) DEFAULT '1.0' COMMENT '版本号',
    is_active INT DEFAULT 1 COMMENT '是否启用: 1-启用, 0-禁用',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    created_by INT COMMENT '创建者ID',
    FOREIGN KEY (created_by) REFERENCES t_user(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='标注指南表';

-- 步骤 4: 创建索引
CREATE INDEX idx_manual_eval_task ON t_manual_evaluation_tasks(evaluation_task_id);
CREATE INDEX idx_manual_eval_assignee ON t_manual_evaluation_tasks(assignee_id);
CREATE INDEX idx_manual_eval_status ON t_manual_evaluation_tasks(status);

CREATE INDEX idx_manual_annotations_task ON t_manual_annotations(task_id);
CREATE INDEX idx_manual_annotations_annotator ON t_manual_annotations(annotator_id);
CREATE INDEX idx_manual_annotations_reviewer ON t_manual_annotations(reviewed_by);

CREATE INDEX idx_guidelines_active ON t_annotation_guidelines(is_active);
CREATE INDEX idx_guidelines_version ON t_annotation_guidelines(version);

-- 步骤 5: 插入默认标注指南
INSERT INTO t_annotation_guidelines (name, description, labels, guidelines, examples, version, is_active, created_by)
VALUES (
    '医保文本情感标注指南',
    '用于标注医保相关文本的情感倾向',
    JSON_ARRAY(
        JSON_OBJECT('name', '正面', 'description', '表达满意、认可、赞扬等积极情感'),
        JSON_OBJECT('name', '负面', 'description', '表达不满、批评、投诉等消极情感'),
        JSON_OBJECT('name', '中性', 'description', '客观陈述、无明显情感倾向')
    ),
    '1. 仔细阅读文本，理解整体情感倾向\n2. 关注情感词汇和语气\n3. 考虑上下文语境\n4. 对于混合情感，选择主导情感',
    JSON_ARRAY(
        JSON_OBJECT('text', '医保政策越来越好，报销比例提高了', 'label', '正面', 'reason', '表达满意和认可'),
        JSON_OBJECT('text', '医保报销手续太繁琐了', 'label', '负面', 'reason', '表达不满和批评'),
        JSON_OBJECT('text', '今年医保缴费标准是500元', 'label', '中性', 'reason', '客观陈述，无情感倾向')
    ),
    '1.0',
    1,
    1
) ON DUPLICATE KEY UPDATE name=name;

-- 完成
SELECT '✅ 手动评估功能数据库迁移完成!' AS status;
