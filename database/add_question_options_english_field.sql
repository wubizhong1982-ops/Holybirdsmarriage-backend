-- SQL 脚本来添加 question_options 表的英文字段
-- 运行此脚本前，请确保已备份数据库

-- 添加 label_en 字段（选项文本英文）
ALTER TABLE question_options 
ADD COLUMN IF NOT EXISTS label_en TEXT;

-- 可选：为现有记录设置默认值（如果需要）
-- UPDATE question_options SET label_en = '' WHERE label_en IS NULL;

-- 验证字段是否添加成功
-- SELECT column_name, data_type 
-- FROM information_schema.columns 
-- WHERE table_name = 'question_options' 
-- AND column_name = 'label_en';



