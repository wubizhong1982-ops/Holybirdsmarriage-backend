-- ============================================================================
-- 创建 user_clients 表
-- 用于存储用户和客户之间的关联关系（负责人关系）
-- ============================================================================

-- 检查表是否已存在，如果不存在则创建
CREATE TABLE IF NOT EXISTS user_clients (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    client_id UUID NOT NULL,
    assigned_at TIMESTAMP WITH TIME ZONE NOT NULL,
    is_primary BOOLEAN NOT NULL DEFAULT FALSE,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- 外键约束
    CONSTRAINT fk_users_clients_user 
        FOREIGN KEY (user_id) 
        REFERENCES users_user(id) 
        ON DELETE CASCADE,
    
    CONSTRAINT fk_users_clients_client 
        FOREIGN KEY (client_id) 
        REFERENCES clients(id) 
        ON DELETE CASCADE,
    
    -- 唯一约束：确保一个用户对一个客户只有一条记录
    CONSTRAINT unique_user_client 
        UNIQUE (user_id, client_id)
);

-- 创建索引以提高查询性能
CREATE INDEX IF NOT EXISTS idx_user_clients_user_id ON user_clients(user_id);
CREATE INDEX IF NOT EXISTS idx_user_clients_client_id ON user_clients(client_id);
CREATE INDEX IF NOT EXISTS idx_user_clients_is_primary ON user_clients(is_primary);

-- 创建更新时间触发器函数（如果不存在）
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- 创建触发器，自动更新 updated_at 字段
DROP TRIGGER IF EXISTS trigger_user_clients_updated_at ON user_clients;
CREATE TRIGGER trigger_user_clients_updated_at
    BEFORE UPDATE ON user_clients
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- 验证表是否创建成功
SELECT 
    'Table created successfully' AS status,
    table_name,
    column_name,
    data_type,
    is_nullable
FROM information_schema.columns
WHERE table_name = 'user_clients'
ORDER BY ordinal_position;

-- 显示表结构摘要
SELECT 
    'user_clients table structure' AS info,
    COUNT(*) AS total_columns
FROM information_schema.columns
WHERE table_name = 'user_clients';

