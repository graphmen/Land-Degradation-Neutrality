import crypto from "crypto";
import fs from "fs/promises";
import path from "path";
import { cookies } from "next/headers";
import {
  supabaseDeleteLdn,
  supabaseInsertLdn,
  supabaseSelectLdn,
  supabaseUpsertLdn,
} from "@/lib/supabase-rest";

export type EmaRole =
  | "national_reporting_officer"
  | "district_verifier"
  | "gis_lead"
  | "ict_dba"
  | "public_donor";

export type AccountStatus = "active" | "pending" | "suspended" | "rejected";

export type StoredUser = {
  id: string;
  email: string;
  full_name: string;
  role: EmaRole;
  status: AccountStatus;
  station: string;
  province: string;
  district: string;
  team_id: string;
  phone: string;
  active: boolean;
  password_hash: string; // "scrypt:<saltHex>:<derivedHex>"
  registration_notes: string;
  approved_by: string | null;
  approved_at: string | null;
  created_at: string;
  last_login_at: string | null;
};

export type PublicUser = Omit<StoredUser, "password_hash"> & {
  is_master?: boolean;
};

export const MASTER_SUPER_USER_EMAIL = (
  process.env.EMA_MASTER_SUPER_USER_EMAIL || "manuza3993@gmail.com"
).trim().toLowerCase();

export const MAX_SUPER_USERS = 2;

export function isMasterSuperUser(email?: string | null): boolean {
  return Boolean(email && email.trim().toLowerCase() === MASTER_SUPER_USER_EMAIL);
}

export type AccessLogEvent = {
  id: string;
  timestamp: string;
  action:
    | "login_success"
    | "login_failed"
    | "logout"
    | "password_changed"
    | "profile_updated"
    | "user_registered"
    | "user_approved"
    | "user_rejected"
    | "user_created"
    | "user_updated"
    | "user_deleted"
    | "password_reset"
    | "mobile_sync";
  actor_email: string;
  actor_role: string;
  target?: string;
  detail: string;
};

export const SESSION_COOKIE_NAME = "ema_ldn_session";
const SESSION_TTL_SECONDS = 60 * 60 * 24 * 7; // 7 days (ideal for field officers & web sessions)

const DATA_DIR = process.env.VERCEL ? path.join("/tmp", "ema-auth-data") : path.join(process.cwd(), "data");
const USERS_FILE = path.join(DATA_DIR, "ema-users.json");
const ACCESS_LOG_FILE = path.join(DATA_DIR, "ema-access-log.json");

// Avoid hammering Supabase on every request if the table isn't provisioned yet in this process
let supabaseAuthBackoffUntil = 0;
let lastStorageMode: "supabase" | "local_file" = "local_file";

export function getAuthStorageMode(): "supabase" | "local_file" {
  return lastStorageMode;
}

function getSessionSecret(): string {
  return (
    process.env.EMA_SESSION_SECRET ||
    process.env.NEXTAUTH_SECRET ||
    "ema-zw-ldn-prais4-local-session-secret-v1"
  );
}

export function hashPassword(plain: string): string {
  const salt = crypto.randomBytes(16).toString("hex");
  const derived = crypto.scryptSync(plain, salt, 64).toString("hex");
  return `scrypt:${salt}:${derived}`;
}

export function verifyPassword(plain: string, stored: string): boolean {
  const parts = stored.split(":");
  if (parts.length !== 3 || parts[0] !== "scrypt") return false;
  const [, salt, keyHex] = parts;
  const derived = crypto.scryptSync(plain, salt, 64);
  const keyBuf = Buffer.from(keyHex, "hex");
  if (derived.length !== keyBuf.length) return false;
  return crypto.timingSafeEqual(derived, keyBuf);
}

export function normalizeUser(raw: Partial<StoredUser> & { id: string; email: string }): StoredUser {
  const active = raw.active !== false;
  const status: AccountStatus =
    raw.status && ["active", "pending", "suspended", "rejected"].includes(raw.status)
      ? raw.status
      : active
        ? "active"
        : "suspended";
  return {
    id: raw.id,
    email: raw.email.toLowerCase(),
    full_name: raw.full_name || raw.email,
    role: (raw.role as EmaRole) || "district_verifier",
    status,
    active: status === "active",
    station: raw.station || "EMA Zimbabwe",
    province: raw.province || "Harare",
    district: raw.district || "",
    team_id: raw.team_id || "",
    phone: raw.phone || "",
    password_hash: raw.password_hash || "",
    registration_notes: raw.registration_notes || "",
    approved_by: raw.approved_by ?? null,
    approved_at: raw.approved_at ?? null,
    created_at: raw.created_at || new Date().toISOString(),
    last_login_at: raw.last_login_at ?? null,
  };
}

