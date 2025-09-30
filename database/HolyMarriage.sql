-- ======================================================================
--  PostgreSQL schema (fixed order)
--  Requires: PostgreSQL 13+
-- ======================================================================

SELECT version();
-- 先删视图（如果存在）
DROP VIEW IF EXISTS v_published_pages       CASCADE;
DROP VIEW IF EXISTS v_user_latest_answers   CASCADE;
DROP VIEW IF EXISTS admins_v                CASCADE;

-- 问卷相关（从依赖最强的开始）
DROP TABLE IF EXISTS user_answer_options        CASCADE;
DROP TABLE IF EXISTS user_answers               CASCADE;
DROP TABLE IF EXISTS question_options           CASCADE;
DROP TABLE IF EXISTS questions                  CASCADE;
DROP TABLE IF EXISTS questionnaire_sections     CASCADE;
DROP TABLE IF EXISTS questionnaires             CASCADE;
-- 兼容早期拼写错误的表（如果曾经存在）
DROP TABLE IF EXISTS questionaire_sections      CASCADE;

-- CMS 通用页面
DROP TABLE IF EXISTS page_revisions             CASCADE;
DROP TABLE IF EXISTS pages                      CASCADE;

-- 活动 & 报名 & 支付
DROP TABLE IF EXISTS activity_revisions         CASCADE;
DROP TABLE IF EXISTS user_activity_participations CASCADE;
DROP TABLE IF EXISTS payments                   CASCADE;
DROP TABLE IF EXISTS activities                 CASCADE;

-- 员工笔记 & 操作日志
DROP TABLE IF EXISTS notes                      CASCADE;
DROP TABLE IF EXISTS manual_actions             CASCADE;

-- 会员体系
DROP TABLE IF EXISTS membership                 CASCADE;
DROP TABLE IF EXISTS user_profiles              CASCADE;

-- 账号主体
DROP TABLE IF EXISTS employees                  CASCADE;
DROP TABLE IF EXISTS users                      CASCADE;

DROP FUNCTION IF EXISTS set_updated_at() CASCADE;
DROP FUNCTION IF EXISTS forbid_change_notes_owner() CASCADE;
DROP FUNCTION IF EXISTS retire_previous_current_answer() CASCADE;

-- 1) Extensions ---------------------------------------------------------
CREATE EXTENSION IF NOT EXISTS pgcrypto;  -- for gen_random_uuid()

-- 2) Enums --------------------------------------------------------------
DO $$
BEGIN
  -- 会员等级
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'membership_level_enum') THEN
    CREATE TYPE membership_level_enum AS ENUM ('basic', 'premium');
  END IF;

  -- 员工角色
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'employee_role_enum') THEN
    CREATE TYPE employee_role_enum AS ENUM ('admin', 'staff');
  END IF;

  -- 活动类型/状态
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'activity_type_enum') THEN
    CREATE TYPE activity_type_enum AS ENUM ('past', 'future');
  END IF;

  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'activity_status_enum') THEN
    CREATE TYPE activity_status_enum AS ENUM ('draft', 'pending_review', 'published', 'archived');
  END IF;

  -- 报名状态
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'participation_status_enum') THEN
    CREATE TYPE participation_status_enum AS ENUM ('registered', 'paid', 'cancelled', 'attended', 'refunded');
  END IF;

  -- 支付状态/方式
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'payment_status_enum') THEN
    CREATE TYPE payment_status_enum AS ENUM ('pending', 'succeeded', 'failed', 'refunded');
  END IF;

  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'payment_method_enum') THEN
    CREATE TYPE payment_method_enum AS ENUM ('card', 'wechat', 'alipay', 'paypal', 'other');
  END IF;
END$$;

-- 3) Utility: updated_at trigger ---------------------------------------
CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  NEW.updated_at := NOW();
  RETURN NEW;
END$$;

-- 4) Users & profiles & membership -------------------------------------

CREATE TABLE IF NOT EXISTS users (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  username      text UNIQUE,
  password_hash text NOT NULL,
  phone         text,
  email         text UNIQUE,
  is_verified   boolean NOT NULL DEFAULT false, -- 邮箱验证结果
  avatar_url	text,
  created_at    timestamptz NOT NULL DEFAULT NOW(),
  updated_at    timestamptz NOT NULL DEFAULT NOW()
);

