-- ============================================================================
-- EMA ZIMBABWE LDN — ONE-CLICK FRESH SUPABASE DATABASE SETUP
-- Run this ENTIRE script once in Supabase Dashboard -> SQL Editor -> New Query
-- ============================================================================

CREATE SCHEMA IF NOT EXISTS ldn;

-- Allow Supabase PostgREST API access to the ldn schema
GRANT USAGE ON SCHEMA ldn TO anon, authenticated, service_role;
GRANT ALL ON ALL TABLES IN SCHEMA ldn TO service_role;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA ldn TO authenticated;
ALTER DEFAULT PRIVILEGES IN SCHEMA ldn GRANT ALL ON TABLES TO service_role;

-- 1. OFFICER ACCOUNTS (Web Portal + Android Mobile App)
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

-- 2. SECURITY & SYNC AUDIT LOG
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

-- 3. MODULAR FIELD SUBMISSIONS (Pressures, Restoration SO4/SO5, Future Modules)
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

-- 4. LAND COVER & DEGRADATION VALIDATIONS (SO1-1 / SO1-2)
CREATE TABLE IF NOT EXISTS ldn.ldn_validations (
  kobo_id TEXT PRIMARY KEY,
  uuid TEXT,
  ceid TEXT,
  province TEXT,
  district TEXT,
  ward TEXT,
  team TEXT,
  lat DOUBLE PRECISION,
  lng DOUBLE PRECISION,
  altitude DOUBLE PRECISION,
  accuracy DOUBLE PRECISION,
  land_cover TEXT,
  land_use TEXT,
  matches_baseline TEXT,
  veg_cover TEXT,
  erosion_signs TEXT,
  severity TEXT,
  raw_data JSONB,
  submission_time TIMESTAMPTZ DEFAULT NOW(),
  verification_status TEXT DEFAULT 'submitted',
  data_tier TEXT DEFAULT 'field_unverified',
  reporting_period TEXT DEFAULT '2020-2023',
  code_list_version TEXT DEFAULT '1.0',
  baseline_period_id TEXT DEFAULT '2000-2015'
);

-- 5. SOIL CORE & LAB SOC SAMPLES (SO1-3)
CREATE TABLE IF NOT EXISTS ldn.soil_samples (
  kobo_id TEXT PRIMARY KEY,
  uuid TEXT,
  ceid TEXT,
  province TEXT,
  district TEXT,
  ward TEXT,
  team TEXT,
  sample_collected TEXT,
  sample_position TEXT,
  lat DOUBLE PRECISION,
  lng DOUBLE PRECISION,
  depth_cm DOUBLE PRECISION,
  moisture TEXT,
  munsell_color TEXT,
  texture TEXT,
  raw_data JSONB,
  submission_time TIMESTAMPTZ DEFAULT NOW(),
  verification_status TEXT DEFAULT 'submitted',
  data_tier TEXT DEFAULT 'field_unverified',
  reporting_period TEXT DEFAULT '2020-2023',
  code_list_version TEXT DEFAULT '1.0',
  baseline_period_id TEXT DEFAULT '2000-2015'
);

-- 6. DRYLANDS & ILUP OBSERVATIONS (SO2 / SO3)
CREATE TABLE IF NOT EXISTS ldn.drylands_observations (
  kobo_id TEXT PRIMARY KEY,
  uuid TEXT,
  enumerator TEXT,
  province TEXT,
  district TEXT,
  ward TEXT,
  lat DOUBLE PRECISION,
  lng DOUBLE PRECISION,
  area_type TEXT,
  dominant_soil TEXT,
  dist_river_m DOUBLE PRECISION,
  dist_wetland_m DOUBLE PRECISION,
  dist_road_m DOUBLE PRECISION,
  interventions TEXT,
  priority TEXT,
  veg_cover TEXT,
  vegetation_condition TEXT,
  erosion_severity TEXT,
  raw_data JSONB,
  submission_time TIMESTAMPTZ DEFAULT NOW(),
  verification_status TEXT DEFAULT 'submitted',
  data_tier TEXT DEFAULT 'field_unverified',
  reporting_period TEXT DEFAULT '2020-2023',
  code_list_version TEXT DEFAULT '1.0',
  baseline_period_id TEXT DEFAULT '2000-2015'
);

-- 7. VERIFICATION LOG
CREATE TABLE IF NOT EXISTS ldn.verification_log (
  id TEXT PRIMARY KEY,
  dataset TEXT NOT NULL,
  record_id TEXT NOT NULL,
  from_status TEXT,
  to_status TEXT NOT NULL,
  actor TEXT NOT NULL,
  role TEXT,
  note TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Refresh PostgREST schema cache
NOTIFY pgrst, 'reload schema';
