-- 为 client_expectation_criteria_weights 增加期望回答列（JSONB）
-- 在 PostgreSQL 中执行（表已存在时使用）

ALTER TABLE client_expectation_criteria_weights
ADD COLUMN IF NOT EXISTS expectation_value JSONB NULL;

COMMENT ON COLUMN client_expectation_criteria_weights.expectation_value IS '用户对该条件的期望回答：integer 为 {"value": 28}，range 为 {"min": 25, "max": 35}，choice 为 {"value": "xxx"} 或 {"values": ["a","b"]}';
