-- 创建客户Token表
-- 用于存储客户的API认证Token

CREATE TABLE IF NOT EXISTS client_tokens (
    key VARCHAR(64) PRIMARY KEY,
    client_id UUID NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE
);

-- 创建索引以提高查询性能
CREATE INDEX IF NOT EXISTS idx_client_tokens_client_id ON client_tokens(client_id);
CREATE INDEX IF NOT EXISTS idx_client_tokens_expires_at ON client_tokens(expires_at);

-- 添加注释
COMMENT ON TABLE client_tokens IS '客户API认证Token表';
COMMENT ON COLUMN client_tokens.key IS 'Token密钥（主键）';
COMMENT ON COLUMN client_tokens.client_id IS '客户ID（外键）';
COMMENT ON COLUMN client_tokens.created_at IS 'Token创建时间';
COMMENT ON COLUMN client_tokens.expires_at IS 'Token过期时间（NULL表示永不过期）';

