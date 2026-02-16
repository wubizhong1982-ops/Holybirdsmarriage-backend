-- 创建客户登录Token表
-- 用于存储客户的登录认证Token（用于API认证）

CREATE TABLE IF NOT EXISTS client_tokens (
    key VARCHAR(64) PRIMARY KEY,
    client_id UUID NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE
);

-- 创建索引以提高查询性能
CREATE INDEX IF NOT EXISTS idx_cli_tokens_client ON client_tokens(client_id);
CREATE INDEX IF NOT EXISTS idx_cli_tokens_expires ON client_tokens(expires_at);

-- 添加注释
COMMENT ON TABLE client_tokens IS '客户登录Token表（用于API认证）';
COMMENT ON COLUMN client_tokens.key IS 'Token密钥（主键，64字符）';
COMMENT ON COLUMN client_tokens.client_id IS '客户ID（外键，级联删除）';
COMMENT ON COLUMN client_tokens.created_at IS 'Token创建时间';
COMMENT ON COLUMN client_tokens.expires_at IS 'Token过期时间（NULL表示永不过期，默认30天）';

-- 说明：
-- 1. 登录Token在客户登录成功后生成，用于API认证
-- 2. 每个客户可以有多个Token（支持多设备登录）
-- 3. Token有效期为30天（默认）
-- 4. Token格式：64字符的URL安全字符串


