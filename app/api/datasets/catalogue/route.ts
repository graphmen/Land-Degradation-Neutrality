import { NextResponse } from "next/server";
import { buildCorpusManifest } from "@/lib/corpus-manifest";
import {
  readCatalogueStore,
  writeCatalogueStore,
  type CustomDataset,
} from "@/lib/dataset-catalogue";
import { getSessionUser } from "@/lib/auth";

export const dynamic = "force-dynamic";

export async function GET() {
  const store = await readCatalogueStore();
  const baseLayers = buildCorpusManifest();

  const mergedBase = baseLayers.map((layer) => {
    const override = store.metadata_overrides[layer.layer_id];
    const reports = store.supporting_reports.filter((r) => r.layer_id === layer.layer_id);
    return {
      ...layer,
      ...(override ?? {}),
      supporting_reports: reports,
      is_custom: false,
    };
  });

  const mergedCustom = store.custom_datasets.map((ds) => {
    const override = store.metadata_overrides[ds.layer_id];
    const reports = store.supporting_reports.filter((r) => r.layer_id === ds.layer_id);
    return {
      ...ds,
      ...(override ?? {}),
      supporting_reports: reports,
      is_custom: true,
    };
  });

  return NextResponse.json({
    updated_at: store.updated_at,
    total_datasets: mergedBase.length + mergedCustom.length,
    total_reports: store.supporting_reports.length,
    datasets: [...mergedCustom, ...mergedBase],
    reports: store.supporting_reports,
  });
}

export async function POST(req: Request) {
  try {
    const body = (await req.json()) as Record<string, unknown>;
    const title = String(body.title ?? "").trim();
    if (!title) {
      return NextResponse.json({ error: "Dataset title is required." }, { status: 400 });
    }

    const session = await getSessionUser();
    const store = await readCatalogueStore();

    const rawId = String(body.layer_id ?? "").trim().toUpperCase().replace(/[^A-Z0-9_-]/g, "-");
    const layerId = rawId || `EMA-DS-${Date.now().toString().slice(-5)}`;

    const soUses = Array.isArray(body.so_uses)
      ? body.so_uses.map(String)
      : String(body.so_uses ?? "SO1")
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean);

    const dataset: CustomDataset = {
      layer_id: layerId,
      title,
      custodian: String(body.custodian ?? "Environmental Management Agency").trim(),
      vintage: String(body.vintage ?? new Date().toISOString().slice(0, 7)).trim(),
      geometry_type: String(body.geometry_type ?? "Tabular / Vector").trim(),
      feature_count:
        body.feature_count != null && body.feature_count !== ""
          ? Number(body.feature_count)
          : null,
      crs: String(body.crs ?? "EPSG:4326").trim(),
      data_tier: String(body.data_tier ?? "tier2_national").trim(),
      so_uses: soUses.length > 0 ? soUses : ["SO1"],
      import_status: "json_loaded",
      confidence: (["high", "medium", "low"].includes(String(body.confidence))
        ? String(body.confidence)
        : "medium") as "high" | "medium" | "low",
      doc_path: String(body.doc_path ?? "Submitted via EMA Web Portal").trim(),
      contact: String(body.contact ?? session?.email ?? "ldn-admin@ema.co.zw").trim(),
      abstract: String(body.abstract ?? "").trim(),
      created_at: new Date().toISOString(),
      created_by: session?.full_name ?? String(body.submitted_by ?? "EMA Officer").trim(),
      data_file_url: body.data_file_url ? String(body.data_file_url) : null,
      data_file_name: body.data_file_name ? String(body.data_file_name) : null,
    };

    const existingIdx = store.custom_datasets.findIndex((d) => d.layer_id === layerId);
    if (existingIdx >= 0) {
      store.custom_datasets[existingIdx] = dataset;
    } else {
      store.custom_datasets.unshift(dataset);
    }

    await writeCatalogueStore(store);
    return NextResponse.json({ success: true, dataset }, { status: 201 });
  } catch (e: unknown) {
    return NextResponse.json(
      { error: e instanceof Error ? e.message : "Failed to register dataset" },
      { status: 500 }
    );
  }
}

export async function PATCH(req: Request) {
  try {
    const body = (await req.json()) as Record<string, unknown>;
    const layerId = String(body.layer_id ?? "").trim();
    if (!layerId) {
      return NextResponse.json({ error: "layer_id is required." }, { status: 400 });
    }

    const session = await getSessionUser();
    const store = await readCatalogueStore();

    const prev = store.metadata_overrides[layerId] ?? {
      updated_at: new Date().toISOString(),
      updated_by: "EMA Officer",
    };

    const next = {
      ...prev,
      ...(typeof body.title === "string" && body.title.trim() ? { title: body.title.trim() } : {}),
      ...(typeof body.custodian === "string" && body.custodian.trim()
        ? { custodian: body.custodian.trim() }
        : {}),
      ...(typeof body.vintage === "string" && body.vintage.trim()
        ? { vintage: body.vintage.trim() }
        : {}),
      ...(typeof body.crs === "string" && body.crs.trim() ? { crs: body.crs.trim() } : {}),
      ...(typeof body.contact === "string" ? { contact: body.contact.trim() } : {}),
      ...(typeof body.abstract === "string" ? { abstract: body.abstract.trim() } : {}),
      ...(typeof body.confidence === "string" &&
      ["high", "medium", "low"].includes(body.confidence)
        ? { confidence: body.confidence as "high" | "medium" | "low" }
        : {}),
      updated_at: new Date().toISOString(),
      updated_by: session?.full_name ?? String(body.updated_by ?? "EMA Officer"),
    };

    store.metadata_overrides[layerId] = next;
    await writeCatalogueStore(store);
    return NextResponse.json({ success: true, layer_id: layerId, metadata: next });
  } catch (e: unknown) {
    return NextResponse.json(
      { error: e instanceof Error ? e.message : "Failed to update metadata" },
      { status: 500 }
    );
  }
}
