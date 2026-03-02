-- 问卷进度表 client_questionnaire_status（供手动执行，不生成 migration）
-- 若表已存在且含 next_unanswered_order，可跳过；若表不存在或缺列，按需执行下面对应语句。

-- 1) 若表不存在，可执行建表（请先确认 clients / questionnaires / questionnaire_sections 表存在）
/*
CREATE TABLE IF NOT EXISTS client_questionnaire_status (
    id UUID PRIMARY KEY,
    client_id UUID NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    questionnaire_id UUID NOT NULL REFERENCES questionnaires(id) ON DELETE CASCADE,
    section_id UUID NOT NULL REFERENCES questionnaire_sections(id) ON DELETE CASCADE,
    status VARCHAR(50) NOT NULL,
    next_unanswered_order INTEGER NULL,
    progress_pct NUMERIC(5,2) NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL,
    UNIQUE (client_id, questionnaire_id, section_id)
);

CREATE INDEX IF NOT EXISTS idx_client_questionnaire_status_client
    ON client_questionnaire_status(client_id);
CREATE INDEX IF NOT EXISTS idx_client_questionnaire_status_section
    ON client_questionnaire_status(section_id);
*/

-- 2) 若表存在但缺少 next_unanswered_order 列，可执行：
-- ALTER TABLE client_questionnaire_status
--     ADD COLUMN IF NOT EXISTS next_unanswered_order INTEGER NULL;

-- 3) 若表存在但缺少 progress_pct 列，可执行：
-- ALTER TABLE client_questionnaire_status
--     ADD COLUMN IF NOT EXISTS progress_pct NUMERIC(5,2) NULL;
