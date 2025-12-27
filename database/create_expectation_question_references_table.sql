-- ============================================================================
-- 创建 expectation_question_references 表
-- 用于存储期望问卷的问题引用关系
-- ============================================================================

-- 检查表是否已存在，如果不存在则创建
CREATE TABLE IF NOT EXISTS expectation_question_references (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    expectation_section_id UUID NOT NULL,
    referenced_question_id UUID NOT NULL,
    order_index INTEGER NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- 外键约束
    CONSTRAINT fk_expectation_section 
        FOREIGN KEY (expectation_section_id) 
        REFERENCES questionnaire_sections(id) 
        ON DELETE CASCADE,
    
    CONSTRAINT fk_referenced_question 
        FOREIGN KEY (referenced_question_id) 
        REFERENCES questions(id) 
        ON DELETE CASCADE,
    
    -- 唯一约束：确保一个section中order_index唯一
    CONSTRAINT unique_expectation_section_order 
        UNIQUE (expectation_section_id, order_index)
);

-- 创建索引以提高查询性能
CREATE INDEX IF NOT EXISTS idx_expectation_refs_section_id ON expectation_question_references(expectation_section_id);
CREATE INDEX IF NOT EXISTS idx_expectation_refs_question_id ON expectation_question_references(referenced_question_id);
CREATE INDEX IF NOT EXISTS idx_expectation_refs_order_index ON expectation_question_references(expectation_section_id, order_index);

-- 创建更新时间触发器函数（如果不存在）
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- 创建触发器，自动更新 updated_at 字段
DROP TRIGGER IF EXISTS trigger_expectation_refs_updated_at ON expectation_question_references;
CREATE TRIGGER trigger_expectation_refs_updated_at
    BEFORE UPDATE ON expectation_question_references
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- 验证表是否创建成功
SELECT 
    table_name,
    column_name,
    data_type,
    is_nullable
FROM information_schema.columns
WHERE table_name = 'expectation_question_references'
ORDER BY ordinal_position;



