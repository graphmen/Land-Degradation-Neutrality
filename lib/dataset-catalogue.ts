import fs from "fs/promises";
import path from "path";
import type { CorpusLayerRow } from "@/lib/corpus-manifest";

export type SupportingReport = {
  id: string;
  layer_id: string;
  title: string;
  report_type: string;
  filename: string;
  url: string;
  size_bytes: number;
  uploaded_by: string;
  uploaded_at: string;
  notes?: string;
};

export type MetadataOverride = Partial<
  Pick<
    CorpusLayerRow,
    | "title"
    | "custodian"
    | "vintage"
    | "geometry_type"
    | "crs"
    | "data_tier"
    | "so_uses"
    | "confidence"
    | "contact"
    | "abstract"
  >
> & {
  updated_at: string;
  updated_by: string;
};

export type CustomDataset = CorpusLayerRow & {
  created_at: string;
  created_by: string;
  data_file_url?: string | null;
  data_file_name?: string | null;
};

export type DatasetCatalogueStore = {
  updated_at: string;
  custom_datasets: CustomDataset[];
  metadata_overrides: Record<string, MetadataOverride>;
  supporting_reports: SupportingReport[];
};

const DATA_DIR = process.env.VERCEL ? path.join("/tmp", "ema-data") : path.join(process.cwd(), "data");
const CATALOGUE_PATH = path.join(DATA_DIR, "dataset-catalogue.json");
export const REPORTS_UPLOAD_DIR = process.env.VERCEL
  ? path.join("/tmp", "ema-uploads", "reports")
  : path.join(process.cwd(), "public", "uploads", "reports");

export async function readCatalogueStore(): Promise<DatasetCatalogueStore> {
  try {
    const raw = await fs.readFile(CATALOGUE_PATH, "utf-8");
    const parsed = JSON.parse(raw) as Partial<DatasetCatalogueStore>;
    return {
      updated_at: parsed.updated_at ?? new Date().toISOString(),
      custom_datasets: Array.isArray(parsed.custom_datasets) ? parsed.custom_datasets : [],
      metadata_overrides:
        parsed.metadata_overrides && typeof parsed.metadata_overrides === "object"
          ? parsed.metadata_overrides
          : {},
      supporting_reports: Array.isArray(parsed.supporting_reports)
        ? parsed.supporting_reports
        : [],
    };
  } catch {
    return {
      updated_at: new Date().toISOString(),
      custom_datasets: [],
      metadata_overrides: {},
      supporting_reports: [],
    };
  }
}

export async function writeCatalogueStore(store: DatasetCatalogueStore): Promise<void> {
  await fs.mkdir(DATA_DIR, { recursive: true });
  store.updated_at = new Date().toISOString();
  await fs.writeFile(CATALOGUE_PATH, JSON.stringify(store, null, 2), "utf-8");
}

export function sanitizeFilename(name: string): string {
  return name.replace(/[^a-zA-Z0-9._-]/g, "_").slice(0, 120);
}