CREATE TRIGGER trg_users_updated_at
BEFORE UPDATE ON users
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TABLE IF NOT EXISTS user_profiles (
  user_id        uuid PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
  gender         text,
  age            int,
  country        text,
  postal_code	 text,
  income         numeric(12,2),
  other_info     jsonb,
  avatar_url     text
);

CREATE TABLE IF NOT EXISTS membership (
  id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id    uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  level      membership_level_enum NOT NULL,
  start_date date,
  end_date   date,
  is_active  boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT NOW(),
  updated_at timestamptz NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_active_membership UNIQUE (user_id, is_active)
    DEFERRABLE INITIALLY IMMEDIATE
);

CREATE INDEX IF NOT EXISTS idx_membership_user_active
  ON membership(user_id) WHERE is_active;

CREATE TRIGGER trg_membership_updated_at
BEFORE UPDATE ON membership
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- 5) Employees (includes admins) ---------------------------------------

CREATE TABLE IF NOT EXISTS employees (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  email         text UNIQUE NOT NULL,
  password_hash text NOT NULL,
  name          text,
  role          employee_role_enum NOT NULL DEFAULT 'staff',
  is_active     boolean NOT NULL DEFAULT true,
  created_at    timestamptz NOT NULL DEFAULT NOW(),
  updated_at    timestamptz NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_employees_role ON employees(role);

CREATE TRIGGER trg_employees_updated_at
BEFORE UPDATE ON employees
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- 6) Notes (employee notes bound to a user) -----------------------------

CREATE TABLE IF NOT EXISTS notes (
  id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  employee_id  uuid NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
  user_id      uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  title        text,
  content      text,       -- 如需富文本可改为 jsonb
  tags         text[],
  is_deleted   boolean NOT NULL DEFAULT false, -- 软删
  created_at   timestamptz NOT NULL DEFAULT NOW(),
  updated_at   timestamptz NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_notes_employee_deleted ON notes(employee_id, is_deleted);
CREATE INDEX IF NOT EXISTS idx_notes_user ON notes(user_id);

CREATE TRIGGER trg_notes_updated_at
BEFORE UPDATE ON notes
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- 防止越权把笔记转移给他人（employee_id 不允许被修改）
CREATE OR REPLACE FUNCTION forbid_change_notes_owner()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF NEW.employee_id IS DISTINCT FROM OLD.employee_id THEN
    RAISE EXCEPTION 'employee_id is immutable';
  END IF;
  RETURN NEW;
END$$;

CREATE TRIGGER trg_notes_owner_immutable
BEFORE UPDATE ON notes
FOR EACH ROW EXECUTE FUNCTION forbid_change_notes_owner();

-- 7) Activities (main) --------------------------------------------------
CREATE TABLE IF NOT EXISTS activities (
  id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  slug                text UNIQUE,
  title               text NOT NULL,
  summary             text,
  type                activity_type_enum NOT NULL,
  status              activity_status_enum NOT NULL DEFAULT 'draft',
  start_time          timestamptz,
  end_time            timestamptz,
  location            text,
  cost                numeric(12,2),
  cover_image_url     text,
  current_revision_id uuid,  -- 外键在创建 activity_revisions 后再添加
  created_by          uuid NOT NULL REFERENCES employees(id),
  reviewed_by         uuid REFERENCES employees(id),
  published_at        timestamptz,
  created_at          timestamptz NOT NULL DEFAULT NOW(),
  updated_at          timestamptz NOT NULL DEFAULT NOW(),
  -- 业务校验
  CONSTRAINT chk_future_requires_start_time
    CHECK (NOT (type = 'future' AND status IN ('pending_review','published') AND start_time IS NULL)),
  CONSTRAINT chk_past_no_cost
    CHECK (NOT (type = 'past' AND cost IS NOT NULL AND cost <> 0))
);

CREATE INDEX IF NOT EXISTS idx_activities_type_status_time
  ON activities(type, status, start_time);

