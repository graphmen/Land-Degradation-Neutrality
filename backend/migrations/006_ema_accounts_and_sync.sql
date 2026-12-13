-- 006_ema_accounts_and_sync.sql
-- Durable EMA Zimbabwe LDN Account Management, Security Audit Log, and Modular Field Submissions
-- Run in Supabase SQL Editor (ldn schema)

CREATE SCHEMA IF NOT EXISTS ldn;

CREATE TABLE IF NOT EXISTS ldn.ema_users (
  id TEXT PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  full_name TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'district_verifier',
  status TEXT NOT NULL DEFAULT 'active', -- active | pending | suspended | rejected
  active BOOLEAN NOT NULL DEFAULT TRUE,
  station TEXT NOT NULL DEFAULT 'EMA Zimbabwe',
  province TEXT NOT NULL DEFAULT 'Harare',
  district TEXT NOT NULL DEFAULT '',
  team_id TEXT NOT NULL DEFAULT '',
  phone TEXT NOT NULL DEFAULT '',
  password_hash TEXT NOT NULL,
  registration_notes TEXT NOT NULL DEFAULT '',
  approved_by TEXT,
  approved_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  last_login_at TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_ema_users_email ON ldn.ema_users (LOWER(email));
CREATE INDEX IF NOT EXISTS idx_ema_users_status ON ldn.ema_users (status);

CREATE TABLE IF NOT EXISTS ldn.ema_access_log (
  id TEXT PRIMARY KEY,
  timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  action TEXT NOT NULL,
  actor_email TEXT NOT NULL,
  actor_role TEXT NOT NULL,
  target TEXT,
  detail TEXT NOT NULL DEFAULT ''
);

CREATE INDEX IF NOT EXISTS idx_ema_access_log_ts ON ldn.ema_access_log (timestamp DESC);

CREATE TABLE IF NOT EXISTS ldn.modular_submissions (
  submission_id TEXT PRIMARY KEY,
  module_id TEXT NOT NULL,
  submitted_by TEXT,
  province TEXT,
  district TEXT,
  verification_status TEXT NOT NULL DEFAULT 'submitted',
  payload JSONB NOT NULL,
  received_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_modular_submissions_module ON ldn.modular_submissions (module_id);
CREATE INDEX IF NOT EXISTS idx_modular_submissions_received ON ldn.modular_submissions (received_at DESC);
