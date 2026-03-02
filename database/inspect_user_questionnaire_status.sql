-- 查看表 user_questionnaire_status 是否存在、列信息与约束
-- 在 PostgreSQL 中执行（psql 或 DBeaver/Navicat 等）

-- 1) 列出 public 下所有包含 questionnaire 或 status 的表名（若表名不同可先确认）
SELECT table_schema, table_name
FROM information_schema.tables
WHERE table_schema = 'public'
  AND (table_name LIKE '%questionnaire%' OR table_name LIKE '%status%')
ORDER BY table_schema, table_name;

-- 2) 查看 user_questionnaire_status 的列（表存在时）
SELECT column_name, data_type, character_maximum_length, is_nullable, column_default
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name = 'user_questionnaire_status'
ORDER BY ordinal_position;

-- 3) 主键
SELECT a.attname AS column_name
FROM pg_index i
JOIN pg_class c ON c.oid = i.indrelid AND c.relname = 'user_questionnaire_status'
JOIN pg_attribute a ON a.attrelid = c.oid AND a.attnum = ANY(i.indkey) AND a.attisdropped = false
WHERE i.indisprimary;

-- 4) 唯一约束（含 unique_together）
SELECT conname AS constraint_name, pg_get_constraintdef(oid) AS definition
FROM pg_constraint
WHERE conrelid = 'public.user_questionnaire_status'::regclass
  AND contype IN ('u', 'p');

-- 5) 外键
SELECT conname AS fk_name,
       (SELECT relname FROM pg_class WHERE oid = confrelid) AS referenced_table
FROM pg_constraint
WHERE conrelid = 'public.user_questionnaire_status'::regclass
  AND contype = 'f';
