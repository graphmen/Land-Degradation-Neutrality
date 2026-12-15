import { NextResponse } from "next/server";
import { appendAccessLog, getSessionUser } from "@/lib/auth";
import { supabaseUpsertLdn } from "@/lib/supabase-rest";
import ldnDataStatic from "@/public/ldn-data.json";
import soilDataStatic from "@/public/soil-data.json";
import drylandsDataStatic from "@/public/drylands-data.json";
import emaProjectsStatic from "@/public/ema-projects-import.json";
import interventionsStatic from "@/public/interventions-data.json";
import pressureStagingStatic from "@/public/pressure-layers-staging.json";
import verificationLogStatic from "@/public/verification-log.json";

export const dynamic = "force-dynamic";
export const maxDuration = 60;

async function upsertInBatches(
  table: string,
  rows: Record<string, unknown>[],
  onConflict: string,
  batchSize = 200
) {
  let uploaded = 0;
  let errors: string[] = [];
  for (let i = 0; i < rows.length; i += batchSize) {
    const batch = rows.slice(i, i + batchSize);
    const res = await supabaseUpsertLdn(table, batch, onConflict);
    if (res.ok) {
      uploaded += batch.length;
    } else {
      errors.push(`batch ${Math.floor(i / batchSize) + 1}: HTTP ${res.status} ${(res.error || "").slice(0, 140)}`);
    }
  }
  return { total: rows.length, uploaded, errors };
}

function numOrNull(v: unknown): number | null {
  if (v === null || v === undefined || v === "") return null;
  const n = Number(v);
  return Number.isFinite(n) ? n : null;
}

