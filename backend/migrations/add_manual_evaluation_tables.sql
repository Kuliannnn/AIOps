-- ============================================
-- 手动评估功能 - 数据库迁移脚本
-- 创建时间: 2026-01-09
-- ============================================

-- 步骤 1: 创建手动评估任务表
CREATE TABLE IF NOT EXISTS t_manual_evaluation_tasks (
    id SERIAL PRIMARY KEY,
    evaluation_task_id BIGINT NOT NULL REFERENCES t_evaluation_task(id) ON DELETE CASCADE,
    status INTEGER DEFAULT 0 NOT NULL, -- 0-pending, 1-in_progress, 2-completed, 3-cancelled
    sample_size INTEGER DEFAULT 100 NOT NULL,
    annotated_count INTEGER DEFAULT 0 NOT NULL,
    sampling_method VARCHAR(50) DEFAULT 'random', -- random, stratified, uncertain
    assignee_id INTEGER REFERENCES t_users(id),
    due_date TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    notes TEXT
);

-- 步骤 2: 创建手动标注记录表
CREATE TABLE IF NOT EXISTS t_manual_annotations (
    id SERIAL PRIMARY KEY,
    task_id INTEGER NOT NULL REFERENCES t_manual_evaluation_tasks(id) ON DELETE CASCADE,
    text TEXT NOT NULL,
    preprocessed_text TEXT,
    true_label VARCHAR(50),
    pred_label VARCHAR(50),
    model_confidence FLOAT,
    is_correct INTEGER, -- 1-正确, 0-错误, -1-未标注
    confidence_score INTEGER, -- 1-低, 2-中, 3-高
    annotator_id INTEGER REFERENCES t_users(id),
    annotated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reviewed_by INTEGER REFERENCES t_users(id),
    reviewed_at TIMESTAMP,
    notes TEXT,
    extra_metadata JSON
);

-- 步骤 3: 创建标注指南表
CREATE TABLE IF NOT EXISTS t_annotation_guidelines (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    labels JSON NOT NULL, -- 标签定义
    guidelines TEXT, -- 标注规则
    examples JSON, -- 标注示例
    version VARCHAR(20) DEFAULT '1.0',
    is_active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by INTEGER REFERENCES t_users(id)
);

-- 步骤 4: 创建索引
CREATE INDEX IF NOT EXISTS idx_manual_eval_task ON t_manual_evaluation_tasks(evaluation_task_id);
CREATE INDEX IF NOT EXISTS idx_manual_eval_assignee ON t_manual_evaluation_tasks(assignee_id);
CREATE INDEX IF NOT EXISTS idx_manual_eval_status ON t_manual_evaluation_tasks(status);

CREATE INDEX IF NOT EXISTS idx_manual_annotations_task ON t_manual_annotations(task_id);
CREATE INDEX IF NOT EXISTS idx_manual_annotations_annotator ON t_manual_annotations(annotator_id);
CREATE INDEX IF NOT EXISTS idx_manual_annotations_reviewer ON t_manual_annotations(reviewed_by);

CREATE INDEX IF NOT EXISTS idx_guidelines_active ON t_annotation_guidelines(is_active);
CREATE INDEX IF NOT EXISTS idx_guidelines_version ON t_annotation_guidelines(version);

-- 步骤 5: 添加注释
COMMENT ON TABLE t_manual_evaluation_tasks IS '手动评估任务表，用于人工标注和审核';
COMMENT ON TABLE t_manual_annotations IS '手动标注记录表，存储人工标注的单个样本';
COMMENT ON TABLE t_annotation_guidelines IS '标注指南表，定义标注规则和示例';

COMMENT ON COLUMN t_manual_evaluation_tasks.status IS '任务状态: 0-待处理, 1-进行中, 2-已完成, 3-已取消';
COMMENT ON COLUMN t_manual_evaluation_tasks.sampling_method IS '采样方法: random-随机, stratified-分层, uncertain-不确定性';
COMMENT ON COLUMN t_manual_annotations.is_correct IS '预测是否正确: 1-正确, 0-错误, -1-未标注';
COMMENT ON COLUMN t_manual_annotations.confidence_score IS '标注者置信度: 1-低, 2-中, 3-高';

-- 步骤 6: 创建默认标注指南（示例）
INSERT INTO t_annotation_guidelines (name, description, labels, guidelines, examples, version, is_active, created_by)
VALUES (
    '医保文本情感标注指南',
    '用于标注医保相关文本的情感倾向',
    '[
        {"name": "正面", "description": "表达满意、认可、赞扬等积极情感"},
        {"name": "负面", "description": "表达不满、批评、投诉等消极情感"},
        {"name": "中性", "description": "客观陈述、无明显情感倾向"}
    ]'::JSON,
    '1. 仔细阅读文本，理解整体情感倾向
2. 关注情感词汇和语气
3. 考虑上下文语境
4. 对于混合情感，选择主导情感',
    '[
        {"text": "医保政策越来越好，报销比例提高了", "label": "正面", "reason": "表达满意和认可"},
        {"text": "医保报销手续太繁琐了", "label": "负面", "reason": "表达不满和批评"},
        {"text": "今年医保缴费标准是500元", "label": "中性", "reason": "客观陈述，无情感倾向"}
    ]'::JSON,
    '1.0',
    1,
    1
) ON CONFLICT DO NOTHING;

-- 步骤 7: 更新 t_evaluation_task 表名（如果还是单数形式）
-- 检查表是否存在且为单数名称
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 't_evaluation_tasks') THEN
        -- 如果表名是复数，不需要修改
        RAISE NOTICE 'Table t_evaluation_tasks already exists';
    ELSIF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 't_evaluation_task') THEN
        -- 如果表名是单数，可以保持不变（根据实际情况）
        RAISE NOTICE 'Table t_evaluation_task exists (singular form)';
    END IF;
END $$;

-- 完成
SELECT '✅ 手动评估功能数据库迁移完成!' AS status;
