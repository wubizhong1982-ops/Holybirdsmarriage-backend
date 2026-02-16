-- 将问题类型从 range 改为 integer
-- 执行日期: 2024
-- 说明: 将所有 range 类型的问题和答案改为 integer 类型

-- 1. 更新 questions 表中的问题类型
UPDATE questions 
SET type = 'integer' 
WHERE type = 'range';

-- 2. 更新 client_answers 表中的答案类型
UPDATE client_answers 
SET answer_type = 'integer' 
WHERE answer_type = 'range';

-- 3. 验证更新结果
SELECT 
    'questions' as table_name,
    COUNT(*) as range_count
FROM questions 
WHERE type = 'range'
UNION ALL
SELECT 
    'client_answers' as table_name,
    COUNT(*) as range_count
FROM client_answers 
WHERE answer_type = 'range';

-- 如果上面的查询返回的 range_count 都是 0，说明迁移成功


