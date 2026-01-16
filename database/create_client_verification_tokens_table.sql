-- 创建客户邮箱验证Token表
-- 用于存储客户的邮箱验证Token（临时表，验证成功后删除）

CREATE TABLE IF NOT EXISTS client_verification_tokens (
    key VARCHAR(64) PRIMARY KEY,
    client_id UUID NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL
);

-- 创建索引以提高查询性能
CREATE INDEX IF NOT EXISTS idx_client_verification_tokens_client_id ON client_verification_tokens(client_id);
CREATE INDEX IF NOT EXISTS idx_client_verification_tokens_expires_at ON client_verification_tokens(expires_at);

-- 添加注释
COMMENT ON TABLE client_verification_tokens IS '客户邮箱验证Token表（临时表，验证成功后删除）';
COMMENT ON COLUMN client_verification_tokens.key IS '验证Token密钥（主键）';
COMMENT ON COLUMN client_verification_tokens.client_id IS '客户ID（外键）';
COMMENT ON COLUMN client_verification_tokens.created_at IS 'Token创建时间';
COMMENT ON COLUMN client_verification_tokens.expires_at IS 'Token过期时间';

-- 说明：
-- 1. 验证Token是临时性的，验证成功后会被删除
-- 2. 验证状态保存在 clients.is_verified 字段中
-- 3. 登录Token（ClientToken）在登录成功后生成，用于API认证