CREATE TRIGGER trg_activities_updated_at
BEFORE UPDATE ON activities
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- 8) Activity revisions (content versions) ------------------------------

CREATE TABLE IF NOT EXISTS activity_revisions (
  id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  activity_id  uuid NOT NULL REFERENCES activities(id) ON DELETE CASCADE,
  editor_id    uuid NOT NULL REFERENCES employees(id),
  message      text,
  content_json jsonb,      -- 模块化数据
  html         text,       -- 可选：预渲染产物
  css          text,       -- 可选
  js           text,       -- 可选（注意 CSP / sanitize）
  created_at   timestamptz NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_activity_revisions_activity_time
  ON activity_revisions(activity_id, created_at DESC);

-- 现在再给 activities.current_revision_id 补充外键（幂等）
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1
    FROM information_schema.table_constraints
    WHERE constraint_name = 'fk_activities_current_rev'
      AND table_name = 'activities'
  ) THEN
    ALTER TABLE activities
      ADD CONSTRAINT fk_activities_current_rev
      FOREIGN KEY (current_revision_id)
      REFERENCES activity_revisions(id)
      DEFERRABLE INITIALLY DEFERRED;
  END IF;
END$$;

-- 9) Payments (支持会员与活动两种支付) ---------------------------------

CREATE TABLE IF NOT EXISTS payments (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id         uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  activity_id     uuid REFERENCES activities(id), -- 当用于活动报名时填写
  amount          numeric(12,2) NOT NULL,
  payment_method  payment_method_enum NOT NULL DEFAULT 'card',
  status          payment_status_enum NOT NULL DEFAULT 'pending',
  provider_txn_id text,
  created_at      timestamptz NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_payments_user ON payments(user_id, created_at);
CREATE INDEX IF NOT EXISTS idx_payments_activity ON payments(activity_id);

-- 10) User participations (M:N) ----------------------------------------

CREATE TABLE IF NOT EXISTS user_activity_participations (
  id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id     uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  activity_id uuid NOT NULL REFERENCES activities(id) ON DELETE CASCADE,
  status      participation_status_enum NOT NULL DEFAULT 'registered',
  payment_id  uuid,  -- 外键稍后添加（payments 已存在，直接添加）
  extra_form  jsonb,
  created_at  timestamptz NOT NULL DEFAULT NOW(),
  updated_at  timestamptz NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_user_activity UNIQUE (user_id, activity_id)
);

CREATE INDEX IF NOT EXISTS idx_participations_activity_status
  ON user_activity_participations(activity_id, status);

CREATE INDEX IF NOT EXISTS idx_participations_user
  ON user_activity_participations(user_id);

CREATE TRIGGER trg_participations_updated_at
BEFORE UPDATE ON user_activity_participations
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- 回填 participations.payment_id 外键（幂等）
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1
    FROM information_schema.table_constraints
    WHERE constraint_name = 'fk_participation_payment'
      AND table_name = 'user_activity_participations'
  ) THEN
    ALTER TABLE user_activity_participations
      ADD CONSTRAINT fk_participation_payment
      FOREIGN KEY (payment_id) REFERENCES payments(id);
  END IF;
END$$;

-- 11) Manual admin actions ---------------------------------------------

CREATE TABLE IF NOT EXISTS manual_actions (
  id             uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  admin_id       uuid NOT NULL REFERENCES employees(id),  -- 期望 admin
  target_user_id uuid REFERENCES users(id),
  action_type    text NOT NULL,   -- e.g., profile_edit / membership_toggle / publish_activity / reject_activity
  details        jsonb,
  created_at     timestamptz NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_manual_actions_admin ON manual_actions(admin_id, created_at DESC);

-- 12) Row-Level Security for notes -------------------------------------
--     员工仅能 CRUD 自己的笔记；管理员可 CRUD 所有笔记。

-- 会话帮助函数：从 GUC 读取当前员工身份（由应用在连接后 SET）
CREATE OR REPLACE FUNCTION app_current_employee_id()
RETURNS uuid LANGUAGE sql STABLE AS $$
  SELECT NULLIF(current_setting('app.employee_id', true), '')::uuid
$$;

