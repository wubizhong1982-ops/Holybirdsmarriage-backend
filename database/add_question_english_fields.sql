-- SQL 脚本来添加问题表的英文字段
-- 运行此脚本前，请确保已备份数据库

-- 添加 prompt_en 字段（问题内容英文）
ALTER TABLE questions 
ADD COLUMN IF NOT EXISTS prompt_en TEXT;

-- 添加 placeholder_en 字段（占位符提示英文）
ALTER TABLE questions 
ADD COLUMN IF NOT EXISTS placeholder_en TEXT;

-- 可选：为现有记录设置默认值（如果需要）
-- UPDATE questions SET prompt_en = '' WHERE prompt_en IS NULL;
-- UPDATE questions SET placeholder_en = '' WHERE placeholder_en IS NULL;

-- 验证字段是否添加成功
-- SELECT column_name, data_type 
-- FROM information_schema.columns 
-- WHERE table_name = 'questions' 
-- AND column_name IN ('prompt_en', 'placeholder_en');



