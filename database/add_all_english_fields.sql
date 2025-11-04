-- SQL 脚本来添加所有英文字段
-- 运行此脚本前，请确保已备份数据库

-- 添加 questions 表的英文字段
ALTER TABLE questions 
ADD COLUMN IF NOT EXISTS prompt_en TEXT;

ALTER TABLE questions 
ADD COLUMN IF NOT EXISTS placeholder_en TEXT;

-- 添加 question_options 表的英文字段
ALTER TABLE question_options 
ADD COLUMN IF NOT EXISTS label_en TEXT;

-- 验证字段是否添加成功
SELECT column_name, data_type, table_name
FROM information_schema.columns 
WHERE table_name IN ('questions', 'question_options')
AND column_name IN ('prompt_en', 'placeholder_en', 'label_en')
ORDER BY table_name, column_name;