CREATE OR REPLACE FUNCTION app_current_employee_role()
RETURNS text LANGUAGE sql STABLE AS $$
  SELECT NULLIF(current_setting('app.employee_role', true), '')
$$;

-- 启用 RLS
ALTER TABLE notes ENABLE ROW LEVEL SECURITY;

-- 先删除旧策略（幂等），再创建
DROP POLICY IF EXISTS notes_select_policy ON notes;
DROP POLICY IF EXISTS notes_insert_policy ON notes;
DROP POLICY IF EXISTS notes_update_policy ON notes;
DROP POLICY IF EXISTS notes_delete_policy ON notes;

-- SELECT：管理员全量，员工仅看自己且过滤软删
CREATE POLICY notes_select_policy ON notes
FOR SELECT
USING (
  app_current_employee_role() = 'admin'
  OR (employee_id = app_current_employee_id() AND is_deleted = false)
);

-- INSERT：管理员可为任意员工创建；员工只能为自己创建
CREATE POLICY notes_insert_policy ON notes
FOR INSERT
WITH CHECK (
  app_current_employee_role() = 'admin'
  OR employee_id = app_current_employee_id()
);

-- UPDATE：管理员可更改任意；员工仅能改自己的（employee_id 不可改，由触发器保护）
CREATE POLICY notes_update_policy ON notes
FOR UPDATE
USING (
  app_current_employee_role() = 'admin'
  OR employee_id = app_current_employee_id()
)
WITH CHECK (
  app_current_employee_role() = 'admin'
  OR employee_id = app_current_employee_id()
);

-- DELETE：管理员任意；员工仅能删自己的
CREATE POLICY notes_delete_policy ON notes
FOR DELETE
USING (
  app_current_employee_role() = 'admin'
  OR employee_id = app_current_employee_id()
);

-- 13) Helpful CHECKs (declarative, NOT VALID for existing data) --------

-- 当活动收费且用户参与状态为 paid/attended 时必须有支付单（可在应用层再补强）
ALTER TABLE user_activity_participations
  ADD CONSTRAINT chk_paid_requires_payment
  CHECK (
    NOT (status IN ('paid','attended') AND payment_id IS NULL)
  ) NOT VALID;

-- 对 published 活动要求 current_revision_id 与 published_at 存在
ALTER TABLE activities
  ADD CONSTRAINT chk_published_requires_revision_time
  CHECK (
    NOT (status = 'published' AND (current_revision_id IS NULL OR published_at IS NULL))
  ) NOT VALID;

-- 14) Views (optional helpers) -----------------------------------------
CREATE OR REPLACE VIEW admins_v AS
  SELECT * FROM employees WHERE role = 'admin';

-- ======================================================================
--  Questionnaire patch (adds questionnaires, sections, questions, answers)
--  Safe to run multiple times (IF NOT EXISTS, DO blocks)
-- ======================================================================

-- 0) 依赖：假定已存在 set_updated_at() 触发器函数与 pgcrypto 扩展
-- CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- 1) Enums --------------------------------------------------------------
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'question_type_enum') THEN
    CREATE TYPE question_type_enum AS ENUM ('short_text', 'single_choice', 'multi_choice', 'range');
  END IF;

  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'section_status_enum') THEN
    CREATE TYPE section_status_enum AS ENUM ('not_started', 'incompleted', 'completed');
  END IF;
END$$;

-- 2) Master: questionnaires --------------------------------------------
CREATE TABLE IF NOT EXISTS questionnaires (
  id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name        text UNIQUE NOT NULL,             -- 如：'default_profile_questionnaire'
  cn_name	  text,
  description text,
  is_active   boolean NOT NULL DEFAULT true,
  created_at  timestamptz NOT NULL DEFAULT now(),
  updated_at  timestamptz NOT NULL DEFAULT now()
);

