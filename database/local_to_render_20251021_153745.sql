--
-- PostgreSQL database dump
--

\restrict IEe7OHqvTOPveOhxMQum1OtsgInIV9pwEsNGDizVhBhlFtZCmNKcEG67tYZ5nIF

-- Dumped from database version 17.6 (Debian 17.6-2.pgdg13+1)
-- Dumped by pg_dump version 17.6 (Debian 17.6-2.pgdg13+1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: pgcrypto; Type: EXTENSION; Schema: -; Owner: -
--

CREATE EXTENSION IF NOT EXISTS pgcrypto WITH SCHEMA public;


--
-- Name: EXTENSION pgcrypto; Type: COMMENT; Schema: -; Owner: 
--

COMMENT ON EXTENSION pgcrypto IS 'cryptographic functions';


--
-- Name: activity_status_enum; Type: TYPE; Schema: public; Owner: root
--

CREATE TYPE public.activity_status_enum AS ENUM (
    'draft',
    'pending_review',
    'published',
    'archived'
);


ALTER TYPE public.activity_status_enum OWNER TO root;

--
-- Name: activity_type_enum; Type: TYPE; Schema: public; Owner: root
--

CREATE TYPE public.activity_type_enum AS ENUM (
    'past',
    'future'
);


ALTER TYPE public.activity_type_enum OWNER TO root;

--
-- Name: employee_role_enum; Type: TYPE; Schema: public; Owner: root
--

CREATE TYPE public.employee_role_enum AS ENUM (
    'admin',
    'staff'
);


ALTER TYPE public.employee_role_enum OWNER TO root;

--
-- Name: membership_level_enum; Type: TYPE; Schema: public; Owner: root
--

CREATE TYPE public.membership_level_enum AS ENUM (
    'basic',
    'premium'
);


ALTER TYPE public.membership_level_enum OWNER TO root;

--
-- Name: page_status_enum; Type: TYPE; Schema: public; Owner: root
--

CREATE TYPE public.page_status_enum AS ENUM (
    'draft',
    'pending_review',
    'published',
    'archived'
);


ALTER TYPE public.page_status_enum OWNER TO root;

--
-- Name: participation_status_enum; Type: TYPE; Schema: public; Owner: root
--

CREATE TYPE public.participation_status_enum AS ENUM (
    'registered',
    'paid',
    'cancelled',
    'attended',
    'refunded'
);


ALTER TYPE public.participation_status_enum OWNER TO root;

--
-- Name: payment_method_enum; Type: TYPE; Schema: public; Owner: root
--

CREATE TYPE public.payment_method_enum AS ENUM (
    'card',
    'wechat',
    'alipay',
    'paypal',
    'other'
);


ALTER TYPE public.payment_method_enum OWNER TO root;

--
-- Name: payment_status_enum; Type: TYPE; Schema: public; Owner: root
--

CREATE TYPE public.payment_status_enum AS ENUM (
    'pending',
    'succeeded',
    'failed',
    'refunded'
);


ALTER TYPE public.payment_status_enum OWNER TO root;

--
-- Name: question_type_enum; Type: TYPE; Schema: public; Owner: root
--

CREATE TYPE public.question_type_enum AS ENUM (
    'short_text',
    'single_choice',
    'multi_choice',
    'range'
);


ALTER TYPE public.question_type_enum OWNER TO root;

--
-- Name: section_status_enum; Type: TYPE; Schema: public; Owner: root
--

CREATE TYPE public.section_status_enum AS ENUM (
    'not_started',
    'incompleted',
    'completed'
);


ALTER TYPE public.section_status_enum OWNER TO root;

--
-- Name: user_role_enum; Type: TYPE; Schema: public; Owner: root
--

CREATE TYPE public.user_role_enum AS ENUM (
    'admin',
    'staff'
);


ALTER TYPE public.user_role_enum OWNER TO root;

--
-- Name: app_current_employee_id(); Type: FUNCTION; Schema: public; Owner: root
--

CREATE FUNCTION public.app_current_employee_id() RETURNS uuid
    LANGUAGE sql STABLE
    AS $$
  SELECT NULLIF(current_setting('app.employee_id', true), '')::uuid
$$;


ALTER FUNCTION public.app_current_employee_id() OWNER TO root;

--
-- Name: app_current_employee_role(); Type: FUNCTION; Schema: public; Owner: root
--

CREATE FUNCTION public.app_current_employee_role() RETURNS text
    LANGUAGE sql STABLE
    AS $$
  SELECT NULLIF(current_setting('app.employee_role', true), '')
$$;


ALTER FUNCTION public.app_current_employee_role() OWNER TO root;

--
-- Name: app_current_user_id(); Type: FUNCTION; Schema: public; Owner: root
--

CREATE FUNCTION public.app_current_user_id() RETURNS uuid
    LANGUAGE sql STABLE
    AS $$
  SELECT NULLIF(current_setting('app.user_id', true), '')::uuid
$$;


ALTER FUNCTION public.app_current_user_id() OWNER TO root;

--
-- Name: app_current_user_role(); Type: FUNCTION; Schema: public; Owner: root
--

CREATE FUNCTION public.app_current_user_role() RETURNS text
    LANGUAGE sql STABLE
    AS $$
  SELECT NULLIF(current_setting('app.user_role', true), '')
$$;


ALTER FUNCTION public.app_current_user_role() OWNER TO root;

--
-- Name: forbid_change_notes_owner(); Type: FUNCTION; Schema: public; Owner: root
--

CREATE FUNCTION public.forbid_change_notes_owner() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
BEGIN
  IF NEW.user_id IS DISTINCT FROM OLD.user_id THEN
    RAISE EXCEPTION 'user_id is immutable';
  END IF;
  RETURN NEW;
END$$;


ALTER FUNCTION public.forbid_change_notes_owner() OWNER TO root;

--
-- Name: retire_previous_current_answer(); Type: FUNCTION; Schema: public; Owner: root
--

CREATE FUNCTION public.retire_previous_current_answer() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
BEGIN
  IF NEW.is_current THEN
    UPDATE client_answers
       SET is_current = false, updated_at = now()
     WHERE client_id = NEW.client_id
       AND question_id = NEW.question_id
       AND is_current = true;
  END IF;
  RETURN NEW;
END$$;


ALTER FUNCTION public.retire_previous_current_answer() OWNER TO root;

--
-- Name: set_updated_at(); Type: FUNCTION; Schema: public; Owner: root
--

CREATE FUNCTION public.set_updated_at() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
BEGIN
  NEW.updated_at := NOW();
  RETURN NEW;
END$$;


ALTER FUNCTION public.set_updated_at() OWNER TO root;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: account_emailaddress; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.account_emailaddress (
    id integer NOT NULL,
    email character varying(254) NOT NULL,
    verified boolean NOT NULL,
    "primary" boolean NOT NULL,
    user_id bigint NOT NULL
);


ALTER TABLE public.account_emailaddress OWNER TO root;

--
-- Name: account_emailaddress_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.account_emailaddress ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.account_emailaddress_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: account_emailconfirmation; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.account_emailconfirmation (
    id integer NOT NULL,
    created timestamp with time zone NOT NULL,
    sent timestamp with time zone,
    key character varying(64) NOT NULL,
    email_address_id integer NOT NULL
);


ALTER TABLE public.account_emailconfirmation OWNER TO root;

--
-- Name: account_emailconfirmation_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.account_emailconfirmation ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.account_emailconfirmation_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: activities; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.activities (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    slug text,
    title text NOT NULL,
    summary text,
    type public.activity_type_enum NOT NULL,
    status public.activity_status_enum DEFAULT 'draft'::public.activity_status_enum NOT NULL,
    start_time timestamp with time zone,
    end_time timestamp with time zone,
    location text,
    cost numeric(12,2),
    cover_image_url text,
    current_revision_id uuid,
    created_by bigint NOT NULL,
    reviewed_by bigint,
    published_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT chk_future_requires_start_time CHECK ((NOT ((type = 'future'::public.activity_type_enum) AND (status = ANY (ARRAY['pending_review'::public.activity_status_enum, 'published'::public.activity_status_enum])) AND (start_time IS NULL)))),
    CONSTRAINT chk_past_no_cost CHECK ((NOT ((type = 'past'::public.activity_type_enum) AND (cost IS NOT NULL) AND (cost <> (0)::numeric))))
);


ALTER TABLE public.activities OWNER TO root;

--
-- Name: activity_revisions; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.activity_revisions (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    activity_id uuid NOT NULL,
    editor_id bigint NOT NULL,
    message text,
    content_json jsonb,
    html text,
    css text,
    js text,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.activity_revisions OWNER TO root;

--
-- Name: auth_group; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.auth_group (
    id integer NOT NULL,
    name character varying(150) NOT NULL
);


ALTER TABLE public.auth_group OWNER TO root;

--
-- Name: auth_group_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.auth_group ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.auth_group_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: auth_group_permissions; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.auth_group_permissions (
    id bigint NOT NULL,
    group_id integer NOT NULL,
    permission_id integer NOT NULL
);


ALTER TABLE public.auth_group_permissions OWNER TO root;

--
-- Name: auth_group_permissions_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.auth_group_permissions ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.auth_group_permissions_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: auth_permission; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.auth_permission (
    id integer NOT NULL,
    name character varying(255) NOT NULL,
    content_type_id integer NOT NULL,
    codename character varying(100) NOT NULL
);


ALTER TABLE public.auth_permission OWNER TO root;

--
-- Name: auth_permission_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.auth_permission ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.auth_permission_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: authtoken_token; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.authtoken_token (
    key character varying(40) NOT NULL,
    created timestamp with time zone NOT NULL,
    user_id bigint NOT NULL
);


ALTER TABLE public.authtoken_token OWNER TO root;

--
-- Name: client_activity_participations; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.client_activity_participations (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    client_id uuid NOT NULL,
    activity_id uuid NOT NULL,
    status public.participation_status_enum DEFAULT 'registered'::public.participation_status_enum NOT NULL,
    payment_id uuid,
    extra_form jsonb,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.client_activity_participations OWNER TO root;

--
-- Name: client_answer_options; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.client_answer_options (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    answer_id uuid NOT NULL,
    option_id uuid NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.client_answer_options OWNER TO root;

--
-- Name: client_answers; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.client_answers (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    client_id uuid NOT NULL,
    questionnaire_id uuid NOT NULL,
    section_id uuid NOT NULL,
    question_id uuid NOT NULL,
    answer_type public.question_type_enum NOT NULL,
    text_value text,
    num_value numeric(14,4),
    range_min numeric(14,4),
    range_max numeric(14,4),
    "json_value" jsonb,
    is_current boolean DEFAULT true NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.client_answers OWNER TO root;

--
-- Name: client_profiles; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.client_profiles (
    client_id uuid NOT NULL,
    gender text,
    age integer,
    country text,
    postal_code text,
    income numeric(12,2),
    other_info jsonb,
    avatar_url text,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.client_profiles OWNER TO root;

--
-- Name: clients; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.clients (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    username text,
    password_hash text NOT NULL,
    phone text,
    email text,
    is_verified boolean DEFAULT false NOT NULL,
    avatar_url text,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.clients OWNER TO root;

--
-- Name: debug_toolbar_historyentry; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.debug_toolbar_historyentry (
    request_id uuid NOT NULL,
    data jsonb NOT NULL,
    created_at timestamp with time zone NOT NULL
);


ALTER TABLE public.debug_toolbar_historyentry OWNER TO root;

--
-- Name: django_admin_log; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.django_admin_log (
    id integer NOT NULL,
    action_time timestamp with time zone NOT NULL,
    object_id text,
    object_repr character varying(200) NOT NULL,
    action_flag smallint NOT NULL,
    change_message text NOT NULL,
    content_type_id integer,
    user_id bigint NOT NULL,
    CONSTRAINT django_admin_log_action_flag_check CHECK ((action_flag >= 0))
);


ALTER TABLE public.django_admin_log OWNER TO root;

--
-- Name: django_admin_log_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.django_admin_log ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_admin_log_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_celery_beat_clockedschedule; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.django_celery_beat_clockedschedule (
    id integer NOT NULL,
    clocked_time timestamp with time zone NOT NULL
);


ALTER TABLE public.django_celery_beat_clockedschedule OWNER TO root;

--
-- Name: django_celery_beat_clockedschedule_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.django_celery_beat_clockedschedule ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_celery_beat_clockedschedule_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_celery_beat_crontabschedule; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.django_celery_beat_crontabschedule (
    id integer NOT NULL,
    minute character varying(240) NOT NULL,
    hour character varying(96) NOT NULL,
    day_of_week character varying(64) NOT NULL,
    day_of_month character varying(124) NOT NULL,
    month_of_year character varying(64) NOT NULL,
    timezone character varying(63) NOT NULL
);


ALTER TABLE public.django_celery_beat_crontabschedule OWNER TO root;

--
-- Name: django_celery_beat_crontabschedule_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.django_celery_beat_crontabschedule ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_celery_beat_crontabschedule_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_celery_beat_intervalschedule; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.django_celery_beat_intervalschedule (
    id integer NOT NULL,
    every integer NOT NULL,
    period character varying(24) NOT NULL
);


ALTER TABLE public.django_celery_beat_intervalschedule OWNER TO root;

--
-- Name: django_celery_beat_intervalschedule_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.django_celery_beat_intervalschedule ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_celery_beat_intervalschedule_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_celery_beat_periodictask; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.django_celery_beat_periodictask (
    id integer NOT NULL,
    name character varying(200) NOT NULL,
    task character varying(200) NOT NULL,
    args text NOT NULL,
    kwargs text NOT NULL,
    queue character varying(200),
    exchange character varying(200),
    routing_key character varying(200),
    expires timestamp with time zone,
    enabled boolean NOT NULL,
    last_run_at timestamp with time zone,
    total_run_count integer NOT NULL,
    date_changed timestamp with time zone NOT NULL,
    description text NOT NULL,
    crontab_id integer,
    interval_id integer,
    solar_id integer,
    one_off boolean NOT NULL,
    start_time timestamp with time zone,
    priority integer,
    headers text NOT NULL,
    clocked_id integer,
    expire_seconds integer,
    CONSTRAINT django_celery_beat_periodictask_expire_seconds_check CHECK ((expire_seconds >= 0)),
    CONSTRAINT django_celery_beat_periodictask_priority_check CHECK ((priority >= 0)),
    CONSTRAINT django_celery_beat_periodictask_total_run_count_check CHECK ((total_run_count >= 0))
);


ALTER TABLE public.django_celery_beat_periodictask OWNER TO root;

--
-- Name: django_celery_beat_periodictask_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.django_celery_beat_periodictask ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_celery_beat_periodictask_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_celery_beat_periodictasks; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.django_celery_beat_periodictasks (
    ident smallint NOT NULL,
    last_update timestamp with time zone NOT NULL
);


ALTER TABLE public.django_celery_beat_periodictasks OWNER TO root;

--
-- Name: django_celery_beat_solarschedule; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.django_celery_beat_solarschedule (
    id integer NOT NULL,
    event character varying(24) NOT NULL,
    latitude numeric(9,6) NOT NULL,
    longitude numeric(9,6) NOT NULL
);


ALTER TABLE public.django_celery_beat_solarschedule OWNER TO root;

--
-- Name: django_celery_beat_solarschedule_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.django_celery_beat_solarschedule ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_celery_beat_solarschedule_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_content_type; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.django_content_type (
    id integer NOT NULL,
    app_label character varying(100) NOT NULL,
    model character varying(100) NOT NULL
);


ALTER TABLE public.django_content_type OWNER TO root;

--
-- Name: django_content_type_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.django_content_type ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_content_type_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_migrations; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.django_migrations (
    id bigint NOT NULL,
    app character varying(255) NOT NULL,
    name character varying(255) NOT NULL,
    applied timestamp with time zone NOT NULL
);


ALTER TABLE public.django_migrations OWNER TO root;

--
-- Name: django_migrations_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.django_migrations ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_migrations_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_session; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.django_session (
    session_key character varying(40) NOT NULL,
    session_data text NOT NULL,
    expire_date timestamp with time zone NOT NULL
);


ALTER TABLE public.django_session OWNER TO root;

--
-- Name: django_site; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.django_site (
    id integer NOT NULL,
    domain character varying(100) NOT NULL,
    name character varying(50) NOT NULL
);


ALTER TABLE public.django_site OWNER TO root;

--
-- Name: django_site_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.django_site ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_site_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: employees; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.employees (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    email text NOT NULL,
    password_hash text NOT NULL,
    name text,
    role public.employee_role_enum DEFAULT 'staff'::public.employee_role_enum NOT NULL,
    is_active boolean DEFAULT true NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.employees OWNER TO root;

--
-- Name: manual_actions; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.manual_actions (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    admin_id bigint NOT NULL,
    target_client_id uuid,
    action_type text NOT NULL,
    details jsonb,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.manual_actions OWNER TO root;

--
-- Name: membership; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.membership (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    client_id uuid NOT NULL,
    level public.membership_level_enum NOT NULL,
    start_date date,
    end_date date,
    is_active boolean DEFAULT true NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.membership OWNER TO root;

--
-- Name: mfa_authenticator; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.mfa_authenticator (
    id bigint NOT NULL,
    type character varying(20) NOT NULL,
    data jsonb NOT NULL,
    user_id bigint NOT NULL,
    created_at timestamp with time zone NOT NULL,
    last_used_at timestamp with time zone
);


ALTER TABLE public.mfa_authenticator OWNER TO root;

--
-- Name: mfa_authenticator_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.mfa_authenticator ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.mfa_authenticator_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: notes; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.notes (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    user_id bigint NOT NULL,
    client_id uuid NOT NULL,
    title text,
    content text,
    tags text[],
    is_deleted boolean DEFAULT false NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.notes OWNER TO root;

--
-- Name: page_revisions; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.page_revisions (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    page_id uuid NOT NULL,
    editor_id bigint NOT NULL,
    message text,
    content_json jsonb,
    html text,
    css text,
    js text,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.page_revisions OWNER TO root;

--
-- Name: pages; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.pages (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    slug text,
    title text NOT NULL,
    summary text,
    status public.page_status_enum DEFAULT 'draft'::public.page_status_enum NOT NULL,
    cover_image_url text,
    seo_title text,
    seo_description text,
    template_key text,
    current_revision_id uuid,
    created_by bigint NOT NULL,
    reviewed_by bigint,
    published_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT chk_page_published_requires_rev_time CHECK ((NOT ((status = 'published'::public.page_status_enum) AND ((current_revision_id IS NULL) OR (published_at IS NULL)))))
);


ALTER TABLE public.pages OWNER TO root;

--
-- Name: pages_activitypage; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.pages_activitypage (
    page_ptr_id integer NOT NULL,
    location character varying(255) NOT NULL,
    activity_type character varying(50) NOT NULL,
    content jsonb NOT NULL,
    cost numeric(10,2),
    cover_image_id integer,
    end_date timestamp with time zone,
    start_date timestamp with time zone,
    summary text NOT NULL,
    activity_id character varying(100) NOT NULL,
    content_en jsonb NOT NULL,
    summary_en text NOT NULL
);


ALTER TABLE public.pages_activitypage OWNER TO root;

--
-- Name: pages_contentmodule; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.pages_contentmodule (
    id bigint NOT NULL,
    title character varying(255) NOT NULL,
    content text NOT NULL,
    is_active boolean NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL
);


ALTER TABLE public.pages_contentmodule OWNER TO root;

--
-- Name: pages_contentmodule_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.pages_contentmodule ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.pages_contentmodule_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: pages_homepage; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.pages_homepage (
    page_ptr_id integer NOT NULL,
    body text NOT NULL,
    hero_title character varying(255) NOT NULL,
    hero_subtitle text NOT NULL,
    hero_image_id integer
);


ALTER TABLE public.pages_homepage OWNER TO root;

--
-- Name: pages_staticpage; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.pages_staticpage (
    page_ptr_id integer NOT NULL,
    content jsonb NOT NULL,
    cover_image_id integer,
    summary text NOT NULL,
    content_en jsonb NOT NULL,
    summary_en text NOT NULL
);


ALTER TABLE public.pages_staticpage OWNER TO root;

--
-- Name: payments; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.payments (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    client_id uuid NOT NULL,
    activity_id uuid,
    amount numeric(12,2) NOT NULL,
    payment_method public.payment_method_enum DEFAULT 'card'::public.payment_method_enum NOT NULL,
    status public.payment_status_enum DEFAULT 'pending'::public.payment_status_enum NOT NULL,
    provider_txn_id text,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.payments OWNER TO root;

--
-- Name: question_options; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.question_options (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    question_id uuid NOT NULL,
    order_index integer NOT NULL,
    label text NOT NULL,
    value text,
    is_active boolean DEFAULT true NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.question_options OWNER TO root;

--
-- Name: questionnaire_sections; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.questionnaire_sections (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    questionnaire_id uuid NOT NULL,
    key text NOT NULL,
    name text NOT NULL,
    cn_name text,
    order_index integer NOT NULL,
    is_active boolean DEFAULT true NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT chk_sections_order CHECK ((order_index >= 1))
);


ALTER TABLE public.questionnaire_sections OWNER TO root;

--
-- Name: questionnaires; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.questionnaires (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    name text NOT NULL,
    cn_name text,
    description text,
    is_active boolean DEFAULT true NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.questionnaires OWNER TO root;

--
-- Name: questions; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.questions (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    questionnaire_id uuid NOT NULL,
    section_id uuid NOT NULL,
    order_index integer NOT NULL,
    prompt text NOT NULL,
    type public.question_type_enum NOT NULL,
    is_required boolean DEFAULT true NOT NULL,
    placeholder text,
    config jsonb,
    is_active boolean DEFAULT true NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT chk_question_order CHECK (((order_index >= 1) AND (order_index <= 50)))
);


ALTER TABLE public.questions OWNER TO root;

--
-- Name: socialaccount_socialaccount; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.socialaccount_socialaccount (
    id integer NOT NULL,
    provider character varying(200) NOT NULL,
    uid character varying(191) NOT NULL,
    last_login timestamp with time zone NOT NULL,
    date_joined timestamp with time zone NOT NULL,
    extra_data jsonb NOT NULL,
    user_id bigint NOT NULL
);


ALTER TABLE public.socialaccount_socialaccount OWNER TO root;

--
-- Name: socialaccount_socialaccount_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.socialaccount_socialaccount ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.socialaccount_socialaccount_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: socialaccount_socialapp; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.socialaccount_socialapp (
    id integer NOT NULL,
    provider character varying(30) NOT NULL,
    name character varying(40) NOT NULL,
    client_id character varying(191) NOT NULL,
    secret character varying(191) NOT NULL,
    key character varying(191) NOT NULL,
    provider_id character varying(200) NOT NULL,
    settings jsonb NOT NULL
);


ALTER TABLE public.socialaccount_socialapp OWNER TO root;

--
-- Name: socialaccount_socialapp_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.socialaccount_socialapp ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.socialaccount_socialapp_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: socialaccount_socialapp_sites; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.socialaccount_socialapp_sites (
    id bigint NOT NULL,
    socialapp_id integer NOT NULL,
    site_id integer NOT NULL
);


ALTER TABLE public.socialaccount_socialapp_sites OWNER TO root;

--
-- Name: socialaccount_socialapp_sites_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.socialaccount_socialapp_sites ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.socialaccount_socialapp_sites_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: socialaccount_socialtoken; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.socialaccount_socialtoken (
    id integer NOT NULL,
    token text NOT NULL,
    token_secret text NOT NULL,
    expires_at timestamp with time zone,
    account_id integer NOT NULL,
    app_id integer
);


ALTER TABLE public.socialaccount_socialtoken OWNER TO root;

--
-- Name: socialaccount_socialtoken_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.socialaccount_socialtoken ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.socialaccount_socialtoken_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: taggit_tag; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.taggit_tag (
    id integer NOT NULL,
    name character varying(100) NOT NULL,
    slug character varying(100) NOT NULL
);


ALTER TABLE public.taggit_tag OWNER TO root;

--
-- Name: taggit_tag_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.taggit_tag ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.taggit_tag_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: taggit_taggeditem; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.taggit_taggeditem (
    id integer NOT NULL,
    object_id integer NOT NULL,
    content_type_id integer NOT NULL,
    tag_id integer NOT NULL
);


ALTER TABLE public.taggit_taggeditem OWNER TO root;

--
-- Name: taggit_taggeditem_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.taggit_taggeditem ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.taggit_taggeditem_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: user_questionnaire_status; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.user_questionnaire_status (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    client_id uuid NOT NULL,
    questionnaire_id uuid NOT NULL,
    section_id uuid NOT NULL,
    status public.section_status_enum DEFAULT 'not_started'::public.section_status_enum NOT NULL,
    next_unanswered_order integer,
    progress_pct numeric(5,2),
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT chk_next_unanswered_order CHECK (((next_unanswered_order IS NULL) OR ((next_unanswered_order >= 1) AND (next_unanswered_order <= 50))))
);


ALTER TABLE public.user_questionnaire_status OWNER TO root;

--
-- Name: users; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.users (
    id bigint NOT NULL,
    password character varying(128) NOT NULL,
    last_login timestamp with time zone,
    is_superuser boolean DEFAULT false NOT NULL,
    email character varying(254) NOT NULL,
    is_active boolean DEFAULT true NOT NULL,
    date_joined timestamp with time zone DEFAULT now() NOT NULL,
    name character varying(255) DEFAULT ''::character varying NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    is_staff boolean DEFAULT false NOT NULL,
    is_admin_approved boolean NOT NULL
);


ALTER TABLE public.users OWNER TO root;

--
-- Name: users_groups; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.users_groups (
    id bigint NOT NULL,
    user_id bigint NOT NULL,
    group_id integer NOT NULL
);


ALTER TABLE public.users_groups OWNER TO root;

--
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.users ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.users_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: users_permissions; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.users_permissions (
    id bigint NOT NULL,
    user_id bigint NOT NULL,
    permission_id integer NOT NULL
);


ALTER TABLE public.users_permissions OWNER TO root;

--
-- Name: users_user_groups_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.users_groups ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.users_user_groups_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: users_user_permissions_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.users_permissions ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.users_user_permissions_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: v_published_pages; Type: VIEW; Schema: public; Owner: root
--

CREATE VIEW public.v_published_pages AS
 SELECT p.id,
    p.slug,
    p.title,
    p.summary,
    p.cover_image_url,
    p.seo_title,
    p.seo_description,
    p.template_key,
    p.published_at,
    r.id AS revision_id,
    r.content_json,
    r.html,
    r.css,
    r.js
   FROM (public.pages p
     JOIN public.page_revisions r ON ((r.id = p.current_revision_id)))
  WHERE (p.status = 'published'::public.page_status_enum);


ALTER VIEW public.v_published_pages OWNER TO root;

--
-- Name: v_user_latest_answers; Type: VIEW; Schema: public; Owner: root
--

CREATE VIEW public.v_user_latest_answers AS
 SELECT id,
    client_id,
    questionnaire_id,
    section_id,
    question_id,
    answer_type,
    text_value,
    num_value,
    range_min,
    range_max,
    "json_value",
    is_current,
    created_at,
    updated_at
   FROM public.client_answers ua
  WHERE (is_current = true);


ALTER VIEW public.v_user_latest_answers OWNER TO root;

--
-- Name: wagtailadmin_admin; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailadmin_admin (
    id integer NOT NULL
);


ALTER TABLE public.wagtailadmin_admin OWNER TO root;

--
-- Name: wagtailadmin_admin_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailadmin_admin ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailadmin_admin_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailadmin_editingsession; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailadmin_editingsession (
    id integer NOT NULL,
    object_id character varying(255) NOT NULL,
    last_seen_at timestamp with time zone NOT NULL,
    content_type_id integer NOT NULL,
    user_id bigint NOT NULL,
    is_editing boolean NOT NULL
);


ALTER TABLE public.wagtailadmin_editingsession OWNER TO root;

--
-- Name: wagtailadmin_editingsession_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailadmin_editingsession ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailadmin_editingsession_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_collection; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_collection (
    id integer NOT NULL,
    path character varying(255) NOT NULL COLLATE pg_catalog."C",
    depth integer NOT NULL,
    numchild integer NOT NULL,
    name character varying(255) NOT NULL,
    CONSTRAINT wagtailcore_collection_depth_check CHECK ((depth >= 0)),
    CONSTRAINT wagtailcore_collection_numchild_check CHECK ((numchild >= 0))
);


ALTER TABLE public.wagtailcore_collection OWNER TO root;

--
-- Name: wagtailcore_collection_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_collection ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_collection_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_collectionviewrestriction; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_collectionviewrestriction (
    id integer NOT NULL,
    restriction_type character varying(20) NOT NULL,
    password character varying(255) NOT NULL,
    collection_id integer NOT NULL
);


ALTER TABLE public.wagtailcore_collectionviewrestriction OWNER TO root;

--
-- Name: wagtailcore_collectionviewrestriction_groups; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_collectionviewrestriction_groups (
    id bigint NOT NULL,
    collectionviewrestriction_id integer NOT NULL,
    group_id integer NOT NULL
);


ALTER TABLE public.wagtailcore_collectionviewrestriction_groups OWNER TO root;

--
-- Name: wagtailcore_collectionviewrestriction_groups_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_collectionviewrestriction_groups ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_collectionviewrestriction_groups_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_collectionviewrestriction_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_collectionviewrestriction ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_collectionviewrestriction_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_comment; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_comment (
    id integer NOT NULL,
    text text NOT NULL,
    contentpath text NOT NULL,
    "position" text NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    resolved_at timestamp with time zone,
    page_id integer NOT NULL,
    resolved_by_id bigint,
    revision_created_id integer,
    user_id bigint NOT NULL
);


ALTER TABLE public.wagtailcore_comment OWNER TO root;

--
-- Name: wagtailcore_comment_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_comment ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_comment_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_commentreply; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_commentreply (
    id integer NOT NULL,
    text text NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    comment_id integer NOT NULL,
    user_id bigint NOT NULL
);


ALTER TABLE public.wagtailcore_commentreply OWNER TO root;

--
-- Name: wagtailcore_commentreply_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_commentreply ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_commentreply_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_groupapprovaltask; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_groupapprovaltask (
    task_ptr_id integer NOT NULL
);


ALTER TABLE public.wagtailcore_groupapprovaltask OWNER TO root;

--
-- Name: wagtailcore_groupapprovaltask_groups; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_groupapprovaltask_groups (
    id bigint NOT NULL,
    groupapprovaltask_id integer NOT NULL,
    group_id integer NOT NULL
);


ALTER TABLE public.wagtailcore_groupapprovaltask_groups OWNER TO root;

--
-- Name: wagtailcore_groupapprovaltask_groups_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_groupapprovaltask_groups ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_groupapprovaltask_groups_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_groupcollectionpermission; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_groupcollectionpermission (
    id integer NOT NULL,
    collection_id integer NOT NULL,
    group_id integer NOT NULL,
    permission_id integer NOT NULL
);


ALTER TABLE public.wagtailcore_groupcollectionpermission OWNER TO root;

--
-- Name: wagtailcore_groupcollectionpermission_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_groupcollectionpermission ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_groupcollectionpermission_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_grouppagepermission; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_grouppagepermission (
    id integer NOT NULL,
    group_id integer NOT NULL,
    page_id integer NOT NULL,
    permission_id integer NOT NULL
);


ALTER TABLE public.wagtailcore_grouppagepermission OWNER TO root;

--
-- Name: wagtailcore_grouppagepermission_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_grouppagepermission ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_grouppagepermission_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_groupsitepermission; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_groupsitepermission (
    id integer NOT NULL,
    group_id integer NOT NULL,
    permission_id integer NOT NULL,
    site_id integer NOT NULL
);


ALTER TABLE public.wagtailcore_groupsitepermission OWNER TO root;

--
-- Name: wagtailcore_groupsitepermission_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_groupsitepermission ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_groupsitepermission_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_locale; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_locale (
    id integer NOT NULL,
    language_code character varying(100) NOT NULL
);


ALTER TABLE public.wagtailcore_locale OWNER TO root;

--
-- Name: wagtailcore_locale_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_locale ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_locale_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_modellogentry; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_modellogentry (
    id integer NOT NULL,
    label text NOT NULL,
    action character varying(255) NOT NULL,
    data jsonb NOT NULL,
    "timestamp" timestamp with time zone NOT NULL,
    content_changed boolean NOT NULL,
    deleted boolean NOT NULL,
    object_id character varying(255) NOT NULL,
    content_type_id integer,
    user_id bigint,
    uuid uuid,
    revision_id integer
);


ALTER TABLE public.wagtailcore_modellogentry OWNER TO root;

--
-- Name: wagtailcore_modellogentry_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_modellogentry ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_modellogentry_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_page; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_page (
    id integer NOT NULL,
    path character varying(255) NOT NULL COLLATE pg_catalog."C",
    depth integer NOT NULL,
    numchild integer NOT NULL,
    title character varying(255) NOT NULL,
    slug character varying(255) NOT NULL,
    live boolean NOT NULL,
    has_unpublished_changes boolean NOT NULL,
    url_path text NOT NULL,
    seo_title character varying(255) NOT NULL,
    show_in_menus boolean NOT NULL,
    search_description text NOT NULL,
    go_live_at timestamp with time zone,
    expire_at timestamp with time zone,
    expired boolean NOT NULL,
    content_type_id integer NOT NULL,
    owner_id bigint,
    locked boolean NOT NULL,
    latest_revision_created_at timestamp with time zone,
    first_published_at timestamp with time zone,
    live_revision_id integer,
    last_published_at timestamp with time zone,
    draft_title character varying(255) NOT NULL,
    locked_at timestamp with time zone,
    locked_by_id bigint,
    translation_key uuid NOT NULL,
    locale_id integer NOT NULL,
    alias_of_id integer,
    latest_revision_id integer,
    CONSTRAINT wagtailcore_page_depth_check CHECK ((depth >= 0)),
    CONSTRAINT wagtailcore_page_numchild_check CHECK ((numchild >= 0))
);


ALTER TABLE public.wagtailcore_page OWNER TO root;

--
-- Name: wagtailcore_page_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_page ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_page_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_pagelogentry; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_pagelogentry (
    id integer NOT NULL,
    label text NOT NULL,
    action character varying(255) NOT NULL,
    data jsonb NOT NULL,
    "timestamp" timestamp with time zone NOT NULL,
    content_changed boolean NOT NULL,
    deleted boolean NOT NULL,
    content_type_id integer,
    page_id integer NOT NULL,
    revision_id integer,
    user_id bigint,
    uuid uuid
);


ALTER TABLE public.wagtailcore_pagelogentry OWNER TO root;

--
-- Name: wagtailcore_pagelogentry_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_pagelogentry ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_pagelogentry_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_revision; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_revision (
    id integer NOT NULL,
    created_at timestamp with time zone NOT NULL,
    content jsonb NOT NULL,
    approved_go_live_at timestamp with time zone,
    object_id character varying(255) NOT NULL,
    user_id bigint,
    content_type_id integer NOT NULL,
    base_content_type_id integer NOT NULL,
    object_str text NOT NULL
);


ALTER TABLE public.wagtailcore_revision OWNER TO root;

--
-- Name: wagtailcore_pagerevision_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_revision ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_pagerevision_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_pagesubscription; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_pagesubscription (
    id integer NOT NULL,
    comment_notifications boolean NOT NULL,
    page_id integer NOT NULL,
    user_id bigint NOT NULL
);


ALTER TABLE public.wagtailcore_pagesubscription OWNER TO root;

--
-- Name: wagtailcore_pagesubscription_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_pagesubscription ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_pagesubscription_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_pageviewrestriction; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_pageviewrestriction (
    id integer NOT NULL,
    password character varying(255) NOT NULL,
    page_id integer NOT NULL,
    restriction_type character varying(20) NOT NULL
);


ALTER TABLE public.wagtailcore_pageviewrestriction OWNER TO root;

--
-- Name: wagtailcore_pageviewrestriction_groups; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_pageviewrestriction_groups (
    id bigint NOT NULL,
    pageviewrestriction_id integer NOT NULL,
    group_id integer NOT NULL
);


ALTER TABLE public.wagtailcore_pageviewrestriction_groups OWNER TO root;

--
-- Name: wagtailcore_pageviewrestriction_groups_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_pageviewrestriction_groups ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_pageviewrestriction_groups_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_pageviewrestriction_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_pageviewrestriction ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_pageviewrestriction_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_referenceindex; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_referenceindex (
    id integer NOT NULL,
    object_id character varying(255) NOT NULL,
    to_object_id character varying(255) NOT NULL,
    model_path text NOT NULL,
    content_path text NOT NULL,
    content_path_hash uuid NOT NULL,
    base_content_type_id integer NOT NULL,
    content_type_id integer NOT NULL,
    to_content_type_id integer NOT NULL
);


ALTER TABLE public.wagtailcore_referenceindex OWNER TO root;

--
-- Name: wagtailcore_referenceindex_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_referenceindex ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_referenceindex_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_site; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_site (
    id integer NOT NULL,
    hostname character varying(255) NOT NULL,
    port integer NOT NULL,
    is_default_site boolean NOT NULL,
    root_page_id integer NOT NULL,
    site_name character varying(255) NOT NULL
);


ALTER TABLE public.wagtailcore_site OWNER TO root;

--
-- Name: wagtailcore_site_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_site ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_site_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_task; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_task (
    id integer NOT NULL,
    name character varying(255) NOT NULL,
    active boolean NOT NULL,
    content_type_id integer NOT NULL
);


ALTER TABLE public.wagtailcore_task OWNER TO root;

--
-- Name: wagtailcore_task_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_task ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_task_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_taskstate; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_taskstate (
    id integer NOT NULL,
    status character varying(50) NOT NULL,
    started_at timestamp with time zone NOT NULL,
    finished_at timestamp with time zone,
    content_type_id integer NOT NULL,
    revision_id integer NOT NULL,
    task_id integer NOT NULL,
    workflow_state_id integer NOT NULL,
    finished_by_id bigint,
    comment text NOT NULL
);


ALTER TABLE public.wagtailcore_taskstate OWNER TO root;

--
-- Name: wagtailcore_taskstate_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_taskstate ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_taskstate_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_uploadedfile; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_uploadedfile (
    id integer NOT NULL,
    file character varying(200) NOT NULL,
    for_content_type_id integer,
    uploaded_by_user_id bigint
);


ALTER TABLE public.wagtailcore_uploadedfile OWNER TO root;

--
-- Name: wagtailcore_uploadedfile_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_uploadedfile ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_uploadedfile_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_workflow; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_workflow (
    id integer NOT NULL,
    name character varying(255) NOT NULL,
    active boolean NOT NULL
);


ALTER TABLE public.wagtailcore_workflow OWNER TO root;

--
-- Name: wagtailcore_workflow_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_workflow ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_workflow_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_workflowcontenttype; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_workflowcontenttype (
    content_type_id integer NOT NULL,
    workflow_id integer NOT NULL
);


ALTER TABLE public.wagtailcore_workflowcontenttype OWNER TO root;

--
-- Name: wagtailcore_workflowpage; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_workflowpage (
    page_id integer NOT NULL,
    workflow_id integer NOT NULL
);


ALTER TABLE public.wagtailcore_workflowpage OWNER TO root;

--
-- Name: wagtailcore_workflowstate; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_workflowstate (
    id integer NOT NULL,
    status character varying(50) NOT NULL,
    created_at timestamp with time zone NOT NULL,
    current_task_state_id integer,
    object_id character varying(255) NOT NULL,
    requested_by_id bigint,
    workflow_id integer NOT NULL,
    content_type_id integer NOT NULL,
    base_content_type_id integer NOT NULL
);


ALTER TABLE public.wagtailcore_workflowstate OWNER TO root;

--
-- Name: wagtailcore_workflowstate_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_workflowstate ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_workflowstate_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailcore_workflowtask; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailcore_workflowtask (
    id integer NOT NULL,
    sort_order integer,
    task_id integer NOT NULL,
    workflow_id integer NOT NULL
);


ALTER TABLE public.wagtailcore_workflowtask OWNER TO root;

--
-- Name: wagtailcore_workflowtask_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailcore_workflowtask ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailcore_workflowtask_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtaildocs_document; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtaildocs_document (
    id integer NOT NULL,
    title character varying(255) NOT NULL,
    file character varying(100) NOT NULL,
    created_at timestamp with time zone NOT NULL,
    uploaded_by_user_id bigint,
    collection_id integer NOT NULL,
    file_size bigint,
    file_hash character varying(40) NOT NULL,
    CONSTRAINT wagtaildocs_document_file_size_check CHECK ((file_size >= 0))
);


ALTER TABLE public.wagtaildocs_document OWNER TO root;

--
-- Name: wagtaildocs_document_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtaildocs_document ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtaildocs_document_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailembeds_embed; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailembeds_embed (
    id integer NOT NULL,
    url text NOT NULL,
    max_width smallint,
    type character varying(10) NOT NULL,
    html text NOT NULL,
    title text NOT NULL,
    author_name text NOT NULL,
    provider_name text NOT NULL,
    thumbnail_url text NOT NULL,
    width integer,
    height integer,
    last_updated timestamp with time zone NOT NULL,
    hash character varying(32) NOT NULL,
    cache_until timestamp with time zone
);


ALTER TABLE public.wagtailembeds_embed OWNER TO root;

--
-- Name: wagtailembeds_embed_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailembeds_embed ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailembeds_embed_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailforms_formsubmission; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailforms_formsubmission (
    id integer NOT NULL,
    form_data jsonb NOT NULL,
    submit_time timestamp with time zone NOT NULL,
    page_id integer NOT NULL
);


ALTER TABLE public.wagtailforms_formsubmission OWNER TO root;

--
-- Name: wagtailforms_formsubmission_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailforms_formsubmission ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailforms_formsubmission_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailimages_image; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailimages_image (
    id integer NOT NULL,
    title character varying(255) NOT NULL,
    file character varying(100) NOT NULL,
    width integer NOT NULL,
    height integer NOT NULL,
    created_at timestamp with time zone NOT NULL,
    focal_point_x integer,
    focal_point_y integer,
    focal_point_width integer,
    focal_point_height integer,
    uploaded_by_user_id bigint,
    file_size integer,
    collection_id integer NOT NULL,
    file_hash character varying(40) NOT NULL,
    description character varying(255) NOT NULL,
    CONSTRAINT wagtailimages_image_file_size_check CHECK ((file_size >= 0)),
    CONSTRAINT wagtailimages_image_focal_point_height_check CHECK ((focal_point_height >= 0)),
    CONSTRAINT wagtailimages_image_focal_point_width_check CHECK ((focal_point_width >= 0)),
    CONSTRAINT wagtailimages_image_focal_point_x_check CHECK ((focal_point_x >= 0)),
    CONSTRAINT wagtailimages_image_focal_point_y_check CHECK ((focal_point_y >= 0))
);


ALTER TABLE public.wagtailimages_image OWNER TO root;

--
-- Name: wagtailimages_image_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailimages_image ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailimages_image_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailimages_rendition; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailimages_rendition (
    id integer NOT NULL,
    file character varying(100) NOT NULL,
    width integer NOT NULL,
    height integer NOT NULL,
    focal_point_key character varying(16) NOT NULL,
    filter_spec character varying(255) NOT NULL,
    image_id integer NOT NULL
);


ALTER TABLE public.wagtailimages_rendition OWNER TO root;

--
-- Name: wagtailimages_rendition_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailimages_rendition ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailimages_rendition_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailredirects_redirect; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailredirects_redirect (
    id integer NOT NULL,
    old_path character varying(255) NOT NULL,
    is_permanent boolean NOT NULL,
    redirect_link character varying(255) NOT NULL,
    redirect_page_id integer,
    site_id integer,
    automatically_created boolean NOT NULL,
    created_at timestamp with time zone,
    redirect_page_route_path character varying(255) NOT NULL
);


ALTER TABLE public.wagtailredirects_redirect OWNER TO root;

--
-- Name: wagtailredirects_redirect_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailredirects_redirect ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailredirects_redirect_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailsearch_indexentry; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailsearch_indexentry (
    id integer NOT NULL,
    object_id character varying(50) NOT NULL,
    title_norm double precision NOT NULL,
    content_type_id integer NOT NULL,
    autocomplete tsvector NOT NULL,
    title tsvector NOT NULL,
    body tsvector NOT NULL
);


ALTER TABLE public.wagtailsearch_indexentry OWNER TO root;

--
-- Name: wagtailsearch_indexentry_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailsearch_indexentry ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailsearch_indexentry_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: wagtailusers_userprofile; Type: TABLE; Schema: public; Owner: root
--

CREATE TABLE public.wagtailusers_userprofile (
    id integer NOT NULL,
    submitted_notifications boolean NOT NULL,
    approved_notifications boolean NOT NULL,
    rejected_notifications boolean NOT NULL,
    user_id bigint NOT NULL,
    preferred_language character varying(10) NOT NULL,
    current_time_zone character varying(40) NOT NULL,
    avatar character varying(100) NOT NULL,
    updated_comments_notifications boolean NOT NULL,
    dismissibles jsonb NOT NULL,
    theme character varying(40) NOT NULL,
    density character varying(40) NOT NULL,
    contrast character varying(40) NOT NULL,
    keyboard_shortcuts boolean NOT NULL
);


ALTER TABLE public.wagtailusers_userprofile OWNER TO root;

--
-- Name: wagtailusers_userprofile_id_seq; Type: SEQUENCE; Schema: public; Owner: root
--

ALTER TABLE public.wagtailusers_userprofile ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.wagtailusers_userprofile_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Data for Name: account_emailaddress; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.account_emailaddress (id, email, verified, "primary", user_id) FROM stdin;
5	test3@test.com	f	t	4
2	globalyy2020@gmail.com	t	t	1
6	test@test.com	t	t	8
7	test1@test.com	t	t	9
8	test2@test.com	f	t	11
\.


--
-- Data for Name: account_emailconfirmation; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.account_emailconfirmation (id, created, sent, key, email_address_id) FROM stdin;
\.


--
-- Data for Name: activities; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.activities (id, slug, title, summary, type, status, start_time, end_time, location, cost, cover_image_url, current_revision_id, created_by, reviewed_by, published_at, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: activity_revisions; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.activity_revisions (id, activity_id, editor_id, message, content_json, html, css, js, created_at) FROM stdin;
\.


--
-- Data for Name: auth_group; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.auth_group (id, name) FROM stdin;
1	Moderators
2	Editors
\.


--
-- Data for Name: auth_group_permissions; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.auth_group_permissions (id, group_id, permission_id) FROM stdin;
1	1	89
2	2	89
3	1	186
4	1	187
5	1	188
6	2	186
7	2	187
8	2	188
9	1	189
10	2	189
11	1	192
12	1	190
13	1	191
14	2	192
15	2	190
16	2	191
17	1	193
18	2	193
\.


--
-- Data for Name: auth_permission; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.auth_permission (id, name, content_type_id, codename) FROM stdin;
1	Can add permission	1	add_permission
2	Can change permission	1	change_permission
3	Can delete permission	1	delete_permission
4	Can view permission	1	view_permission
5	Can add group	2	add_group
6	Can change group	2	change_group
7	Can delete group	2	delete_group
8	Can view group	2	view_group
9	Can add content type	3	add_contenttype
10	Can change content type	3	change_contenttype
11	Can delete content type	3	delete_contenttype
12	Can view content type	3	view_contenttype
13	Can add session	4	add_session
14	Can change session	4	change_session
15	Can delete session	4	delete_session
16	Can view session	4	view_session
17	Can add site	5	add_site
18	Can change site	5	change_site
19	Can delete site	5	delete_site
20	Can view site	5	view_site
21	Can add log entry	6	add_logentry
22	Can change log entry	6	change_logentry
23	Can delete log entry	6	delete_logentry
24	Can view log entry	6	view_logentry
25	Can add email address	7	add_emailaddress
26	Can change email address	7	change_emailaddress
27	Can delete email address	7	delete_emailaddress
28	Can view email address	7	view_emailaddress
29	Can add email confirmation	8	add_emailconfirmation
30	Can change email confirmation	8	change_emailconfirmation
31	Can delete email confirmation	8	delete_emailconfirmation
32	Can view email confirmation	8	view_emailconfirmation
33	Can add authenticator	9	add_authenticator
34	Can change authenticator	9	change_authenticator
35	Can delete authenticator	9	delete_authenticator
36	Can view authenticator	9	view_authenticator
37	Can add social account	10	add_socialaccount
38	Can change social account	10	change_socialaccount
39	Can delete social account	10	delete_socialaccount
40	Can view social account	10	view_socialaccount
41	Can add social application	11	add_socialapp
42	Can change social application	11	change_socialapp
43	Can delete social application	11	delete_socialapp
44	Can view social application	11	view_socialapp
45	Can add social application token	12	add_socialtoken
46	Can change social application token	12	change_socialtoken
47	Can delete social application token	12	delete_socialtoken
48	Can view social application token	12	view_socialtoken
49	Can add crontab	13	add_crontabschedule
50	Can change crontab	13	change_crontabschedule
51	Can delete crontab	13	delete_crontabschedule
52	Can view crontab	13	view_crontabschedule
53	Can add interval	14	add_intervalschedule
54	Can change interval	14	change_intervalschedule
55	Can delete interval	14	delete_intervalschedule
56	Can view interval	14	view_intervalschedule
57	Can add periodic task	15	add_periodictask
58	Can change periodic task	15	change_periodictask
59	Can delete periodic task	15	delete_periodictask
60	Can view periodic task	15	view_periodictask
61	Can add periodic task track	16	add_periodictasks
62	Can change periodic task track	16	change_periodictasks
63	Can delete periodic task track	16	delete_periodictasks
64	Can view periodic task track	16	view_periodictasks
65	Can add solar event	17	add_solarschedule
66	Can change solar event	17	change_solarschedule
67	Can delete solar event	17	delete_solarschedule
68	Can view solar event	17	view_solarschedule
69	Can add clocked	18	add_clockedschedule
70	Can change clocked	18	change_clockedschedule
71	Can delete clocked	18	delete_clockedschedule
72	Can view clocked	18	view_clockedschedule
73	Can add Token	19	add_token
74	Can change Token	19	change_token
75	Can delete Token	19	delete_token
76	Can view Token	19	view_token
77	Can add Token	20	add_tokenproxy
78	Can change Token	20	change_tokenproxy
79	Can delete Token	20	delete_tokenproxy
80	Can view Token	20	view_tokenproxy
81	Can add user	21	add_user
82	Can change user	21	change_user
83	Can delete user	21	delete_user
84	Can view user	21	view_user
85	Can add history entry	22	add_historyentry
86	Can change history entry	22	change_historyentry
87	Can delete history entry	22	delete_historyentry
88	Can view history entry	22	view_historyentry
89	Can access Wagtail admin	24	access_admin
90	Can add locale	26	add_locale
91	Can change locale	26	change_locale
92	Can delete locale	26	delete_locale
93	Can view locale	26	view_locale
94	Can add site	27	add_site
95	Can change site	27	change_site
96	Can delete site	27	delete_site
97	Can view site	27	view_site
98	Can add model log entry	28	add_modellogentry
99	Can change model log entry	28	change_modellogentry
100	Can delete model log entry	28	delete_modellogentry
101	Can view model log entry	28	view_modellogentry
102	Can add collection view restriction	29	add_collectionviewrestriction
103	Can change collection view restriction	29	change_collectionviewrestriction
104	Can delete collection view restriction	29	delete_collectionviewrestriction
105	Can view collection view restriction	29	view_collectionviewrestriction
106	Can add collection	30	add_collection
107	Can change collection	30	change_collection
108	Can delete collection	30	delete_collection
109	Can view collection	30	view_collection
110	Can add group collection permission	31	add_groupcollectionpermission
111	Can change group collection permission	31	change_groupcollectionpermission
112	Can delete group collection permission	31	delete_groupcollectionpermission
113	Can view group collection permission	31	view_groupcollectionpermission
114	Can add reference index	32	add_referenceindex
115	Can change reference index	32	change_referenceindex
116	Can delete reference index	32	delete_referenceindex
117	Can view reference index	32	view_referenceindex
118	Can add page	23	add_page
119	Can change page	23	change_page
120	Can delete page	23	delete_page
121	Can view page	23	view_page
122	Delete pages with children	23	bulk_delete_page
123	Lock/unlock pages you've locked	23	lock_page
124	Publish any page	23	publish_page
125	Unlock any page	23	unlock_page
126	Can add revision	33	add_revision
127	Can change revision	33	change_revision
128	Can delete revision	33	delete_revision
129	Can view revision	33	view_revision
130	Can add group page permission	34	add_grouppagepermission
131	Can change group page permission	34	change_grouppagepermission
132	Can delete group page permission	34	delete_grouppagepermission
133	Can view group page permission	34	view_grouppagepermission
134	Can add page view restriction	35	add_pageviewrestriction
135	Can change page view restriction	35	change_pageviewrestriction
136	Can delete page view restriction	35	delete_pageviewrestriction
137	Can view page view restriction	35	view_pageviewrestriction
138	Can add workflow page	36	add_workflowpage
139	Can change workflow page	36	change_workflowpage
140	Can delete workflow page	36	delete_workflowpage
141	Can view workflow page	36	view_workflowpage
142	Can add workflow content type	37	add_workflowcontenttype
143	Can change workflow content type	37	change_workflowcontenttype
144	Can delete workflow content type	37	delete_workflowcontenttype
145	Can view workflow content type	37	view_workflowcontenttype
146	Can add workflow task order	38	add_workflowtask
147	Can change workflow task order	38	change_workflowtask
148	Can delete workflow task order	38	delete_workflowtask
149	Can view workflow task order	38	view_workflowtask
150	Can add task	39	add_task
151	Can change task	39	change_task
152	Can delete task	39	delete_task
153	Can view task	39	view_task
154	Can add workflow	40	add_workflow
155	Can change workflow	40	change_workflow
156	Can delete workflow	40	delete_workflow
157	Can view workflow	40	view_workflow
158	Can add Group approval task	25	add_groupapprovaltask
159	Can change Group approval task	25	change_groupapprovaltask
160	Can delete Group approval task	25	delete_groupapprovaltask
161	Can view Group approval task	25	view_groupapprovaltask
162	Can add Workflow state	41	add_workflowstate
163	Can change Workflow state	41	change_workflowstate
164	Can delete Workflow state	41	delete_workflowstate
165	Can view Workflow state	41	view_workflowstate
166	Can add Task state	42	add_taskstate
167	Can change Task state	42	change_taskstate
168	Can delete Task state	42	delete_taskstate
169	Can view Task state	42	view_taskstate
170	Can add page log entry	43	add_pagelogentry
171	Can change page log entry	43	change_pagelogentry
172	Can delete page log entry	43	delete_pagelogentry
173	Can view page log entry	43	view_pagelogentry
174	Can add comment	44	add_comment
175	Can change comment	44	change_comment
176	Can delete comment	44	delete_comment
177	Can view comment	44	view_comment
178	Can add comment reply	45	add_commentreply
179	Can change comment reply	45	change_commentreply
180	Can delete comment reply	45	delete_commentreply
181	Can view comment reply	45	view_commentreply
182	Can add page subscription	46	add_pagesubscription
183	Can change page subscription	46	change_pagesubscription
184	Can delete page subscription	46	delete_pagesubscription
185	Can view page subscription	46	view_pagesubscription
186	Can add document	47	add_document
187	Can change document	47	change_document
188	Can delete document	47	delete_document
189	Can choose document	47	choose_document
190	Can add image	48	add_image
191	Can change image	48	change_image
192	Can delete image	48	delete_image
193	Can choose image	48	choose_image
194	Can add form submission	49	add_formsubmission
195	Can change form submission	49	change_formsubmission
196	Can delete form submission	49	delete_formsubmission
197	Can view form submission	49	view_formsubmission
198	Can add redirect	50	add_redirect
199	Can change redirect	50	change_redirect
200	Can delete redirect	50	delete_redirect
201	Can view redirect	50	view_redirect
202	Can add embed	51	add_embed
203	Can change embed	51	change_embed
204	Can delete embed	51	delete_embed
205	Can view embed	51	view_embed
206	Can add user profile	52	add_userprofile
207	Can change user profile	52	change_userprofile
208	Can delete user profile	52	delete_userprofile
209	Can view user profile	52	view_userprofile
210	Can view document	47	view_document
211	Can add uploaded document	53	add_uploadeddocument
212	Can change uploaded document	53	change_uploadeddocument
213	Can delete uploaded document	53	delete_uploadeddocument
214	Can view uploaded document	53	view_uploadeddocument
215	Can view image	48	view_image
216	Can add rendition	54	add_rendition
217	Can change rendition	54	change_rendition
218	Can delete rendition	54	delete_rendition
219	Can view rendition	54	view_rendition
220	Can add uploaded image	55	add_uploadedimage
221	Can change uploaded image	55	change_uploadedimage
222	Can delete uploaded image	55	delete_uploadedimage
223	Can view uploaded image	55	view_uploadedimage
224	Can add query	56	add_query
225	Can change query	56	change_query
226	Can delete query	56	delete_query
227	Can view query	56	view_query
228	Can add Query Daily Hits	57	add_querydailyhits
229	Can change Query Daily Hits	57	change_querydailyhits
230	Can delete Query Daily Hits	57	delete_querydailyhits
231	Can view Query Daily Hits	57	view_querydailyhits
232	Can add index entry	58	add_indexentry
233	Can change index entry	58	change_indexentry
234	Can delete index entry	58	delete_indexentry
235	Can view index entry	58	view_indexentry
236	Can add tag	59	add_tag
237	Can change tag	59	change_tag
238	Can delete tag	59	delete_tag
239	Can view tag	59	view_tag
240	Can add tagged item	60	add_taggeditem
241	Can change tagged item	60	change_taggeditem
242	Can delete tagged item	60	delete_taggeditem
243	Can view tagged item	60	view_taggeditem
244	Can add Employee	61	add_employee
245	Can change Employee	61	change_employee
246	Can delete Employee	61	delete_employee
247	Can view Employee	61	view_employee
248	Can add Note	62	add_note
249	Can change Note	62	change_note
250	Can delete Note	62	delete_note
251	Can view Note	62	view_note
252	Can add Payment	63	add_payment
253	Can change Payment	63	change_payment
254	Can delete Payment	63	delete_payment
255	Can view Payment	63	view_payment
256	Can add Activity	64	add_activity
257	Can change Activity	64	change_activity
258	Can delete Activity	64	delete_activity
259	Can view Activity	64	view_activity
260	Can add home page	65	add_homepage
261	Can change home page	65	change_homepage
262	Can delete home page	65	delete_homepage
263	Can view home page	65	view_homepage
264	Can add activity page	66	add_activitypage
265	Can change activity page	66	change_activitypage
266	Can delete activity page	66	delete_activitypage
267	Can view activity page	66	view_activitypage
268	Can add static page	67	add_staticpage
269	Can change static page	67	change_staticpage
270	Can delete static page	67	delete_staticpage
271	Can view static page	67	view_staticpage
272	Can add Content Module	68	add_contentmodule
273	Can change Content Module	68	change_contentmodule
274	Can delete Content Module	68	delete_contentmodule
275	Can view Content Module	68	view_contentmodule
276	Can add 用户档案	69	add_userprofile
277	Can change 用户档案	69	change_userprofile
278	Can delete 用户档案	69	delete_userprofile
279	Can view 用户档案	69	view_userprofile
280	Can add 活动参与	70	add_useractivityparticipation
281	Can change 活动参与	70	change_useractivityparticipation
282	Can delete 活动参与	70	delete_useractivityparticipation
283	Can view 活动参与	70	view_useractivityparticipation
284	Can add 会员	71	add_membership
285	Can change 会员	71	change_membership
286	Can delete 会员	71	delete_membership
287	Can view 会员	71	view_membership
288	Can add 管理员操作	72	add_manualaction
289	Can change 管理员操作	72	change_manualaction
290	Can delete 管理员操作	72	delete_manualaction
291	Can view 管理员操作	72	view_manualaction
292	Can add 活动版本	73	add_activityrevision
293	Can change 活动版本	73	change_activityrevision
294	Can delete 活动版本	73	delete_activityrevision
295	Can view 活动版本	73	view_activityrevision
296	Can add Employee	74	add_employees
297	Can change Employee	74	change_employees
298	Can delete Employee	74	delete_employees
299	Can view Employee	74	view_employees
300	Can add user permissions	75	add_userpermissions
301	Can change user permissions	75	change_userpermissions
302	Can delete user permissions	75	delete_userpermissions
303	Can view user permissions	75	view_userpermissions
304	Can add user groups	76	add_usergroups
305	Can change user groups	76	change_usergroups
306	Can delete user groups	76	delete_usergroups
307	Can view user groups	76	view_usergroups
308	Can add user groups through	77	add_usergroupsthrough
309	Can change user groups through	77	change_usergroupsthrough
310	Can delete user groups through	77	delete_usergroupsthrough
311	Can view user groups through	77	view_usergroupsthrough
312	Can publish static pages	67	can_publish_staticpage
313	Can unpublish static pages	67	can_unpublish_staticpage
314	Can publish home pages	65	can_publish_homepage
315	Can unpublish home pages	65	can_unpublish_homepage
316	Can publish activity pages	66	can_publish_activitypage
317	Can unpublish activity pages	66	can_unpublish_activitypage
318	Can add editing session	78	add_editingsession
319	Can change editing session	78	change_editingsession
320	Can delete editing session	78	delete_editingsession
321	Can view editing session	78	view_editingsession
322	Can add uploaded file	79	add_uploadedfile
323	Can change uploaded file	79	change_uploadedfile
324	Can delete uploaded file	79	delete_uploadedfile
325	Can view uploaded file	79	view_uploadedfile
326	Can add group site permission	80	add_groupsitepermission
327	Can change group site permission	80	change_groupsitepermission
328	Can delete group site permission	80	delete_groupsitepermission
329	Can view group site permission	80	view_groupsitepermission
\.


--
-- Data for Name: authtoken_token; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.authtoken_token (key, created, user_id) FROM stdin;
\.


--
-- Data for Name: client_activity_participations; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.client_activity_participations (id, client_id, activity_id, status, payment_id, extra_form, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: client_answer_options; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.client_answer_options (id, answer_id, option_id, created_at) FROM stdin;
\.


--
-- Data for Name: client_answers; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.client_answers (id, client_id, questionnaire_id, section_id, question_id, answer_type, text_value, num_value, range_min, range_max, "json_value", is_current, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: client_profiles; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.client_profiles (client_id, gender, age, country, postal_code, income, other_info, avatar_url, created_at) FROM stdin;
\.


--
-- Data for Name: clients; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.clients (id, username, password_hash, phone, email, is_verified, avatar_url, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: debug_toolbar_historyentry; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.debug_toolbar_historyentry (request_id, data, created_at) FROM stdin;
\.


--
-- Data for Name: django_admin_log; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.django_admin_log (id, action_time, object_id, object_repr, action_flag, change_message, content_type_id, user_id) FROM stdin;
1	2025-10-11 21:53:52.645532+00	1	admin@example.com	3		7	1
2	2025-10-11 21:54:02.207097+00	4	test1@test.com	3		7	1
3	2025-10-11 21:54:02.20835+00	3	test@test.com	3		7	1
4	2025-10-12 23:09:26.954595+00	3	editor	3		2	1
5	2025-10-12 23:10:11.643179+00	4	editor	3		2	1
\.


--
-- Data for Name: django_celery_beat_clockedschedule; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.django_celery_beat_clockedschedule (id, clocked_time) FROM stdin;
\.


--
-- Data for Name: django_celery_beat_crontabschedule; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.django_celery_beat_crontabschedule (id, minute, hour, day_of_week, day_of_month, month_of_year, timezone) FROM stdin;
\.


--
-- Data for Name: django_celery_beat_intervalschedule; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.django_celery_beat_intervalschedule (id, every, period) FROM stdin;
\.


--
-- Data for Name: django_celery_beat_periodictask; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.django_celery_beat_periodictask (id, name, task, args, kwargs, queue, exchange, routing_key, expires, enabled, last_run_at, total_run_count, date_changed, description, crontab_id, interval_id, solar_id, one_off, start_time, priority, headers, clocked_id, expire_seconds) FROM stdin;
\.


--
-- Data for Name: django_celery_beat_periodictasks; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.django_celery_beat_periodictasks (ident, last_update) FROM stdin;
\.


--
-- Data for Name: django_celery_beat_solarschedule; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.django_celery_beat_solarschedule (id, event, latitude, longitude) FROM stdin;
\.


--
-- Data for Name: django_content_type; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.django_content_type (id, app_label, model) FROM stdin;
1	auth	permission
2	auth	group
3	contenttypes	contenttype
4	sessions	session
5	sites	site
6	admin	logentry
7	account	emailaddress
8	account	emailconfirmation
9	mfa	authenticator
10	socialaccount	socialaccount
11	socialaccount	socialapp
12	socialaccount	socialtoken
13	django_celery_beat	crontabschedule
14	django_celery_beat	intervalschedule
15	django_celery_beat	periodictask
16	django_celery_beat	periodictasks
17	django_celery_beat	solarschedule
18	django_celery_beat	clockedschedule
19	authtoken	token
20	authtoken	tokenproxy
21	users	user
22	debug_toolbar	historyentry
23	wagtailcore	page
24	wagtailadmin	admin
25	wagtailcore	groupapprovaltask
26	wagtailcore	locale
27	wagtailcore	site
28	wagtailcore	modellogentry
29	wagtailcore	collectionviewrestriction
30	wagtailcore	collection
31	wagtailcore	groupcollectionpermission
32	wagtailcore	referenceindex
33	wagtailcore	revision
34	wagtailcore	grouppagepermission
35	wagtailcore	pageviewrestriction
36	wagtailcore	workflowpage
37	wagtailcore	workflowcontenttype
38	wagtailcore	workflowtask
39	wagtailcore	task
40	wagtailcore	workflow
41	wagtailcore	workflowstate
42	wagtailcore	taskstate
43	wagtailcore	pagelogentry
44	wagtailcore	comment
45	wagtailcore	commentreply
46	wagtailcore	pagesubscription
47	wagtaildocs	document
48	wagtailimages	image
49	wagtailforms	formsubmission
50	wagtailredirects	redirect
51	wagtailembeds	embed
52	wagtailusers	userprofile
53	wagtaildocs	uploadeddocument
54	wagtailimages	rendition
55	wagtailimages	uploadedimage
56	wagtailsearch	query
57	wagtailsearch	querydailyhits
58	wagtailsearch	indexentry
59	taggit	tag
60	taggit	taggeditem
61	business	employee
62	business	note
63	business	payment
64	business	activity
65	pages	homepage
66	pages	activitypage
67	pages	staticpage
68	pages	contentmodule
69	business	userprofile
70	business	useractivityparticipation
71	business	membership
72	business	manualaction
73	business	activityrevision
74	business	employees
75	users	userpermissions
76	users	usergroups
77	users	usergroupsthrough
78	wagtailadmin	editingsession
79	wagtailcore	uploadedfile
80	wagtailcore	groupsitepermission
\.


--
-- Data for Name: django_migrations; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.django_migrations (id, app, name, applied) FROM stdin;
1	contenttypes	0001_initial	2025-09-30 00:39:17.81004+00
2	contenttypes	0002_remove_content_type_name	2025-09-30 00:39:17.815268+00
3	auth	0001_initial	2025-09-30 00:39:17.832036+00
4	auth	0002_alter_permission_name_max_length	2025-09-30 00:39:17.83587+00
5	auth	0003_alter_user_email_max_length	2025-09-30 00:39:17.839866+00
6	auth	0004_alter_user_username_opts	2025-09-30 00:39:17.843482+00
7	auth	0005_alter_user_last_login_null	2025-09-30 00:39:17.847559+00
8	auth	0006_require_contenttypes_0002	2025-09-30 00:39:17.84889+00
9	auth	0007_alter_validators_add_error_messages	2025-09-30 00:39:17.853835+00
10	auth	0008_alter_user_username_max_length	2025-09-30 00:39:17.858199+00
11	auth	0009_alter_user_last_name_max_length	2025-09-30 00:39:17.862094+00
12	auth	0010_alter_group_name_max_length	2025-09-30 00:39:17.866797+00
13	auth	0011_update_proxy_permissions	2025-09-30 00:39:17.873131+00
14	auth	0012_alter_user_first_name_max_length	2025-09-30 00:39:17.876743+00
15	users	0001_initial	2025-09-30 00:39:17.8909+00
16	account	0001_initial	2025-09-30 00:39:17.913732+00
17	account	0002_email_max_length	2025-09-30 00:39:17.921135+00
18	account	0003_alter_emailaddress_create_unique_verified_email	2025-09-30 00:39:17.931832+00
19	account	0004_alter_emailaddress_drop_unique_email	2025-09-30 00:39:17.942661+00
20	account	0005_emailaddress_idx_upper_email	2025-09-30 00:39:17.949515+00
21	account	0006_emailaddress_lower	2025-09-30 00:39:17.957576+00
22	account	0007_emailaddress_idx_email	2025-09-30 00:39:17.968618+00
23	account	0008_emailaddress_unique_primary_email_fixup	2025-09-30 00:39:17.977287+00
24	account	0009_emailaddress_unique_primary_email	2025-09-30 00:39:17.984231+00
25	admin	0001_initial	2025-09-30 00:39:17.996463+00
26	admin	0002_logentry_remove_auto_add	2025-09-30 00:39:18.00198+00
27	admin	0003_logentry_add_action_flag_choices	2025-09-30 00:39:18.008183+00
28	authtoken	0001_initial	2025-09-30 00:39:18.019527+00
29	authtoken	0002_auto_20160226_1747	2025-09-30 00:39:18.042669+00
30	authtoken	0003_tokenproxy	2025-09-30 00:39:18.045397+00
31	authtoken	0004_alter_tokenproxy_options	2025-09-30 00:39:18.048738+00
32	debug_toolbar	0001_initial	2025-09-30 00:39:18.052825+00
33	django_celery_beat	0001_initial	2025-09-30 00:39:18.067582+00
34	django_celery_beat	0002_auto_20161118_0346	2025-09-30 00:39:18.076213+00
35	django_celery_beat	0003_auto_20161209_0049	2025-09-30 00:39:18.082226+00
36	django_celery_beat	0004_auto_20170221_0000	2025-09-30 00:39:18.084852+00
37	django_celery_beat	0005_add_solarschedule_events_choices	2025-09-30 00:39:18.088644+00
38	django_celery_beat	0006_auto_20180322_0932	2025-09-30 00:39:18.114027+00
39	django_celery_beat	0007_auto_20180521_0826	2025-09-30 00:39:18.127707+00
40	django_celery_beat	0008_auto_20180914_1922	2025-09-30 00:39:18.157702+00
41	django_celery_beat	0006_auto_20180210_1226	2025-09-30 00:39:18.176205+00
42	django_celery_beat	0006_periodictask_priority	2025-09-30 00:39:18.184483+00
43	django_celery_beat	0009_periodictask_headers	2025-09-30 00:39:18.193042+00
44	django_celery_beat	0010_auto_20190429_0326	2025-09-30 00:39:18.394811+00
45	django_celery_beat	0011_auto_20190508_0153	2025-09-30 00:39:18.407606+00
46	django_celery_beat	0012_periodictask_expire_seconds	2025-09-30 00:39:18.417209+00
47	django_celery_beat	0013_auto_20200609_0727	2025-09-30 00:39:18.425089+00
48	django_celery_beat	0014_remove_clockedschedule_enabled	2025-09-30 00:39:18.430009+00
49	django_celery_beat	0015_edit_solarschedule_events_choices	2025-09-30 00:39:18.433978+00
50	django_celery_beat	0016_alter_crontabschedule_timezone	2025-09-30 00:39:18.442726+00
51	django_celery_beat	0017_alter_crontabschedule_month_of_year	2025-09-30 00:39:18.45062+00
52	django_celery_beat	0018_improve_crontab_helptext	2025-09-30 00:39:18.460509+00
53	django_celery_beat	0019_alter_periodictasks_options	2025-09-30 00:39:18.463247+00
54	mfa	0001_initial	2025-09-30 00:39:18.473293+00
55	mfa	0002_authenticator_timestamps	2025-09-30 00:39:18.484998+00
56	mfa	0003_authenticator_type_uniq	2025-09-30 00:39:18.506369+00
57	sessions	0001_initial	2025-09-30 00:39:18.511781+00
58	sites	0001_initial	2025-09-30 00:39:18.514357+00
59	sites	0002_alter_domain_unique	2025-09-30 00:39:18.518538+00
60	sites	0003_set_site_domain_and_name	2025-09-30 00:39:18.535352+00
61	sites	0004_alter_options_ordering_domain	2025-09-30 00:39:18.537955+00
62	socialaccount	0001_initial	2025-09-30 00:39:18.578539+00
63	socialaccount	0002_token_max_lengths	2025-09-30 00:39:18.595849+00
64	socialaccount	0003_extra_data_default_dict	2025-09-30 00:39:18.603372+00
65	socialaccount	0004_app_provider_id_settings	2025-09-30 00:39:18.622168+00
66	socialaccount	0005_socialtoken_nullable_app	2025-09-30 00:39:18.639414+00
67	socialaccount	0006_alter_socialaccount_extra_data	2025-09-30 00:39:18.650612+00
68	taggit	0001_initial	2025-09-30 04:02:49.530597+00
69	taggit	0002_auto_20150616_2121	2025-09-30 04:02:49.536878+00
70	taggit	0003_taggeditem_add_unique_index	2025-09-30 04:02:49.542215+00
71	taggit	0004_alter_taggeditem_content_type_alter_taggeditem_tag	2025-09-30 04:02:49.560547+00
72	taggit	0005_auto_20220424_2025	2025-09-30 04:02:49.564399+00
73	wagtailcore	0001_initial	2025-09-30 04:02:49.714402+00
74	wagtailcore	0002_initial_data	2025-09-30 04:02:49.716384+00
75	wagtailcore	0003_add_uniqueness_constraint_on_group_page_permission	2025-09-30 04:02:49.718091+00
76	wagtailcore	0004_page_locked	2025-09-30 04:02:49.720041+00
77	wagtailcore	0005_add_page_lock_permission_to_moderators	2025-09-30 04:02:49.722141+00
78	wagtailcore	0006_add_lock_page_permission	2025-09-30 04:02:49.724316+00
79	wagtailcore	0007_page_latest_revision_created_at	2025-09-30 04:02:49.726118+00
80	wagtailcore	0008_populate_latest_revision_created_at	2025-09-30 04:02:49.72786+00
81	wagtailcore	0009_remove_auto_now_add_from_pagerevision_created_at	2025-09-30 04:02:49.729694+00
82	wagtailcore	0010_change_page_owner_to_null_on_delete	2025-09-30 04:02:49.731567+00
83	wagtailcore	0011_page_first_published_at	2025-09-30 04:02:49.733453+00
84	wagtailcore	0012_extend_page_slug_field	2025-09-30 04:02:49.735252+00
85	wagtailcore	0013_update_golive_expire_help_text	2025-09-30 04:02:49.73716+00
86	wagtailcore	0014_add_verbose_name	2025-09-30 04:02:49.739225+00
87	wagtailcore	0015_add_more_verbose_names	2025-09-30 04:02:49.741418+00
88	wagtailcore	0016_change_page_url_path_to_text_field	2025-09-30 04:02:49.745227+00
89	wagtailcore	0017_change_edit_page_permission_description	2025-09-30 04:02:49.752779+00
90	wagtailcore	0018_pagerevision_submitted_for_moderation_index	2025-09-30 04:02:49.762626+00
91	wagtailcore	0019_verbose_names_cleanup	2025-09-30 04:02:49.795474+00
92	wagtailcore	0020_add_index_on_page_first_published_at	2025-09-30 04:02:49.805982+00
93	wagtailcore	0021_capitalizeverbose	2025-09-30 04:02:50.043054+00
94	wagtailcore	0022_add_site_name	2025-09-30 04:02:50.052317+00
95	wagtailcore	0023_alter_page_revision_on_delete_behaviour	2025-09-30 04:02:50.066114+00
96	wagtailcore	0024_collection	2025-09-30 04:02:50.072447+00
97	wagtailcore	0025_collection_initial_data	2025-09-30 04:02:50.092902+00
98	wagtailcore	0026_group_collection_permission	2025-09-30 04:02:50.11933+00
99	wagtailadmin	0001_create_admin_access_permissions	2025-09-30 04:02:50.149576+00
100	wagtailadmin	0002_admin	2025-09-30 04:02:50.15309+00
101	wagtailadmin	0003_admin_managed	2025-09-30 04:02:50.158038+00
102	wagtailcore	0027_fix_collection_path_collation	2025-09-30 04:02:50.18344+00
103	wagtailcore	0024_alter_page_content_type_on_delete_behaviour	2025-09-30 04:02:50.199398+00
104	wagtailcore	0028_merge	2025-09-30 04:02:50.202109+00
105	wagtailcore	0029_unicode_slugfield_dj19	2025-09-30 04:02:50.215784+00
106	wagtailcore	0030_index_on_pagerevision_created_at	2025-09-30 04:02:50.22638+00
107	wagtailcore	0031_add_page_view_restriction_types	2025-09-30 04:02:50.262805+00
108	wagtailcore	0032_add_bulk_delete_page_permission	2025-09-30 04:02:50.271677+00
109	wagtailcore	0033_remove_golive_expiry_help_text	2025-09-30 04:02:50.290921+00
110	wagtailcore	0034_page_live_revision	2025-09-30 04:02:50.309224+00
111	wagtailcore	0035_page_last_published_at	2025-09-30 04:02:50.32644+00
112	wagtailcore	0036_populate_page_last_published_at	2025-09-30 04:02:50.347766+00
113	wagtailcore	0037_set_page_owner_editable	2025-09-30 04:02:50.360427+00
114	wagtailcore	0038_make_first_published_at_editable	2025-09-30 04:02:50.371522+00
115	wagtailcore	0039_collectionviewrestriction	2025-09-30 04:02:50.402638+00
116	wagtailcore	0040_page_draft_title	2025-09-30 04:02:50.43911+00
117	wagtailcore	0041_group_collection_permissions_verbose_name_plural	2025-09-30 04:02:50.44667+00
118	wagtailcore	0042_index_on_pagerevision_approved_go_live_at	2025-09-30 04:02:50.459179+00
119	wagtailcore	0043_lock_fields	2025-09-30 04:02:50.483149+00
120	wagtailcore	0044_add_unlock_grouppagepermission	2025-09-30 04:02:50.492308+00
121	wagtailcore	0045_assign_unlock_grouppagepermission	2025-09-30 04:02:50.517188+00
122	wagtailcore	0046_site_name_remove_null	2025-09-30 04:02:50.525938+00
123	wagtailcore	0047_add_workflow_models	2025-09-30 04:02:50.678399+00
124	wagtailcore	0048_add_default_workflows	2025-09-30 04:02:50.72325+00
125	wagtailcore	0049_taskstate_finished_by	2025-09-30 04:02:50.745052+00
126	wagtailcore	0050_workflow_rejected_to_needs_changes	2025-09-30 04:02:50.781899+00
127	wagtailcore	0051_taskstate_comment	2025-09-30 04:02:50.800395+00
128	wagtailcore	0052_pagelogentry	2025-09-30 04:02:50.900309+00
129	wagtailcore	0053_locale_model	2025-09-30 04:02:50.906218+00
130	wagtailcore	0054_initial_locale	2025-09-30 04:02:50.931445+00
131	wagtailcore	0055_page_locale_fields	2025-09-30 04:02:50.982982+00
132	wagtailcore	0056_page_locale_fields_populate	2025-09-30 04:02:51.051776+00
133	wagtailcore	0057_page_locale_fields_notnull	2025-09-30 04:02:51.110169+00
134	wagtailcore	0058_page_alias_of	2025-09-30 04:02:51.134805+00
135	wagtailcore	0059_apply_collection_ordering	2025-09-30 04:02:51.181776+00
136	wagtailcore	0060_fix_workflow_unique_constraint	2025-09-30 04:02:51.253951+00
137	wagtailcore	0061_change_promote_tab_helpt_text_and_verbose_names	2025-09-30 04:02:51.299859+00
138	wagtailcore	0062_comment_models_and_pagesubscription	2025-09-30 04:02:51.404333+00
139	wagtailcore	0063_modellogentry	2025-09-30 04:02:51.441506+00
140	wagtailcore	0064_log_timestamp_indexes	2025-09-30 04:02:51.477943+00
141	wagtailcore	0065_log_entry_uuid	2025-09-30 04:02:51.516627+00
142	wagtailcore	0066_collection_management_permissions	2025-09-30 04:02:51.555328+00
143	wagtailcore	0067_alter_pagerevision_content_json	2025-09-30 04:02:51.586707+00
144	wagtailcore	0068_log_entry_empty_object	2025-09-30 04:02:51.612778+00
145	wagtailcore	0069_log_entry_jsonfield	2025-09-30 04:02:51.670291+00
146	wagtailcore	0070_rename_pagerevision_revision	2025-09-30 04:02:51.865324+00
147	wagtailcore	0071_populate_revision_content_type	2025-09-30 04:02:51.892771+00
148	wagtailcore	0072_alter_revision_content_type_notnull	2025-09-30 04:02:51.936261+00
149	wagtailcore	0073_page_latest_revision	2025-09-30 04:02:51.963591+00
150	wagtailcore	0074_revision_object_str	2025-09-30 04:02:51.977272+00
151	wagtailcore	0075_populate_latest_revision_and_revision_object_str	2025-09-30 04:02:52.032402+00
152	wagtailcore	0076_modellogentry_revision	2025-09-30 04:02:52.05802+00
153	wagtailcore	0077_alter_revision_user	2025-09-30 04:02:52.076682+00
154	wagtailcore	0078_referenceindex	2025-09-30 04:02:52.105215+00
155	wagtailcore	0079_rename_taskstate_page_revision	2025-09-30 04:02:52.126621+00
156	wagtailcore	0080_generic_workflowstate	2025-09-30 04:02:52.267287+00
157	wagtailcore	0081_populate_workflowstate_content_type	2025-09-30 04:02:52.420042+00
158	wagtailcore	0082_alter_workflowstate_content_type_notnull	2025-09-30 04:02:52.468723+00
159	wagtailcore	0083_workflowcontenttype	2025-09-30 04:02:52.494832+00
160	wagtailcore	0084_add_default_page_permissions	2025-09-30 04:02:52.515581+00
161	wagtailcore	0085_add_grouppagepermission_permission	2025-09-30 04:02:52.551159+00
162	wagtailcore	0086_populate_grouppagepermission_permission	2025-09-30 04:02:52.634314+00
163	wagtailcore	0087_alter_grouppagepermission_unique_together_and_more	2025-09-30 04:02:52.686353+00
164	wagtailcore	0088_fix_log_entry_json_timestamps	2025-09-30 04:02:52.746586+00
165	wagtailcore	0089_log_entry_data_json_null_to_object	2025-09-30 04:02:52.775628+00
166	wagtaildocs	0001_initial	2025-09-30 04:02:52.799387+00
167	wagtaildocs	0002_initial_data	2025-09-30 04:02:52.84133+00
168	wagtaildocs	0003_add_verbose_names	2025-09-30 04:02:52.885693+00
169	wagtaildocs	0004_capitalizeverbose	2025-09-30 04:02:52.972316+00
170	wagtaildocs	0005_document_collection	2025-09-30 04:02:52.997887+00
171	wagtaildocs	0006_copy_document_permissions_to_collections	2025-09-30 04:02:53.035188+00
172	wagtaildocs	0005_alter_uploaded_by_user_on_delete_action	2025-09-30 04:02:53.056849+00
173	wagtaildocs	0007_merge	2025-09-30 04:02:53.059399+00
174	wagtaildocs	0008_document_file_size	2025-09-30 04:02:53.074406+00
175	wagtaildocs	0009_document_verbose_name_plural	2025-09-30 04:02:53.089001+00
176	wagtaildocs	0010_document_file_hash	2025-09-30 04:02:53.107086+00
177	wagtaildocs	0011_add_choose_permissions	2025-09-30 04:02:53.181752+00
178	wagtaildocs	0012_uploadeddocument	2025-09-30 04:02:53.206848+00
179	wagtailembeds	0001_initial	2025-09-30 04:02:53.214958+00
180	wagtailembeds	0002_add_verbose_names	2025-09-30 04:02:53.219298+00
181	wagtailembeds	0003_capitalizeverbose	2025-09-30 04:02:53.223509+00
182	wagtailembeds	0004_embed_verbose_name_plural	2025-09-30 04:02:53.228131+00
183	wagtailembeds	0005_specify_thumbnail_url_max_length	2025-09-30 04:02:53.233148+00
184	wagtailembeds	0006_add_embed_hash	2025-09-30 04:02:53.238206+00
185	wagtailembeds	0007_populate_hash	2025-09-30 04:02:53.273428+00
186	wagtailembeds	0008_allow_long_urls	2025-09-30 04:02:53.291447+00
187	wagtailembeds	0009_embed_cache_until	2025-09-30 04:02:53.29794+00
188	wagtailforms	0001_initial	2025-09-30 04:02:53.323485+00
189	wagtailforms	0002_add_verbose_names	2025-09-30 04:02:53.342815+00
190	wagtailforms	0003_capitalizeverbose	2025-09-30 04:02:53.360963+00
191	wagtailforms	0004_add_verbose_name_plural	2025-09-30 04:02:53.375186+00
192	wagtailforms	0005_alter_formsubmission_form_data	2025-09-30 04:02:53.387072+00
193	wagtailimages	0001_initial	2025-09-30 04:02:53.525214+00
194	wagtailimages	0002_initial_data	2025-09-30 04:02:53.527419+00
195	wagtailimages	0003_fix_focal_point_fields	2025-09-30 04:02:53.529389+00
196	wagtailimages	0004_make_focal_point_key_not_nullable	2025-09-30 04:02:53.531511+00
197	wagtailimages	0005_make_filter_spec_unique	2025-09-30 04:02:53.533699+00
198	wagtailimages	0006_add_verbose_names	2025-09-30 04:02:53.536232+00
199	wagtailimages	0007_image_file_size	2025-09-30 04:02:53.538268+00
200	wagtailimages	0008_image_created_at_index	2025-09-30 04:02:53.540544+00
201	wagtailimages	0009_capitalizeverbose	2025-09-30 04:02:53.542705+00
202	wagtailimages	0010_change_on_delete_behaviour	2025-09-30 04:02:53.544623+00
203	wagtailimages	0011_image_collection	2025-09-30 04:02:53.546779+00
204	wagtailimages	0012_copy_image_permissions_to_collections	2025-09-30 04:02:53.548818+00
205	wagtailimages	0013_make_rendition_upload_callable	2025-09-30 04:02:53.550866+00
206	wagtailimages	0014_add_filter_spec_field	2025-09-30 04:02:53.553044+00
207	wagtailimages	0015_fill_filter_spec_field	2025-09-30 04:02:53.555392+00
208	wagtailimages	0016_deprecate_rendition_filter_relation	2025-09-30 04:02:53.557559+00
209	wagtailimages	0017_reduce_focal_point_key_max_length	2025-09-30 04:02:53.559535+00
210	wagtailimages	0018_remove_rendition_filter	2025-09-30 04:02:53.565321+00
211	wagtailimages	0019_delete_filter	2025-09-30 04:02:53.567612+00
212	wagtailimages	0020_add-verbose-name	2025-09-30 04:02:53.569626+00
213	wagtailimages	0021_image_file_hash	2025-09-30 04:02:53.57175+00
214	wagtailimages	0022_uploadedimage	2025-09-30 04:02:53.598652+00
215	wagtailimages	0023_add_choose_permissions	2025-09-30 04:02:53.791535+00
216	wagtailimages	0024_index_image_file_hash	2025-09-30 04:02:53.812455+00
217	wagtailimages	0025_alter_image_file_alter_rendition_file	2025-09-30 04:02:53.83443+00
218	wagtailredirects	0001_initial	2025-09-30 04:02:53.86875+00
219	wagtailredirects	0002_add_verbose_names	2025-09-30 04:02:53.904147+00
220	wagtailredirects	0003_make_site_field_editable	2025-09-30 04:02:53.929059+00
221	wagtailredirects	0004_set_unique_on_path_and_site	2025-09-30 04:02:53.958507+00
222	wagtailredirects	0005_capitalizeverbose	2025-09-30 04:02:54.054409+00
223	wagtailredirects	0006_redirect_increase_max_length	2025-09-30 04:02:54.065934+00
224	wagtailredirects	0007_add_autocreate_fields	2025-09-30 04:02:54.096841+00
225	wagtailredirects	0008_add_verbose_name_plural	2025-09-30 04:02:54.106711+00
226	wagtailsearch	0001_initial	2025-09-30 04:02:54.167875+00
227	wagtailsearch	0002_add_verbose_names	2025-09-30 04:02:54.216838+00
228	wagtailsearch	0003_remove_editors_pick	2025-09-30 04:02:54.219792+00
229	wagtailsearch	0004_querydailyhits_verbose_name_plural	2025-09-30 04:02:54.224215+00
230	wagtailsearch	0005_create_indexentry	2025-09-30 04:02:54.263959+00
231	wagtailsearch	0006_customise_indexentry	2025-09-30 04:02:54.318916+00
232	wagtailsearch	0007_delete_editorspick	2025-09-30 04:02:54.323928+00
233	wagtailusers	0001_initial	2025-09-30 04:02:54.355539+00
234	wagtailusers	0002_add_verbose_name_on_userprofile	2025-09-30 04:02:54.396345+00
235	wagtailusers	0003_add_verbose_names	2025-09-30 04:02:54.417605+00
236	wagtailusers	0004_capitalizeverbose	2025-09-30 04:02:54.478761+00
237	wagtailusers	0005_make_related_name_wagtail_specific	2025-09-30 04:02:54.511973+00
238	wagtailusers	0006_userprofile_prefered_language	2025-09-30 04:02:54.528832+00
239	wagtailusers	0007_userprofile_current_time_zone	2025-09-30 04:02:54.546766+00
240	wagtailusers	0008_userprofile_avatar	2025-09-30 04:02:54.563661+00
241	wagtailusers	0009_userprofile_verbose_name_plural	2025-09-30 04:02:54.579298+00
242	wagtailusers	0010_userprofile_updated_comments_notifications	2025-09-30 04:02:54.595968+00
243	wagtailusers	0011_userprofile_dismissibles	2025-09-30 04:02:54.614921+00
244	wagtailusers	0012_userprofile_theme	2025-09-30 04:02:54.637783+00
245	wagtailimages	0001_squashed_0021	2025-09-30 04:02:54.64367+00
246	wagtailcore	0001_squashed_0016_change_page_url_path_to_text_field	2025-09-30 04:02:54.647959+00
247	pages	0001_initial	2025-09-30 04:20:41.501848+00
250	business	0001_initial	2025-09-30 11:42:39.499203+00
251	business	0002_auto_20250930_1301	2025-09-30 13:02:56.352504+00
252	users	0002_add_is_staff_field	2025-10-11 22:22:51.801588+00
253	users	0003_add_is_admin_approved_field	2025-10-11 22:23:05.041623+00
254	users	0004_alter_user_options	2025-10-11 22:23:05.063149+00
255	business	0003_employees_remove_activityrevision_activity_and_more	2025-10-11 22:38:42.192863+00
256	users	0005_auto_20251011_2241	2025-10-11 22:41:23.436824+00
257	pages	0002_alter_activitypage_options_remove_activitypage_date_and_more	2025-10-12 23:38:26.217867+00
258	pages	0003_alter_activitypage_activity_type	2025-10-12 23:40:28.440673+00
259	pages	0004_activitypage_activity_id_and_more	2025-10-12 23:50:05.515516+00
260	pages	0005_remove_staticpage_body_staticpage_content_and_more	2025-10-13 03:49:01.257036+00
261	pages	0006_alter_staticpage_options	2025-10-13 03:49:01.271843+00
262	pages	0007_alter_activitypage_options_alter_homepage_options_and_more	2025-10-13 04:13:37.53423+00
263	pages	0008_activitypage_content_en_activitypage_summary_en_and_more	2025-10-16 18:48:25.92087+00
264	taggit	0006_rename_taggeditem_content_type_object_id_taggit_tagg_content_8fc721_idx	2025-10-21 07:33:11.734203+00
265	wagtailadmin	0004_editingsession	2025-10-21 07:33:11.799866+00
266	wagtailadmin	0005_editingsession_is_editing	2025-10-21 07:33:11.827954+00
267	wagtailcore	0090_remove_grouppagepermission_permission_type	2025-10-21 07:33:11.918598+00
268	wagtailcore	0091_remove_revision_submitted_for_moderation	2025-10-21 07:33:11.944329+00
269	wagtailcore	0092_alter_collectionviewrestriction_password_and_more	2025-10-21 07:33:11.997067+00
270	wagtailcore	0093_uploadedfile	2025-10-21 07:33:12.044657+00
271	wagtailcore	0094_alter_page_locale	2025-10-21 07:33:12.087095+00
272	wagtailcore	0095_groupsitepermission	2025-10-21 07:33:12.131151+00
273	wagtaildocs	0013_delete_uploadeddocument	2025-10-21 07:33:12.135035+00
274	wagtaildocs	0014_alter_document_file_size	2025-10-21 07:33:12.160144+00
275	wagtailimages	0026_delete_uploadedimage	2025-10-21 07:33:12.164583+00
276	wagtailimages	0027_image_description	2025-10-21 07:33:12.194664+00
277	wagtailsearch	0008_remove_query_and_querydailyhits_models	2025-10-21 07:33:12.209764+00
278	wagtailsearch	0009_remove_ngram_autocomplete	2025-10-21 07:33:12.211656+00
279	wagtailusers	0013_userprofile_density	2025-10-21 07:33:12.230279+00
280	wagtailusers	0014_userprofile_contrast	2025-10-21 07:33:12.249623+00
281	wagtailusers	0015_userprofile_keyboard_shortcuts	2025-10-21 07:33:12.272584+00
\.


--
-- Data for Name: django_session; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.django_session (session_key, session_data, expire_date) FROM stdin;
u0wu8vxmo3zkp50yk2swphbxeg75icw9	.eJztVttu4zYQ_RcD0kvCQLzowgB6sNdeIMUmWeTSLVoUAkUObTayZEi0E6fov5eSFa-ySoD2pcCiCwgEec7McDQXkn9OMrG1q2zbQJ0ZNTmf4MnpEMuFfICyJURRtPCZkLLalvask-np5mzqVlBaI4U1VTnrtV6ZWolm5ewQkSiIMUm4ZApzRiWlOA5jiEJOIx6xREnBAhGJhMacJiFEMgSsgOYxdYqt0Qaaxm2TwdPG1PvJeXA6eRRLK0yBNjXsDDwiTCbnv01ktV47t7Kyskb3zjVpVfqyqfXaKFXAo6jBVs7d9IvhN9clvvx59cev-sIUn-f3Nr5ekPVsfz3_SeLm7hnq-80uefxgH6Jw_lzJm722X4o5KW_v6Se_hCeb-tbYAlJvEXkz5s1m3iL0kqk3TbAvpDU7Y_eZ3W8g1Vu7rcFvrKhtpoSFlAQkRBgjzE9w7NFpwHwXxTHHWy7wi-rwQ-lCravSVqVHPpxMZ76sGpvi4MyJyGrXJnYtls6C32zXa1HvUweX1oUFdZlM2XEdIAUFWFDpAKpqBXUaDJDO_c7oADQqTQQwibFCkZIhYphhxLXMEeWR5ERTLgM90NiJYtu69YLg8e643x0PkG5360Kd5S4CDwPGuRASIKFONIoFOBdUzpAIZYJi4DHJRSJpKAcanQuoNZZ68cwjpDPZuIkLsRfODuAD7HuEkPBRVVG7Ih_c2GoeqXHKu0nkJWE7mS68Gf8h8x_JHDPkquWYoW3Z2H0B6sgq2NjVgQ4OiCkLU8JtK3YjyiUMaiGcH0Tac87u32Ndt4oedcUTz9vvteal2HwjMKpI7dZZY54hLUQ9aLMXXhRmWbYnWyrdAPVRgIx7iPQ9RAZI10MrEMqUywHsGkgnSUiUVgioJohxrpCgmqGYhgEPKCYs1gONQw938efe9GObGhfJJPYWbkk87lLjMpV4ydfzg45dpL2LdIC81-a09ZIl7u4AHiBGKUNMa4oEiygiQnLOchk7XwcaP9r8_yzzfR4FdHQUrEGZ7XokMDoL-ms-c08a2DnoRcMB_Y2Ph9D40j-g39z7B_CdrjyQbWPqiDLNOcojxhETgqCcMYK0DnMSiSgPMXmt9O97k-roib_dm93_dsPJaPyn8PdZL8NgvlcyQ5mvVVOAtn4DVXZ4uLqpqOUqU9DI2my6B6bfv6MbdHd9N_2Ufby-ubztSqOHL64u7i7eIi4vrrKr-8s3iOkvA8JfVllhdpAJ94DuXvXddHKK4wgHSZDw8IxHPCA4-v2vvwFhI6j3:1vBJaZ:lHInn4Egz6uZo9MnF-JRIjfZyvzi8eWp0t3falhcx-Y	2025-11-04 21:08:15.98635+00
xjfe8spaeqwzzf6fidokq7mr4vwni0m9	.eJztVltv2zYU_i8GpJeEgXiTxAB6sNMEy9YkXZICLYZBoMhDW4suhkQ7cYf991Gy4ipVAmwvA4oVMGjy-845PDoXkn_OUrmxq3TTQpPmenY6w7PjMZZJ9QBVR8ii6OATqVS9qexJLzPQ7cncraCyuZI2r6vFoPXC1Eq2K2eHyFhDhEksFNNYMKooxRGPIOSChiJksVaSBTKUMY0EjTmEigPWQLOIOsXOaAtt67ZJ4WmdN7vZaXA8e5RLK_MCrRvY5vCIMJmd_jZTdVk6t9KqtrkZnGuTuvJV25gy17qAR9mArZ27yfaCxzS--KMU7-9tXd7e_brCq3dVdA8P9e0XJcj13Yo-fvykPpx9_vknkuFLef2LWFzcbM2H5upz7lfwZBPf5raAxDsPvQXzFgvvnHvx3JvH2JfK5tvc7lK7W0NiNnbTgN9a2dhUSwsJCQhHGCMsjnDk0XnAfBfFKSc6LvCLev9Bybku68rWlUfOjuYLX9WtTXDg_rddVku5dOp-uylL2ewSB1fWxQT1aUzYYR0gDQVY0MkIqhsNTRKMkN733ugIzHUSS2AKY41CrThimGEkjMoQFaELnaFCBWaksZXFpnPrGcHT3fGwOx4h_e7WxTnN3Oc_jBjnAidAuIkNiiQ4F3TGkOQqRhGIiGQyVpSrkUbvAuqMJV608AjpTbZu4uLr8cUefIDdgBDCH3Uddity5sZO80BN891PQi_m3WR-7i3ED5n_SOaQIVcthwxtqtbuCtAHVsParvZ0sEfyqsgruOvEbmW1hFEt8Hd7ke6Qs7u3WNeqckBd8UTvut9LzSu5_kZgUpHGrdM2_wJJIZtRmz3zssiXVXesJcoN0BwEyLSHyNBDZIT0PbQCqfNqOYJdA5k45kQbjYAagpgQGklqGIooD0RAMWGRGWnse7iPv_DmF11qXCTjyDt3S-IJlxqXqdiLv54fdOoiHVykI-StNqedlyx2FweIADFKGWLGUCRZSBGRSgiWqcj5OtL40eb_Z5nv8yigk6OgBJ1vyonA5CwYrvnUvWdg66BnDQcMNz4eQ9NLf49-c-_vwTe6ck92jWlCyowQKAuZQExKgjLGCDKGZySUYcYxean073uTmvBJvN6b_ff2w9Fk_Kfw91kv42C-VTJjma9VU4Cxfgt1un-1uqls1CrV0KomX_evS394RLfo_uZ-_j69uLm9uutLY4Avry_vL18jri6v0-uPV68Q808jwl_WaZFvIZXu9dw_6fvp7BhHYRDyMIijk1BEHP_-198Ue6bh:1v9X4p:211QVyMxYV16EFOCMCYVEeKAwogUBng1MaJ6K6Jj8sY	2025-10-30 23:08:07.715882+00
\.


--
-- Data for Name: django_site; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.django_site (id, domain, name) FROM stdin;
1	example.com	Holy Marriage Backend
\.


--
-- Data for Name: employees; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.employees (id, email, password_hash, name, role, is_active, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: manual_actions; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.manual_actions (id, admin_id, target_client_id, action_type, details, created_at) FROM stdin;
\.


--
-- Data for Name: membership; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.membership (id, client_id, level, start_date, end_date, is_active, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: mfa_authenticator; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.mfa_authenticator (id, type, data, user_id, created_at, last_used_at) FROM stdin;
\.


--
-- Data for Name: notes; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.notes (id, user_id, client_id, title, content, tags, is_deleted, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: page_revisions; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.page_revisions (id, page_id, editor_id, message, content_json, html, css, js, created_at) FROM stdin;
\.


--
-- Data for Name: pages; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.pages (id, slug, title, summary, status, cover_image_url, seo_title, seo_description, template_key, current_revision_id, created_by, reviewed_by, published_at, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: pages_activitypage; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.pages_activitypage (page_ptr_id, location, activity_type, content, cost, cover_image_id, end_date, start_date, summary, activity_id, content_en, summary_en) FROM stdin;
6	Edmonton, AB	future	[{"id": "849af8c9-7d98-405e-8961-5f255195057d", "type": "text_block", "value": {"text": "<p data-block-key=\\"ovlpz\\">test test test test</p>", "alignment": "left", "font_size": "medium"}}, {"id": "0d708fad-e841-422e-86af-fcb0578d3ac2", "type": "heading", "value": "title2"}, {"id": "89ec21fb-3b3f-4f4c-beca-e67ce9588f96", "type": "image", "value": 1}, {"id": "fc11935b-35db-4cab-b5d6-a45ea7b1083a", "type": "text_block", "value": {"text": "<p data-block-key=\\"ovlpz\\">some erkwtm wietkwr tiwet wtwt itrfvwetwtwtertvv tertingh irhjhnken rtweubwebkwgbwg greb ruthwt iyjndf ietrw </p>", "alignment": "left", "font_size": "medium"}}]	0.00	1	2025-10-12 20:00:00+00	2025-10-12 18:00:00+00			""	
11	Edmonton, AB	future	[{"id": "902b3cdf-86a7-46b7-9fed-9b1ec008dc07", "type": "text_block", "value": {"text": "<p data-block-key=\\"0ld83\\">一些活动内容一些活动内容一些活动内容一些活动内容一些活动内容一些活动内容一些活动内容一些活动内容一些活动内容一些活动内容一些活动内容一些活动内容一些活动内容一些活动内容一些活动内容一些活动内容</p>", "alignment": "left", "font_size": "medium"}}]	20.00	\N	2025-10-16 15:00:00+00	2025-10-16 12:00:00+00		ACT_20251016191101_d07704c0	[{"id": "876fd52f-9a75-4c96-9055-2fc232a599f1", "type": "text_block", "value": {"text": "<p data-block-key=\\"jnjd8\\">event event event event event event event event event event event event event event event event </p>", "alignment": "center", "font_size": "medium"}}]	event
10	Edmonton, AB	future	[{"id": "81c7e04e-3ac8-428e-96af-bfe1b6872638", "type": "text_block", "value": {"text": "<p data-block-key=\\"i35xd\\">活动内容活动内容活动内容活动内容活动内容活动内容活动内容活动内容活动内容活动内容活动内容活动内容活动内容活动内容活动内容活动内容</p>", "alignment": "left", "font_size": "medium"}}]	20.00	\N	2025-10-17 15:00:00+00	2025-10-17 14:00:00+00		ACT_20251016190050_73396d11	[{"id": "e5658e2a-9b1c-47d4-bdba-3a3a08b2b34e", "type": "text_block", "value": {"text": "<p data-block-key=\\"6jco2\\">event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event </p>", "alignment": "center", "font_size": "large"}}]	event
12	Edmonton, AB	future	[{"id": "8ae4c11d-6dc5-4141-9fcb-396c92f39c0f", "type": "image", "value": 2}, {"id": "52e25f8f-7ae5-4db4-a5c8-7e972ba8c35c", "type": "text_block", "value": {"text": "<p data-block-key=\\"5wdo6\\">活动内容活动内容活动内容活动内容活动内容活动内容活动内容活动内容活动内容活动内容活动内容</p>", "alignment": "center", "font_size": "large"}}, {"id": "f8852dfd-e3f2-499d-a3f4-73509031247f", "type": "heading", "value": "副标题一"}, {"id": "484d1e90-4334-4ff3-a463-2ac994bc7090", "type": "text_block", "value": {"text": "<p data-block-key=\\"5wdo6\\">活动内容活动内容活动内容活动内容活动内容活动内容活动内容活动内容活动内容活动内容活动内容活动内容</p>", "alignment": "center", "font_size": "medium"}}]	10.00	2	2025-11-19 19:00:00+00	2025-11-19 17:04:00+00		ACT_20251016230648_176720a9	[{"id": "4f634f99-b649-4aa2-b442-ff5b26a6b512", "type": "text_block", "value": {"text": "<p data-block-key=\\"3f6x9\\">eventevent event event eventevent event event eventevent event event</p>", "alignment": "left", "font_size": "medium"}}]	event
\.


--
-- Data for Name: pages_contentmodule; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.pages_contentmodule (id, title, content, is_active, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: pages_homepage; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.pages_homepage (page_ptr_id, body, hero_title, hero_subtitle, hero_image_id) FROM stdin;
\.


--
-- Data for Name: pages_staticpage; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.pages_staticpage (page_ptr_id, content, cover_image_id, summary, content_en, summary_en) FROM stdin;
7	[{"id": "5f71ae5b-9d0d-4e0a-b3be-80c02ddb42d5", "type": "text_block", "value": {"text": "<p data-block-key=\\"gxkf1\\">about our company</p><p data-block-key=\\"cc898\\">phone:11111111</p><p data-block-key=\\"5jbcj\\">email:test@test.com</p>", "alignment": "center", "font_size": "medium"}}]	\N	About us	""	
\.


--
-- Data for Name: payments; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.payments (id, client_id, activity_id, amount, payment_method, status, provider_txn_id, created_at) FROM stdin;
\.


--
-- Data for Name: question_options; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.question_options (id, question_id, order_index, label, value, is_active, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: questionnaire_sections; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.questionnaire_sections (id, questionnaire_id, key, name, cn_name, order_index, is_active, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: questionnaires; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.questionnaires (id, name, cn_name, description, is_active, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: questions; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.questions (id, questionnaire_id, section_id, order_index, prompt, type, is_required, placeholder, config, is_active, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: socialaccount_socialaccount; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.socialaccount_socialaccount (id, provider, uid, last_login, date_joined, extra_data, user_id) FROM stdin;
\.


--
-- Data for Name: socialaccount_socialapp; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.socialaccount_socialapp (id, provider, name, client_id, secret, key, provider_id, settings) FROM stdin;
\.


--
-- Data for Name: socialaccount_socialapp_sites; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.socialaccount_socialapp_sites (id, socialapp_id, site_id) FROM stdin;
\.


--
-- Data for Name: socialaccount_socialtoken; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.socialaccount_socialtoken (id, token, token_secret, expires_at, account_id, app_id) FROM stdin;
\.


--
-- Data for Name: taggit_tag; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.taggit_tag (id, name, slug) FROM stdin;
\.


--
-- Data for Name: taggit_taggeditem; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.taggit_taggeditem (id, object_id, content_type_id, tag_id) FROM stdin;
\.


--
-- Data for Name: user_questionnaire_status; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.user_questionnaire_status (id, client_id, questionnaire_id, section_id, status, next_unanswered_order, progress_pct, created_at, updated_at) FROM stdin;
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.users (id, password, last_login, is_superuser, email, is_active, date_joined, name, created_at, updated_at, is_staff, is_admin_approved) FROM stdin;
2	argon2$argon2id$v=19$m=102400,t=2,p=8$NzJsblhCOW1PWnBVWHd0MVdCN1FveQ$Qle5Emx4mvdxUcoHzHXjx4luPKPH4Xs9paKMSzaVzF4	\N	f	staff1@holybird.com	t	2025-10-11 21:52:42.889222+00	Staff User 1	2025-10-11 21:52:42.930266+00	2025-10-11 21:52:42.930272+00	t	f
3	argon2$argon2id$v=19$m=102400,t=2,p=8$RldPZnpzckxlNHJYekE5bkVmclFyNg$ok1NrcEtGP7vQIBU4xOJlxH24MJyn0EE7LGWjql8Kmw	\N	f	staff2@holybird.com	t	2025-10-11 21:52:42.932546+00	Staff User 2	2025-10-11 21:52:42.981619+00	2025-10-11 21:52:42.981625+00	t	f
6	argon2$argon2id$v=19$m=102400,t=2,p=8$d1RHbE5nc1Y5ZHhWNEpEaE1oZlRqOA$cegiqvySRnPz1aEwPq0RT7MMLxaJkiDuu/XMZEhvEX8	\N	f	test1760221461@example.com	t	2025-10-11 22:24:21.427151+00	Test User	2025-10-11 22:24:21.479741+00	2025-10-11 22:24:21.580374+00	t	t
7	argon2$argon2id$v=19$m=102400,t=2,p=8$QTV5cFVzNkFkRVN3cVZmSTlRa0VPSQ$SW0Ekdeu0NM28WCS6NIhqSi8e27HC/H7TZ9CsgNwYeU	\N	f	test1760221503@example.com	t	2025-10-11 22:25:03.755121+00	Test User	2025-10-11 22:25:03.802929+00	2025-10-11 22:25:03.916116+00	t	t
4	argon2$argon2id$v=19$m=102400,t=2,p=8$ckZxbENlM2RFMm45dktjOGg3R29sdw$BMJ1GWuK/wKhq2FsxtMTq+zYobkhVUyGqsFFzoynBc8	\N	f	test@example.com	t	2025-10-11 22:23:19.907302+00	Test User	2025-10-11 22:23:19.95413+00	2025-10-11 23:11:21.20269+00	t	f
9	argon2$argon2id$v=19$m=102400,t=2,p=8$dG5TVVdlbnpYTGFRVW10WERBcTh2RA$SQJFZjErsuRB15wrfFMNohoLQSO2yC01ByAGJ2pvDPo	2025-10-13 04:15:03.883111+00	f	test1@test.com	t	2025-10-11 23:03:35.514212+00		2025-10-11 23:03:35.555697+00	2025-10-13 04:15:03.824825+00	t	t
11	argon2$argon2id$v=19$m=102400,t=2,p=8$Y1FjYTlYTnFqYndaRzlwUXZiaVZmSA$yLE2mp6gk++3On7x5MrksmEU67o3mrDuDApIKxR3zXU	2025-10-16 22:53:12.62167+00	f	test2@test.com	t	2025-10-16 22:53:12.467678+00		2025-10-16 22:53:12.565418+00	2025-10-16 22:55:15.61114+00	t	t
1	argon2$argon2id$v=19$m=102400,t=2,p=8$WnZ3SWF4UFVqWW5zTkdKQUluY0FxQw$6NkVbDD9S7qIYl2KMD51H8/KCuM+fiuceF5gnTY0Dtc	2025-10-21 21:07:08.298151+00	t	globalyy2020@gmail.com	t	2025-10-11 21:52:42.833173+00	Admin User	2025-10-11 21:52:42.885446+00	2025-10-21 21:07:08.145002+00	t	t
8	argon2$argon2id$v=19$m=102400,t=2,p=8$a3BDbnNOTmNXSlQ4YTJXVGlGZVBNMQ$6X/eeIvQ1hB3T6kJfgc8oonZ+wqO84iLfku7f+cT90U	2025-10-11 23:47:14.59535+00	f	test@test.com	t	2025-10-11 22:36:43.829081+00		2025-10-11 22:36:43.871437+00	2025-10-11 23:47:14.505081+00	f	f
\.


--
-- Data for Name: users_groups; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.users_groups (id, user_id, group_id) FROM stdin;
3	9	2
4	11	2
\.


--
-- Data for Name: users_permissions; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.users_permissions (id, user_id, permission_id) FROM stdin;
\.


--
-- Data for Name: wagtailadmin_admin; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailadmin_admin (id) FROM stdin;
\.


--
-- Data for Name: wagtailadmin_editingsession; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailadmin_editingsession (id, object_id, last_seen_at, content_type_id, user_id, is_editing) FROM stdin;
\.


--
-- Data for Name: wagtailcore_collection; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_collection (id, path, depth, numchild, name) FROM stdin;
1	0001	1	0	Root
\.


--
-- Data for Name: wagtailcore_collectionviewrestriction; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_collectionviewrestriction (id, restriction_type, password, collection_id) FROM stdin;
\.


--
-- Data for Name: wagtailcore_collectionviewrestriction_groups; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_collectionviewrestriction_groups (id, collectionviewrestriction_id, group_id) FROM stdin;
\.


--
-- Data for Name: wagtailcore_comment; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_comment (id, text, contentpath, "position", created_at, updated_at, resolved_at, page_id, resolved_by_id, revision_created_id, user_id) FROM stdin;
\.


--
-- Data for Name: wagtailcore_commentreply; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_commentreply (id, text, created_at, updated_at, comment_id, user_id) FROM stdin;
\.


--
-- Data for Name: wagtailcore_groupapprovaltask; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_groupapprovaltask (task_ptr_id) FROM stdin;
1
\.


--
-- Data for Name: wagtailcore_groupapprovaltask_groups; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_groupapprovaltask_groups (id, groupapprovaltask_id, group_id) FROM stdin;
1	1	1
\.


--
-- Data for Name: wagtailcore_groupcollectionpermission; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_groupcollectionpermission (id, collection_id, group_id, permission_id) FROM stdin;
1	1	1	186
2	1	2	186
3	1	1	187
4	1	2	187
5	1	1	189
6	1	2	189
7	1	1	190
8	1	2	190
9	1	1	191
10	1	2	191
11	1	1	193
12	1	2	193
\.


--
-- Data for Name: wagtailcore_grouppagepermission; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_grouppagepermission (id, group_id, page_id, permission_id) FROM stdin;
1	1	1	118
2	1	1	119
3	1	1	124
4	2	1	118
5	2	1	119
6	1	1	123
7	1	1	125
\.


--
-- Data for Name: wagtailcore_groupsitepermission; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_groupsitepermission (id, group_id, permission_id, site_id) FROM stdin;
\.


--
-- Data for Name: wagtailcore_locale; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_locale (id, language_code) FROM stdin;
1	en
\.


--
-- Data for Name: wagtailcore_modellogentry; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_modellogentry (id, label, action, data, "timestamp", content_changed, deleted, object_id, content_type_id, user_id, uuid, revision_id) FROM stdin;
\.


--
-- Data for Name: wagtailcore_page; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_page (id, path, depth, numchild, title, slug, live, has_unpublished_changes, url_path, seo_title, show_in_menus, search_description, go_live_at, expire_at, expired, content_type_id, owner_id, locked, latest_revision_created_at, first_published_at, live_revision_id, last_published_at, draft_title, locked_at, locked_by_id, translation_key, locale_id, alias_of_id, latest_revision_id) FROM stdin;
10	000100010003	3	0	test2	ACT_20251016190050_73396d11	t	f	/home/ACT_20251016190050_73396d11/		f		\N	\N	f	66	1	f	2025-10-16 19:00:50.437739+00	2025-10-16 19:01:30.739597+00	11	2025-10-16 19:01:30.739597+00	test2	\N	\N	38f1bff0-3a3b-4409-9564-0ea8596b1928	1	\N	11
1	0001	1	1	Root	root	t	f	/		f		\N	\N	f	23	\N	f	\N	\N	\N	\N	Root	\N	\N	4c6d2b96-a12c-43d6-afc8-c2e1c7176fb9	1	\N	\N
7	000100010002	3	0	About	about	f	t	/home/about/		f		\N	\N	f	67	1	f	2025-10-13 04:03:37.272105+00	\N	\N	\N	About	\N	\N	94240767-8dc1-496d-a2ba-25a80dc5c8d4	1	\N	6
6	000100010001	3	0	test	test	f	t	/home/test/		f		\N	\N	f	66	1	f	2025-10-13 03:59:57.635824+00	2025-10-13 04:00:32.17486+00	\N	2025-10-13 04:00:32.17486+00	test	\N	\N	da2fc883-591c-4b99-89df-b176f06c8d37	1	\N	5
11	000100010004	3	0	test3	ACT_20251016191101_d07704c0	t	f	/home/ACT_20251016191101_d07704c0/		f		\N	\N	f	66	1	f	2025-10-16 19:11:01.27153+00	2025-10-16 19:11:10.745399+00	12	2025-10-16 19:11:10.745399+00	test3	\N	\N	ffb4ed68-536f-4133-be55-7474d538f551	1	\N	12
2	00010001	2	5	Welcome to your new Wagtail site!	home	t	t	/home/		f		\N	\N	f	23	\N	f	2025-10-13 04:04:20.825904+00	\N	\N	\N	home	\N	\N	47fdc6df-e0dd-4199-a87f-8f4f1563f65f	1	\N	7
12	000100010005	3	0	活动1	ACT_20251016230648_176720a9	t	f	/home/ACT_20251016230648_176720a9/		f		\N	\N	f	66	1	f	2025-10-16 23:08:05.458994+00	2025-10-16 23:08:41.870794+00	15	2025-10-16 23:08:41.870794+00	活动1	\N	\N	e9a3c7af-a986-42bc-b403-8a197d4cd76e	1	\N	15
\.


--
-- Data for Name: wagtailcore_pagelogentry; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_pagelogentry (id, label, action, data, "timestamp", content_changed, deleted, content_type_id, page_id, revision_id, user_id, uuid) FROM stdin;
1	Welcome to your new Wagtail site!	wagtail.edit	{}	2025-10-12 23:16:12.743971+00	t	f	23	2	1	1	f167b5c5-d223-4bce-ae81-769ce0f7070c
2	大标题	wagtail.create	{}	2025-10-12 23:54:01.050781+00	t	f	66	4	\N	1	40d0c21f-5ca6-4c05-bd2a-a058c3332d90
3	大标题	wagtail.edit	{}	2025-10-12 23:54:01.085082+00	t	f	66	4	2	1	40d0c21f-5ca6-4c05-bd2a-a058c3332d90
4	大标题	wagtail.edit	{}	2025-10-13 00:51:52.443968+00	t	f	66	4	3	1	098a86a5-22ec-4135-82e2-331f31c0e8e1
5	About	wagtail.create	{}	2025-10-13 03:51:07.191066+00	t	f	67	5	\N	1	4b3c17d0-472e-4b70-80cc-28477c5d6d7f
6	About	wagtail.edit	{}	2025-10-13 03:51:07.225256+00	t	f	67	5	4	1	4b3c17d0-472e-4b70-80cc-28477c5d6d7f
7	About	wagtail.publish	{}	2025-10-13 03:54:01.5804+00	t	f	67	5	4	1	b22bdf63-0574-44f4-a039-7fbf959086e2
8	大标题	wagtail.delete	{}	2025-10-13 03:58:30.049039+00	f	t	66	4	\N	1	dc35d840-15d3-4dd0-9a6d-09f1e514d2c7
9	About	wagtail.delete	{}	2025-10-13 03:58:30.151845+00	f	t	67	5	\N	1	dc35d840-15d3-4dd0-9a6d-09f1e514d2c7
10	test	wagtail.create	{}	2025-10-13 03:59:57.619731+00	t	f	66	6	\N	1	4fb6da90-0693-4ca1-b691-4b917d3856f4
11	test	wagtail.edit	{}	2025-10-13 03:59:57.650823+00	t	f	66	6	5	1	4fb6da90-0693-4ca1-b691-4b917d3856f4
12	test	wagtail.publish	{}	2025-10-13 04:00:32.222724+00	t	f	66	6	5	1	4e7301d4-c542-40a9-927f-fef69342a644
13	About	wagtail.create	{}	2025-10-13 04:03:37.251621+00	t	f	67	7	\N	1	c9e9a026-bc3f-482e-9cec-77e48bdb4cc9
14	About	wagtail.edit	{}	2025-10-13 04:03:37.289604+00	t	f	67	7	6	1	c9e9a026-bc3f-482e-9cec-77e48bdb4cc9
15	home	wagtail.edit	{}	2025-10-13 04:04:20.84469+00	t	f	23	2	7	1	3be168b7-41ee-4f59-bbfe-41bc38c886f6
16	test	wagtail.unpublish	{}	2025-10-13 04:14:44.492671+00	f	f	23	6	\N	1	09590843-2739-4a0f-bd26-6c378885612a
17	test2	wagtail.create	{}	2025-10-16 18:32:31.237771+00	t	f	66	8	\N	9	17ecb05f-91b2-444a-aba7-b1198299c953
18	test2	wagtail.edit	{}	2025-10-16 18:32:31.27385+00	t	f	66	8	8	9	17ecb05f-91b2-444a-aba7-b1198299c953
19	test2	wagtail.edit	{}	2025-10-16 18:32:47.000663+00	t	f	66	8	9	9	98a1590b-42f4-4f67-aadd-56312212f84b
20	test2	wagtail.publish	{}	2025-10-16 18:34:52.748815+00	t	f	66	8	9	1	51a824d1-4cbe-411c-abe2-eae17ab2bc89
21	test2	wagtail.create	{}	2025-10-16 18:51:54.736671+00	t	f	66	9	\N	1	17a96e5b-41a4-4663-b235-6d56aa9cc8b9
22	test2	wagtail.edit	{}	2025-10-16 18:51:54.767819+00	t	f	66	9	10	1	17a96e5b-41a4-4663-b235-6d56aa9cc8b9
23	test2	wagtail.publish	{}	2025-10-16 18:55:32.382317+00	t	f	66	9	10	1	799f0e8d-ae81-446b-b396-b6cc50d3b897
24	test2	wagtail.delete	{}	2025-10-16 18:57:47.471004+00	f	t	66	8	\N	1	e6cdf18e-bd2d-4356-b080-1ad89fe8aca1
25	test2	wagtail.delete	{}	2025-10-16 18:57:52.719023+00	f	t	66	9	\N	1	42f62bb8-8105-4982-80d4-aed66493f964
26	test2	wagtail.create	{}	2025-10-16 19:00:50.422432+00	t	f	66	10	\N	1	1842372d-3ac8-4ff2-a4aa-469e2c946db7
27	test2	wagtail.edit	{}	2025-10-16 19:00:50.453504+00	t	f	66	10	11	1	1842372d-3ac8-4ff2-a4aa-469e2c946db7
28	test2	wagtail.publish	{}	2025-10-16 19:01:30.772172+00	t	f	66	10	11	1	8a402c89-5985-4c44-8505-8a1ad9fb4466
29	test3	wagtail.create	{}	2025-10-16 19:11:01.255663+00	t	f	66	11	\N	1	cfb990d7-9876-4b02-b0aa-dfe916ba010a
30	test3	wagtail.edit	{}	2025-10-16 19:11:01.286691+00	t	f	66	11	12	1	cfb990d7-9876-4b02-b0aa-dfe916ba010a
31	test3	wagtail.publish	{}	2025-10-16 19:11:10.77802+00	t	f	66	11	12	1	314fc81a-3115-4ae1-96e1-2b34c8e39d86
32	活动1	wagtail.create	{}	2025-10-16 23:06:48.09762+00	t	f	66	12	\N	1	f1be4ee2-2d09-46d3-9d64-10f48442cee9
33	活动1	wagtail.edit	{}	2025-10-16 23:06:48.131776+00	t	f	66	12	13	1	f1be4ee2-2d09-46d3-9d64-10f48442cee9
34	活动1	wagtail.edit	{}	2025-10-16 23:07:47.896895+00	t	f	66	12	14	1	e338203e-88c8-4f94-bf3b-ecb0a08c18f3
35	活动1	wagtail.edit	{}	2025-10-16 23:08:05.479555+00	t	f	66	12	15	1	f8b6c73b-ec06-4902-b320-45c2cff5c55c
36	活动1	wagtail.publish	{}	2025-10-16 23:08:41.916107+00	t	f	66	12	15	1	e6aee829-3067-4075-a394-d72b83a0ccde
\.


--
-- Data for Name: wagtailcore_pagesubscription; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_pagesubscription (id, comment_notifications, page_id, user_id) FROM stdin;
4	t	6	1
5	t	7	1
1	f	2	1
6	f	6	9
10	t	10	1
11	t	11	1
12	t	12	1
\.


--
-- Data for Name: wagtailcore_pageviewrestriction; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_pageviewrestriction (id, password, page_id, restriction_type) FROM stdin;
\.


--
-- Data for Name: wagtailcore_pageviewrestriction_groups; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_pageviewrestriction_groups (id, pageviewrestriction_id, group_id) FROM stdin;
\.


--
-- Data for Name: wagtailcore_referenceindex; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_referenceindex (id, object_id, to_object_id, model_path, content_path, content_path_hash, base_content_type_id, content_type_id, to_content_type_id) FROM stdin;
1	1	1	collection	collection	b40b1263-e929-57f2-a7f8-9dbce56b887b	48	48	30
5	6	1	cover_image	cover_image	5c6e54b5-3590-5522-aa22-9757390b726e	23	66	48
6	6	1	content.image	content.89ec21fb-3b3f-4f4c-beca-e67ce9588f96	0898bd20-e6cf-505d-b273-123818c58251	23	66	48
7	2	1	collection	collection	b40b1263-e929-57f2-a7f8-9dbce56b887b	48	48	30
8	12	2	cover_image	cover_image	5c6e54b5-3590-5522-aa22-9757390b726e	23	66	48
9	12	2	content.image	content.8ae4c11d-6dc5-4141-9fcb-396c92f39c0f	ef8b0584-2f0c-5d30-b83d-f5c32acfb852	23	66	48
\.


--
-- Data for Name: wagtailcore_revision; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_revision (id, created_at, content, approved_go_live_at, object_id, user_id, content_type_id, base_content_type_id, object_str) FROM stdin;
1	2025-10-12 23:16:12.698177+00	{"pk": 2, "live": true, "path": "00010001", "slug": "home", "depth": 2, "owner": null, "title": "Welcome to your new Wagtail site!", "locale": 1, "locked": false, "expired": false, "alias_of": null, "numchild": 0, "url_path": "/home/", "expire_at": null, "locked_at": null, "locked_by": null, "seo_title": "", "go_live_at": null, "draft_title": "Welcome to your new Wagtail site!", "content_type": 23, "live_revision": null, "show_in_menus": false, "latest_revision": null, "translation_key": "47fdc6df-e0dd-4199-a87f-8f4f1563f65f", "last_published_at": null, "first_published_at": null, "search_description": "", "wagtail_admin_comments": [], "has_unpublished_changes": false, "latest_revision_created_at": null}	\N	2	1	23	23	Welcome to your new Wagtail site!
5	2025-10-13 03:59:57.635824+00	{"pk": 6, "cost": "0", "live": false, "path": "000100010001", "slug": "test", "depth": 3, "owner": 1, "title": "test", "locale": 1, "locked": false, "content": "[{\\"type\\": \\"text_block\\", \\"value\\": {\\"text\\": \\"<p data-block-key=\\\\\\"ovlpz\\\\\\">test test test test</p>\\", \\"font_size\\": \\"medium\\", \\"alignment\\": \\"left\\"}, \\"id\\": \\"849af8c9-7d98-405e-8961-5f255195057d\\"}, {\\"type\\": \\"heading\\", \\"value\\": \\"title2\\", \\"id\\": \\"0d708fad-e841-422e-86af-fcb0578d3ac2\\"}, {\\"type\\": \\"image\\", \\"value\\": 1, \\"id\\": \\"89ec21fb-3b3f-4f4c-beca-e67ce9588f96\\"}, {\\"type\\": \\"text_block\\", \\"value\\": {\\"text\\": \\"<p data-block-key=\\\\\\"ovlpz\\\\\\">some erkwtm wietkwr tiwet wtwt itrfvwetwtwtertvv tertingh irhjhnken rtweubwebkwgbwg greb ruthwt iyjndf ietrw </p>\\", \\"font_size\\": \\"medium\\", \\"alignment\\": \\"left\\"}, \\"id\\": \\"fc11935b-35db-4cab-b5d6-a45ea7b1083a\\"}]", "expired": false, "summary": "", "alias_of": null, "end_date": "2025-10-12T20:00:00Z", "location": "Edmonton, AB", "numchild": 0, "url_path": "/home/test/", "expire_at": null, "locked_at": null, "locked_by": null, "seo_title": "", "go_live_at": null, "start_date": "2025-10-12T18:00:00Z", "activity_id": "", "cover_image": 1, "draft_title": "test", "content_type": 66, "activity_type": "future", "live_revision": null, "show_in_menus": false, "latest_revision": null, "translation_key": "da2fc883-591c-4b99-89df-b176f06c8d37", "last_published_at": null, "first_published_at": null, "search_description": "", "wagtail_admin_comments": [], "has_unpublished_changes": false, "latest_revision_created_at": null}	\N	6	1	66	23	test
6	2025-10-13 04:03:37.272105+00	{"pk": 7, "live": false, "path": "000100010002", "slug": "about", "depth": 3, "owner": 1, "title": "About", "locale": 1, "locked": false, "content": "[{\\"type\\": \\"text_block\\", \\"value\\": {\\"text\\": \\"<p data-block-key=\\\\\\"gxkf1\\\\\\">about our company</p><p data-block-key=\\\\\\"cc898\\\\\\">phone:11111111</p><p data-block-key=\\\\\\"5jbcj\\\\\\">email:test@test.com</p>\\", \\"font_size\\": \\"medium\\", \\"alignment\\": \\"center\\"}, \\"id\\": \\"5f71ae5b-9d0d-4e0a-b3be-80c02ddb42d5\\"}]", "expired": false, "summary": "About us", "alias_of": null, "numchild": 0, "url_path": "/home/about/", "expire_at": null, "locked_at": null, "locked_by": null, "seo_title": "", "go_live_at": null, "cover_image": null, "draft_title": "About", "content_type": 67, "live_revision": null, "show_in_menus": false, "latest_revision": null, "translation_key": "94240767-8dc1-496d-a2ba-25a80dc5c8d4", "last_published_at": null, "first_published_at": null, "search_description": "", "wagtail_admin_comments": [], "has_unpublished_changes": false, "latest_revision_created_at": null}	\N	7	1	67	23	About
7	2025-10-13 04:04:20.825904+00	{"pk": 2, "live": true, "path": "00010001", "slug": "home", "depth": 2, "owner": null, "title": "home", "locale": 1, "locked": false, "expired": false, "alias_of": null, "numchild": 2, "url_path": "/home/", "expire_at": null, "locked_at": null, "locked_by": null, "seo_title": "", "go_live_at": null, "draft_title": "Welcome to your new Wagtail site!", "content_type": 23, "live_revision": null, "show_in_menus": false, "latest_revision": 1, "translation_key": "47fdc6df-e0dd-4199-a87f-8f4f1563f65f", "last_published_at": null, "first_published_at": null, "search_description": "", "wagtail_admin_comments": [], "has_unpublished_changes": true, "latest_revision_created_at": "2025-10-12T23:16:12.698Z"}	\N	2	1	23	23	home
11	2025-10-16 19:00:50.437739+00	{"pk": 10, "cost": "20", "live": false, "path": "000100010003", "slug": "ACT_20251016190050_73396d11", "depth": 3, "owner": 1, "title": "test2", "locale": 1, "locked": false, "content": "[{\\"type\\": \\"text_block\\", \\"value\\": {\\"text\\": \\"<p data-block-key=\\\\\\"i35xd\\\\\\">\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9</p>\\", \\"font_size\\": \\"medium\\", \\"alignment\\": \\"left\\"}, \\"id\\": \\"81c7e04e-3ac8-428e-96af-bfe1b6872638\\"}]", "expired": false, "summary": "", "alias_of": null, "end_date": "2025-10-17T15:00:00Z", "location": "Edmonton, AB", "numchild": 0, "url_path": "/home/ACT_20251016190050_73396d11/", "expire_at": null, "locked_at": null, "locked_by": null, "seo_title": "", "content_en": "[{\\"type\\": \\"text_block\\", \\"value\\": {\\"text\\": \\"<p data-block-key=\\\\\\"6jco2\\\\\\">event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event event </p>\\", \\"font_size\\": \\"large\\", \\"alignment\\": \\"center\\"}, \\"id\\": \\"e5658e2a-9b1c-47d4-bdba-3a3a08b2b34e\\"}]", "go_live_at": null, "start_date": "2025-10-17T14:00:00Z", "summary_en": "event", "activity_id": "ACT_20251016190050_73396d11", "cover_image": null, "draft_title": "test2", "content_type": 66, "activity_type": "future", "live_revision": null, "show_in_menus": false, "latest_revision": null, "translation_key": "38f1bff0-3a3b-4409-9564-0ea8596b1928", "last_published_at": null, "first_published_at": null, "search_description": "", "wagtail_admin_comments": [], "has_unpublished_changes": false, "latest_revision_created_at": null}	\N	10	1	66	23	test2
12	2025-10-16 19:11:01.27153+00	{"pk": 11, "cost": "20", "live": false, "path": "000100010004", "slug": "ACT_20251016191101_d07704c0", "depth": 3, "owner": 1, "title": "test3", "locale": 1, "locked": false, "content": "[{\\"type\\": \\"text_block\\", \\"value\\": {\\"text\\": \\"<p data-block-key=\\\\\\"0ld83\\\\\\">\\\\u4e00\\\\u4e9b\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u4e00\\\\u4e9b\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u4e00\\\\u4e9b\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u4e00\\\\u4e9b\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u4e00\\\\u4e9b\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u4e00\\\\u4e9b\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u4e00\\\\u4e9b\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u4e00\\\\u4e9b\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u4e00\\\\u4e9b\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u4e00\\\\u4e9b\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u4e00\\\\u4e9b\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u4e00\\\\u4e9b\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u4e00\\\\u4e9b\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u4e00\\\\u4e9b\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u4e00\\\\u4e9b\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u4e00\\\\u4e9b\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9</p>\\", \\"font_size\\": \\"medium\\", \\"alignment\\": \\"left\\"}, \\"id\\": \\"902b3cdf-86a7-46b7-9fed-9b1ec008dc07\\"}]", "expired": false, "summary": "", "alias_of": null, "end_date": "2025-10-16T15:00:00Z", "location": "Edmonton, AB", "numchild": 0, "url_path": "/home/ACT_20251016191101_d07704c0/", "expire_at": null, "locked_at": null, "locked_by": null, "seo_title": "", "content_en": "[{\\"type\\": \\"text_block\\", \\"value\\": {\\"text\\": \\"<p data-block-key=\\\\\\"jnjd8\\\\\\">event event event event event event event event event event event event event event event event </p>\\", \\"font_size\\": \\"medium\\", \\"alignment\\": \\"center\\"}, \\"id\\": \\"876fd52f-9a75-4c96-9055-2fc232a599f1\\"}]", "go_live_at": null, "start_date": "2025-10-16T12:00:00Z", "summary_en": "event", "activity_id": "ACT_20251016191101_d07704c0", "cover_image": null, "draft_title": "test3", "content_type": 66, "activity_type": "future", "live_revision": null, "show_in_menus": false, "latest_revision": null, "translation_key": "ffb4ed68-536f-4133-be55-7474d538f551", "last_published_at": null, "first_published_at": null, "search_description": "", "wagtail_admin_comments": [], "has_unpublished_changes": false, "latest_revision_created_at": null}	\N	11	1	66	23	test3
13	2025-10-16 23:06:48.114146+00	{"pk": 12, "cost": "10", "live": false, "path": "000100010005", "slug": "ACT_20251016230648_176720a9", "depth": 3, "owner": 1, "title": "活动1", "locale": 1, "locked": false, "content": "[{\\"type\\": \\"image\\", \\"value\\": 2, \\"id\\": \\"8ae4c11d-6dc5-4141-9fcb-396c92f39c0f\\"}, {\\"type\\": \\"text_block\\", \\"value\\": {\\"text\\": \\"<p data-block-key=\\\\\\"5wdo6\\\\\\">\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9</p>\\", \\"font_size\\": \\"large\\", \\"alignment\\": \\"center\\"}, \\"id\\": \\"52e25f8f-7ae5-4db4-a5c8-7e972ba8c35c\\"}, {\\"type\\": \\"heading\\", \\"value\\": \\"\\\\u526f\\\\u6807\\\\u9898\\\\u4e00\\", \\"id\\": \\"f8852dfd-e3f2-499d-a3f4-73509031247f\\"}, {\\"type\\": \\"text_block\\", \\"value\\": {\\"text\\": \\"<p data-block-key=\\\\\\"5wdo6\\\\\\">\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9</p>\\", \\"font_size\\": \\"medium\\", \\"alignment\\": \\"center\\"}, \\"id\\": \\"484d1e90-4334-4ff3-a463-2ac994bc7090\\"}]", "expired": false, "summary": "", "alias_of": null, "end_date": "2025-11-19T19:00:00Z", "location": "Edmonton, AB", "numchild": 0, "url_path": "/home/ACT_20251016230648_176720a9/", "expire_at": null, "locked_at": null, "locked_by": null, "seo_title": "", "content_en": "[]", "go_live_at": null, "start_date": "2025-11-19T17:04:00Z", "summary_en": "", "activity_id": "ACT_20251016230648_176720a9", "cover_image": 2, "draft_title": "活动1", "content_type": 66, "activity_type": "future", "live_revision": null, "show_in_menus": false, "latest_revision": null, "translation_key": "e9a3c7af-a986-42bc-b403-8a197d4cd76e", "last_published_at": null, "first_published_at": null, "search_description": "", "wagtail_admin_comments": [], "has_unpublished_changes": false, "latest_revision_created_at": null}	\N	12	1	66	23	活动1
14	2025-10-16 23:07:47.874997+00	{"pk": 12, "cost": "10", "live": false, "path": "000100010005", "slug": "ACT_20251016230648_176720a9", "depth": 3, "owner": 1, "title": "活动1", "locale": 1, "locked": false, "content": "[{\\"type\\": \\"image\\", \\"value\\": 2, \\"id\\": \\"8ae4c11d-6dc5-4141-9fcb-396c92f39c0f\\"}, {\\"type\\": \\"text_block\\", \\"value\\": {\\"text\\": \\"<p data-block-key=\\\\\\"5wdo6\\\\\\">\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9</p>\\", \\"font_size\\": \\"large\\", \\"alignment\\": \\"center\\"}, \\"id\\": \\"52e25f8f-7ae5-4db4-a5c8-7e972ba8c35c\\"}, {\\"type\\": \\"heading\\", \\"value\\": \\"\\\\u526f\\\\u6807\\\\u9898\\\\u4e00\\", \\"id\\": \\"f8852dfd-e3f2-499d-a3f4-73509031247f\\"}, {\\"type\\": \\"text_block\\", \\"value\\": {\\"text\\": \\"<p data-block-key=\\\\\\"5wdo6\\\\\\">\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9</p>\\", \\"font_size\\": \\"medium\\", \\"alignment\\": \\"center\\"}, \\"id\\": \\"484d1e90-4334-4ff3-a463-2ac994bc7090\\"}]", "expired": false, "summary": "", "alias_of": null, "end_date": "2025-11-19T19:00:00Z", "location": "Edmonton, AB", "numchild": 0, "url_path": "/home/ACT_20251016230648_176720a9/", "expire_at": null, "locked_at": null, "locked_by": null, "seo_title": "", "content_en": "[{\\"type\\": \\"text_block\\", \\"value\\": {\\"text\\": \\"<p data-block-key=\\\\\\"3f6x9\\\\\\">eventevent event event eventevent event event eventevent event event</p>\\", \\"font_size\\": \\"medium\\", \\"alignment\\": \\"left\\"}, \\"id\\": \\"4f634f99-b649-4aa2-b442-ff5b26a6b512\\"}]", "go_live_at": null, "start_date": "2025-11-19T17:04:00Z", "summary_en": "event", "activity_id": "ACT_20251016230648_176720a9", "cover_image": 2, "draft_title": "活动1", "content_type": 66, "activity_type": "future", "live_revision": null, "show_in_menus": false, "latest_revision": 13, "translation_key": "e9a3c7af-a986-42bc-b403-8a197d4cd76e", "last_published_at": null, "first_published_at": null, "search_description": "", "wagtail_admin_comments": [], "has_unpublished_changes": true, "latest_revision_created_at": "2025-10-16T23:06:48.114Z"}	\N	12	1	66	23	活动1
15	2025-10-16 23:08:05.458994+00	{"pk": 12, "cost": "10", "live": false, "path": "000100010005", "slug": "ACT_20251016230648_176720a9", "depth": 3, "owner": 1, "title": "活动1", "locale": 1, "locked": false, "content": "[{\\"type\\": \\"image\\", \\"value\\": 2, \\"id\\": \\"8ae4c11d-6dc5-4141-9fcb-396c92f39c0f\\"}, {\\"type\\": \\"text_block\\", \\"value\\": {\\"text\\": \\"<p data-block-key=\\\\\\"5wdo6\\\\\\">\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9</p>\\", \\"font_size\\": \\"large\\", \\"alignment\\": \\"center\\"}, \\"id\\": \\"52e25f8f-7ae5-4db4-a5c8-7e972ba8c35c\\"}, {\\"type\\": \\"heading\\", \\"value\\": \\"\\\\u526f\\\\u6807\\\\u9898\\\\u4e00\\", \\"id\\": \\"f8852dfd-e3f2-499d-a3f4-73509031247f\\"}, {\\"type\\": \\"text_block\\", \\"value\\": {\\"text\\": \\"<p data-block-key=\\\\\\"5wdo6\\\\\\">\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9\\\\u6d3b\\\\u52a8\\\\u5185\\\\u5bb9</p>\\", \\"font_size\\": \\"medium\\", \\"alignment\\": \\"center\\"}, \\"id\\": \\"484d1e90-4334-4ff3-a463-2ac994bc7090\\"}]", "expired": false, "summary": "", "alias_of": null, "end_date": "2025-11-19T19:00:00Z", "location": "Edmonton, AB", "numchild": 0, "url_path": "/home/ACT_20251016230648_176720a9/", "expire_at": null, "locked_at": null, "locked_by": null, "seo_title": "", "content_en": "[{\\"type\\": \\"text_block\\", \\"value\\": {\\"text\\": \\"<p data-block-key=\\\\\\"3f6x9\\\\\\">eventevent event event eventevent event event eventevent event event</p>\\", \\"font_size\\": \\"medium\\", \\"alignment\\": \\"left\\"}, \\"id\\": \\"4f634f99-b649-4aa2-b442-ff5b26a6b512\\"}]", "go_live_at": null, "start_date": "2025-11-19T17:04:00Z", "summary_en": "event", "activity_id": "ACT_20251016230648_176720a9", "cover_image": 2, "draft_title": "活动1", "content_type": 66, "activity_type": "future", "live_revision": null, "show_in_menus": false, "latest_revision": 14, "translation_key": "e9a3c7af-a986-42bc-b403-8a197d4cd76e", "last_published_at": null, "first_published_at": null, "search_description": "", "wagtail_admin_comments": [], "has_unpublished_changes": true, "latest_revision_created_at": "2025-10-16T23:07:47.874Z"}	\N	12	1	66	23	活动1
\.


--
-- Data for Name: wagtailcore_site; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_site (id, hostname, port, is_default_site, root_page_id, site_name) FROM stdin;
1	localhost	80	t	2	
\.


--
-- Data for Name: wagtailcore_task; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_task (id, name, active, content_type_id) FROM stdin;
1	Moderators approval	t	25
\.


--
-- Data for Name: wagtailcore_taskstate; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_taskstate (id, status, started_at, finished_at, content_type_id, revision_id, task_id, workflow_state_id, finished_by_id, comment) FROM stdin;
\.


--
-- Data for Name: wagtailcore_uploadedfile; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_uploadedfile (id, file, for_content_type_id, uploaded_by_user_id) FROM stdin;
\.


--
-- Data for Name: wagtailcore_workflow; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_workflow (id, name, active) FROM stdin;
1	Moderators approval	t
\.


--
-- Data for Name: wagtailcore_workflowcontenttype; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_workflowcontenttype (content_type_id, workflow_id) FROM stdin;
\.


--
-- Data for Name: wagtailcore_workflowpage; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_workflowpage (page_id, workflow_id) FROM stdin;
1	1
\.


--
-- Data for Name: wagtailcore_workflowstate; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_workflowstate (id, status, created_at, current_task_state_id, object_id, requested_by_id, workflow_id, content_type_id, base_content_type_id) FROM stdin;
\.


--
-- Data for Name: wagtailcore_workflowtask; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailcore_workflowtask (id, sort_order, task_id, workflow_id) FROM stdin;
1	0	1	1
\.


--
-- Data for Name: wagtaildocs_document; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtaildocs_document (id, title, file, created_at, uploaded_by_user_id, collection_id, file_size, file_hash) FROM stdin;
\.


--
-- Data for Name: wagtailembeds_embed; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailembeds_embed (id, url, max_width, type, html, title, author_name, provider_name, thumbnail_url, width, height, last_updated, hash, cache_until) FROM stdin;
\.


--
-- Data for Name: wagtailforms_formsubmission; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailforms_formsubmission (id, form_data, submit_time, page_id) FROM stdin;
\.


--
-- Data for Name: wagtailimages_image; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailimages_image (id, title, file, width, height, created_at, focal_point_x, focal_point_y, focal_point_width, focal_point_height, uploaded_by_user_id, file_size, collection_id, file_hash, description) FROM stdin;
1	屏幕截图 2025-09-11 204756	original_images/PingMuJieTu_2025-09-11_204756.png	832	1072	2025-09-30 16:10:18.085892+00	\N	\N	\N	\N	1	65467	1	b19bcbd47e0c7278bee8b5638868b77079b7b1f8	
2	IMG_4036	original_images/IMG_4036.JPEG	1536	2048	2025-10-16 23:05:43.055028+00	\N	\N	\N	\N	1	588069	1	a306348e2ecce8fb647dab314a093ec3edd95886	
\.


--
-- Data for Name: wagtailimages_rendition; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailimages_rendition (id, file, width, height, focal_point_key, filter_spec, image_id) FROM stdin;
1	images/PingMuJieTu_2025-09-11_204756.max-165x165.png	128	165		max-165x165	1
2	images/PingMuJieTu_2025-09-11_204756.original.png	832	1072		original	1
3	images/PingMuJieTu_2025-09-11_204756.max-800x600.png	465	600		max-800x600	1
4	images/PingMuJieTu_2025-09-11_204756.width-800.png	800	1030		width-800	1
5	images/PingMuJieTu_2025-09-11_204756.width-400.png	400	515		width-400	1
6	images/IMG_4036.max-165x165.jpg	123	165		max-165x165	2
7	images/IMG_4036.original.jpg	1536	2048		original	2
8	images/IMG_4036.width-800.jpg	800	1066		width-800	2
\.


--
-- Data for Name: wagtailredirects_redirect; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailredirects_redirect (id, old_path, is_permanent, redirect_link, redirect_page_id, site_id, automatically_created, created_at, redirect_page_route_path) FROM stdin;
\.


--
-- Data for Name: wagtailsearch_indexentry; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailsearch_indexentry (id, object_id, title_norm, content_type_id, autocomplete, title, body) FROM stdin;
34	2	1.0714285714285714	48	'4036':2 'img':1	'4036':2A 'img':1A	
1	1	0.9	48	'-09':3 '-11':4 '2025':2 '204756':5 '屏幕截图':1	'-09':3A '-11':4A '2025':2A '204756':5A '屏幕截图':1A	
36	12	2	66	'活动1':1	'活动1':1B	
10	1	3.3333333333333335	23	'root':1	'root':1B	
15	7	1	67	'about':1		
12	6	2.75	66	'test':1	'test':1B	
3	2	0.6	23	'new':4 'site':6 'to':2 'wagtail':5 'welcome':1 'your':3	'new':4B 'site':6B 'wagtail':5B 'welcom':1B	
28	10	2.4	66	'test2':1	'test2':1B	
31	11	2.1666666666666665	66	'test3':1	'test3':1B	
\.


--
-- Data for Name: wagtailusers_userprofile; Type: TABLE DATA; Schema: public; Owner: root
--

COPY public.wagtailusers_userprofile (id, submitted_notifications, approved_notifications, rejected_notifications, user_id, preferred_language, current_time_zone, avatar, updated_comments_notifications, dismissibles, theme, density, contrast, keyboard_shortcuts) FROM stdin;
1	t	t	t	1				t	{"help": true, "editor-guide": true, "whats-new-in-wagtail-5.2": true}	system	default	system	t
\.


--
-- Name: account_emailaddress_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.account_emailaddress_id_seq', 8, true);


--
-- Name: account_emailconfirmation_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.account_emailconfirmation_id_seq', 1, false);


--
-- Name: auth_group_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.auth_group_id_seq', 4, true);


--
-- Name: auth_group_permissions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.auth_group_permissions_id_seq', 18, true);


--
-- Name: auth_permission_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.auth_permission_id_seq', 329, true);


--
-- Name: django_admin_log_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.django_admin_log_id_seq', 5, true);


--
-- Name: django_celery_beat_clockedschedule_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.django_celery_beat_clockedschedule_id_seq', 1, false);


--
-- Name: django_celery_beat_crontabschedule_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.django_celery_beat_crontabschedule_id_seq', 1, false);


--
-- Name: django_celery_beat_intervalschedule_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.django_celery_beat_intervalschedule_id_seq', 1, false);


--
-- Name: django_celery_beat_periodictask_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.django_celery_beat_periodictask_id_seq', 1, false);


--
-- Name: django_celery_beat_solarschedule_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.django_celery_beat_solarschedule_id_seq', 1, false);


--
-- Name: django_content_type_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.django_content_type_id_seq', 80, true);


--
-- Name: django_migrations_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.django_migrations_id_seq', 281, true);


--
-- Name: django_site_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.django_site_id_seq', 2, false);


--
-- Name: mfa_authenticator_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.mfa_authenticator_id_seq', 1, false);


--
-- Name: pages_contentmodule_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.pages_contentmodule_id_seq', 1, false);


--
-- Name: socialaccount_socialaccount_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.socialaccount_socialaccount_id_seq', 1, false);


--
-- Name: socialaccount_socialapp_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.socialaccount_socialapp_id_seq', 1, false);


--
-- Name: socialaccount_socialapp_sites_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.socialaccount_socialapp_sites_id_seq', 1, false);


--
-- Name: socialaccount_socialtoken_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.socialaccount_socialtoken_id_seq', 1, false);


--
-- Name: taggit_tag_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.taggit_tag_id_seq', 1, false);


--
-- Name: taggit_taggeditem_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.taggit_taggeditem_id_seq', 1, false);


--
-- Name: users_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.users_id_seq', 11, true);


--
-- Name: users_user_groups_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.users_user_groups_id_seq', 4, true);


--
-- Name: users_user_permissions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.users_user_permissions_id_seq', 1, false);


--
-- Name: wagtailadmin_admin_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailadmin_admin_id_seq', 1, false);


--
-- Name: wagtailadmin_editingsession_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailadmin_editingsession_id_seq', 1, true);


--
-- Name: wagtailcore_collection_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_collection_id_seq', 1, true);


--
-- Name: wagtailcore_collectionviewrestriction_groups_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_collectionviewrestriction_groups_id_seq', 1, false);


--
-- Name: wagtailcore_collectionviewrestriction_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_collectionviewrestriction_id_seq', 1, false);


--
-- Name: wagtailcore_comment_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_comment_id_seq', 1, false);


--
-- Name: wagtailcore_commentreply_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_commentreply_id_seq', 1, false);


--
-- Name: wagtailcore_groupapprovaltask_groups_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_groupapprovaltask_groups_id_seq', 1, true);


--
-- Name: wagtailcore_groupcollectionpermission_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_groupcollectionpermission_id_seq', 12, true);


--
-- Name: wagtailcore_grouppagepermission_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_grouppagepermission_id_seq', 7, true);


--
-- Name: wagtailcore_groupsitepermission_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_groupsitepermission_id_seq', 1, false);


--
-- Name: wagtailcore_locale_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_locale_id_seq', 1, true);


--
-- Name: wagtailcore_modellogentry_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_modellogentry_id_seq', 1, false);


--
-- Name: wagtailcore_page_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_page_id_seq', 12, true);


--
-- Name: wagtailcore_pagelogentry_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_pagelogentry_id_seq', 36, true);


--
-- Name: wagtailcore_pagerevision_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_pagerevision_id_seq', 15, true);


--
-- Name: wagtailcore_pagesubscription_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_pagesubscription_id_seq', 12, true);


--
-- Name: wagtailcore_pageviewrestriction_groups_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_pageviewrestriction_groups_id_seq', 1, false);


--
-- Name: wagtailcore_pageviewrestriction_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_pageviewrestriction_id_seq', 1, false);


--
-- Name: wagtailcore_referenceindex_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_referenceindex_id_seq', 9, true);


--
-- Name: wagtailcore_site_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_site_id_seq', 1, true);


--
-- Name: wagtailcore_task_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_task_id_seq', 1, true);


--
-- Name: wagtailcore_taskstate_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_taskstate_id_seq', 1, false);


--
-- Name: wagtailcore_uploadedfile_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_uploadedfile_id_seq', 1, false);


--
-- Name: wagtailcore_workflow_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_workflow_id_seq', 1, true);


--
-- Name: wagtailcore_workflowstate_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_workflowstate_id_seq', 1, false);


--
-- Name: wagtailcore_workflowtask_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailcore_workflowtask_id_seq', 1, true);


--
-- Name: wagtaildocs_document_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtaildocs_document_id_seq', 1, false);


--
-- Name: wagtailembeds_embed_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailembeds_embed_id_seq', 1, false);


--
-- Name: wagtailforms_formsubmission_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailforms_formsubmission_id_seq', 1, false);


--
-- Name: wagtailimages_image_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailimages_image_id_seq', 2, true);


--
-- Name: wagtailimages_rendition_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailimages_rendition_id_seq', 8, true);


--
-- Name: wagtailredirects_redirect_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailredirects_redirect_id_seq', 1, false);


--
-- Name: wagtailsearch_indexentry_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailsearch_indexentry_id_seq', 40, true);


--
-- Name: wagtailusers_userprofile_id_seq; Type: SEQUENCE SET; Schema: public; Owner: root
--

SELECT pg_catalog.setval('public.wagtailusers_userprofile_id_seq', 1, true);


--
-- Name: account_emailaddress account_emailaddress_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.account_emailaddress
    ADD CONSTRAINT account_emailaddress_pkey PRIMARY KEY (id);


--
-- Name: account_emailaddress account_emailaddress_user_id_email_987c8728_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.account_emailaddress
    ADD CONSTRAINT account_emailaddress_user_id_email_987c8728_uniq UNIQUE (user_id, email);


--
-- Name: account_emailconfirmation account_emailconfirmation_key_key; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.account_emailconfirmation
    ADD CONSTRAINT account_emailconfirmation_key_key UNIQUE (key);


--
-- Name: account_emailconfirmation account_emailconfirmation_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.account_emailconfirmation
    ADD CONSTRAINT account_emailconfirmation_pkey PRIMARY KEY (id);


--
-- Name: activities activities_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.activities
    ADD CONSTRAINT activities_pkey PRIMARY KEY (id);


--
-- Name: activities activities_slug_key; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.activities
    ADD CONSTRAINT activities_slug_key UNIQUE (slug);


--
-- Name: activity_revisions activity_revisions_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.activity_revisions
    ADD CONSTRAINT activity_revisions_pkey PRIMARY KEY (id);


--
-- Name: auth_group auth_group_name_key; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.auth_group
    ADD CONSTRAINT auth_group_name_key UNIQUE (name);


--
-- Name: auth_group_permissions auth_group_permissions_group_id_permission_id_0cd325b0_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.auth_group_permissions
    ADD CONSTRAINT auth_group_permissions_group_id_permission_id_0cd325b0_uniq UNIQUE (group_id, permission_id);


--
-- Name: auth_group_permissions auth_group_permissions_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.auth_group_permissions
    ADD CONSTRAINT auth_group_permissions_pkey PRIMARY KEY (id);


--
-- Name: auth_group auth_group_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.auth_group
    ADD CONSTRAINT auth_group_pkey PRIMARY KEY (id);


--
-- Name: auth_permission auth_permission_content_type_id_codename_01ab375a_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.auth_permission
    ADD CONSTRAINT auth_permission_content_type_id_codename_01ab375a_uniq UNIQUE (content_type_id, codename);


--
-- Name: auth_permission auth_permission_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.auth_permission
    ADD CONSTRAINT auth_permission_pkey PRIMARY KEY (id);


--
-- Name: authtoken_token authtoken_token_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.authtoken_token
    ADD CONSTRAINT authtoken_token_pkey PRIMARY KEY (key);


--
-- Name: authtoken_token authtoken_token_user_id_key; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.authtoken_token
    ADD CONSTRAINT authtoken_token_user_id_key UNIQUE (user_id);


--
-- Name: client_activity_participations chk_paid_requires_payment; Type: CHECK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE public.client_activity_participations
    ADD CONSTRAINT chk_paid_requires_payment CHECK ((NOT ((status = ANY (ARRAY['paid'::public.participation_status_enum, 'attended'::public.participation_status_enum])) AND (payment_id IS NULL)))) NOT VALID;


--
-- Name: activities chk_published_requires_revision_time; Type: CHECK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE public.activities
    ADD CONSTRAINT chk_published_requires_revision_time CHECK ((NOT ((status = 'published'::public.activity_status_enum) AND ((current_revision_id IS NULL) OR (published_at IS NULL))))) NOT VALID;


--
-- Name: client_activity_participations client_activity_participations_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.client_activity_participations
    ADD CONSTRAINT client_activity_participations_pkey PRIMARY KEY (id);


--
-- Name: client_answer_options client_answer_options_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.client_answer_options
    ADD CONSTRAINT client_answer_options_pkey PRIMARY KEY (id);


--
-- Name: client_answers client_answers_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.client_answers
    ADD CONSTRAINT client_answers_pkey PRIMARY KEY (id);


--
-- Name: client_profiles client_profiles_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.client_profiles
    ADD CONSTRAINT client_profiles_pkey PRIMARY KEY (client_id);


--
-- Name: clients clients_email_key; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.clients
    ADD CONSTRAINT clients_email_key UNIQUE (email);


--
-- Name: clients clients_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.clients
    ADD CONSTRAINT clients_pkey PRIMARY KEY (id);


--
-- Name: clients clients_username_key; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.clients
    ADD CONSTRAINT clients_username_key UNIQUE (username);


--
-- Name: debug_toolbar_historyentry debug_toolbar_historyentry_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.debug_toolbar_historyentry
    ADD CONSTRAINT debug_toolbar_historyentry_pkey PRIMARY KEY (request_id);


--
-- Name: django_admin_log django_admin_log_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.django_admin_log
    ADD CONSTRAINT django_admin_log_pkey PRIMARY KEY (id);


--
-- Name: django_celery_beat_clockedschedule django_celery_beat_clockedschedule_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.django_celery_beat_clockedschedule
    ADD CONSTRAINT django_celery_beat_clockedschedule_pkey PRIMARY KEY (id);


--
-- Name: django_celery_beat_crontabschedule django_celery_beat_crontabschedule_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.django_celery_beat_crontabschedule
    ADD CONSTRAINT django_celery_beat_crontabschedule_pkey PRIMARY KEY (id);


--
-- Name: django_celery_beat_intervalschedule django_celery_beat_intervalschedule_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.django_celery_beat_intervalschedule
    ADD CONSTRAINT django_celery_beat_intervalschedule_pkey PRIMARY KEY (id);


--
-- Name: django_celery_beat_periodictask django_celery_beat_periodictask_name_key; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.django_celery_beat_periodictask
    ADD CONSTRAINT django_celery_beat_periodictask_name_key UNIQUE (name);


--
-- Name: django_celery_beat_periodictask django_celery_beat_periodictask_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.django_celery_beat_periodictask
    ADD CONSTRAINT django_celery_beat_periodictask_pkey PRIMARY KEY (id);


--
-- Name: django_celery_beat_periodictasks django_celery_beat_periodictasks_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.django_celery_beat_periodictasks
    ADD CONSTRAINT django_celery_beat_periodictasks_pkey PRIMARY KEY (ident);


--
-- Name: django_celery_beat_solarschedule django_celery_beat_solar_event_latitude_longitude_ba64999a_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.django_celery_beat_solarschedule
    ADD CONSTRAINT django_celery_beat_solar_event_latitude_longitude_ba64999a_uniq UNIQUE (event, latitude, longitude);


--
-- Name: django_celery_beat_solarschedule django_celery_beat_solarschedule_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.django_celery_beat_solarschedule
    ADD CONSTRAINT django_celery_beat_solarschedule_pkey PRIMARY KEY (id);


--
-- Name: django_content_type django_content_type_app_label_model_76bd3d3b_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.django_content_type
    ADD CONSTRAINT django_content_type_app_label_model_76bd3d3b_uniq UNIQUE (app_label, model);


--
-- Name: django_content_type django_content_type_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.django_content_type
    ADD CONSTRAINT django_content_type_pkey PRIMARY KEY (id);


--
-- Name: django_migrations django_migrations_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.django_migrations
    ADD CONSTRAINT django_migrations_pkey PRIMARY KEY (id);


--
-- Name: django_session django_session_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.django_session
    ADD CONSTRAINT django_session_pkey PRIMARY KEY (session_key);


--
-- Name: django_site django_site_domain_a2e37b91_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.django_site
    ADD CONSTRAINT django_site_domain_a2e37b91_uniq UNIQUE (domain);


--
-- Name: django_site django_site_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.django_site
    ADD CONSTRAINT django_site_pkey PRIMARY KEY (id);


--
-- Name: employees employees_email_key; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.employees
    ADD CONSTRAINT employees_email_key UNIQUE (email);


--
-- Name: employees employees_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.employees
    ADD CONSTRAINT employees_pkey PRIMARY KEY (id);


--
-- Name: manual_actions manual_actions_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.manual_actions
    ADD CONSTRAINT manual_actions_pkey PRIMARY KEY (id);


--
-- Name: membership membership_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.membership
    ADD CONSTRAINT membership_pkey PRIMARY KEY (id);


--
-- Name: mfa_authenticator mfa_authenticator_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.mfa_authenticator
    ADD CONSTRAINT mfa_authenticator_pkey PRIMARY KEY (id);


--
-- Name: notes notes_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.notes
    ADD CONSTRAINT notes_pkey PRIMARY KEY (id);


--
-- Name: page_revisions page_revisions_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.page_revisions
    ADD CONSTRAINT page_revisions_pkey PRIMARY KEY (id);


--
-- Name: pages_activitypage pages_activitypage_activity_id_key; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.pages_activitypage
    ADD CONSTRAINT pages_activitypage_activity_id_key UNIQUE (activity_id);


--
-- Name: pages_activitypage pages_activitypage_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.pages_activitypage
    ADD CONSTRAINT pages_activitypage_pkey PRIMARY KEY (page_ptr_id);


--
-- Name: pages_contentmodule pages_contentmodule_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.pages_contentmodule
    ADD CONSTRAINT pages_contentmodule_pkey PRIMARY KEY (id);


--
-- Name: pages_homepage pages_homepage_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.pages_homepage
    ADD CONSTRAINT pages_homepage_pkey PRIMARY KEY (page_ptr_id);


--
-- Name: pages pages_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.pages
    ADD CONSTRAINT pages_pkey PRIMARY KEY (id);


--
-- Name: pages pages_slug_key; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.pages
    ADD CONSTRAINT pages_slug_key UNIQUE (slug);


--
-- Name: pages_staticpage pages_staticpage_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.pages_staticpage
    ADD CONSTRAINT pages_staticpage_pkey PRIMARY KEY (page_ptr_id);


--
-- Name: payments payments_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.payments
    ADD CONSTRAINT payments_pkey PRIMARY KEY (id);


--
-- Name: question_options question_options_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.question_options
    ADD CONSTRAINT question_options_pkey PRIMARY KEY (id);


--
-- Name: questionnaire_sections questionnaire_sections_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.questionnaire_sections
    ADD CONSTRAINT questionnaire_sections_pkey PRIMARY KEY (id);


--
-- Name: questionnaires questionnaires_name_key; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.questionnaires
    ADD CONSTRAINT questionnaires_name_key UNIQUE (name);


--
-- Name: questionnaires questionnaires_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.questionnaires
    ADD CONSTRAINT questionnaires_pkey PRIMARY KEY (id);


--
-- Name: questions questions_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.questions
    ADD CONSTRAINT questions_pkey PRIMARY KEY (id);


--
-- Name: socialaccount_socialaccount socialaccount_socialaccount_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.socialaccount_socialaccount
    ADD CONSTRAINT socialaccount_socialaccount_pkey PRIMARY KEY (id);


--
-- Name: socialaccount_socialaccount socialaccount_socialaccount_provider_uid_fc810c6e_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.socialaccount_socialaccount
    ADD CONSTRAINT socialaccount_socialaccount_provider_uid_fc810c6e_uniq UNIQUE (provider, uid);


--
-- Name: socialaccount_socialapp_sites socialaccount_socialapp__socialapp_id_site_id_71a9a768_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.socialaccount_socialapp_sites
    ADD CONSTRAINT socialaccount_socialapp__socialapp_id_site_id_71a9a768_uniq UNIQUE (socialapp_id, site_id);


--
-- Name: socialaccount_socialapp socialaccount_socialapp_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.socialaccount_socialapp
    ADD CONSTRAINT socialaccount_socialapp_pkey PRIMARY KEY (id);


--
-- Name: socialaccount_socialapp_sites socialaccount_socialapp_sites_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.socialaccount_socialapp_sites
    ADD CONSTRAINT socialaccount_socialapp_sites_pkey PRIMARY KEY (id);


--
-- Name: socialaccount_socialtoken socialaccount_socialtoken_app_id_account_id_fca4e0ac_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.socialaccount_socialtoken
    ADD CONSTRAINT socialaccount_socialtoken_app_id_account_id_fca4e0ac_uniq UNIQUE (app_id, account_id);


--
-- Name: socialaccount_socialtoken socialaccount_socialtoken_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.socialaccount_socialtoken
    ADD CONSTRAINT socialaccount_socialtoken_pkey PRIMARY KEY (id);


--
-- Name: taggit_tag taggit_tag_name_key; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.taggit_tag
    ADD CONSTRAINT taggit_tag_name_key UNIQUE (name);


--
-- Name: taggit_tag taggit_tag_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.taggit_tag
    ADD CONSTRAINT taggit_tag_pkey PRIMARY KEY (id);


--
-- Name: taggit_tag taggit_tag_slug_key; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.taggit_tag
    ADD CONSTRAINT taggit_tag_slug_key UNIQUE (slug);


--
-- Name: taggit_taggeditem taggit_taggeditem_content_type_id_object_i_4bb97a8e_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.taggit_taggeditem
    ADD CONSTRAINT taggit_taggeditem_content_type_id_object_i_4bb97a8e_uniq UNIQUE (content_type_id, object_id, tag_id);


--
-- Name: taggit_taggeditem taggit_taggeditem_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.taggit_taggeditem
    ADD CONSTRAINT taggit_taggeditem_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_grouppagepermission unique_permission; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_grouppagepermission
    ADD CONSTRAINT unique_permission UNIQUE (group_id, page_id, permission_id);


--
-- Name: membership uq_active_membership; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.membership
    ADD CONSTRAINT uq_active_membership UNIQUE (client_id, is_active) DEFERRABLE;


--
-- Name: client_answer_options uq_answer_option; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.client_answer_options
    ADD CONSTRAINT uq_answer_option UNIQUE (answer_id, option_id);


--
-- Name: client_activity_participations uq_client_activity; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.client_activity_participations
    ADD CONSTRAINT uq_client_activity UNIQUE (client_id, activity_id);


--
-- Name: client_answers uq_client_question_current; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.client_answers
    ADD CONSTRAINT uq_client_question_current UNIQUE (client_id, question_id, is_current) DEFERRABLE;


--
-- Name: user_questionnaire_status uq_client_section; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.user_questionnaire_status
    ADD CONSTRAINT uq_client_section UNIQUE (client_id, questionnaire_id, section_id);


--
-- Name: question_options uq_qoptions_order; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.question_options
    ADD CONSTRAINT uq_qoptions_order UNIQUE (question_id, order_index);


--
-- Name: questions uq_question_order; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.questions
    ADD CONSTRAINT uq_question_order UNIQUE (section_id, order_index);


--
-- Name: questionnaire_sections uq_sections_key; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.questionnaire_sections
    ADD CONSTRAINT uq_sections_key UNIQUE (questionnaire_id, key);


--
-- Name: questionnaire_sections uq_sections_order; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.questionnaire_sections
    ADD CONSTRAINT uq_sections_order UNIQUE (questionnaire_id, order_index);


--
-- Name: user_questionnaire_status user_questionnaire_status_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.user_questionnaire_status
    ADD CONSTRAINT user_questionnaire_status_pkey PRIMARY KEY (id);


--
-- Name: users users_email_key; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_email_key UNIQUE (email);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: users_groups users_user_groups_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.users_groups
    ADD CONSTRAINT users_user_groups_pkey PRIMARY KEY (id);


--
-- Name: users_groups users_user_groups_user_id_group_id_b88eab82_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.users_groups
    ADD CONSTRAINT users_user_groups_user_id_group_id_b88eab82_uniq UNIQUE (user_id, group_id);


--
-- Name: users_permissions users_user_permissions_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.users_permissions
    ADD CONSTRAINT users_user_permissions_pkey PRIMARY KEY (id);


--
-- Name: users_permissions users_user_permissions_user_id_permission_id_3b86cbdf_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.users_permissions
    ADD CONSTRAINT users_user_permissions_user_id_permission_id_3b86cbdf_uniq UNIQUE (user_id, permission_id);


--
-- Name: wagtailadmin_admin wagtailadmin_admin_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailadmin_admin
    ADD CONSTRAINT wagtailadmin_admin_pkey PRIMARY KEY (id);


--
-- Name: wagtailadmin_editingsession wagtailadmin_editingsession_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailadmin_editingsession
    ADD CONSTRAINT wagtailadmin_editingsession_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_collection wagtailcore_collection_path_key; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_collection
    ADD CONSTRAINT wagtailcore_collection_path_key UNIQUE (path);


--
-- Name: wagtailcore_collection wagtailcore_collection_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_collection
    ADD CONSTRAINT wagtailcore_collection_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_collectionviewrestriction_groups wagtailcore_collectionvi_collectionviewrestrictio_988995ae_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_collectionviewrestriction_groups
    ADD CONSTRAINT wagtailcore_collectionvi_collectionviewrestrictio_988995ae_uniq UNIQUE (collectionviewrestriction_id, group_id);


--
-- Name: wagtailcore_collectionviewrestriction_groups wagtailcore_collectionviewrestriction_groups_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_collectionviewrestriction_groups
    ADD CONSTRAINT wagtailcore_collectionviewrestriction_groups_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_collectionviewrestriction wagtailcore_collectionviewrestriction_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_collectionviewrestriction
    ADD CONSTRAINT wagtailcore_collectionviewrestriction_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_comment wagtailcore_comment_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_comment
    ADD CONSTRAINT wagtailcore_comment_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_commentreply wagtailcore_commentreply_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_commentreply
    ADD CONSTRAINT wagtailcore_commentreply_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_groupapprovaltask_groups wagtailcore_groupapprova_groupapprovaltask_id_gro_bb5ee7eb_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_groupapprovaltask_groups
    ADD CONSTRAINT wagtailcore_groupapprova_groupapprovaltask_id_gro_bb5ee7eb_uniq UNIQUE (groupapprovaltask_id, group_id);


--
-- Name: wagtailcore_groupapprovaltask_groups wagtailcore_groupapprovaltask_groups_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_groupapprovaltask_groups
    ADD CONSTRAINT wagtailcore_groupapprovaltask_groups_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_groupapprovaltask wagtailcore_groupapprovaltask_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_groupapprovaltask
    ADD CONSTRAINT wagtailcore_groupapprovaltask_pkey PRIMARY KEY (task_ptr_id);


--
-- Name: wagtailcore_groupcollectionpermission wagtailcore_groupcollect_group_id_collection_id_p_a21cefe9_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_groupcollectionpermission
    ADD CONSTRAINT wagtailcore_groupcollect_group_id_collection_id_p_a21cefe9_uniq UNIQUE (group_id, collection_id, permission_id);


--
-- Name: wagtailcore_groupcollectionpermission wagtailcore_groupcollectionpermission_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_groupcollectionpermission
    ADD CONSTRAINT wagtailcore_groupcollectionpermission_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_grouppagepermission wagtailcore_grouppagepermission_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_grouppagepermission
    ADD CONSTRAINT wagtailcore_grouppagepermission_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_groupsitepermission wagtailcore_groupsiteper_group_id_site_id_permiss_a58ee30d_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_groupsitepermission
    ADD CONSTRAINT wagtailcore_groupsiteper_group_id_site_id_permiss_a58ee30d_uniq UNIQUE (group_id, site_id, permission_id);


--
-- Name: wagtailcore_groupsitepermission wagtailcore_groupsitepermission_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_groupsitepermission
    ADD CONSTRAINT wagtailcore_groupsitepermission_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_locale wagtailcore_locale_language_code_key; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_locale
    ADD CONSTRAINT wagtailcore_locale_language_code_key UNIQUE (language_code);


--
-- Name: wagtailcore_locale wagtailcore_locale_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_locale
    ADD CONSTRAINT wagtailcore_locale_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_modellogentry wagtailcore_modellogentry_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_modellogentry
    ADD CONSTRAINT wagtailcore_modellogentry_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_page wagtailcore_page_path_key; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_page
    ADD CONSTRAINT wagtailcore_page_path_key UNIQUE (path);


--
-- Name: wagtailcore_page wagtailcore_page_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_page
    ADD CONSTRAINT wagtailcore_page_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_page wagtailcore_page_translation_key_locale_id_9b041bad_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_page
    ADD CONSTRAINT wagtailcore_page_translation_key_locale_id_9b041bad_uniq UNIQUE (translation_key, locale_id);


--
-- Name: wagtailcore_pagelogentry wagtailcore_pagelogentry_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_pagelogentry
    ADD CONSTRAINT wagtailcore_pagelogentry_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_revision wagtailcore_pagerevision_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_revision
    ADD CONSTRAINT wagtailcore_pagerevision_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_pagesubscription wagtailcore_pagesubscription_page_id_user_id_0cef73ed_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_pagesubscription
    ADD CONSTRAINT wagtailcore_pagesubscription_page_id_user_id_0cef73ed_uniq UNIQUE (page_id, user_id);


--
-- Name: wagtailcore_pagesubscription wagtailcore_pagesubscription_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_pagesubscription
    ADD CONSTRAINT wagtailcore_pagesubscription_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_pageviewrestriction_groups wagtailcore_pageviewrest_pageviewrestriction_id_g_d23f80bb_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_pageviewrestriction_groups
    ADD CONSTRAINT wagtailcore_pageviewrest_pageviewrestriction_id_g_d23f80bb_uniq UNIQUE (pageviewrestriction_id, group_id);


--
-- Name: wagtailcore_pageviewrestriction_groups wagtailcore_pageviewrestriction_groups_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_pageviewrestriction_groups
    ADD CONSTRAINT wagtailcore_pageviewrestriction_groups_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_pageviewrestriction wagtailcore_pageviewrestriction_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_pageviewrestriction
    ADD CONSTRAINT wagtailcore_pageviewrestriction_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_referenceindex wagtailcore_referenceind_base_content_type_id_obj_9e6ccd6a_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_referenceindex
    ADD CONSTRAINT wagtailcore_referenceind_base_content_type_id_obj_9e6ccd6a_uniq UNIQUE (base_content_type_id, object_id, to_content_type_id, to_object_id, content_path_hash);


--
-- Name: wagtailcore_referenceindex wagtailcore_referenceindex_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_referenceindex
    ADD CONSTRAINT wagtailcore_referenceindex_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_site wagtailcore_site_hostname_port_2c626d70_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_site
    ADD CONSTRAINT wagtailcore_site_hostname_port_2c626d70_uniq UNIQUE (hostname, port);


--
-- Name: wagtailcore_site wagtailcore_site_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_site
    ADD CONSTRAINT wagtailcore_site_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_task wagtailcore_task_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_task
    ADD CONSTRAINT wagtailcore_task_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_taskstate wagtailcore_taskstate_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_taskstate
    ADD CONSTRAINT wagtailcore_taskstate_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_uploadedfile wagtailcore_uploadedfile_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_uploadedfile
    ADD CONSTRAINT wagtailcore_uploadedfile_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_workflow wagtailcore_workflow_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_workflow
    ADD CONSTRAINT wagtailcore_workflow_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_workflowcontenttype wagtailcore_workflowcontenttype_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_workflowcontenttype
    ADD CONSTRAINT wagtailcore_workflowcontenttype_pkey PRIMARY KEY (content_type_id);


--
-- Name: wagtailcore_workflowpage wagtailcore_workflowpage_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_workflowpage
    ADD CONSTRAINT wagtailcore_workflowpage_pkey PRIMARY KEY (page_id);


--
-- Name: wagtailcore_workflowstate wagtailcore_workflowstate_current_task_state_id_key; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_workflowstate
    ADD CONSTRAINT wagtailcore_workflowstate_current_task_state_id_key UNIQUE (current_task_state_id);


--
-- Name: wagtailcore_workflowstate wagtailcore_workflowstate_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_workflowstate
    ADD CONSTRAINT wagtailcore_workflowstate_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_workflowtask wagtailcore_workflowtask_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_workflowtask
    ADD CONSTRAINT wagtailcore_workflowtask_pkey PRIMARY KEY (id);


--
-- Name: wagtailcore_workflowtask wagtailcore_workflowtask_workflow_id_task_id_4ec7a62b_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_workflowtask
    ADD CONSTRAINT wagtailcore_workflowtask_workflow_id_task_id_4ec7a62b_uniq UNIQUE (workflow_id, task_id);


--
-- Name: wagtaildocs_document wagtaildocs_document_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtaildocs_document
    ADD CONSTRAINT wagtaildocs_document_pkey PRIMARY KEY (id);


--
-- Name: wagtailembeds_embed wagtailembeds_embed_hash_c9bd8c9a_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailembeds_embed
    ADD CONSTRAINT wagtailembeds_embed_hash_c9bd8c9a_uniq UNIQUE (hash);


--
-- Name: wagtailembeds_embed wagtailembeds_embed_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailembeds_embed
    ADD CONSTRAINT wagtailembeds_embed_pkey PRIMARY KEY (id);


--
-- Name: wagtailforms_formsubmission wagtailforms_formsubmission_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailforms_formsubmission
    ADD CONSTRAINT wagtailforms_formsubmission_pkey PRIMARY KEY (id);


--
-- Name: wagtailimages_image wagtailimages_image_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailimages_image
    ADD CONSTRAINT wagtailimages_image_pkey PRIMARY KEY (id);


--
-- Name: wagtailimages_rendition wagtailimages_rendition_image_id_filter_spec_foc_323c8fe0_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailimages_rendition
    ADD CONSTRAINT wagtailimages_rendition_image_id_filter_spec_foc_323c8fe0_uniq UNIQUE (image_id, filter_spec, focal_point_key);


--
-- Name: wagtailimages_rendition wagtailimages_rendition_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailimages_rendition
    ADD CONSTRAINT wagtailimages_rendition_pkey PRIMARY KEY (id);


--
-- Name: wagtailredirects_redirect wagtailredirects_redirect_old_path_site_id_783622d7_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailredirects_redirect
    ADD CONSTRAINT wagtailredirects_redirect_old_path_site_id_783622d7_uniq UNIQUE (old_path, site_id);


--
-- Name: wagtailredirects_redirect wagtailredirects_redirect_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailredirects_redirect
    ADD CONSTRAINT wagtailredirects_redirect_pkey PRIMARY KEY (id);


--
-- Name: wagtailsearch_indexentry wagtailsearch_indexentry_content_type_id_object_i_bcd7ba73_uniq; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailsearch_indexentry
    ADD CONSTRAINT wagtailsearch_indexentry_content_type_id_object_i_bcd7ba73_uniq UNIQUE (content_type_id, object_id);


--
-- Name: wagtailsearch_indexentry wagtailsearch_indexentry_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailsearch_indexentry
    ADD CONSTRAINT wagtailsearch_indexentry_pkey PRIMARY KEY (id);


--
-- Name: wagtailusers_userprofile wagtailusers_userprofile_pkey; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailusers_userprofile
    ADD CONSTRAINT wagtailusers_userprofile_pkey PRIMARY KEY (id);


--
-- Name: wagtailusers_userprofile wagtailusers_userprofile_user_id_key; Type: CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailusers_userprofile
    ADD CONSTRAINT wagtailusers_userprofile_user_id_key UNIQUE (user_id);


--
-- Name: account_emailaddress_email_03be32b2; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX account_emailaddress_email_03be32b2 ON public.account_emailaddress USING btree (email);


--
-- Name: account_emailaddress_email_03be32b2_like; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX account_emailaddress_email_03be32b2_like ON public.account_emailaddress USING btree (email varchar_pattern_ops);


--
-- Name: account_emailaddress_user_id_2c513194; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX account_emailaddress_user_id_2c513194 ON public.account_emailaddress USING btree (user_id);


--
-- Name: account_emailconfirmation_email_address_id_5b7f8c58; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX account_emailconfirmation_email_address_id_5b7f8c58 ON public.account_emailconfirmation USING btree (email_address_id);


--
-- Name: account_emailconfirmation_key_f43612bd_like; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX account_emailconfirmation_key_f43612bd_like ON public.account_emailconfirmation USING btree (key varchar_pattern_ops);


--
-- Name: auth_group_name_a6ea08ec_like; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX auth_group_name_a6ea08ec_like ON public.auth_group USING btree (name varchar_pattern_ops);


--
-- Name: auth_group_permissions_group_id_b120cbf9; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX auth_group_permissions_group_id_b120cbf9 ON public.auth_group_permissions USING btree (group_id);


--
-- Name: auth_group_permissions_permission_id_84c5c92e; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX auth_group_permissions_permission_id_84c5c92e ON public.auth_group_permissions USING btree (permission_id);


--
-- Name: auth_permission_content_type_id_2f476e4b; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX auth_permission_content_type_id_2f476e4b ON public.auth_permission USING btree (content_type_id);


--
-- Name: authtoken_token_key_10f0b77e_like; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX authtoken_token_key_10f0b77e_like ON public.authtoken_token USING btree (key varchar_pattern_ops);


--
-- Name: base_content_object_idx; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX base_content_object_idx ON public.wagtailcore_revision USING btree (base_content_type_id, object_id);


--
-- Name: content_object_idx; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX content_object_idx ON public.wagtailcore_revision USING btree (content_type_id, object_id);


--
-- Name: django_admin_log_content_type_id_c4bce8eb; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX django_admin_log_content_type_id_c4bce8eb ON public.django_admin_log USING btree (content_type_id);


--
-- Name: django_admin_log_user_id_c564eba6; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX django_admin_log_user_id_c564eba6 ON public.django_admin_log USING btree (user_id);


--
-- Name: django_celery_beat_periodictask_clocked_id_47a69f82; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX django_celery_beat_periodictask_clocked_id_47a69f82 ON public.django_celery_beat_periodictask USING btree (clocked_id);


--
-- Name: django_celery_beat_periodictask_crontab_id_d3cba168; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX django_celery_beat_periodictask_crontab_id_d3cba168 ON public.django_celery_beat_periodictask USING btree (crontab_id);


--
-- Name: django_celery_beat_periodictask_interval_id_a8ca27da; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX django_celery_beat_periodictask_interval_id_a8ca27da ON public.django_celery_beat_periodictask USING btree (interval_id);


--
-- Name: django_celery_beat_periodictask_name_265a36b7_like; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX django_celery_beat_periodictask_name_265a36b7_like ON public.django_celery_beat_periodictask USING btree (name varchar_pattern_ops);


--
-- Name: django_celery_beat_periodictask_solar_id_a87ce72c; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX django_celery_beat_periodictask_solar_id_a87ce72c ON public.django_celery_beat_periodictask USING btree (solar_id);


--
-- Name: django_session_expire_date_a5c62663; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX django_session_expire_date_a5c62663 ON public.django_session USING btree (expire_date);


--
-- Name: django_session_session_key_c0390e0f_like; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX django_session_session_key_c0390e0f_like ON public.django_session USING btree (session_key varchar_pattern_ops);


--
-- Name: django_site_domain_a2e37b91_like; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX django_site_domain_a2e37b91_like ON public.django_site USING btree (domain varchar_pattern_ops);


--
-- Name: idx_activities_type_status_time; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX idx_activities_type_status_time ON public.activities USING btree (type, status, start_time);


--
-- Name: idx_activity_revisions_activity_time; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX idx_activity_revisions_activity_time ON public.activity_revisions USING btree (activity_id, created_at DESC);


--
-- Name: idx_employees_role; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX idx_employees_role ON public.employees USING btree (role);


--
-- Name: idx_manual_actions_admin; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX idx_manual_actions_admin ON public.manual_actions USING btree (admin_id, created_at DESC);


--
-- Name: idx_membership_client_active; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX idx_membership_client_active ON public.membership USING btree (client_id) WHERE is_active;


--
-- Name: idx_notes_client; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX idx_notes_client ON public.notes USING btree (client_id);


--
-- Name: idx_notes_user_deleted; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX idx_notes_user_deleted ON public.notes USING btree (user_id, is_deleted);


--
-- Name: idx_page_revisions_page_time; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX idx_page_revisions_page_time ON public.page_revisions USING btree (page_id, created_at DESC);


--
-- Name: idx_pages_status; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX idx_pages_status ON public.pages USING btree (status);


--
-- Name: idx_participations_activity_status; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX idx_participations_activity_status ON public.client_activity_participations USING btree (activity_id, status);


--
-- Name: idx_participations_user; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX idx_participations_user ON public.client_activity_participations USING btree (client_id);


--
-- Name: idx_payments_activity; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX idx_payments_activity ON public.payments USING btree (activity_id);


--
-- Name: idx_payments_client; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX idx_payments_client ON public.payments USING btree (client_id, created_at);


--
-- Name: idx_qoptions_q; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX idx_qoptions_q ON public.question_options USING btree (question_id, order_index);


--
-- Name: idx_qsections_qid; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX idx_qsections_qid ON public.questionnaire_sections USING btree (questionnaire_id);


--
-- Name: idx_questions_qid; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX idx_questions_qid ON public.questions USING btree (questionnaire_id);


--
-- Name: idx_questions_section; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX idx_questions_section ON public.questions USING btree (section_id, order_index);


--
-- Name: idx_uanswer_options_answer; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX idx_uanswer_options_answer ON public.client_answer_options USING btree (answer_id);


--
-- Name: idx_uanswer_options_option; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX idx_uanswer_options_option ON public.client_answer_options USING btree (option_id);


--
-- Name: idx_uanswers_latest; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX idx_uanswers_latest ON public.client_answers USING btree (client_id, question_id) WHERE (is_current = true);


--
-- Name: idx_uanswers_question; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX idx_uanswers_question ON public.client_answers USING btree (question_id, created_at);


--
-- Name: idx_uqstatus_client; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX idx_uqstatus_client ON public.user_questionnaire_status USING btree (client_id, questionnaire_id);


--
-- Name: mfa_authenticator_user_id_0c3a50c0; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX mfa_authenticator_user_id_0c3a50c0 ON public.mfa_authenticator USING btree (user_id);


--
-- Name: pages_activitypage_activity_id_e4cbb95c_like; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX pages_activitypage_activity_id_e4cbb95c_like ON public.pages_activitypage USING btree (activity_id varchar_pattern_ops);


--
-- Name: pages_activitypage_cover_image_id_b0b5e40e; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX pages_activitypage_cover_image_id_b0b5e40e ON public.pages_activitypage USING btree (cover_image_id);


--
-- Name: pages_homepage_hero_image_id_b119d33f; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX pages_homepage_hero_image_id_b119d33f ON public.pages_homepage USING btree (hero_image_id);


--
-- Name: pages_staticpage_cover_image_id_c7b49a5f; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX pages_staticpage_cover_image_id_c7b49a5f ON public.pages_staticpage USING btree (cover_image_id);


--
-- Name: socialaccount_socialaccount_user_id_8146e70c; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX socialaccount_socialaccount_user_id_8146e70c ON public.socialaccount_socialaccount USING btree (user_id);


--
-- Name: socialaccount_socialapp_sites_site_id_2579dee5; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX socialaccount_socialapp_sites_site_id_2579dee5 ON public.socialaccount_socialapp_sites USING btree (site_id);


--
-- Name: socialaccount_socialapp_sites_socialapp_id_97fb6e7d; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX socialaccount_socialapp_sites_socialapp_id_97fb6e7d ON public.socialaccount_socialapp_sites USING btree (socialapp_id);


--
-- Name: socialaccount_socialtoken_account_id_951f210e; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX socialaccount_socialtoken_account_id_951f210e ON public.socialaccount_socialtoken USING btree (account_id);


--
-- Name: socialaccount_socialtoken_app_id_636a42d7; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX socialaccount_socialtoken_app_id_636a42d7 ON public.socialaccount_socialtoken USING btree (app_id);


--
-- Name: taggit_tag_name_58eb2ed9_like; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX taggit_tag_name_58eb2ed9_like ON public.taggit_tag USING btree (name varchar_pattern_ops);


--
-- Name: taggit_tag_slug_6be58b2c_like; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX taggit_tag_slug_6be58b2c_like ON public.taggit_tag USING btree (slug varchar_pattern_ops);


--
-- Name: taggit_tagg_content_8fc721_idx; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX taggit_tagg_content_8fc721_idx ON public.taggit_taggeditem USING btree (content_type_id, object_id);


--
-- Name: taggit_taggeditem_content_type_id_9957a03c; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX taggit_taggeditem_content_type_id_9957a03c ON public.taggit_taggeditem USING btree (content_type_id);


--
-- Name: taggit_taggeditem_object_id_e2d7d1df; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX taggit_taggeditem_object_id_e2d7d1df ON public.taggit_taggeditem USING btree (object_id);


--
-- Name: taggit_taggeditem_tag_id_f4f5b767; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX taggit_taggeditem_tag_id_f4f5b767 ON public.taggit_taggeditem USING btree (tag_id);


--
-- Name: unique_authenticator_type; Type: INDEX; Schema: public; Owner: root
--

CREATE UNIQUE INDEX unique_authenticator_type ON public.mfa_authenticator USING btree (user_id, type) WHERE ((type)::text = ANY ((ARRAY['totp'::character varying, 'recovery_codes'::character varying])::text[]));


--
-- Name: unique_in_progress_workflow; Type: INDEX; Schema: public; Owner: root
--

CREATE UNIQUE INDEX unique_in_progress_workflow ON public.wagtailcore_workflowstate USING btree (base_content_type_id, object_id) WHERE ((status)::text = ANY ((ARRAY['in_progress'::character varying, 'needs_changes'::character varying])::text[]));


--
-- Name: unique_primary_email; Type: INDEX; Schema: public; Owner: root
--

CREATE UNIQUE INDEX unique_primary_email ON public.account_emailaddress USING btree (user_id, "primary") WHERE "primary";


--
-- Name: unique_verified_email; Type: INDEX; Schema: public; Owner: root
--

CREATE UNIQUE INDEX unique_verified_email ON public.account_emailaddress USING btree (email) WHERE verified;


--
-- Name: users_user_groups_group_id_9afc8d0e; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX users_user_groups_group_id_9afc8d0e ON public.users_groups USING btree (group_id);


--
-- Name: users_user_groups_user_id_5f6f5a90; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX users_user_groups_user_id_5f6f5a90 ON public.users_groups USING btree (user_id);


--
-- Name: users_user_permissions_permission_id_6d08dcd2; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX users_user_permissions_permission_id_6d08dcd2 ON public.users_permissions USING btree (permission_id);


--
-- Name: users_user_permissions_user_id_92473840; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX users_user_permissions_user_id_92473840 ON public.users_permissions USING btree (user_id);


--
-- Name: wagtailadmi_content_717955_idx; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailadmi_content_717955_idx ON public.wagtailadmin_editingsession USING btree (content_type_id, object_id);


--
-- Name: wagtailadmin_editingsession_content_type_id_4df7730e; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailadmin_editingsession_content_type_id_4df7730e ON public.wagtailadmin_editingsession USING btree (content_type_id);


--
-- Name: wagtailadmin_editingsession_user_id_6e1a9b70; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailadmin_editingsession_user_id_6e1a9b70 ON public.wagtailadmin_editingsession USING btree (user_id);


--
-- Name: wagtailcore_collection_path_d848dc19_like; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_collection_path_d848dc19_like ON public.wagtailcore_collection USING btree (path varchar_pattern_ops);


--
-- Name: wagtailcore_collectionview_collectionviewrestriction__47320efd; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_collectionview_collectionviewrestriction__47320efd ON public.wagtailcore_collectionviewrestriction_groups USING btree (collectionviewrestriction_id);


--
-- Name: wagtailcore_collectionviewrestriction_collection_id_761908ec; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_collectionviewrestriction_collection_id_761908ec ON public.wagtailcore_collectionviewrestriction USING btree (collection_id);


--
-- Name: wagtailcore_collectionviewrestriction_groups_group_id_1823f2a3; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_collectionviewrestriction_groups_group_id_1823f2a3 ON public.wagtailcore_collectionviewrestriction_groups USING btree (group_id);


--
-- Name: wagtailcore_comment_page_id_108444b5; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_comment_page_id_108444b5 ON public.wagtailcore_comment USING btree (page_id);


--
-- Name: wagtailcore_comment_resolved_by_id_a282aa0e; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_comment_resolved_by_id_a282aa0e ON public.wagtailcore_comment USING btree (resolved_by_id);


--
-- Name: wagtailcore_comment_revision_created_id_1d058279; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_comment_revision_created_id_1d058279 ON public.wagtailcore_comment USING btree (revision_created_id);


--
-- Name: wagtailcore_comment_user_id_0c577ca6; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_comment_user_id_0c577ca6 ON public.wagtailcore_comment USING btree (user_id);


--
-- Name: wagtailcore_commentreply_comment_id_afc7e027; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_commentreply_comment_id_afc7e027 ON public.wagtailcore_commentreply USING btree (comment_id);


--
-- Name: wagtailcore_commentreply_user_id_d0b3b9c3; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_commentreply_user_id_d0b3b9c3 ON public.wagtailcore_commentreply USING btree (user_id);


--
-- Name: wagtailcore_groupapprovalt_groupapprovaltask_id_9a9255ea; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_groupapprovalt_groupapprovaltask_id_9a9255ea ON public.wagtailcore_groupapprovaltask_groups USING btree (groupapprovaltask_id);


--
-- Name: wagtailcore_groupapprovaltask_groups_group_id_2e64b61f; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_groupapprovaltask_groups_group_id_2e64b61f ON public.wagtailcore_groupapprovaltask_groups USING btree (group_id);


--
-- Name: wagtailcore_groupcollectionpermission_collection_id_5423575a; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_groupcollectionpermission_collection_id_5423575a ON public.wagtailcore_groupcollectionpermission USING btree (collection_id);


--
-- Name: wagtailcore_groupcollectionpermission_group_id_05d61460; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_groupcollectionpermission_group_id_05d61460 ON public.wagtailcore_groupcollectionpermission USING btree (group_id);


--
-- Name: wagtailcore_groupcollectionpermission_permission_id_1b626275; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_groupcollectionpermission_permission_id_1b626275 ON public.wagtailcore_groupcollectionpermission USING btree (permission_id);


--
-- Name: wagtailcore_grouppagepermission_group_id_fc07e671; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_grouppagepermission_group_id_fc07e671 ON public.wagtailcore_grouppagepermission USING btree (group_id);


--
-- Name: wagtailcore_grouppagepermission_page_id_710b114a; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_grouppagepermission_page_id_710b114a ON public.wagtailcore_grouppagepermission USING btree (page_id);


--
-- Name: wagtailcore_grouppagepermission_permission_id_05acb22e; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_grouppagepermission_permission_id_05acb22e ON public.wagtailcore_grouppagepermission USING btree (permission_id);


--
-- Name: wagtailcore_groupsitepermission_group_id_e5cdbee4; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_groupsitepermission_group_id_e5cdbee4 ON public.wagtailcore_groupsitepermission USING btree (group_id);


--
-- Name: wagtailcore_groupsitepermission_permission_id_459b1f38; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_groupsitepermission_permission_id_459b1f38 ON public.wagtailcore_groupsitepermission USING btree (permission_id);


--
-- Name: wagtailcore_groupsitepermission_site_id_245de488; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_groupsitepermission_site_id_245de488 ON public.wagtailcore_groupsitepermission USING btree (site_id);


--
-- Name: wagtailcore_locale_language_code_03149338_like; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_locale_language_code_03149338_like ON public.wagtailcore_locale USING btree (language_code varchar_pattern_ops);


--
-- Name: wagtailcore_modellogentry_action_d2d856ee; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_modellogentry_action_d2d856ee ON public.wagtailcore_modellogentry USING btree (action);


--
-- Name: wagtailcore_modellogentry_action_d2d856ee_like; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_modellogentry_action_d2d856ee_like ON public.wagtailcore_modellogentry USING btree (action varchar_pattern_ops);


--
-- Name: wagtailcore_modellogentry_content_changed_8bc39742; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_modellogentry_content_changed_8bc39742 ON public.wagtailcore_modellogentry USING btree (content_changed);


--
-- Name: wagtailcore_modellogentry_content_type_id_68849e77; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_modellogentry_content_type_id_68849e77 ON public.wagtailcore_modellogentry USING btree (content_type_id);


--
-- Name: wagtailcore_modellogentry_object_id_e0e7d4ef; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_modellogentry_object_id_e0e7d4ef ON public.wagtailcore_modellogentry USING btree (object_id);


--
-- Name: wagtailcore_modellogentry_object_id_e0e7d4ef_like; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_modellogentry_object_id_e0e7d4ef_like ON public.wagtailcore_modellogentry USING btree (object_id varchar_pattern_ops);


--
-- Name: wagtailcore_modellogentry_revision_id_df6ca33a; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_modellogentry_revision_id_df6ca33a ON public.wagtailcore_modellogentry USING btree (revision_id);


--
-- Name: wagtailcore_modellogentry_timestamp_9694521b; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_modellogentry_timestamp_9694521b ON public.wagtailcore_modellogentry USING btree ("timestamp");


--
-- Name: wagtailcore_modellogentry_user_id_0278d1bf; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_modellogentry_user_id_0278d1bf ON public.wagtailcore_modellogentry USING btree (user_id);


--
-- Name: wagtailcore_page_alias_of_id_12945502; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_page_alias_of_id_12945502 ON public.wagtailcore_page USING btree (alias_of_id);


--
-- Name: wagtailcore_page_content_type_id_c28424df; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_page_content_type_id_c28424df ON public.wagtailcore_page USING btree (content_type_id);


--
-- Name: wagtailcore_page_first_published_at_2b5dd637; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_page_first_published_at_2b5dd637 ON public.wagtailcore_page USING btree (first_published_at);


--
-- Name: wagtailcore_page_latest_revision_id_e60fef51; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_page_latest_revision_id_e60fef51 ON public.wagtailcore_page USING btree (latest_revision_id);


--
-- Name: wagtailcore_page_live_revision_id_930bd822; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_page_live_revision_id_930bd822 ON public.wagtailcore_page USING btree (live_revision_id);


--
-- Name: wagtailcore_page_locale_id_3c7e30a6; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_page_locale_id_3c7e30a6 ON public.wagtailcore_page USING btree (locale_id);


--
-- Name: wagtailcore_page_locked_by_id_bcb86245; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_page_locked_by_id_bcb86245 ON public.wagtailcore_page USING btree (locked_by_id);


--
-- Name: wagtailcore_page_owner_id_fbf7c332; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_page_owner_id_fbf7c332 ON public.wagtailcore_page USING btree (owner_id);


--
-- Name: wagtailcore_page_path_98eba2c8_like; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_page_path_98eba2c8_like ON public.wagtailcore_page USING btree (path varchar_pattern_ops);


--
-- Name: wagtailcore_page_slug_e7c11b8f; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_page_slug_e7c11b8f ON public.wagtailcore_page USING btree (slug);


--
-- Name: wagtailcore_page_slug_e7c11b8f_like; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_page_slug_e7c11b8f_like ON public.wagtailcore_page USING btree (slug varchar_pattern_ops);


--
-- Name: wagtailcore_pagelogentry_action_c2408198; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_pagelogentry_action_c2408198 ON public.wagtailcore_pagelogentry USING btree (action);


--
-- Name: wagtailcore_pagelogentry_action_c2408198_like; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_pagelogentry_action_c2408198_like ON public.wagtailcore_pagelogentry USING btree (action varchar_pattern_ops);


--
-- Name: wagtailcore_pagelogentry_content_changed_99f27ade; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_pagelogentry_content_changed_99f27ade ON public.wagtailcore_pagelogentry USING btree (content_changed);


--
-- Name: wagtailcore_pagelogentry_content_type_id_74e7708a; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_pagelogentry_content_type_id_74e7708a ON public.wagtailcore_pagelogentry USING btree (content_type_id);


--
-- Name: wagtailcore_pagelogentry_page_id_8464e327; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_pagelogentry_page_id_8464e327 ON public.wagtailcore_pagelogentry USING btree (page_id);


--
-- Name: wagtailcore_pagelogentry_revision_id_8043d103; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_pagelogentry_revision_id_8043d103 ON public.wagtailcore_pagelogentry USING btree (revision_id);


--
-- Name: wagtailcore_pagelogentry_timestamp_deb774c4; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_pagelogentry_timestamp_deb774c4 ON public.wagtailcore_pagelogentry USING btree ("timestamp");


--
-- Name: wagtailcore_pagelogentry_user_id_604ccfd8; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_pagelogentry_user_id_604ccfd8 ON public.wagtailcore_pagelogentry USING btree (user_id);


--
-- Name: wagtailcore_pagerevision_approved_go_live_at_e56afc67; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_pagerevision_approved_go_live_at_e56afc67 ON public.wagtailcore_revision USING btree (approved_go_live_at);


--
-- Name: wagtailcore_pagerevision_created_at_66954e3b; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_pagerevision_created_at_66954e3b ON public.wagtailcore_revision USING btree (created_at);


--
-- Name: wagtailcore_pagerevision_user_id_2409d2f4; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_pagerevision_user_id_2409d2f4 ON public.wagtailcore_revision USING btree (user_id);


--
-- Name: wagtailcore_pagesubscription_page_id_a085e7a6; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_pagesubscription_page_id_a085e7a6 ON public.wagtailcore_pagesubscription USING btree (page_id);


--
-- Name: wagtailcore_pagesubscription_user_id_89d7def9; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_pagesubscription_user_id_89d7def9 ON public.wagtailcore_pagesubscription USING btree (user_id);


--
-- Name: wagtailcore_pageviewrestri_pageviewrestriction_id_f147a99a; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_pageviewrestri_pageviewrestriction_id_f147a99a ON public.wagtailcore_pageviewrestriction_groups USING btree (pageviewrestriction_id);


--
-- Name: wagtailcore_pageviewrestriction_groups_group_id_6460f223; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_pageviewrestriction_groups_group_id_6460f223 ON public.wagtailcore_pageviewrestriction_groups USING btree (group_id);


--
-- Name: wagtailcore_pageviewrestriction_page_id_15a8bea6; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_pageviewrestriction_page_id_15a8bea6 ON public.wagtailcore_pageviewrestriction USING btree (page_id);


--
-- Name: wagtailcore_referenceindex_base_content_type_id_313cf40f; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_referenceindex_base_content_type_id_313cf40f ON public.wagtailcore_referenceindex USING btree (base_content_type_id);


--
-- Name: wagtailcore_referenceindex_content_type_id_766e0336; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_referenceindex_content_type_id_766e0336 ON public.wagtailcore_referenceindex USING btree (content_type_id);


--
-- Name: wagtailcore_referenceindex_to_content_type_id_93690bbd; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_referenceindex_to_content_type_id_93690bbd ON public.wagtailcore_referenceindex USING btree (to_content_type_id);


--
-- Name: wagtailcore_revision_base_content_type_id_5b4ef7bd; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_revision_base_content_type_id_5b4ef7bd ON public.wagtailcore_revision USING btree (base_content_type_id);


--
-- Name: wagtailcore_revision_content_type_id_c8cb69c0; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_revision_content_type_id_c8cb69c0 ON public.wagtailcore_revision USING btree (content_type_id);


--
-- Name: wagtailcore_site_hostname_96b20b46; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_site_hostname_96b20b46 ON public.wagtailcore_site USING btree (hostname);


--
-- Name: wagtailcore_site_hostname_96b20b46_like; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_site_hostname_96b20b46_like ON public.wagtailcore_site USING btree (hostname varchar_pattern_ops);


--
-- Name: wagtailcore_site_root_page_id_e02fb95c; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_site_root_page_id_e02fb95c ON public.wagtailcore_site USING btree (root_page_id);


--
-- Name: wagtailcore_task_content_type_id_249ab8ba; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_task_content_type_id_249ab8ba ON public.wagtailcore_task USING btree (content_type_id);


--
-- Name: wagtailcore_taskstate_content_type_id_0a758fdc; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_taskstate_content_type_id_0a758fdc ON public.wagtailcore_taskstate USING btree (content_type_id);


--
-- Name: wagtailcore_taskstate_finished_by_id_13f98229; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_taskstate_finished_by_id_13f98229 ON public.wagtailcore_taskstate USING btree (finished_by_id);


--
-- Name: wagtailcore_taskstate_page_revision_id_9f52c88e; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_taskstate_page_revision_id_9f52c88e ON public.wagtailcore_taskstate USING btree (revision_id);


--
-- Name: wagtailcore_taskstate_task_id_c3677c34; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_taskstate_task_id_c3677c34 ON public.wagtailcore_taskstate USING btree (task_id);


--
-- Name: wagtailcore_taskstate_workflow_state_id_9239a775; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_taskstate_workflow_state_id_9239a775 ON public.wagtailcore_taskstate USING btree (workflow_state_id);


--
-- Name: wagtailcore_uploadedfile_for_content_type_id_b0fc87b2; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_uploadedfile_for_content_type_id_b0fc87b2 ON public.wagtailcore_uploadedfile USING btree (for_content_type_id);


--
-- Name: wagtailcore_uploadedfile_uploaded_by_user_id_c7580fe8; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_uploadedfile_uploaded_by_user_id_c7580fe8 ON public.wagtailcore_uploadedfile USING btree (uploaded_by_user_id);


--
-- Name: wagtailcore_workflowcontenttype_workflow_id_9aad7cd2; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_workflowcontenttype_workflow_id_9aad7cd2 ON public.wagtailcore_workflowcontenttype USING btree (workflow_id);


--
-- Name: wagtailcore_workflowpage_workflow_id_56f56ff6; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_workflowpage_workflow_id_56f56ff6 ON public.wagtailcore_workflowpage USING btree (workflow_id);


--
-- Name: wagtailcore_workflowstate_base_content_type_id_a30dc576; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_workflowstate_base_content_type_id_a30dc576 ON public.wagtailcore_workflowstate USING btree (base_content_type_id);


--
-- Name: wagtailcore_workflowstate_content_type_id_2bb78ce1; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_workflowstate_content_type_id_2bb78ce1 ON public.wagtailcore_workflowstate USING btree (content_type_id);


--
-- Name: wagtailcore_workflowstate_requested_by_id_4090bca3; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_workflowstate_requested_by_id_4090bca3 ON public.wagtailcore_workflowstate USING btree (requested_by_id);


--
-- Name: wagtailcore_workflowstate_workflow_id_1f18378f; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_workflowstate_workflow_id_1f18378f ON public.wagtailcore_workflowstate USING btree (workflow_id);


--
-- Name: wagtailcore_workflowtask_task_id_ce7716fe; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_workflowtask_task_id_ce7716fe ON public.wagtailcore_workflowtask USING btree (task_id);


--
-- Name: wagtailcore_workflowtask_workflow_id_b9717175; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailcore_workflowtask_workflow_id_b9717175 ON public.wagtailcore_workflowtask USING btree (workflow_id);


--
-- Name: wagtaildocs_document_collection_id_23881625; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtaildocs_document_collection_id_23881625 ON public.wagtaildocs_document USING btree (collection_id);


--
-- Name: wagtaildocs_document_uploaded_by_user_id_17258b41; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtaildocs_document_uploaded_by_user_id_17258b41 ON public.wagtaildocs_document USING btree (uploaded_by_user_id);


--
-- Name: wagtailembeds_embed_cache_until_26c94bb0; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailembeds_embed_cache_until_26c94bb0 ON public.wagtailembeds_embed USING btree (cache_until);


--
-- Name: wagtailembeds_embed_hash_c9bd8c9a_like; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailembeds_embed_hash_c9bd8c9a_like ON public.wagtailembeds_embed USING btree (hash varchar_pattern_ops);


--
-- Name: wagtailforms_formsubmission_page_id_e48e93e7; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailforms_formsubmission_page_id_e48e93e7 ON public.wagtailforms_formsubmission USING btree (page_id);


--
-- Name: wagtailimages_image_collection_id_c2f8af7e; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailimages_image_collection_id_c2f8af7e ON public.wagtailimages_image USING btree (collection_id);


--
-- Name: wagtailimages_image_created_at_86fa6cd4; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailimages_image_created_at_86fa6cd4 ON public.wagtailimages_image USING btree (created_at);


--
-- Name: wagtailimages_image_file_hash_fb5bbb23; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailimages_image_file_hash_fb5bbb23 ON public.wagtailimages_image USING btree (file_hash);


--
-- Name: wagtailimages_image_file_hash_fb5bbb23_like; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailimages_image_file_hash_fb5bbb23_like ON public.wagtailimages_image USING btree (file_hash varchar_pattern_ops);


--
-- Name: wagtailimages_image_uploaded_by_user_id_5d73dc75; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailimages_image_uploaded_by_user_id_5d73dc75 ON public.wagtailimages_image USING btree (uploaded_by_user_id);


--
-- Name: wagtailimages_rendition_filter_spec_1cba3201; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailimages_rendition_filter_spec_1cba3201 ON public.wagtailimages_rendition USING btree (filter_spec);


--
-- Name: wagtailimages_rendition_filter_spec_1cba3201_like; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailimages_rendition_filter_spec_1cba3201_like ON public.wagtailimages_rendition USING btree (filter_spec varchar_pattern_ops);


--
-- Name: wagtailimages_rendition_image_id_3e1fd774; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailimages_rendition_image_id_3e1fd774 ON public.wagtailimages_rendition USING btree (image_id);


--
-- Name: wagtailredirects_redirect_old_path_bb35247b; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailredirects_redirect_old_path_bb35247b ON public.wagtailredirects_redirect USING btree (old_path);


--
-- Name: wagtailredirects_redirect_old_path_bb35247b_like; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailredirects_redirect_old_path_bb35247b_like ON public.wagtailredirects_redirect USING btree (old_path varchar_pattern_ops);


--
-- Name: wagtailredirects_redirect_redirect_page_id_b5728a8f; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailredirects_redirect_redirect_page_id_b5728a8f ON public.wagtailredirects_redirect USING btree (redirect_page_id);


--
-- Name: wagtailredirects_redirect_site_id_780a0e1e; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailredirects_redirect_site_id_780a0e1e ON public.wagtailredirects_redirect USING btree (site_id);


--
-- Name: wagtailsear_autocom_476c89_gin; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailsear_autocom_476c89_gin ON public.wagtailsearch_indexentry USING gin (autocomplete);


--
-- Name: wagtailsear_body_90c85d_gin; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailsear_body_90c85d_gin ON public.wagtailsearch_indexentry USING gin (body);


--
-- Name: wagtailsear_title_9caae0_gin; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailsear_title_9caae0_gin ON public.wagtailsearch_indexentry USING gin (title);


--
-- Name: wagtailsearch_indexentry_content_type_id_62ed694f; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX wagtailsearch_indexentry_content_type_id_62ed694f ON public.wagtailsearch_indexentry USING btree (content_type_id);


--
-- Name: workflowstate_base_ct_id_idx; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX workflowstate_base_ct_id_idx ON public.wagtailcore_workflowstate USING btree (base_content_type_id, object_id);


--
-- Name: workflowstate_ct_id_idx; Type: INDEX; Schema: public; Owner: root
--

CREATE INDEX workflowstate_ct_id_idx ON public.wagtailcore_workflowstate USING btree (content_type_id, object_id);


--
-- Name: activities trg_activities_updated_at; Type: TRIGGER; Schema: public; Owner: root
--

CREATE TRIGGER trg_activities_updated_at BEFORE UPDATE ON public.activities FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();


--
-- Name: client_answers trg_client_answers_retire_prev; Type: TRIGGER; Schema: public; Owner: root
--

CREATE TRIGGER trg_client_answers_retire_prev BEFORE INSERT ON public.client_answers FOR EACH ROW EXECUTE FUNCTION public.retire_previous_current_answer();


--
-- Name: clients trg_client_updated_at; Type: TRIGGER; Schema: public; Owner: root
--

CREATE TRIGGER trg_client_updated_at BEFORE UPDATE ON public.clients FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();


--
-- Name: membership trg_membership_updated_at; Type: TRIGGER; Schema: public; Owner: root
--

CREATE TRIGGER trg_membership_updated_at BEFORE UPDATE ON public.membership FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();


--
-- Name: notes trg_notes_owner_immutable; Type: TRIGGER; Schema: public; Owner: root
--

CREATE TRIGGER trg_notes_owner_immutable BEFORE UPDATE ON public.notes FOR EACH ROW EXECUTE FUNCTION public.forbid_change_notes_owner();


--
-- Name: notes trg_notes_updated_at; Type: TRIGGER; Schema: public; Owner: root
--

CREATE TRIGGER trg_notes_updated_at BEFORE UPDATE ON public.notes FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();


--
-- Name: pages trg_pages_updated_at; Type: TRIGGER; Schema: public; Owner: root
--

CREATE TRIGGER trg_pages_updated_at BEFORE UPDATE ON public.pages FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();


--
-- Name: client_activity_participations trg_participations_updated_at; Type: TRIGGER; Schema: public; Owner: root
--

CREATE TRIGGER trg_participations_updated_at BEFORE UPDATE ON public.client_activity_participations FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();


--
-- Name: question_options trg_qoptions_updated_at; Type: TRIGGER; Schema: public; Owner: root
--

CREATE TRIGGER trg_qoptions_updated_at BEFORE UPDATE ON public.question_options FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();


--
-- Name: questionnaire_sections trg_qsections_updated_at; Type: TRIGGER; Schema: public; Owner: root
--

CREATE TRIGGER trg_qsections_updated_at BEFORE UPDATE ON public.questionnaire_sections FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();


--
-- Name: questionnaires trg_questionnaires_updated_at; Type: TRIGGER; Schema: public; Owner: root
--

CREATE TRIGGER trg_questionnaires_updated_at BEFORE UPDATE ON public.questionnaires FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();


--
-- Name: questions trg_questions_updated_at; Type: TRIGGER; Schema: public; Owner: root
--

CREATE TRIGGER trg_questions_updated_at BEFORE UPDATE ON public.questions FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();


--
-- Name: client_answers trg_uanswers_updated_at; Type: TRIGGER; Schema: public; Owner: root
--

CREATE TRIGGER trg_uanswers_updated_at BEFORE UPDATE ON public.client_answers FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();


--
-- Name: user_questionnaire_status trg_uqstatus_updated_at; Type: TRIGGER; Schema: public; Owner: root
--

CREATE TRIGGER trg_uqstatus_updated_at BEFORE UPDATE ON public.user_questionnaire_status FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();


--
-- Name: users trg_users_updated_at; Type: TRIGGER; Schema: public; Owner: root
--

CREATE TRIGGER trg_users_updated_at BEFORE UPDATE ON public.users FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();


--
-- Name: account_emailconfirmation account_emailconfirm_email_address_id_5b7f8c58_fk_account_e; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.account_emailconfirmation
    ADD CONSTRAINT account_emailconfirm_email_address_id_5b7f8c58_fk_account_e FOREIGN KEY (email_address_id) REFERENCES public.account_emailaddress(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: activities activities_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.activities
    ADD CONSTRAINT activities_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.users(id);


--
-- Name: activities activities_reviewed_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.activities
    ADD CONSTRAINT activities_reviewed_by_fkey FOREIGN KEY (reviewed_by) REFERENCES public.users(id);


--
-- Name: activity_revisions activity_revisions_activity_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.activity_revisions
    ADD CONSTRAINT activity_revisions_activity_id_fkey FOREIGN KEY (activity_id) REFERENCES public.activities(id) ON DELETE CASCADE;


--
-- Name: activity_revisions activity_revisions_editor_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.activity_revisions
    ADD CONSTRAINT activity_revisions_editor_id_fkey FOREIGN KEY (editor_id) REFERENCES public.users(id);


--
-- Name: auth_group_permissions auth_group_permissio_permission_id_84c5c92e_fk_auth_perm; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.auth_group_permissions
    ADD CONSTRAINT auth_group_permissio_permission_id_84c5c92e_fk_auth_perm FOREIGN KEY (permission_id) REFERENCES public.auth_permission(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: auth_group_permissions auth_group_permissions_group_id_b120cbf9_fk_auth_group_id; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.auth_group_permissions
    ADD CONSTRAINT auth_group_permissions_group_id_b120cbf9_fk_auth_group_id FOREIGN KEY (group_id) REFERENCES public.auth_group(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: auth_permission auth_permission_content_type_id_2f476e4b_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.auth_permission
    ADD CONSTRAINT auth_permission_content_type_id_2f476e4b_fk_django_co FOREIGN KEY (content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: client_activity_participations client_activity_participations_activity_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.client_activity_participations
    ADD CONSTRAINT client_activity_participations_activity_id_fkey FOREIGN KEY (activity_id) REFERENCES public.activities(id) ON DELETE CASCADE;


--
-- Name: client_activity_participations client_activity_participations_client_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.client_activity_participations
    ADD CONSTRAINT client_activity_participations_client_id_fkey FOREIGN KEY (client_id) REFERENCES public.clients(id) ON DELETE CASCADE;


--
-- Name: client_answer_options client_answer_options_answer_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.client_answer_options
    ADD CONSTRAINT client_answer_options_answer_id_fkey FOREIGN KEY (answer_id) REFERENCES public.client_answers(id) ON DELETE CASCADE;


--
-- Name: client_answer_options client_answer_options_option_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.client_answer_options
    ADD CONSTRAINT client_answer_options_option_id_fkey FOREIGN KEY (option_id) REFERENCES public.question_options(id) ON DELETE CASCADE;


--
-- Name: client_answers client_answers_client_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.client_answers
    ADD CONSTRAINT client_answers_client_id_fkey FOREIGN KEY (client_id) REFERENCES public.clients(id) ON DELETE CASCADE;


--
-- Name: client_answers client_answers_question_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.client_answers
    ADD CONSTRAINT client_answers_question_id_fkey FOREIGN KEY (question_id) REFERENCES public.questions(id) ON DELETE CASCADE;


--
-- Name: client_answers client_answers_questionnaire_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.client_answers
    ADD CONSTRAINT client_answers_questionnaire_id_fkey FOREIGN KEY (questionnaire_id) REFERENCES public.questionnaires(id) ON DELETE CASCADE;


--
-- Name: client_answers client_answers_section_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.client_answers
    ADD CONSTRAINT client_answers_section_id_fkey FOREIGN KEY (section_id) REFERENCES public.questionnaire_sections(id) ON DELETE CASCADE;


--
-- Name: client_profiles client_profiles_client_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.client_profiles
    ADD CONSTRAINT client_profiles_client_id_fkey FOREIGN KEY (client_id) REFERENCES public.clients(id) ON DELETE CASCADE;


--
-- Name: django_admin_log django_admin_log_content_type_id_c4bce8eb_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.django_admin_log
    ADD CONSTRAINT django_admin_log_content_type_id_c4bce8eb_fk_django_co FOREIGN KEY (content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: django_celery_beat_periodictask django_celery_beat_p_clocked_id_47a69f82_fk_django_ce; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.django_celery_beat_periodictask
    ADD CONSTRAINT django_celery_beat_p_clocked_id_47a69f82_fk_django_ce FOREIGN KEY (clocked_id) REFERENCES public.django_celery_beat_clockedschedule(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: django_celery_beat_periodictask django_celery_beat_p_crontab_id_d3cba168_fk_django_ce; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.django_celery_beat_periodictask
    ADD CONSTRAINT django_celery_beat_p_crontab_id_d3cba168_fk_django_ce FOREIGN KEY (crontab_id) REFERENCES public.django_celery_beat_crontabschedule(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: django_celery_beat_periodictask django_celery_beat_p_interval_id_a8ca27da_fk_django_ce; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.django_celery_beat_periodictask
    ADD CONSTRAINT django_celery_beat_p_interval_id_a8ca27da_fk_django_ce FOREIGN KEY (interval_id) REFERENCES public.django_celery_beat_intervalschedule(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: django_celery_beat_periodictask django_celery_beat_p_solar_id_a87ce72c_fk_django_ce; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.django_celery_beat_periodictask
    ADD CONSTRAINT django_celery_beat_p_solar_id_a87ce72c_fk_django_ce FOREIGN KEY (solar_id) REFERENCES public.django_celery_beat_solarschedule(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: activities fk_activities_current_rev; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.activities
    ADD CONSTRAINT fk_activities_current_rev FOREIGN KEY (current_revision_id) REFERENCES public.activity_revisions(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: pages fk_pages_current_rev; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.pages
    ADD CONSTRAINT fk_pages_current_rev FOREIGN KEY (current_revision_id) REFERENCES public.page_revisions(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: client_activity_participations fk_participation_payment; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.client_activity_participations
    ADD CONSTRAINT fk_participation_payment FOREIGN KEY (payment_id) REFERENCES public.payments(id);


--
-- Name: manual_actions manual_actions_admin_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.manual_actions
    ADD CONSTRAINT manual_actions_admin_id_fkey FOREIGN KEY (admin_id) REFERENCES public.users(id);


--
-- Name: manual_actions manual_actions_target_client_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.manual_actions
    ADD CONSTRAINT manual_actions_target_client_id_fkey FOREIGN KEY (target_client_id) REFERENCES public.clients(id);


--
-- Name: membership membership_client_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.membership
    ADD CONSTRAINT membership_client_id_fkey FOREIGN KEY (client_id) REFERENCES public.clients(id) ON DELETE CASCADE;


--
-- Name: notes notes_client_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.notes
    ADD CONSTRAINT notes_client_id_fkey FOREIGN KEY (client_id) REFERENCES public.clients(id) ON DELETE CASCADE;


--
-- Name: notes notes_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.notes
    ADD CONSTRAINT notes_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: page_revisions page_revisions_editor_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.page_revisions
    ADD CONSTRAINT page_revisions_editor_id_fkey FOREIGN KEY (editor_id) REFERENCES public.users(id);


--
-- Name: page_revisions page_revisions_page_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.page_revisions
    ADD CONSTRAINT page_revisions_page_id_fkey FOREIGN KEY (page_id) REFERENCES public.pages(id) ON DELETE CASCADE;


--
-- Name: pages_activitypage pages_activitypage_cover_image_id_b0b5e40e_fk_wagtailim; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.pages_activitypage
    ADD CONSTRAINT pages_activitypage_cover_image_id_b0b5e40e_fk_wagtailim FOREIGN KEY (cover_image_id) REFERENCES public.wagtailimages_image(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: pages_activitypage pages_activitypage_page_ptr_id_9870754f_fk_wagtailcore_page_id; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.pages_activitypage
    ADD CONSTRAINT pages_activitypage_page_ptr_id_9870754f_fk_wagtailcore_page_id FOREIGN KEY (page_ptr_id) REFERENCES public.wagtailcore_page(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: pages pages_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.pages
    ADD CONSTRAINT pages_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.users(id);


--
-- Name: pages_homepage pages_homepage_hero_image_id_b119d33f_fk_wagtailimages_image_id; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.pages_homepage
    ADD CONSTRAINT pages_homepage_hero_image_id_b119d33f_fk_wagtailimages_image_id FOREIGN KEY (hero_image_id) REFERENCES public.wagtailimages_image(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: pages_homepage pages_homepage_page_ptr_id_5b805d74_fk_wagtailcore_page_id; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.pages_homepage
    ADD CONSTRAINT pages_homepage_page_ptr_id_5b805d74_fk_wagtailcore_page_id FOREIGN KEY (page_ptr_id) REFERENCES public.wagtailcore_page(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: pages pages_reviewed_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.pages
    ADD CONSTRAINT pages_reviewed_by_fkey FOREIGN KEY (reviewed_by) REFERENCES public.users(id);


--
-- Name: pages_staticpage pages_staticpage_cover_image_id_c7b49a5f_fk_wagtailim; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.pages_staticpage
    ADD CONSTRAINT pages_staticpage_cover_image_id_c7b49a5f_fk_wagtailim FOREIGN KEY (cover_image_id) REFERENCES public.wagtailimages_image(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: pages_staticpage pages_staticpage_page_ptr_id_70b0bae9_fk_wagtailcore_page_id; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.pages_staticpage
    ADD CONSTRAINT pages_staticpage_page_ptr_id_70b0bae9_fk_wagtailcore_page_id FOREIGN KEY (page_ptr_id) REFERENCES public.wagtailcore_page(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: payments payments_activity_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.payments
    ADD CONSTRAINT payments_activity_id_fkey FOREIGN KEY (activity_id) REFERENCES public.activities(id);


--
-- Name: payments payments_client_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.payments
    ADD CONSTRAINT payments_client_id_fkey FOREIGN KEY (client_id) REFERENCES public.clients(id) ON DELETE CASCADE;


--
-- Name: question_options question_options_question_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.question_options
    ADD CONSTRAINT question_options_question_id_fkey FOREIGN KEY (question_id) REFERENCES public.questions(id) ON DELETE CASCADE;


--
-- Name: questionnaire_sections questionnaire_sections_questionnaire_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.questionnaire_sections
    ADD CONSTRAINT questionnaire_sections_questionnaire_id_fkey FOREIGN KEY (questionnaire_id) REFERENCES public.questionnaires(id) ON DELETE CASCADE;


--
-- Name: questions questions_questionnaire_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.questions
    ADD CONSTRAINT questions_questionnaire_id_fkey FOREIGN KEY (questionnaire_id) REFERENCES public.questionnaires(id) ON DELETE CASCADE;


--
-- Name: questions questions_section_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.questions
    ADD CONSTRAINT questions_section_id_fkey FOREIGN KEY (section_id) REFERENCES public.questionnaire_sections(id) ON DELETE CASCADE;


--
-- Name: socialaccount_socialtoken socialaccount_social_account_id_951f210e_fk_socialacc; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.socialaccount_socialtoken
    ADD CONSTRAINT socialaccount_social_account_id_951f210e_fk_socialacc FOREIGN KEY (account_id) REFERENCES public.socialaccount_socialaccount(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: socialaccount_socialtoken socialaccount_social_app_id_636a42d7_fk_socialacc; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.socialaccount_socialtoken
    ADD CONSTRAINT socialaccount_social_app_id_636a42d7_fk_socialacc FOREIGN KEY (app_id) REFERENCES public.socialaccount_socialapp(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: socialaccount_socialapp_sites socialaccount_social_site_id_2579dee5_fk_django_si; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.socialaccount_socialapp_sites
    ADD CONSTRAINT socialaccount_social_site_id_2579dee5_fk_django_si FOREIGN KEY (site_id) REFERENCES public.django_site(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: socialaccount_socialapp_sites socialaccount_social_socialapp_id_97fb6e7d_fk_socialacc; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.socialaccount_socialapp_sites
    ADD CONSTRAINT socialaccount_social_socialapp_id_97fb6e7d_fk_socialacc FOREIGN KEY (socialapp_id) REFERENCES public.socialaccount_socialapp(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: taggit_taggeditem taggit_taggeditem_content_type_id_9957a03c_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.taggit_taggeditem
    ADD CONSTRAINT taggit_taggeditem_content_type_id_9957a03c_fk_django_co FOREIGN KEY (content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: taggit_taggeditem taggit_taggeditem_tag_id_f4f5b767_fk_taggit_tag_id; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.taggit_taggeditem
    ADD CONSTRAINT taggit_taggeditem_tag_id_f4f5b767_fk_taggit_tag_id FOREIGN KEY (tag_id) REFERENCES public.taggit_tag(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: user_questionnaire_status user_questionnaire_status_client_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.user_questionnaire_status
    ADD CONSTRAINT user_questionnaire_status_client_id_fkey FOREIGN KEY (client_id) REFERENCES public.clients(id) ON DELETE CASCADE;


--
-- Name: user_questionnaire_status user_questionnaire_status_questionnaire_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.user_questionnaire_status
    ADD CONSTRAINT user_questionnaire_status_questionnaire_id_fkey FOREIGN KEY (questionnaire_id) REFERENCES public.questionnaires(id) ON DELETE CASCADE;


--
-- Name: user_questionnaire_status user_questionnaire_status_section_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.user_questionnaire_status
    ADD CONSTRAINT user_questionnaire_status_section_id_fkey FOREIGN KEY (section_id) REFERENCES public.questionnaire_sections(id) ON DELETE CASCADE;


--
-- Name: users_groups users_user_groups_group_id_9afc8d0e_fk_auth_group_id; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.users_groups
    ADD CONSTRAINT users_user_groups_group_id_9afc8d0e_fk_auth_group_id FOREIGN KEY (group_id) REFERENCES public.auth_group(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: users_groups users_user_groups_user_id_5f6f5a90_fk_users_id; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.users_groups
    ADD CONSTRAINT users_user_groups_user_id_5f6f5a90_fk_users_id FOREIGN KEY (user_id) REFERENCES public.users(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: users_permissions users_user_permissio_permission_id_6d08dcd2_fk_auth_perm; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.users_permissions
    ADD CONSTRAINT users_user_permissio_permission_id_6d08dcd2_fk_auth_perm FOREIGN KEY (permission_id) REFERENCES public.auth_permission(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: users_permissions users_user_permissions_user_id_92473840_fk_users_id; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.users_permissions
    ADD CONSTRAINT users_user_permissions_user_id_92473840_fk_users_id FOREIGN KEY (user_id) REFERENCES public.users(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailadmin_editingsession wagtailadmin_editing_content_type_id_4df7730e_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailadmin_editingsession
    ADD CONSTRAINT wagtailadmin_editing_content_type_id_4df7730e_fk_django_co FOREIGN KEY (content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailadmin_editingsession wagtailadmin_editingsession_user_id_6e1a9b70_fk_users_id; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailadmin_editingsession
    ADD CONSTRAINT wagtailadmin_editingsession_user_id_6e1a9b70_fk_users_id FOREIGN KEY (user_id) REFERENCES public.users(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_collectionviewrestriction wagtailcore_collecti_collection_id_761908ec_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_collectionviewrestriction
    ADD CONSTRAINT wagtailcore_collecti_collection_id_761908ec_fk_wagtailco FOREIGN KEY (collection_id) REFERENCES public.wagtailcore_collection(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_collectionviewrestriction_groups wagtailcore_collecti_collectionviewrestri_47320efd_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_collectionviewrestriction_groups
    ADD CONSTRAINT wagtailcore_collecti_collectionviewrestri_47320efd_fk_wagtailco FOREIGN KEY (collectionviewrestriction_id) REFERENCES public.wagtailcore_collectionviewrestriction(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_collectionviewrestriction_groups wagtailcore_collecti_group_id_1823f2a3_fk_auth_grou; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_collectionviewrestriction_groups
    ADD CONSTRAINT wagtailcore_collecti_group_id_1823f2a3_fk_auth_grou FOREIGN KEY (group_id) REFERENCES public.auth_group(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_comment wagtailcore_comment_page_id_108444b5_fk_wagtailcore_page_id; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_comment
    ADD CONSTRAINT wagtailcore_comment_page_id_108444b5_fk_wagtailcore_page_id FOREIGN KEY (page_id) REFERENCES public.wagtailcore_page(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_comment wagtailcore_comment_revision_created_id_1d058279_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_comment
    ADD CONSTRAINT wagtailcore_comment_revision_created_id_1d058279_fk_wagtailco FOREIGN KEY (revision_created_id) REFERENCES public.wagtailcore_revision(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_commentreply wagtailcore_commentr_comment_id_afc7e027_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_commentreply
    ADD CONSTRAINT wagtailcore_commentr_comment_id_afc7e027_fk_wagtailco FOREIGN KEY (comment_id) REFERENCES public.wagtailcore_comment(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_groupapprovaltask_groups wagtailcore_groupapp_group_id_2e64b61f_fk_auth_grou; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_groupapprovaltask_groups
    ADD CONSTRAINT wagtailcore_groupapp_group_id_2e64b61f_fk_auth_grou FOREIGN KEY (group_id) REFERENCES public.auth_group(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_groupapprovaltask_groups wagtailcore_groupapp_groupapprovaltask_id_9a9255ea_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_groupapprovaltask_groups
    ADD CONSTRAINT wagtailcore_groupapp_groupapprovaltask_id_9a9255ea_fk_wagtailco FOREIGN KEY (groupapprovaltask_id) REFERENCES public.wagtailcore_groupapprovaltask(task_ptr_id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_groupapprovaltask wagtailcore_groupapp_task_ptr_id_cfe58781_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_groupapprovaltask
    ADD CONSTRAINT wagtailcore_groupapp_task_ptr_id_cfe58781_fk_wagtailco FOREIGN KEY (task_ptr_id) REFERENCES public.wagtailcore_task(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_groupcollectionpermission wagtailcore_groupcol_collection_id_5423575a_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_groupcollectionpermission
    ADD CONSTRAINT wagtailcore_groupcol_collection_id_5423575a_fk_wagtailco FOREIGN KEY (collection_id) REFERENCES public.wagtailcore_collection(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_groupcollectionpermission wagtailcore_groupcol_group_id_05d61460_fk_auth_grou; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_groupcollectionpermission
    ADD CONSTRAINT wagtailcore_groupcol_group_id_05d61460_fk_auth_grou FOREIGN KEY (group_id) REFERENCES public.auth_group(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_groupcollectionpermission wagtailcore_groupcol_permission_id_1b626275_fk_auth_perm; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_groupcollectionpermission
    ADD CONSTRAINT wagtailcore_groupcol_permission_id_1b626275_fk_auth_perm FOREIGN KEY (permission_id) REFERENCES public.auth_permission(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_grouppagepermission wagtailcore_grouppag_group_id_fc07e671_fk_auth_grou; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_grouppagepermission
    ADD CONSTRAINT wagtailcore_grouppag_group_id_fc07e671_fk_auth_grou FOREIGN KEY (group_id) REFERENCES public.auth_group(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_grouppagepermission wagtailcore_grouppag_page_id_710b114a_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_grouppagepermission
    ADD CONSTRAINT wagtailcore_grouppag_page_id_710b114a_fk_wagtailco FOREIGN KEY (page_id) REFERENCES public.wagtailcore_page(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_grouppagepermission wagtailcore_grouppag_permission_id_05acb22e_fk_auth_perm; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_grouppagepermission
    ADD CONSTRAINT wagtailcore_grouppag_permission_id_05acb22e_fk_auth_perm FOREIGN KEY (permission_id) REFERENCES public.auth_permission(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_groupsitepermission wagtailcore_groupsit_group_id_e5cdbee4_fk_auth_grou; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_groupsitepermission
    ADD CONSTRAINT wagtailcore_groupsit_group_id_e5cdbee4_fk_auth_grou FOREIGN KEY (group_id) REFERENCES public.auth_group(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_groupsitepermission wagtailcore_groupsit_permission_id_459b1f38_fk_auth_perm; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_groupsitepermission
    ADD CONSTRAINT wagtailcore_groupsit_permission_id_459b1f38_fk_auth_perm FOREIGN KEY (permission_id) REFERENCES public.auth_permission(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_groupsitepermission wagtailcore_groupsit_site_id_245de488_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_groupsitepermission
    ADD CONSTRAINT wagtailcore_groupsit_site_id_245de488_fk_wagtailco FOREIGN KEY (site_id) REFERENCES public.wagtailcore_site(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_modellogentry wagtailcore_modellog_content_type_id_68849e77_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_modellogentry
    ADD CONSTRAINT wagtailcore_modellog_content_type_id_68849e77_fk_django_co FOREIGN KEY (content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_page wagtailcore_page_alias_of_id_12945502_fk_wagtailcore_page_id; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_page
    ADD CONSTRAINT wagtailcore_page_alias_of_id_12945502_fk_wagtailcore_page_id FOREIGN KEY (alias_of_id) REFERENCES public.wagtailcore_page(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_page wagtailcore_page_content_type_id_c28424df_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_page
    ADD CONSTRAINT wagtailcore_page_content_type_id_c28424df_fk_django_co FOREIGN KEY (content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_page wagtailcore_page_latest_revision_id_e60fef51_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_page
    ADD CONSTRAINT wagtailcore_page_latest_revision_id_e60fef51_fk_wagtailco FOREIGN KEY (latest_revision_id) REFERENCES public.wagtailcore_revision(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_page wagtailcore_page_live_revision_id_930bd822_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_page
    ADD CONSTRAINT wagtailcore_page_live_revision_id_930bd822_fk_wagtailco FOREIGN KEY (live_revision_id) REFERENCES public.wagtailcore_revision(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_page wagtailcore_page_locale_id_3c7e30a6_fk_wagtailcore_locale_id; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_page
    ADD CONSTRAINT wagtailcore_page_locale_id_3c7e30a6_fk_wagtailcore_locale_id FOREIGN KEY (locale_id) REFERENCES public.wagtailcore_locale(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_pagelogentry wagtailcore_pageloge_content_type_id_74e7708a_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_pagelogentry
    ADD CONSTRAINT wagtailcore_pageloge_content_type_id_74e7708a_fk_django_co FOREIGN KEY (content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_pagesubscription wagtailcore_pagesubs_page_id_a085e7a6_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_pagesubscription
    ADD CONSTRAINT wagtailcore_pagesubs_page_id_a085e7a6_fk_wagtailco FOREIGN KEY (page_id) REFERENCES public.wagtailcore_page(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_pageviewrestriction_groups wagtailcore_pageview_group_id_6460f223_fk_auth_grou; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_pageviewrestriction_groups
    ADD CONSTRAINT wagtailcore_pageview_group_id_6460f223_fk_auth_grou FOREIGN KEY (group_id) REFERENCES public.auth_group(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_pageviewrestriction wagtailcore_pageview_page_id_15a8bea6_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_pageviewrestriction
    ADD CONSTRAINT wagtailcore_pageview_page_id_15a8bea6_fk_wagtailco FOREIGN KEY (page_id) REFERENCES public.wagtailcore_page(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_pageviewrestriction_groups wagtailcore_pageview_pageviewrestriction__f147a99a_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_pageviewrestriction_groups
    ADD CONSTRAINT wagtailcore_pageview_pageviewrestriction__f147a99a_fk_wagtailco FOREIGN KEY (pageviewrestriction_id) REFERENCES public.wagtailcore_pageviewrestriction(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_referenceindex wagtailcore_referenc_base_content_type_id_313cf40f_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_referenceindex
    ADD CONSTRAINT wagtailcore_referenc_base_content_type_id_313cf40f_fk_django_co FOREIGN KEY (base_content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_referenceindex wagtailcore_referenc_content_type_id_766e0336_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_referenceindex
    ADD CONSTRAINT wagtailcore_referenc_content_type_id_766e0336_fk_django_co FOREIGN KEY (content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_referenceindex wagtailcore_referenc_to_content_type_id_93690bbd_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_referenceindex
    ADD CONSTRAINT wagtailcore_referenc_to_content_type_id_93690bbd_fk_django_co FOREIGN KEY (to_content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_revision wagtailcore_revision_base_content_type_id_5b4ef7bd_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_revision
    ADD CONSTRAINT wagtailcore_revision_base_content_type_id_5b4ef7bd_fk_django_co FOREIGN KEY (base_content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_revision wagtailcore_revision_content_type_id_c8cb69c0_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_revision
    ADD CONSTRAINT wagtailcore_revision_content_type_id_c8cb69c0_fk_django_co FOREIGN KEY (content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_site wagtailcore_site_root_page_id_e02fb95c_fk_wagtailcore_page_id; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_site
    ADD CONSTRAINT wagtailcore_site_root_page_id_e02fb95c_fk_wagtailcore_page_id FOREIGN KEY (root_page_id) REFERENCES public.wagtailcore_page(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_task wagtailcore_task_content_type_id_249ab8ba_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_task
    ADD CONSTRAINT wagtailcore_task_content_type_id_249ab8ba_fk_django_co FOREIGN KEY (content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_taskstate wagtailcore_taskstat_content_type_id_0a758fdc_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_taskstate
    ADD CONSTRAINT wagtailcore_taskstat_content_type_id_0a758fdc_fk_django_co FOREIGN KEY (content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_taskstate wagtailcore_taskstat_revision_id_df25a499_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_taskstate
    ADD CONSTRAINT wagtailcore_taskstat_revision_id_df25a499_fk_wagtailco FOREIGN KEY (revision_id) REFERENCES public.wagtailcore_revision(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_taskstate wagtailcore_taskstat_workflow_state_id_9239a775_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_taskstate
    ADD CONSTRAINT wagtailcore_taskstat_workflow_state_id_9239a775_fk_wagtailco FOREIGN KEY (workflow_state_id) REFERENCES public.wagtailcore_workflowstate(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_taskstate wagtailcore_taskstate_task_id_c3677c34_fk_wagtailcore_task_id; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_taskstate
    ADD CONSTRAINT wagtailcore_taskstate_task_id_c3677c34_fk_wagtailcore_task_id FOREIGN KEY (task_id) REFERENCES public.wagtailcore_task(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_uploadedfile wagtailcore_uploaded_for_content_type_id_b0fc87b2_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_uploadedfile
    ADD CONSTRAINT wagtailcore_uploaded_for_content_type_id_b0fc87b2_fk_django_co FOREIGN KEY (for_content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_uploadedfile wagtailcore_uploaded_uploaded_by_user_id_c7580fe8_fk_users_id; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_uploadedfile
    ADD CONSTRAINT wagtailcore_uploaded_uploaded_by_user_id_c7580fe8_fk_users_id FOREIGN KEY (uploaded_by_user_id) REFERENCES public.users(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_workflowstate wagtailcore_workflow_base_content_type_id_a30dc576_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_workflowstate
    ADD CONSTRAINT wagtailcore_workflow_base_content_type_id_a30dc576_fk_django_co FOREIGN KEY (base_content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_workflowstate wagtailcore_workflow_content_type_id_2bb78ce1_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_workflowstate
    ADD CONSTRAINT wagtailcore_workflow_content_type_id_2bb78ce1_fk_django_co FOREIGN KEY (content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_workflowcontenttype wagtailcore_workflow_content_type_id_b261bb37_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_workflowcontenttype
    ADD CONSTRAINT wagtailcore_workflow_content_type_id_b261bb37_fk_django_co FOREIGN KEY (content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_workflowstate wagtailcore_workflow_current_task_state_i_3a1a0632_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_workflowstate
    ADD CONSTRAINT wagtailcore_workflow_current_task_state_i_3a1a0632_fk_wagtailco FOREIGN KEY (current_task_state_id) REFERENCES public.wagtailcore_taskstate(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_workflowpage wagtailcore_workflow_page_id_81e7bab6_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_workflowpage
    ADD CONSTRAINT wagtailcore_workflow_page_id_81e7bab6_fk_wagtailco FOREIGN KEY (page_id) REFERENCES public.wagtailcore_page(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_workflowtask wagtailcore_workflow_task_id_ce7716fe_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_workflowtask
    ADD CONSTRAINT wagtailcore_workflow_task_id_ce7716fe_fk_wagtailco FOREIGN KEY (task_id) REFERENCES public.wagtailcore_task(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_workflowstate wagtailcore_workflow_workflow_id_1f18378f_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_workflowstate
    ADD CONSTRAINT wagtailcore_workflow_workflow_id_1f18378f_fk_wagtailco FOREIGN KEY (workflow_id) REFERENCES public.wagtailcore_workflow(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_workflowpage wagtailcore_workflow_workflow_id_56f56ff6_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_workflowpage
    ADD CONSTRAINT wagtailcore_workflow_workflow_id_56f56ff6_fk_wagtailco FOREIGN KEY (workflow_id) REFERENCES public.wagtailcore_workflow(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_workflowcontenttype wagtailcore_workflow_workflow_id_9aad7cd2_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_workflowcontenttype
    ADD CONSTRAINT wagtailcore_workflow_workflow_id_9aad7cd2_fk_wagtailco FOREIGN KEY (workflow_id) REFERENCES public.wagtailcore_workflow(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailcore_workflowtask wagtailcore_workflow_workflow_id_b9717175_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailcore_workflowtask
    ADD CONSTRAINT wagtailcore_workflow_workflow_id_b9717175_fk_wagtailco FOREIGN KEY (workflow_id) REFERENCES public.wagtailcore_workflow(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtaildocs_document wagtaildocs_document_collection_id_23881625_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtaildocs_document
    ADD CONSTRAINT wagtaildocs_document_collection_id_23881625_fk_wagtailco FOREIGN KEY (collection_id) REFERENCES public.wagtailcore_collection(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailforms_formsubmission wagtailforms_formsub_page_id_e48e93e7_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailforms_formsubmission
    ADD CONSTRAINT wagtailforms_formsub_page_id_e48e93e7_fk_wagtailco FOREIGN KEY (page_id) REFERENCES public.wagtailcore_page(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailimages_image wagtailimages_image_collection_id_c2f8af7e_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailimages_image
    ADD CONSTRAINT wagtailimages_image_collection_id_c2f8af7e_fk_wagtailco FOREIGN KEY (collection_id) REFERENCES public.wagtailcore_collection(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailimages_rendition wagtailimages_rendit_image_id_3e1fd774_fk_wagtailim; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailimages_rendition
    ADD CONSTRAINT wagtailimages_rendit_image_id_3e1fd774_fk_wagtailim FOREIGN KEY (image_id) REFERENCES public.wagtailimages_image(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailredirects_redirect wagtailredirects_red_redirect_page_id_b5728a8f_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailredirects_redirect
    ADD CONSTRAINT wagtailredirects_red_redirect_page_id_b5728a8f_fk_wagtailco FOREIGN KEY (redirect_page_id) REFERENCES public.wagtailcore_page(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailredirects_redirect wagtailredirects_red_site_id_780a0e1e_fk_wagtailco; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailredirects_redirect
    ADD CONSTRAINT wagtailredirects_red_site_id_780a0e1e_fk_wagtailco FOREIGN KEY (site_id) REFERENCES public.wagtailcore_site(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: wagtailsearch_indexentry wagtailsearch_indexe_content_type_id_62ed694f_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: root
--

ALTER TABLE ONLY public.wagtailsearch_indexentry
    ADD CONSTRAINT wagtailsearch_indexe_content_type_id_62ed694f_fk_django_co FOREIGN KEY (content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: notes; Type: ROW SECURITY; Schema: public; Owner: root
--

ALTER TABLE public.notes ENABLE ROW LEVEL SECURITY;

--
-- PostgreSQL database dump complete
--

\unrestrict IEe7OHqvTOPveOhxMQum1OtsgInIV9pwEsNGDizVhBhlFtZCmNKcEG67tYZ5nIF

