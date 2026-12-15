import { NextResponse } from "next/server";
import fs from "fs/promises";
import path from "path";
import { appendAccessLog, getSessionUser } from "@/lib/auth";
import { supabaseSelectLdn, supabaseUpsertLdn } from "@/lib/supabase-rest";

export const dynamic = "force-dynamic";

const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type, Authorization",
};

export async function OPTIONS() {
  return new NextResponse(null, { status: 204, headers: CORS_HEADERS });
}

const MODULAR_STORE_PATH = process.env.VERCEL
  ? path.join("/tmp", "modular-field-submissions.json")
  : path.join(process.cwd(), "public", "modular-field-submissions.json");

type ModularStore = {
  updated_at: string;
  count: number;
  records: Record<string, unknown>[];
};

async function readStore(): Promise<ModularStore> {
  try {
    const raw = await fs.readFile(MODULAR_STORE_PATH, "utf-8");
    return JSON.parse(raw) as ModularStore;
  } catch {
    return { updated_at: new Date().toISOString(), count: 0, records: [] };
  }
}

export async function GET(req: Request) {
  const { searchParams } = new URL(req.url);
  const moduleId = searchParams.get("module_id");

  // Try Supabase durable store first, fall back to local store
  const db = await supabaseSelectLdn<{
    submission_id: string;
    module_id: string;
    payload: Record<string, unknown>;
    received_at: string;
  }>(
    "modular_submissions",
    moduleId
      ? `select=submission_id,module_id,payload,received_at&module_id=eq.${encodeURIComponent(moduleId)}&order=received_at.desc&limit=500`
      : "select=submission_id,module_id,payload,received_at&order=received_at.desc&limit=500"
  );

  if (db.ok) {
    const records = db.data.map((row) => ({
      ...(row.payload || {}),
      submission_id: row.submission_id,
      module_id: row.module_id,
      received_at: row.received_at,
    }));
    return NextResponse.json(
      {
        updated_at: new Date().toISOString(),
        storage: "supabase",
        count: records.length,
        records,
      },
      { headers: CORS_HEADERS }
    );
  }

  const store = await readStore();
  const records = moduleId
    ? store.records.filter((r) => r.module_id === moduleId)
    : store.records;
  return NextResponse.json(
    {
      updated_at: store.updated_at,
      storage: "local_cache",
      count: records.length,
      records,
    },
    { headers: CORS_HEADERS }
  );
}

/**
 * Universal Mobile Field Submission Endpoint.
 * Persists to Supabase ldn.modular_submissions (when available) + local/tmp cache,
 * with idempotent deduplication on submission_id and optional officer attribution.
 */
export async function POST(req: Request) {
  try {
    const sessionUser = await getSessionUser(req);
    if (!sessionUser) {
      return NextResponse.json(
        { success: false, error: "Sign in with an approved EMA account to submit or sync field data." },
        { status: 401, headers: CORS_HEADERS }
      );
    }
    if (sessionUser.role === "public_donor") {
      return NextResponse.json(
        { success: false, error: "Read-only accounts cannot submit field data." },
        { status: 403, headers: CORS_HEADERS }
      );
    }

    const body = (await req.json()) as Record<string, unknown>;
    const submissionId = String(body?.submission_id ?? "");
    const moduleId = String(body?.module_id ?? "");

    if (!submissionId || !moduleId) {
      return NextResponse.json(
        { success: false, error: "submission_id and module_id are required" },
        { status: 400, headers: CORS_HEADERS }
      );
    }

    const receivedAt = new Date().toISOString();
    const record: Record<string, unknown> = {
      ...body,
      received_at: receivedAt,
      authenticated_officer: sessionUser
        ? {
            id: sessionUser.id,
            email: sessionUser.email,
            full_name: sessionUser.full_name,
            role: sessionUser.role,
          }
        : null,
      governance: {
        ...(typeof body.governance === "object" && body.governance ? body.governance : {}),
        verification_status: "submitted",
      },
    };

    // 1. Persist to Supabase durable table (best-effort)
    const location = (body.location as Record<string, unknown> | undefined) ?? {};
    const db = await supabaseUpsertLdn(
      "modular_submissions",
      {
        submission_id: submissionId,
        module_id: moduleId,
        submitted_by: sessionUser?.email ?? String((body.enumerator as Record<string, unknown> | undefined)?.name ?? "field_officer"),
        province: String(location.province ?? ""),
        district: String(location.district ?? ""),
        verification_status: "submitted",
        payload: record,
        received_at: receivedAt,
      },
      "submission_id"
    );

    // 2. Persist to local/tmp cache
    const store = await readStore();
    const existingIdx = store.records.findIndex(
      (r) => String(r.submission_id) === submissionId
    );

    if (existingIdx >= 0) {
      store.records[existingIdx] = record;
    } else {
      store.records.unshift(record);
    }

    store.count = store.records.length;
    store.updated_at = receivedAt;

    await fs.writeFile(MODULAR_STORE_PATH, JSON.stringify(store, null, 2), "utf-8");

    if (sessionUser) {
      await appendAccessLog({
        action: "mobile_sync",
        actor_email: sessionUser.email,
        actor_role: sessionUser.role,
        target: submissionId,
        detail: `Synced ${moduleId} submission (${db.ok ? "supabase+cache" : "cache"})`,
      });
    }

    return NextResponse.json(
      {
        success: true,
        submission_id: submissionId,
        module_id: moduleId,
        deduplicated: existingIdx >= 0,
        persisted_to: db.ok ? ["supabase", "local_cache"] : ["local_cache"],
        total_modular_records: store.count,
      },
      { headers: CORS_HEADERS }
    );
  } catch (e: unknown) {
    const message = e instanceof Error ? e.message : String(e);
    return NextResponse.json({ success: false, error: message }, { status: 500, headers: CORS_HEADERS });
  }
}
