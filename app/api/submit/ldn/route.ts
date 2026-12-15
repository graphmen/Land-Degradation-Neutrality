import { NextResponse } from "next/server";
import { appendAccessLog, getSessionUser } from "@/lib/auth";
import { appendLocalRecords } from "@/lib/local-data-modifications";
import { buildLdnFromMobileDraft, type MobileLdnDraft } from "@/lib/mobile-submit-mappers";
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

/** Mobile & Web upload: requires approved EMA officer session; Supabase first, cache second. */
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

    const draft = (await req.json()) as MobileLdnDraft;
    if (!draft?.ceid || !draft?.dist) {
      return NextResponse.json(
        { success: false, error: "Invalid LDN draft: ceid and dist required" },
        { status: 400, headers: CORS_HEADERS }
      );
    }

    const { cacheRecord, supabaseRow, koboId } = buildLdnFromMobileDraft(draft);
    const db = await supabaseInsertLdn("ldn_validations", supabaseRow);
    await appendLocalRecords("ldn", cacheRecord);
    await appendAccessLog({
      action: "mobile_sync",
      actor_email: sessionUser.email,
      actor_role: sessionUser.role,
      target: koboId,
      detail: `Synced LDN observation (${draft.dist}, ${db.ok ? "supabase" : "cache"})`,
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