CREATE TRIGGER trg_questionnaires_updated_at
BEFORE UPDATE ON questionnaires
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- 3) Sections（问卷分段，可配 6～8 段） --------------------------------
CREATE TABLE IF NOT EXISTS questionnaire_sections (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  questionnaire_id uuid NOT NULL REFERENCES questionnaires(id) ON DELETE CASCADE,
  key             text NOT NULL,                -- 机器可读键，如 'personal_info' / 'health' ...
  name            text NOT NULL,                -- 展示名
  cn_name	  	text,
  order_index     int  NOT NULL,                -- 段的排列顺序（1..N）
  is_active       boolean NOT NULL DEFAULT true,
  created_at      timestamptz NOT NULL DEFAULT now(),
  updated_at      timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT uq_sections_order UNIQUE (questionnaire_id, order_index),
  CONSTRAINT uq_sections_key   UNIQUE (questionnaire_id, key),
  CONSTRAINT chk_sections_order CHECK (order_index >= 1)
);

CREATE TRIGGER trg_qsections_updated_at
BEFORE UPDATE ON questionnaire_sections
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE INDEX IF NOT EXISTS idx_qsections_qid ON questionnaire_sections(questionnaire_id);

-- 4) Questions（题目定义） ---------------------------------------------
CREATE TABLE IF NOT EXISTS questions (
  id               uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  questionnaire_id uuid NOT NULL REFERENCES questionnaires(id) ON DELETE CASCADE,
  section_id       uuid NOT NULL REFERENCES questionnaire_sections(id) ON DELETE CASCADE,
  order_index      int  NOT NULL,                       -- 题目在该 section 内的序号（1..50）
  prompt           text NOT NULL,                       -- 题目文案
  type             question_type_enum NOT NULL,         -- 题型
  is_required      boolean NOT NULL DEFAULT true,
  placeholder      text,                                -- 输入占位（可空）
  config           jsonb,                               -- 题目元数据：如 {min:18,max:60,step:1,unit:"岁",max_choices:3}
  is_active        boolean NOT NULL DEFAULT true,
  created_at       timestamptz NOT NULL DEFAULT now(),
  updated_at       timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT uq_question_order UNIQUE (section_id, order_index),
  CONSTRAINT chk_question_order CHECK (order_index BETWEEN 1 AND 50)
);

CREATE TRIGGER trg_questions_updated_at
BEFORE UPDATE ON questions
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE INDEX IF NOT EXISTS idx_questions_section ON questions(section_id, order_index);
CREATE INDEX IF NOT EXISTS idx_questions_qid ON questions(questionnaire_id);

-- 5) Question options（单/多选选项池） ---------------------------------
CREATE TABLE IF NOT EXISTS question_options (
  id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  question_id  uuid NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
  order_index  int  NOT NULL,               -- 选项展示顺序
  label        text NOT NULL,               -- 展示文本
  value        text,                        -- 选项值（可与 label 相同，或编码）
  is_active    boolean NOT NULL DEFAULT true,
  created_at   timestamptz NOT NULL DEFAULT now(),
  updated_at   timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT uq_qoptions_order UNIQUE (question_id, order_index)
);

CREATE TRIGGER trg_qoptions_updated_at
BEFORE UPDATE ON question_options
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE INDEX IF NOT EXISTS idx_qoptions_q ON question_options(question_id, order_index);

-- 6) 用户分段进度（记录每段完成/未完成与下一题序号） ---------------------
CREATE TABLE IF NOT EXISTS user_questionnaire_status (
  id               uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id          uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  questionnaire_id uuid NOT NULL REFERENCES questionnaires(id) ON DELETE CASCADE,
  section_id       uuid NOT NULL REFERENCES questionnaire_sections(id) ON DELETE CASCADE,
  status           section_status_enum NOT NULL DEFAULT 'not_started',  -- completed / incompleted / not_started
  next_unanswered_order int,                                           -- 未完成时提示下一道题的序号（1..50）
  progress_pct     numeric(5,2),                                       -- 可选：冗余字段，便于快速展示
  created_at       timestamptz NOT NULL DEFAULT now(),
  updated_at       timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT uq_user_section UNIQUE (user_id, questionnaire_id, section_id),
  CONSTRAINT chk_next_unanswered_order CHECK (next_unanswered_order IS NULL OR next_unanswered_order BETWEEN 1 AND 50)
);

