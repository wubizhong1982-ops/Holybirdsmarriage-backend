-- 用户期望条件权重表：客户对已答期望条件赋予的重要性 1-5，最多 5 条
-- 在 PostgreSQL 中执行

CREATE TABLE IF NOT EXISTS client_expectation_criteria_weights (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    client_id UUID NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    expectation_reference_id UUID NOT NULL REFERENCES expectation_question_references(id) ON DELETE CASCADE,
    weight INTEGER NOT NULL CHECK (weight >= 1 AND weight <= 5),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    UNIQUE (client_id, expectation_reference_id)
);

CREATE INDEX IF NOT EXISTS idx_client_exp_weights_client ON client_expectation_criteria_weights(client_id);
