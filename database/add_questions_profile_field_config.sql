-- 将问卷题目与客户资料字段关联（与 migration 0008_questions_profile_field_config 一致）
-- 年收入（经济基础章节 order_index 2）、年龄（个人信息章节 order_index 13）
-- 执行前请确认 questions.id 与当前环境一致（若重新导题导致 UUID 变化，请改用实际 id）

UPDATE questions
SET config = COALESCE(config, '{}'::jsonb) || '{"profile_field": "income"}'::jsonb,
    updated_at = NOW()
WHERE id = '5fdab1e9-61fa-458a-8c86-85dd1a6bf77d'::uuid;

UPDATE questions
SET config = COALESCE(config, '{}'::jsonb) || '{"profile_field": "age"}'::jsonb,
    updated_at = NOW()
WHERE id = '557b1ed7-5061-4778-9edf-71eebc4de53d'::uuid;
