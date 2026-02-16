-- ============================================================================
-- 添加 'integer' 到 question_type_enum 枚举类型
-- 用于支持整数类型的问题（如年龄）
-- ============================================================================

-- 检查枚举类型是否存在，如果存在则添加新值
DO $$
BEGIN
    -- 检查枚举值是否已存在
    IF NOT EXISTS (
        SELECT 1 
        FROM pg_enum 
        WHERE enumlabel = 'integer' 
        AND enumtypid = (
            SELECT oid 
            FROM pg_type 
            WHERE typname = 'question_type_enum'
        )
    ) THEN
        -- 添加 'integer' 到枚举类型
        ALTER TYPE question_type_enum ADD VALUE 'integer';
        RAISE NOTICE '已成功添加 integer 到 question_type_enum 枚举类型';
    ELSE
        RAISE NOTICE 'integer 值已存在于 question_type_enum 枚举类型中';
    END IF;
END $$;

-- 验证枚举类型的所有值
SELECT 
    enumlabel as enum_value,
    enumsortorder as sort_order
FROM pg_enum
WHERE enumtypid = (
    SELECT oid 
    FROM pg_type 
    WHERE typname = 'question_type_enum'
)
ORDER BY enumsortorder;

-- 说明：
-- 1. 此脚本会检查 'integer' 值是否已存在，避免重复添加
-- 2. 如果枚举类型不存在，脚本会报错（需要先创建枚举类型）
-- 3. 执行后，questions 表的 type 字段和 client_answers 表的 answer_type 字段都可以使用 'integer' 值



