/** Server-side Supabase PostgREST helpers (ldn schema) with safe timeout & upsert/select support. */

const DEFAULT_URL = "https://pqfbcvxisrmtmhmuxbjk.supabase.co";
const DEFAULT_KEY_B64 = "c2Jfc2VjcmV0X3pXVmVzZ0JnNU8zVU80WnVkUi1TQndfTXprQ0VuelI=";
const SUPABASE_TIMEOUT_MS = 4500;

export function getSupabaseRestConfig() {
  const url = (process.env.SUPABASE_URL || DEFAULT_URL).replace(/\/$/, "");
  const key =
    process.env.SUPABASE_SERVICE_ROLE_KEY ||
    process.env.SUPABASE_KEY ||
    Buffer.from(DEFAULT_KEY_B64, "base64").toString("utf-8");
  return { url, key };
}

function withTimeoutSignal(ms = SUPABASE_TIMEOUT_MS): AbortSignal {
  const ctrl = new AbortController();
  setTimeout(() => ctrl.abort(), ms);
  return ctrl.signal;
}

function ldnHeaders(key: string, extra?: Record<string, string>) {
  const headers: Record<string, string> = {
    apikey: key,
    "Content-Type": "application/json",
    "Accept-Profile": "ldn",
    "Content-Profile": "ldn",
    ...extra,
  };
  // Only legacy JWT keys (eyJ...) go in Authorization: Bearer; new sb_secret_ keys must ONLY use apikey
  if (!key.startsWith("sb_secret_") && !key.startsWith("sb_publishable_")) {
    headers.Authorization = `Bearer ${key}`;
  }
  return headers;
}

export async function supabaseInsertLdn(
  table: string,
  rows: Record<string, unknown> | Record<string, unknown>[]
): Promise<{ ok: boolean; status: number; error?: string }> {
  const { url, key } = getSupabaseRestConfig();
  const body = Array.isArray(rows) ? rows : [rows];
  try {
    const res = await fetch(`${url}/rest/v1/${table}`, {
      method: "POST",
      headers: ldnHeaders(key, { Prefer: "return=minimal" }),
      body: JSON.stringify(body),
      signal: withTimeoutSignal(),
    });
    if (!res.ok) {
      const txt = await res.text();
      return { ok: false, status: res.status, error: txt };
    }
    return { ok: true, status: res.status };
  } catch (e: unknown) {
    const message = e instanceof Error ? e.message : String(e);
    return { ok: false, status: 0, error: message };
  }
}

export async function supabaseUpsertLdn(
  table: string,
  rows: Record<string, unknown> | Record<string, unknown>[],
  onConflict?: string
): Promise<{ ok: boolean; status: number; error?: string }> {
  const { url, key } = getSupabaseRestConfig();
  const body = Array.isArray(rows) ? rows : [rows];
  const qs = onConflict ? `?on_conflict=${encodeURIComponent(onConflict)}` : "";
  try {
    const res = await fetch(`${url}/rest/v1/${table}${qs}`, {
      method: "POST",
      headers: ldnHeaders(key, {
        Prefer: "resolution=merge-duplicates,return=minimal",
      }),
      body: JSON.stringify(body),
      signal: withTimeoutSignal(),
    });
    if (!res.ok) {
      const txt = await res.text();
      return { ok: false, status: res.status, error: txt };
    }
    return { ok: true, status: res.status };
  } catch (e: unknown) {
    const message = e instanceof Error ? e.message : String(e);
    return { ok: false, status: 0, error: message };
  }
}

export async function supabaseSelectLdn<T = Record<string, unknown>>(
  table: string,
  query = "select=*"
): Promise<{ ok: boolean; status: number; data: T[]; error?: string }> {
  const { url, key } = getSupabaseRestConfig();
  try {
    const res = await fetch(`${url}/rest/v1/${table}?${query}`, {
      method: "GET",
      headers: ldnHeaders(key),
      signal: withTimeoutSignal(),
      cache: "no-store",
    });
    if (!res.ok) {
      const txt = await res.text();
      return { ok: false, status: res.status, data: [], error: txt };
    }
    const data = (await res.json()) as T[];
    return { ok: true, status: res.status, data: Array.isArray(data) ? data : [] };
  } catch (e: unknown) {
    const message = e instanceof Error ? e.message : String(e);
    return { ok: false, status: 0, data: [], error: message };
  }
}

export async function supabaseDeleteLdn(
  table: string,
  filterQuery: string
): Promise<{ ok: boolean; status: number; error?: string }> {
  const { url, key } = getSupabaseRestConfig();
  try {
    const res = await fetch(`${url}/rest/v1/${table}?${filterQuery}`, {
      method: "DELETE",
      headers: ldnHeaders(key, { Prefer: "return=minimal" }),
      signal: withTimeoutSignal(),
    });
    if (!res.ok) {
      const txt = await res.text();
      return { ok: false, status: res.status, error: txt };
    }
    return { ok: true, status: res.status };
  } catch (e: unknown) {
    const message = e instanceof Error ? e.message : String(e);
    return { ok: false, status: 0, error: message };
  }
}
