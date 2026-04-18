-- weight 改为 0-5，默认 0（0=已答题未选入权重）
-- 在 PostgreSQL 中直接执行

ALTER TABLE client_expectation_criteria_weights
  DROP CONSTRAINT IF EXISTS client_expectation_criteria_weights_weight_check;

ALTER TABLE client_expectation_criteria_weights
  ADD CONSTRAINT client_expectation_criteria_weights_weight_check
  CHECK (weight >= 0 AND weight <= 5);

ALTER TABLE client_expectation_criteria_weights
  ALTER COLUMN weight SET DEFAULT 0;
