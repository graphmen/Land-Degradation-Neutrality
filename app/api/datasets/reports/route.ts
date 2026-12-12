import fs from "fs/promises";
import path from "path";
import { NextResponse } from "next/server";
import {
  readCatalogueStore,
  REPORTS_UPLOAD_DIR,
  sanitizeFilename,
  writeCatalogueStore,
  type SupportingReport,
} from "@/lib/dataset-catalogue";
import { getSessionUser } from "@/lib/auth";

export const dynamic = "force-dynamic";

const MAX_BYTES = 15 * 1024 * 1024; // 15 MB

export async function POST(req: Request) {
  try {
    const form = await req.formData();
    const file = form.get("file");
    const layerId = String(form.get("layer_id") ?? "").trim();
    const title = String(form.get("title") ?? "").trim();
    const reportType = String(form.get("report_type") ?? "Supporting Technical Report").trim();
    const notes = String(form.get("notes") ?? "").trim();
    const uploaderInput = String(form.get("uploaded_by") ?? "").trim();

    if (!layerId) {
      return NextResponse.json({ error: "Target dataset (layer_id) is required." }, { status: 400 });
    }
    if (!(file instanceof File) || file.size === 0) {
      return NextResponse.json({ error: "Please attach a non-empty file." }, { status: 400 });
    }
    if (file.size > MAX_BYTES) {
      return NextResponse.json(
        { error: "File exceeds maximum allowed size of 15 MB." },
        { status: 400 }
      );
    }

    const session = await getSessionUser();
    const safeName = `${Date.now()}_${sanitizeFilename(file.name)}`;
    await fs.mkdir(REPORTS_UPLOAD_DIR, { recursive: true });
    const bytes = Buffer.from(await file.arrayBuffer());
    await fs.writeFile(path.join(REPORTS_UPLOAD_DIR, safeName), bytes);

    const report: SupportingReport = {
      id: `RPT-${Date.now().toString().slice(-6)}`,
      layer_id: layerId,
      title: title || file.name,
      report_type: reportType,
      filename: file.name,
      url: `/uploads/reports/${safeName}`,
      size_bytes: file.size,
      uploaded_by: session?.full_name || uploaderInput || "EMA Officer",
      uploaded_at: new Date().toISOString(),
      notes: notes || undefined,
    };

    const store = await readCatalogueStore();
    store.supporting_reports.unshift(report);
    await writeCatalogueStore(store);

    return NextResponse.json({ success: true, report }, { status: 201 });
  } catch (e: unknown) {
    return NextResponse.json(
      { error: e instanceof Error ? e.message : "Failed to upload supporting report" },
      { status: 500 }
    );
  }
}
