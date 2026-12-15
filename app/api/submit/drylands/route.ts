import { NextResponse } from "next/server";
import { appendAccessLog, getSessionUser } from "@/lib/auth";
import { appendLocalRecords } from "@/lib/local-data-modifications";
import { buildDrylandsFromMobileDraft, type MobileDrylandsDraft } from "@/lib/mobile-submit-mappers";
import { supabaseInsertLdn } from "@/lib/supabase-rest";

export const dynamic = "force-dynamic";

const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type, Authorization",
};

export async function OPTIONS() {
  return new NextResponse(null, { status: 204, headers: CORS_HEADERS });
}

export async function POST(req: Request) {
  try {
    const sessionUser = await getSessionUser(req);
    if (!sessionUser) {
      return NextResponse.json(
        { success: false, error: "Sign in with an approved EMA account to submit or sync drylands data." },
        { status: 401, headers: CORS_HEADERS }
      );
    }
    if (sessionUser.role === "public_donor") {
      return NextResponse.json(
        { success: false, error: "Read-only accounts cannot submit drylands data." },
        { status: 403, headers: CORS_HEADERS }
      );
    }

    const draft = (await req.json()) as MobileDrylandsDraft;
    if (!draft?.id) {
      return NextResponse.json({ success: false, error: "Invalid drylands draft" }, { status: 400, headers: CORS_HEADERS });
    }

    const { cacheRecord, supabaseRow, koboId } = buildDrylandsFromMobileDraft(draft);
    const db = await supabaseInsertLdn("drylands_observations", supabaseRow);
    await appendLocalRecords("drylands", cacheRecord);
    await appendAccessLog({
      action: "mobile_sync",
      actor_email: sessionUser.email,
      actor_role: sessionUser.role,
      target: koboId,
      detail: `Synced Drylands observation (${db.ok ? "supabase" : "cache"})`,
    });

    return NextResponse.json({
      success: true,
      kobo_id: koboId,
      submitted_by: sessionUser.email,
      persisted_to: db.ok ? ["supabase", "local_cache"] : ["local_cache"],
      supabase: db.ok ? "ok" : { status: db.status, error: db.error },
      governance: {
        verification_status: cacheRecord.verification_status,
        data_tier: cacheRecord.data_tier,
        reporting_period: cacheRecord.reporting_period,
        code_list_version: cacheRecord.code_list_version,
        baseline_period_id: cacheRecord.baseline_period_id,
      },
    }, { headers: CORS_HEADERS });
  } catch (e: unknown) {
    const message = e instanceof Error ? e.message : String(e);
    return NextResponse.json({ success: false, error: message }, { status: 500, headers: CORS_HEADERS });
  }
}