-- 特权会员状态：clients 表增加 supreme_expires_at（有效期截止时间，NULL 表示非特权会员）
-- 在 PostgreSQL 中直接执行

ALTER TABLE clients
  ADD COLUMN IF NOT EXISTS supreme_expires_at TIMESTAMP WITH TIME ZONE NULL;

COMMENT ON COLUMN clients.supreme_expires_at IS '特权会员有效期截止时间，NULL 表示非特权会员，超过此时间视为已过期';
