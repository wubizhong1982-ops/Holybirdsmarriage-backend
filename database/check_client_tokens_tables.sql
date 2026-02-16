-- 检查 client_tokens 和 client_verification_tokens 表是否存在

-- 1. 检查 client_tokens 表
SELECT 
    CASE 
        WHEN EXISTS (
            SELECT 1 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_name = 'client_tokens'
        ) 
        THEN 'client_tokens 表已存在' 
        ELSE 'client_tokens 表不存在' 
    END AS client_tokens_status;

-- 2. 检查 client_verification_tokens 表
SELECT 
    CASE 
        WHEN EXISTS (
            SELECT 1 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_name = 'client_verification_tokens'
        ) 
        THEN 'client_verification_tokens 表已存在' 
        ELSE 'client_verification_tokens 表不存在' 
    END AS client_verification_tokens_status;

-- 3. 如果表存在，查看表结构
SELECT 
    table_name,
    column_name,
    data_type,
    character_maximum_length,
    is_nullable,
    column_default
FROM information_schema.columns
WHERE table_schema = 'public' 
AND table_name IN ('client_tokens', 'client_verification_tokens')
ORDER BY table_name, ordinal_position;

-- 4. 如果表存在，查看索引
SELECT 
    tablename,
    indexname,
    indexdef
FROM pg_indexes
WHERE schemaname = 'public' 
AND tablename IN ('client_tokens', 'client_verification_tokens')
ORDER BY tablename, indexname;