export async function POST(req: Request) {
  const session = await getSessionUser(req);
  if (!session) {
    return NextResponse.json({ error: "Authentication required." }, { status: 401 });
  }
  if (session.role !== "ict_dba") {
    return NextResponse.json(
      { error: "Forbidden: Super User (ICT Admin) role required." },
      { status: 403 }
    );
  }

  const { searchParams } = new URL(req.url);
  const dataset = (searchParams.get("dataset") || "all").toLowerCase();
  const report: Record<string, unknown> = {};

  // 1. LDN Validations
  if (dataset === "all" || dataset === "ldn") {
    const recs = ((ldnDataStatic as { records?: Record<string, unknown>[] }).records ?? []);
    const seen = new Set<string>();
    const rows: Record<string, unknown>[] = [];
    for (const r of recs) {
      const raw = (r.raw_data as Record<string, unknown>) || r;
      const koboId = String(r.kobo_id ?? r._id ?? raw._id ?? r.id ?? "");
      if (!koboId || seen.has(koboId)) continue;
      seen.add(koboId);
      const geo = Array.isArray(raw._geolocation) ? (raw._geolocation as unknown[]) : [];
      rows.push({
        kobo_id: koboId,
        uuid: String(r.uuid ?? raw._uuid ?? raw["formhub/uuid"] ?? "") || null,
        ceid: String(r.ceid ?? raw["geninfo/ceid"] ?? "") || null,
        province: String(r.province ?? raw["prov"] ?? "") || null,
        district: String(r.district ?? raw["geninfo/dist"] ?? "") || null,
        ward: r.ward != null ? String(r.ward) : (raw["geninfo/ward"] != null ? String(raw["geninfo/ward"]) : null),
        team: String(r.team ?? raw["geninfo/Team"] ?? "") || null,
        lat: numOrNull(r.lat ?? geo[0]),
        lng: numOrNull(r.lng ?? geo[1]),
        altitude: numOrNull(r.altitude),
        accuracy: numOrNull(r.accuracy),
        land_cover: String(r.land_cover ?? raw["poidet/landcov"] ?? "") || null,
        land_use: String(r.land_use ?? raw["poidet/landus"] ?? "") || null,
        matches_baseline: String(r.matches_baseline ?? raw["poidet/lndmat"] ?? "") || null,
        veg_cover: String(r.veg_cover ?? raw["ldi/veg_cov"] ?? "") || null,
        erosion_signs: String(r.erosion_signs ?? raw["ldi/signs_ero"] ?? "") || null,
        severity: String(r.severity ?? raw["ldi/sev"] ?? "") || null,
        raw_data: raw,
        submission_time: String(r.submission_time ?? raw._submission_time ?? new Date().toISOString()),
        verification_status: String(r.verification_status ?? "submitted"),
        data_tier: String(r.data_tier ?? "field_unverified"),
        reporting_period: String(r.reporting_period ?? "2020-2023"),
        code_list_version: String(r.code_list_version ?? "1.0"),
        baseline_period_id: String(r.baseline_period_id ?? "2000-2015"),
      });
    }
    report.ldn_validations = await upsertInBatches("ldn_validations", rows, "kobo_id", 100);
  }

  // 2. Soil Core & Lab SOC Samples
  if (dataset === "all" || dataset === "soil") {
    const recs = ((soilDataStatic as { records?: Record<string, unknown>[] }).records ?? []);
    const seen = new Set<string>();
    const rows: Record<string, unknown>[] = [];
    for (const r of recs) {
      const raw = (r.raw_data as Record<string, unknown>) || r;
      const koboId = String(r.kobo_id ?? r._id ?? raw._id ?? r.id ?? "");
      if (!koboId || seen.has(koboId)) continue;
      seen.add(koboId);
      rows.push({
        kobo_id: koboId,
        uuid: String(r.uuid ?? raw._uuid ?? "") || null,
        ceid: String(r.ceid ?? raw["geninfo/ceid"] ?? "") || null,
        province: String(r.province ?? raw["prov"] ?? "") || null,
        district: String(r.district ?? raw["geninfo/dist"] ?? "") || null,
        ward: r.ward != null ? String(r.ward) : null,
        team: String(r.team ?? raw["geninfo/Team"] ?? "") || null,
        sample_collected: String(r.sample_collected ?? raw["sampl/samplecoll"] ?? "") || null,
        sample_position: String(r.sample_position ?? raw["sampl/samloc"] ?? "") || null,
        lat: numOrNull(r.lat),
        lng: numOrNull(r.lng),
        depth_cm: numOrNull(r.depth_cm ?? raw["sampl/dep"]),
        moisture: String(r.moisture ?? raw["sampl/moisture"] ?? "") || null,
        munsell_color: String(r.munsell_color ?? raw["sampl/col"] ?? "") || null,
        texture: String(r.texture ?? raw["sampl/tex"] ?? "") || null,
        raw_data: raw,
        submission_time: String(r.submission_time ?? raw._submission_time ?? new Date().toISOString()),
        verification_status: String(r.verification_status ?? "submitted"),
        data_tier: String(r.data_tier ?? "field_unverified"),
        reporting_period: String(r.reporting_period ?? "2020-2023"),
        code_list_version: String(r.code_list_version ?? "1.0"),
        baseline_period_id: String(r.baseline_period_id ?? "2000-2015"),
      });
    }
    report.soil_samples = await upsertInBatches("soil_samples", rows, "kobo_id", 150);
  }

  // 3. Drylands & ILUP Observations
  if (dataset === "all" || dataset === "drylands") {
    const recs = ((drylandsDataStatic as { records?: Record<string, unknown>[] }).records ?? []);
    const seen = new Set<string>();
    const rows: Record<string, unknown>[] = [];
    for (const r of recs) {
      const raw = (r.raw_data as Record<string, unknown>) || r;
      const koboId = String(r.kobo_id ?? r._id ?? raw._id ?? r.id ?? "");
      if (!koboId || seen.has(koboId)) continue;
      seen.add(koboId);
      const geo = Array.isArray(raw._geolocation) ? (raw._geolocation as unknown[]) : [];
      const areaType = Array.isArray(r.area_type)
        ? (r.area_type as string[]).join(", ")
        : String(r.area_type ?? raw.area_type ?? "");
      const interventions = Array.isArray(r.recommended_interventions)
        ? (r.recommended_interventions as string[]).join(", ")
        : String(r.recommended_interventions ?? raw.recommended_interventions ?? "");
      rows.push({
        kobo_id: koboId,
        uuid: String(r.uuid ?? raw._uuid ?? raw["formhub/uuid"] ?? "") || null,
        enumerator: String(r.enumerator_name ?? raw.enumerator_name ?? raw.rm_name ?? "") || null,
        province: String(r.province ?? raw.province ?? "") || null,
        district: String(r.district ?? raw.district ?? raw.dstct ?? "") || null,
        ward: r.ward_name != null ? String(r.ward_name) : (raw.ward_name != null ? String(raw.ward_name) : null),
        lat: numOrNull(r.lat ?? geo[0]),
        lng: numOrNull(r.lng ?? geo[1]),
        area_type: areaType || null,
        dominant_soil: String(r.dominant_soil_type ?? raw.dominant_soil_type ?? "") || null,
        dist_river_m: numOrNull(r.distance_to_river ?? raw.distance_to_river),
        dist_wetland_m: numOrNull(r.distance_to_wetland ?? raw.distance_to_wetland),
        dist_road_m: numOrNull(r.distance_to_road ?? raw.distance_to_road),
        interventions: interventions || null,
        priority: String(r.priority_level ?? raw.priority_level ?? "") || null,
        veg_cover: String(r.vegetation_condition ?? raw.vegetation_condition ?? "") || null,
        vegetation_condition: String(r.vegetation_condition ?? raw.vegetation_condition ?? "") || null,
        erosion_severity: String(r.erosion_severity ?? raw.erosion_severity ?? "") || null,
        raw_data: { ...raw, photo_1_url: r.photo_1_url, photo_2_url: r.photo_2_url, photo_3_url: r.photo_3_url },
        submission_time: String(r.submission_time ?? raw._submission_time ?? new Date().toISOString()),
        verification_status: String(r.verification_status ?? "submitted"),
        data_tier: String(r.data_tier ?? "field_unverified"),
        reporting_period: String(r.reporting_period ?? "2020-2023"),
        code_list_version: String(r.code_list_version ?? "1.0"),
        baseline_period_id: String(r.baseline_period_id ?? "2000-2015"),
      });
    }
    report.drylands_observations = await upsertInBatches("drylands_observations", rows, "kobo_id", 50);
  }

  // 4. Restoration Projects (EMA Projects + Interventions -> ldn.modular_submissions)
  if (dataset === "all" || dataset === "restoration") {
    const emaRecs = ((emaProjectsStatic as { records?: Record<string, unknown>[] }).records ?? []);
    const intRecs = ((interventionsStatic as { records?: Record<string, unknown>[] }).records ?? []);
    const combined = [...emaRecs, ...intRecs];
    const seen = new Set<string>();
    const rows: Record<string, unknown>[] = [];
    for (const r of combined) {
      const id = `REST-${String(r._id ?? r.id ?? rows.length + 1)}`;
      if (seen.has(id)) continue;
      seen.add(id);
      rows.push({
        submission_id: id,
        module_id: "so4_interventions",
        submitted_by: String(r.org ?? "EMA Zimbabwe"),
        province: String(r.province ?? r.admin_area ?? ""),
        district: String(r.district ?? r.admin_area ?? ""),
        verification_status: String(r.status ?? "verified"),
        payload: r,
        received_at: new Date().toISOString(),
      });
    }
    report.restoration_projects = await upsertInBatches("modular_submissions", rows, "submission_id", 100);
  }

  // 5. Degradation Pressures (Invasive Species, Illegal Mining, Sand Poaching, Fires -> ldn.modular_submissions)
  if (dataset === "all" || dataset === "pressures") {
    const pRecs = ((pressureStagingStatic as { records?: Record<string, unknown>[] }).records ?? []);
    const seen = new Set<string>();
    const rows: Record<string, unknown>[] = [];
    for (const r of pRecs) {
      const id = `PRS-${String(r._id ?? rows.length + 1)}`;
      if (seen.has(id)) continue;
      seen.add(id);
      const attrs = (r.attributes as Record<string, unknown>) || {};
      rows.push({
        submission_id: id,
        module_id: "pressures",
        submitted_by: String(r.source_layer ?? "EMA Geomatics"),
        province: String(attrs.Province ?? attrs.PROVINCE ?? attrs.province ?? ""),
        district: String(attrs.District ?? attrs.DISTRICT ?? attrs.district ?? ""),
        verification_status: String(r.data_tier ?? "verified"),
        payload: r,
        received_at: new Date().toISOString(),
      });
    }
    report.pressure_layers = await upsertInBatches("modular_submissions", rows, "submission_id", 250);
  }

  // 6. Verification Log
  if (dataset === "all" || dataset === "verification") {
    const vRecs = ((verificationLogStatic as { entries?: Record<string, unknown>[] }).entries ?? []);
    const rows = vRecs.map((v, idx) => ({
      id: String(v.id ?? `VLOG-${idx + 1}`),
      dataset: String(v.record_type ?? "ldn"),
      record_id: String(v.record_id ?? ""),
      from_status: v.from_status != null ? String(v.from_status) : null,
      to_status: String(v.to_status ?? "submitted"),
      actor: String(v.actor_id ?? "ema_admin"),
      role: v.actor_role != null ? String(v.actor_role) : null,
      note: v.note != null ? String(v.note) : null,
      created_at: String(v.created_at ?? new Date().toISOString()),
    }));
    report.verification_log = await upsertInBatches("verification_log", rows, "id", 100);
  }

  await appendAccessLog({
    action: "user_updated",
    actor_email: session.email,
    actor_role: session.role,
    target: `supabase_migration:${dataset}`,
    detail: `Executed historical Supabase Pro migration (${dataset})`,
  });

  return NextResponse.json({
    success: true,
    dataset,
    report,
  });
}