export function toPublicUser(u: StoredUser): PublicUser {
  const { password_hash: _omit, ...pub } = normalizeUser(u);
  return {
    ...pub,
    is_master: isMasterSuperUser(pub.email),
  };
}

type SessionPayload = {
  uid: string;
  email: string;
  role: EmaRole;
  exp: number;
};

export function createSessionToken(user: StoredUser): string {
  const payload: SessionPayload = {
    uid: user.id,
    email: user.email,
    role: user.role,
    exp: Math.floor(Date.now() / 1000) + SESSION_TTL_SECONDS,
  };
  const b64 = Buffer.from(JSON.stringify(payload), "utf-8").toString("base64url");
  const sig = crypto
    .createHmac("sha256", getSessionSecret())
    .update(b64)
    .digest("base64url");
  return `${b64}.${sig}`;
}

export function verifySessionToken(token: string): SessionPayload | null {
  const parts = token.split(".");
  if (parts.length !== 2) return null;
  const [b64, sig] = parts;
  const expected = crypto
    .createHmac("sha256", getSessionSecret())
    .update(b64)
    .digest("base64url");
  const sigBuf = Buffer.from(sig);
  const expBuf = Buffer.from(expected);
  if (sigBuf.length !== expBuf.length || !crypto.timingSafeEqual(sigBuf, expBuf)) {
    return null;
  }
  try {
    const parsed = JSON.parse(Buffer.from(b64, "base64url").toString("utf-8")) as SessionPayload;
    if (!parsed.uid || !parsed.exp || parsed.exp < Math.floor(Date.now() / 1000)) {
      return null;
    }
    return parsed;
  } catch {
    return null;
  }
}

async function ensureDataDir() {
  await fs.mkdir(DATA_DIR, { recursive: true });
}

function buildSeedUsers(): StoredUser[] {
  const now = new Date().toISOString();
  return [
    {
      id: "usr-ema-master",
      email: MASTER_SUPER_USER_EMAIL,
      full_name: "Manuel Ndebele",
      role: "ict_dba",
      status: "active",
      station: "EMA LDN National Platform — Master Developer",
      province: "Harare",
      district: "Harare",
      team_id: "EMA-MASTER-01",
      phone: "",
      active: true,
      password_hash: hashPassword("EmaMaster@2026"),
      registration_notes: "Master Super User (Primary System Developer)",
      approved_by: "system",
      approved_at: now,
      created_at: now,
      last_login_at: null,
    },
    {
      id: "usr-ema-reporting",
      email: "reporting@ema.co.zw",
      full_name: "National LDN Reporting Officer",
      role: "national_reporting_officer",
      status: "active",
      station: "EMA National Focal Point — Harare",
      province: "Harare",
      district: "Harare",
      team_id: "EMA-HQ-LDN",
      phone: "",
      active: true,
      password_hash: hashPassword("EmaReport@2026"),
      registration_notes: "Initial UNCCD National Focal Point account",
      approved_by: "system",
      approved_at: now,
      created_at: now,
      last_login_at: null,
    },
    {
      id: "usr-ema-gis",
      email: "gis@ema.co.zw",
      full_name: "National GIS & Remote Sensing Lead",
      role: "gis_lead",
      status: "active",
      station: "EMA Geomatics Unit — Harare",
      province: "Harare",
      district: "Harare",
      team_id: "EMA-HQ-GIS",
      phone: "",
      active: true,
      password_hash: hashPassword("EmaGis@2026"),
      registration_notes: "Initial GIS Lead account",
      approved_by: "system",
      approved_at: now,
      created_at: now,
      last_login_at: null,
    },
    {
      id: "usr-ema-district",
      email: "district@ema.co.zw",
      full_name: "Masvingo District Verifier",
      role: "district_verifier",
      status: "active",
      station: "EMA Provincial Office — Masvingo",
      province: "Masvingo",
      district: "Masvingo",
      team_id: "EMA-MSV-01",
      phone: "",
      active: true,
      password_hash: hashPassword("EmaDistrict@2026"),
      registration_notes: "Initial Provincial/District verifier account",
      approved_by: "system",
      approved_at: now,
      created_at: now,
      last_login_at: null,
    },
  ];
}

async function readLocalUsers(): Promise<StoredUser[] | null> {
  try {
    const raw = await fs.readFile(USERS_FILE, "utf-8");
    const parsed = JSON.parse(raw) as { users?: StoredUser[] };
    if (Array.isArray(parsed.users) && parsed.users.length > 0) {
      return parsed.users.map(normalizeUser);
    }
  } catch {
    // not present yet
  }
  return null;
}

async function writeLocalUsers(users: StoredUser[]): Promise<void> {
  await ensureDataDir();
  await fs.writeFile(
    USERS_FILE,
    JSON.stringify({ updated_at: new Date().toISOString(), users }, null, 2),
    "utf-8"
  );
}

