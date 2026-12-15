import { NextResponse } from "next/server";
import { appendAccessLog, getSessionUser } from "@/lib/auth";
import { appendLocalRecords } from "@/lib/local-data-modifications";
import { buildSoilRowsFromMobileDraft, type MobileSoilDraft } from "@/lib/mobile-submit-mappers";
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
        { success: false, error: "Sign in with an approved EMA account to submit or sync soil samples." },
        { status: 401, headers: CORS_HEADERS }
      );
    }
    if (sessionUser.role === "public_donor") {
      return NextResponse.json(
        { success: false, error: "Read-only accounts cannot submit soil samples." },
        { status: 403, headers: CORS_HEADERS }
      );
    }

    const draft = (await req.json()) as MobileSoilDraft;
    if (!draft?.ceid || !draft?.cores?.length) {
      return NextResponse.json(
        { success: false, error: "Invalid soil draft: ceid and at least one core required" },
        { status: 400, headers: CORS_HEADERS }
      );
    }

    const { cacheRecords, supabaseRows } = buildSoilRowsFromMobileDraft(draft);
    const db = await supabaseInsertLdn("soil_samples", supabaseRows);
    await appendLocalRecords("soil", cacheRecords);
    await appendAccessLog({
      action: "mobile_sync",
      actor_email: sessionUser.email,
      actor_role: sessionUser.role,
      target: draft.ceid,
      detail: `Synced ${cacheRecords.length} soil horizon(s) (${db.ok ? "supabase" : "cache"})`,
    });

    const sampleGov = cacheRecords[0];
    return NextResponse.json({
      success: true,
      rows: cacheRecords.length,
      submitted_by: sessionUser.email,
      persisted_to: db.ok ? ["supabase", "local_cache"] : ["local_cache"],
      supabase: db.ok ? "ok" : { status: db.status, error: db.error },
      governance: sampleGov
        ? {
            verification_status: sampleGov.verification_status,
            data_tier: sampleGov.data_tier,
            reporting_period: sampleGov.reporting_period,
            code_list_version: sampleGov.code_list_version,
            baseline_period_id: sampleGov.baseline_period_id,
          }
        : null,
    }, { headers: CORS_HEADERS });
  } catch (e: unknown) {
    const message = e instanceof Error ? e.message : String(e);
    return NextResponse.json({ success: false, error: message }, { status: 500, headers: CORS_HEADERS });
  }
}