CREATE TRIGGER trg_uqstatus_updated_at
BEFORE UPDATE ON user_questionnaire_status
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE INDEX IF NOT EXISTS idx_uqstatus_user ON user_questionnaire_status(user_id, questionnaire_id);

-- 7) 用户答案主表（保留历史，标记当前答案 is_current=true） --------------
CREATE TABLE IF NOT EXISTS user_answers (
  id               uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id          uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  questionnaire_id uuid NOT NULL REFERENCES questionnaires(id) ON DELETE CASCADE,
  section_id       uuid NOT NULL REFERENCES questionnaire_sections(id) ON DELETE CASCADE,
  question_id      uuid NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
  answer_type      question_type_enum NOT NULL,         -- 冗余，便于查询与校验
  -- 以下几个字段用于不同题型的答案载体（按需其一或多个）
  text_value       text,                                -- 简答题文本
  num_value        numeric(14,4),                       -- 数值题（如单值数字）
  range_min        numeric(14,4),                       -- 区间题下限（如期望年龄最小）
  range_max        numeric(14,4),                       -- 区间题上限（如期望年龄最大）
  json_value       jsonb,                               -- 复杂答案（备用）
  is_current       boolean NOT NULL DEFAULT true,       -- 当前是否为最新答案
  created_at       timestamptz NOT NULL DEFAULT now(),
  updated_at       timestamptz NOT NULL DEFAULT now(),
  -- 同一用户对同一题目最多只有一个 is_current = true
  CONSTRAINT uq_user_question_current UNIQUE (user_id, question_id, is_current)
    DEFERRABLE INITIALLY IMMEDIATE
);

CREATE TRIGGER trg_uanswers_updated_at
BEFORE UPDATE ON user_answers
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE INDEX IF NOT EXISTS idx_uanswers_latest
  ON user_answers(user_id, question_id) WHERE is_current = true;

CREATE INDEX IF NOT EXISTS idx_uanswers_question
  ON user_answers(question_id, created_at);

-- 7.1) 触发器：新插入当前答案时，自动把既有“当前答案”退役为 is_current=false
CREATE OR REPLACE FUNCTION retire_previous_current_answer()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF NEW.is_current THEN
    UPDATE user_answers
       SET is_current = false, updated_at = now()
     WHERE user_id = NEW.user_id
       AND question_id = NEW.question_id
       AND is_current = true;
  END IF;
  RETURN NEW;
END$$;

DROP TRIGGER IF EXISTS trg_uanswers_retire_prev ON user_answers;
CREATE TRIGGER trg_uanswers_retire_prev
BEFORE INSERT ON user_answers
FOR EACH ROW EXECUTE FUNCTION retire_previous_current_answer();

-- 8) 多/单选答案明细（选项勾选表；单选也记 1 条） ----------------------
CREATE TABLE IF NOT EXISTS user_answer_options (
  id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  answer_id  uuid NOT NULL REFERENCES user_answers(id) ON DELETE CASCADE,
  option_id  uuid NOT NULL REFERENCES question_options(id) ON DELETE CASCADE,
  created_at timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT uq_answer_option UNIQUE (answer_id, option_id)
);

CREATE INDEX IF NOT EXISTS idx_uanswer_options_answer ON user_answer_options(answer_id);
CREATE INDEX IF NOT EXISTS idx_uanswer_options_option ON user_answer_options(option_id);

-- 9) 便捷视图：用户“当前答案”（仅 is_current=true） ---------------------
CREATE OR REPLACE VIEW v_user_latest_answers AS
SELECT ua.*
FROM user_answers ua
WHERE ua.is_current = true;

-- ======================================================================
-- 问卷部分结束
-- ======================================================================

-- ======================================================================
--  Generic CMS Pages (employee edits, admin reviews & publishes)
--  Safe to run multiple times (IF NOT EXISTS / DO blocks)
--  Depends on: pgcrypto, set_updated_at(), employees 已存在
-- ======================================================================

-- 1) Enum for page status ------------------------------------------------
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'page_status_enum') THEN
    CREATE TYPE page_status_enum AS ENUM ('draft', 'pending_review', 'published', 'archived');
  END IF;
END$$;