export async function loadUsers(): Promise<StoredUser[]> {
  // 1. Try Supabase durable store first (if not in temporary backoff)
  if (Date.now() > supabaseAuthBackoffUntil) {
    const res = await supabaseSelectLdn<StoredUser>(
      "ema_users",
      "select=*&order=created_at.desc"
    );
    if (res.ok) {
      lastStorageMode = "supabase";
      if (res.data.length > 0) {
        const normalized = res.data.map(normalizeUser);
        await writeLocalUsers(normalized).catch(() => {});
        return normalized;
      }
      // Table exists and is empty -> seed initial EMA accounts into Supabase
      const seeded = buildSeedUsers();
      await supabaseUpsertLdn("ema_users", seeded, "id");
      await writeLocalUsers(seeded).catch(() => {});
      return seeded;
    } else {
      // Back off Supabase auth queries for 60s if table not yet created or unreachable
      supabaseAuthBackoffUntil = Date.now() + 60_000;
      lastStorageMode = "local_file";
    }
  }

  // 2. Local file store fallback
  const local = await readLocalUsers();
  if (local) return local;

  const seeded = buildSeedUsers();
  await writeLocalUsers(seeded);
  return seeded;
}

export async function saveUsers(users: StoredUser[]): Promise<void> {
  const normalized = users.map(normalizeUser);
  await writeLocalUsers(normalized);
  if (Date.now() > supabaseAuthBackoffUntil) {
    const res = await supabaseUpsertLdn("ema_users", normalized, "id");
    if (res.ok) {
      lastStorageMode = "supabase";
    } else {
      supabaseAuthBackoffUntil = Date.now() + 60_000;
    }
  }
}

export async function deleteUserById(id: string): Promise<void> {
  if (Date.now() > supabaseAuthBackoffUntil) {
    await supabaseDeleteLdn("ema_users", `id=eq.${encodeURIComponent(id)}`).catch(() => {});
  }
}

export async function appendAccessLog(
  event: Omit<AccessLogEvent, "id" | "timestamp">
): Promise<void> {
  const next: AccessLogEvent = {
    id: `AUD-${Date.now().toString().slice(-6)}-${crypto.randomBytes(2).toString("hex")}`,
    timestamp: new Date().toISOString(),
    ...event,
  };

  if (Date.now() > supabaseAuthBackoffUntil) {
    await supabaseInsertLdn("ema_access_log", next).catch(() => {});
  }

  try {
    await ensureDataDir();
    const existing = await listLocalAccessLog(500);
    const updated = [next, ...existing].slice(0, 500);
    await fs.writeFile(
      ACCESS_LOG_FILE,
      JSON.stringify({ updated_at: new Date().toISOString(), events: updated }, null, 2),
      "utf-8"
    );
  } catch {
    // ignore local log error
  }
}

async function listLocalAccessLog(limit = 100): Promise<AccessLogEvent[]> {
  try {
    const raw = await fs.readFile(ACCESS_LOG_FILE, "utf-8");
    const parsed = JSON.parse(raw) as { events?: AccessLogEvent[] };
    const list = Array.isArray(parsed.events) ? parsed.events : [];
    return list.slice(0, limit);
  } catch {
    return [];
  }
}

export async function listAccessLog(limit = 100): Promise<AccessLogEvent[]> {
  if (Date.now() > supabaseAuthBackoffUntil) {
    const res = await supabaseSelectLdn<AccessLogEvent>(
      "ema_access_log",
      `select=*&order=timestamp.desc&limit=${limit}`
    );
    if (res.ok) {
      return res.data;
    }
  }
  return listLocalAccessLog(limit);
}

/**
 * Resolves the authenticated EMA user from either:
 * 1. Authorization: Bearer <token> (Mobile App / API clients)
 * 2. HttpOnly ema_ldn_session cookie (Web Portal)
 */
export async function getSessionUser(req?: Request): Promise<PublicUser | null> {
  try {
    let token: string | undefined;

    if (req) {
      const authHeader = req.headers.get("authorization") || req.headers.get("Authorization");
      if (authHeader && authHeader.toLowerCase().startsWith("bearer ")) {
        token = authHeader.slice(7).trim();
      }
    }

    if (!token) {
      const cookieStore = cookies();
      token = cookieStore.get(SESSION_COOKIE_NAME)?.value;
    }

    if (!token) return null;
    const payload = verifySessionToken(token);
    if (!payload) return null;
    const users = await loadUsers();
    const user = users.find((u) => u.id === payload.uid && u.active && u.status === "active");
    return user ? toPublicUser(user) : null;
  } catch {
    return null;
  }
}

export function buildSessionCookieHeader(token: string) {
  return {
    name: SESSION_COOKIE_NAME,
    value: token,
    httpOnly: true,
    sameSite: "lax" as const,
    secure: process.env.NODE_ENV === "production",
    path: "/",
    maxAge: SESSION_TTL_SECONDS,
  };
}