-- 2) pages 主表（元信息 + 指向当前发布版本） --------------------------------
CREATE TABLE IF NOT EXISTS pages (
  id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  slug                text UNIQUE,                     -- 路由/SEO
  title               text NOT NULL,                   -- 页面标题
  summary             text,                            -- 摘要（列表卡片可用）
  status              page_status_enum NOT NULL DEFAULT 'draft',
  cover_image_url     text,
  seo_title           text,                            -- SEO 元信息（可选）
  seo_description     text,
  template_key        text,                            -- 可选：前端模板标识，如 'landing','legal'
  current_revision_id uuid,                            -- 生效的内容版本（发布时指向）
  created_by          uuid NOT NULL REFERENCES employees(id),
  reviewed_by         uuid REFERENCES employees(id),
  published_at        timestamptz,                     -- 发布时打点
  created_at          timestamptz NOT NULL DEFAULT now(),
  updated_at          timestamptz NOT NULL DEFAULT now(),
  -- 业务校验：published 必须指定版本与发布时间
  CONSTRAINT chk_page_published_requires_rev_time
    CHECK (NOT (status = 'published' AND (current_revision_id IS NULL OR published_at IS NULL)))
);

CREATE INDEX IF NOT EXISTS idx_pages_status ON pages(status);

-- 更新时间戳触发器
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM pg_trigger
    WHERE tgname='trg_pages_updated_at'
      AND tgrelid='pages'::regclass
  ) THEN
    CREATE TRIGGER trg_pages_updated_at
    BEFORE UPDATE ON pages
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();
  END IF;
END$$;

-- 3) page_revisions（页面版本/内容表） ----------------------------------------
CREATE TABLE IF NOT EXISTS page_revisions (
  id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  page_id      uuid NOT NULL REFERENCES pages(id) ON DELETE CASCADE,
  editor_id    uuid NOT NULL REFERENCES employees(id),
  message      text,               -- 本次修改说明
  content_json jsonb,              -- 推荐：模块化内容（主存储）
  html         text,               -- 可选：预渲染 HTML
  css          text,               -- 可选
  js           text,               -- 可选（注意 CSP / sanitize）
  created_at   timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_page_revisions_page_time
  ON page_revisions(page_id, created_at DESC);

-- 4) 为 pages.current_revision_id 添加外键（幂等） ------------------------------
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1
    FROM information_schema.table_constraints
    WHERE constraint_name = 'fk_pages_current_rev'
      AND table_name = 'pages'
  ) THEN
    ALTER TABLE pages
      ADD CONSTRAINT fk_pages_current_rev
      FOREIGN KEY (current_revision_id)
      REFERENCES page_revisions(id)
      DEFERRABLE INITIALLY DEFERRED;
  END IF;
END$$;

-- 5) 便捷视图：对外只读“已发布页面 + 当前版本内容” ------------------------------
CREATE OR REPLACE VIEW v_published_pages AS
SELECT
  p.id,
  p.slug,
  p.title,
  p.summary,
  p.cover_image_url,
  p.seo_title,
  p.seo_description,
  p.template_key,
  p.published_at,
  r.id              AS revision_id,
  r.content_json,
  r.html,
  r.css,
  r.js
FROM pages p
JOIN page_revisions r ON r.id = p.current_revision_id
WHERE p.status = 'published';

-- ======================================================================
-- 使用说明（简要）
-- 1) 员工创建草稿：
--    INSERT INTO pages (slug, title, status, created_by) VALUES ('about', 'About Us', 'draft', '<employee_uuid>') RETURNING id;
-- 2) 员工保存版本：
--    INSERT INTO page_revisions (page_id, editor_id, message, content_json) VALUES ('<page_uuid>', '<employee_uuid>', '初稿', '{"blocks":[...]}');
-- 3) 管理员审核发布（绑定要展示的 revision）：
--    UPDATE pages
--       SET status='published',
--           current_revision_id='<revision_uuid>',
--           reviewed_by='<admin_uuid>',
--           published_at=now()
--     WHERE id='<page_uuid>';
-- 4) 前端只读：
--    SELECT * FROM v_published_pages WHERE slug = 'about';
-- ======================================================================


