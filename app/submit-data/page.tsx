"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import type { SupportingReport } from "@/lib/dataset-catalogue";
import { useGovPlatform } from "@/components/GovPlatformContext";
import RequireOfficerGate from "@/components/RequireOfficerGate";

type CatalogueDataset = {
  layer_id: string;
  title: string;
  custodian: string;
  vintage: string;
  geometry_type: string;
  feature_count: number | null;
  crs: string;
  data_tier: string;
  so_uses: string[];
  import_status: string;
  confidence: "high" | "medium" | "low";
  contact?: string;
  abstract?: string;
  is_custom?: boolean;
  data_file_url?: string | null;
  data_file_name?: string | null;
  supporting_reports: SupportingReport[];
};

type TabId = "register" | "metadata_reports" | "field_record";

const ZIM_PROVINCE_DISTRICTS: Record<string, string[]> = {
  Bulawayo: ["Bulawayo"],
  Harare: ["Harare", "Chitungwiza", "Epworth"],
  Manicaland: ["Buhera", "Chimanimani", "Chipinge", "Makoni", "Mutare", "Mutasa", "Nyanga"],
  "Mashonaland Central": ["Bindura", "Mbire", "Guruve", "Mazowe", "Mount Darwin", "Rushinga", "Shamva", "Muzarabani"],
  "Mashonaland East": ["Chikomba", "Goromonzi", "Hwedza", "Marondera", "Mudzi", "Murehwa", "Mutoko", "Seke", "Uzumba-Maramba-Pfungwe"],
  "Mashonaland West": ["Chegutu", "Hurungwe", "Kariba", "Makonde", "Mhondoro-Ngezi", "Sanyati", "Zvimba"],
  Masvingo: ["Bikita", "Chiredzi", "Chivi", "Gutu", "Masvingo", "Mwenezi", "Zaka"],
  "Matabeleland North": ["Binga", "Bubi", "Hwange", "Lupane", "Nkayi", "Tsholotsho", "Umguza"],
  "Matabeleland South": ["Beitbridge", "Bulilima", "Mangwe", "Gwanda", "Insiza", "Matobo", "Umzingwane"],
  Midlands: ["Chirumhanzu", "Gokwe North", "Gokwe South", "Gweru", "Kwekwe", "Mberengwa", "Shurugwi", "Zvishavane"],
};

const RESTORATION_PRACTICES = [
  "Reforestation / Afforestation",
  "Vetiver Grass Planting",
  "Contour Ridges & Terracing",
  "Gabions / Gully Reclamation",
  "Wetland Protection & Fencing",
  "Conservation Agriculture (Pfumvudza)",
  "Controlled / Holistic Grazing",
  "Invasive Species Clearing & Rehab",
];

const PRESSURE_CATEGORIES = [
  "Invasive Alien Species",
  "Illegal Mining / Panning",
  "Gully / Sheet Erosion",
  "Deforestation / Tree Clearing",
  "Veld Fire Scar",
];

function formatBytes(n: number) {
  if (n < 1024) return `${n} B`;
  if (n < 1024 * 1024) return `${(n / 1024).toFixed(1)} KB`;
  return `${(n / (1024 * 1024)).toFixed(2)} MB`;
}

function SubmitDataPageInner() {
  const { user, period } = useGovPlatform();
  const [activeTab, setActiveTab] = useState<TabId>("register");
  const [datasets, setDatasets] = useState<CatalogueDataset[]>([]);
  const [loading, setLoading] = useState(true);
  const [notice, setNotice] = useState<{ type: "ok" | "err"; text: string } | null>(null);

  // Tab 1: Register New Dataset + Metadata + Optional Files
  const [dsTitle, setDsTitle] = useState("");
  const [dsLayerId, setDsLayerId] = useState("");
  const [dsCustodian, setDsCustodian] = useState("Environmental Management Agency (EMA)");
  const [dsVintage, setDsVintage] = useState(new Date().toISOString().slice(0, 7));
  const [dsGeomType, setDsGeomType] = useState("Vector (Points / Polygons)");
  const [dsCrs, setDsCrs] = useState("EPSG:4326");
  const [dsSoUses, setDsSoUses] = useState("SO1-1, SO1-2");
  const [dsConfidence, setDsConfidence] = useState<"high" | "medium" | "low">("medium");
  const [dsContact, setDsContact] = useState("");
  const [dsAbstract, setDsAbstract] = useState("");
  const [dsDataFile, setDsDataFile] = useState<File | null>(null);
  const [dsReportFile, setDsReportFile] = useState<File | null>(null);
  const [dsReportTitle, setDsReportTitle] = useState("");
  const [dsSubmitting, setDsSubmitting] = useState(false);

  // Tab 2: Update Metadata & Attach Supporting Report to Existing Dataset
  const [selectedLayerId, setSelectedLayerId] = useState("");
  const [metaCustodian, setMetaCustodian] = useState("");
  const [metaVintage, setMetaVintage] = useState("");
  const [metaCrs, setMetaCrs] = useState("");
  const [metaConfidence, setMetaConfidence] = useState<"high" | "medium" | "low">("medium");
  const [metaContact, setMetaContact] = useState("");
  const [metaAbstract, setMetaAbstract] = useState("");
  const [metaSaving, setMetaSaving] = useState(false);

  const [rptTitle, setRptTitle] = useState("");
  const [rptType, setRptType] = useState("Technical / Field Report");
  const [rptNotes, setRptNotes] = useState("");
  const [rptFile, setRptFile] = useState<File | null>(null);
  const [rptUploading, setRptUploading] = useState(false);

  // Tab 3: Quick Web Field Record Entry
  const [recModule, setRecModule] = useState<"pressures" | "so4_interventions">("so4_interventions");
  const [recProvince, setRecProvince] = useState("Masvingo");
  const [recDistrict, setRecDistrict] = useState("");
  const [recWard, setRecWard] = useState("");
  const [recSiteName, setRecSiteName] = useState("");
  const [recLat, setRecLat] = useState("");
  const [recLng, setRecLng] = useState("");
  const [recAreaHa, setRecAreaHa] = useState("");
  const [recCategory, setRecCategory] = useState("Reforestation / Afforestation");
  const [recNotes, setRecNotes] = useState("");
  const [recSubmitting, setRecSubmitting] = useState(false);

  const loadCatalogue = useCallback(async () => {
    setLoading(true);
    try {
      const res = await fetch("/api/datasets/catalogue", { cache: "no-store" });
      if (res.ok) {
        const json = (await res.json()) as { datasets?: CatalogueDataset[] };
        const list = json.datasets ?? [];
        setDatasets(list);
        if (list.length > 0 && !selectedLayerId) {
          setSelectedLayerId(list[0].layer_id);
        }
      }
    } finally {
      setLoading(false);
    }
  }, [selectedLayerId]);

  useEffect(() => {
    loadCatalogue();
  }, [loadCatalogue]);

  useEffect(() => {
    if (user?.email && !dsContact) {
      setDsContact(user.email);
    }
  }, [user, dsContact]);

  // Populate Tab 2 metadata fields when selectedLayerId changes
  useEffect(() => {
    const found = datasets.find((d) => d.layer_id === selectedLayerId);
    if (!found) return;
    setMetaCustodian(found.custodian ?? "");
    setMetaVintage(found.vintage ?? "");
    setMetaCrs(found.crs ?? "EPSG:4326");
    setMetaConfidence(found.confidence ?? "medium");
    setMetaContact(found.contact ?? "");
    setMetaAbstract(found.abstract ?? "");
  }, [selectedLayerId, datasets]);

  const handleRegisterDataset = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!dsTitle.trim()) return;
    setDsSubmitting(true);
    setNotice(null);
    try {
      const res = await fetch("/api/datasets/catalogue", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: dsTitle,
          layer_id: dsLayerId,
          custodian: dsCustodian,
          vintage: dsVintage,
          geometry_type: dsGeomType,
          crs: dsCrs,
          so_uses: dsSoUses,
          confidence: dsConfidence,
          contact: dsContact,
          abstract: dsAbstract,
        }),
      });
      const json = (await res.json()) as { error?: string; dataset?: CatalogueDataset };
      if (!res.ok || !json.dataset) {
        setNotice({ type: "err", text: json.error ?? "Failed to register dataset." });
        return;
      }

      const targetId = json.dataset.layer_id;

      // Upload dataset file if provided
      if (dsDataFile) {
        const fd = new FormData();
        fd.set("layer_id", targetId);
        fd.set("title", `${dsTitle} — Dataset Package`);
        fd.set("report_type", "Dataset File (CSV / GeoJSON / ZIP)");
        fd.set("file", dsDataFile);
        await fetch("/api/datasets/reports", { method: "POST", body: fd });
      }

      // Upload supporting report if provided
      if (dsReportFile) {
        const fd = new FormData();
        fd.set("layer_id", targetId);
        fd.set("title", dsReportTitle.trim() || dsReportFile.name);
        fd.set("report_type", "Supporting Technical Report");
        fd.set("file", dsReportFile);
        await fetch("/api/datasets/reports", { method: "POST", body: fd });
      }

      setDsTitle("");
      setDsLayerId("");
      setDsAbstract("");
      setDsDataFile(null);
      setDsReportFile(null);
      setDsReportTitle("");
      setSelectedLayerId(targetId);
      await loadCatalogue();
      setNotice({
        type: "ok",
        text: `Dataset "${json.dataset.title}" (${targetId}) registered with metadata and attachments.`,
      });
    } catch (err: unknown) {
      setNotice({
        type: "err",
        text: err instanceof Error ? err.message : "Error registering dataset.",
      });
    } finally {
      setDsSubmitting(false);
    }
  };

  const handleSaveMetadata = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedLayerId) return;
    setMetaSaving(true);
    setNotice(null);
    try {
      const res = await fetch("/api/datasets/catalogue", {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          layer_id: selectedLayerId,
          custodian: metaCustodian,
          vintage: metaVintage,
          crs: metaCrs,
          confidence: metaConfidence,
          contact: metaContact,
          abstract: metaAbstract,
        }),
      });
      const json = (await res.json()) as { error?: string };
      if (!res.ok) {
        setNotice({ type: "err", text: json.error ?? "Failed to update metadata." });
        return;
      }
      await loadCatalogue();
      setNotice({ type: "ok", text: `Metadata updated for ${selectedLayerId}.` });
    } finally {
      setMetaSaving(false);
    }
  };

  const handleUploadReport = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedLayerId || !rptFile) {
      setNotice({ type: "err", text: "Select a dataset and attach a file first." });
      return;
    }
    setRptUploading(true);
    setNotice(null);
    try {
      const fd = new FormData();
      fd.set("layer_id", selectedLayerId);
      fd.set("title", rptTitle.trim() || rptFile.name);
      fd.set("report_type", rptType);
      fd.set("notes", rptNotes);
      fd.set("file", rptFile);
      const res = await fetch("/api/datasets/reports", { method: "POST", body: fd });
      const json = (await res.json()) as { error?: string };
      if (!res.ok) {
        setNotice({ type: "err", text: json.error ?? "Upload failed." });
        return;
      }
      setRptTitle("");
      setRptNotes("");
      setRptFile(null);
      await loadCatalogue();
      setNotice({ type: "ok", text: `Supporting report attached to ${selectedLayerId}.` });
    } finally {
      setRptUploading(false);
    }
  };

  const handleSubmitFieldRecord = async (e: React.FormEvent) => {
    e.preventDefault();
    const lat = parseFloat(recLat);
    const lng = parseFloat(recLng);
    if (!recDistrict.trim() || !recSiteName.trim() || isNaN(lat) || isNaN(lng)) {
      setNotice({
        type: "err",
        text: "District, Site / Project Name, and valid Zimbabwe Latitude & Longitude are required.",
      });
      return;
    }
    if (lat < -22.6 || lat > -15.4 || lng < 25.0 || lng > 33.2) {
      setNotice({
        type: "err",
        text: "Coordinates must be within Zimbabwe bounds (lat -22.6 to -15.4, lng 25.0 to 33.2).",
      });
      return;
    }
    setRecSubmitting(true);
    setNotice(null);
    try {
      const now = new Date().toISOString();
      const subId = `web-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`;
      const res = await fetch("/api/submit/modular", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          submission_id: subId,
          module_id: recModule,
          form_version: "1.0.0-web",
          reporting_period: period,
          enumerator: {
            name: user?.full_name ?? "EMA Web Officer",
            team: user?.station ?? "EMA Web Portal",
          },
          location: {
            province: recProvince,
            district: recDistrict.trim(),
            ward: recWard.trim(),
            site_name: recSiteName.trim(),
          },
          geometry: {
            mode: "point",
            point: { lat, lng, accuracy_m: 10, captured_at: now },
            polygon: null,
          },
          area_ha: recAreaHa ? Number(recAreaHa) : null,
          photos: [],
          payload:
            recModule === "so4_interventions"
              ? {
                  project_name: recSiteName.trim(),
                  slm_practice: recCategory,
                  restored_area_ha: recAreaHa ? Number(recAreaHa) : null,
                  notes: recNotes.trim(),
                }
              : {
                  pressure_type: recCategory,
                  affected_area_ha: recAreaHa ? Number(recAreaHa) : null,
                  notes: recNotes.trim(),
                },
          governance: {
            data_tier: "field_verify",
            verification_status: "submitted",
            code_list_version: "1.0",
            sensitivity: "standard",
          },
          created_at: now,
          updated_at: now,
        }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      setRecSiteName("");
      setRecLat("");
      setRecLng("");
      setRecAreaHa("");
      setRecNotes("");
      setNotice({
        type: "ok",
        text: `Field record submitted (${subId}). It is now visible in Evidence Registry, Verification Queue, and Spatial Layers.`,
      });
    } catch (err: unknown) {
      setNotice({
        type: "err",
        text: err instanceof Error ? err.message : "Failed to submit field record.",
      });
    } finally {
      setRecSubmitting(false);
    }
  };

  const selectedDataset = datasets.find((d) => d.layer_id === selectedLayerId) ?? null;

  return (
    <>
      <div className="gov-page-header">
        <div>
          <div className="gov-page-kicker">Data Contribution &amp; Metadata · Cycle {period}</div>
          <h1 className="gov-page-title">Submit Data, Metadata &amp; Reports</h1>
          <p className="gov-page-subtitle">
            Register new national or provincial LDN datasets, edit ISO 19115 / UNCCD Annex II metadata, attach supporting reports, or submit field records.
          </p>
        </div>
        <div className="gov-page-actions">
          <Link href="/layers" className="gov-btn">
            Spatial Layers
          </Link>
          <Link href="/evidence/registry" className="gov-btn">
            Evidence Registry
          </Link>
        </div>
      </div>

      {/* Tabs */}
      <div className="gov-tabs-bar" style={{ marginTop: -6 }}>
        {(
          [
            { id: "register", label: "1. Register New Dataset" },
            { id: "metadata_reports", label: "2. Metadata & Supporting Reports" },
            { id: "field_record", label: "3. Add Field Record (Web)" },
          ] as Array<{ id: TabId; label: string }>
        ).map((t) => {
          const active = activeTab === t.id;
          return (
            <button
              key={t.id}
              type="button"
              onClick={() => {
                setActiveTab(t.id);
                setNotice(null);
              }}
              style={{
                background: "none",
                border: "none",
                borderBottom: active ? "2px solid #005a2b" : "2px solid transparent",
                padding: "10px 2px",
                fontSize: 13,
                fontWeight: active ? 700 : 500,
                color: active ? "#005a2b" : "#52606d",
                cursor: "pointer",
                marginBottom: -1,
              }}
            >
              {t.label}
            </button>
          );
        })}
      </div>

      {notice && (
        <div className={`gov-alert ${notice.type === "ok" ? "gov-alert-green" : "gov-alert-red"}`}>
          {notice.text}
        </div>
      )}

      {/* TAB 1: REGISTER NEW DATASET WITH METADATA & SUPPORTING REPORT */}
      {activeTab === "register" && (
        <section className="gov-card">
          <div className="gov-card-header">
            <h2 className="gov-card-title">Register Dataset &amp; Annex II Metadata</h2>
            <span className="gov-badge gov-badge-slate">Published to National Layer Catalogue</span>
          </div>

          <form onSubmit={handleRegisterDataset} style={{ display: "flex", flexDirection: "column", gap: 14 }}>
            <div className="gov-grid-3">
              <div>
                <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                  Dataset Title *
                </label>
                <input
                  type="text"
                  className="gov-input"
                  style={{ width: "100%" }}
                  placeholder="e.g. Midlands 2026 Gully Reclamation Survey"
                  value={dsTitle}
                  onChange={(e) => setDsTitle(e.target.value)}
                  required
                />
              </div>
              <div>
                <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                  Dataset / Layer Code (Optional)
                </label>
                <input
                  type="text"
                  className="gov-input"
                  style={{ width: "100%" }}
                  placeholder="e.g. INT-MIDLANDS-2026"
                  value={dsLayerId}
                  onChange={(e) => setDsLayerId(e.target.value)}
                />
              </div>
              <div>
                <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                  Custodian / Agency *
                </label>
                <input
                  type="text"
                  className="gov-input"
                  style={{ width: "100%" }}
                  value={dsCustodian}
                  onChange={(e) => setDsCustodian(e.target.value)}
                  required
                />
              </div>
              <div>
                <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                  Reference Vintage / Date
                </label>
                <input
                  type="text"
                  className="gov-input"
                  style={{ width: "100%" }}
                  placeholder="YYYY-MM"
                  value={dsVintage}
                  onChange={(e) => setDsVintage(e.target.value)}
                />
              </div>
              <div>
                <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                  Geometry / Format
                </label>
                <select
                  className="gov-select"
                  style={{ width: "100%" }}
                  value={dsGeomType}
                  onChange={(e) => setDsGeomType(e.target.value)}
                >
                  <option>Vector (Points / Polygons)</option>
                  <option>Polygon</option>
                  <option>Point</option>
                  <option>Raster (GeoTIFF)</option>
                  <option>Tabular (CSV / Excel)</option>
                </select>
              </div>
              <div>
                <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                  Coordinate Reference System (CRS)
                </label>
                <input
                  type="text"
                  className="gov-input"
                  style={{ width: "100%" }}
                  value={dsCrs}
                  onChange={(e) => setDsCrs(e.target.value)}
                />
              </div>
              <div>
                <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                  UNCCD Strategic Objectives (SO1–SO5)
                </label>
                <input
                  type="text"
                  className="gov-input"
                  style={{ width: "100%" }}
                  placeholder="e.g. SO1-1, SO4"
                  value={dsSoUses}
                  onChange={(e) => setDsSoUses(e.target.value)}
                />
              </div>
              <div>
                <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                  Data Confidence Level
                </label>
                <select
                  className="gov-select"
                  style={{ width: "100%" }}
                  value={dsConfidence}
                  onChange={(e) => setDsConfidence(e.target.value as "high" | "medium" | "low")}
                >
                  <option value="high">High (Verified / Lab / Ground-truthed)</option>
                  <option value="medium">Medium (Provincial / Partner)</option>
                  <option value="low">Low (Preliminary / Draft)</option>
                </select>
              </div>
              <div>
                <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                  Custodian Contact Email
                </label>
                <input
                  type="email"
                  className="gov-input"
                  style={{ width: "100%" }}
                  placeholder="officer@ema.co.zw"
                  value={dsContact}
                  onChange={(e) => setDsContact(e.target.value)}
                />
              </div>
            </div>

            <div>
              <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                Dataset Abstract / Methodology Summary
              </label>
              <textarea
                className="gov-textarea"
                style={{ width: "100%", minHeight: 80 }}
                placeholder="Describe sampling methodology, spatial extent, quality assurance steps, and intended PRAIS 4 use…"
                value={dsAbstract}
                onChange={(e) => setDsAbstract(e.target.value)}
              />
            </div>

            <div className="gov-grid-2" style={{ paddingTop: 6, borderTop: "1px solid #e8ecef" }}>
              <div>
                <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                  Attach Dataset File (CSV, GeoJSON, ZIP, XLSX — max 15 MB)
                </label>
                <input
                  type="file"
                  className="gov-input"
                  style={{ width: "100%" }}
                  accept=".csv,.geojson,.json,.zip,.xlsx,.xls,.kml,.gpkg"
                  onChange={(e) => setDsDataFile(e.target.files?.[0] ?? null)}
                />
              </div>
              <div>
                <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                  Attach Supporting Report (PDF, DOCX, XLSX — max 15 MB)
                </label>
                <input
                  type="file"
                  className="gov-input"
                  style={{ width: "100%" }}
                  accept=".pdf,.doc,.docx,.xlsx,.xls,.txt,.md"
                  onChange={(e) => setDsReportFile(e.target.files?.[0] ?? null)}
                />
                {dsReportFile && (
                  <input
                    type="text"
                    className="gov-input"
                    style={{ width: "100%", marginTop: 6 }}
                    placeholder="Supporting report title (optional)"
                    value={dsReportTitle}
                    onChange={(e) => setDsReportTitle(e.target.value)}
                  />
                )}
              </div>
            </div>

            <div>
              <button type="submit" className="gov-btn gov-btn-primary" disabled={dsSubmitting}>
                {dsSubmitting ? "Registering…" : "Register Dataset & Save Metadata"}
              </button>
            </div>
          </form>
        </section>
      )}

      {/* TAB 2: ADD / EDIT METADATA & SUPPORTING REPORTS ON ANY DATASET */}
      {activeTab === "metadata_reports" && (
        <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
          <div className="gov-filters">
            <label className="gov-kv-label" style={{ whiteSpace: "nowrap" }}>
              Select Dataset:
            </label>
            <select
              className="gov-select"
              style={{ flex: 1, minWidth: 260 }}
              value={selectedLayerId}
              onChange={(e) => setSelectedLayerId(e.target.value)}
              disabled={loading}
            >
              {datasets.map((d) => (
                <option key={d.layer_id} value={d.layer_id}>
                  {d.layer_id} — {d.title} ({d.supporting_reports.length} report
                  {d.supporting_reports.length === 1 ? "" : "s"})
                </option>
              ))}
            </select>
          </div>

          {selectedDataset && (
            <div className="gov-grid-2">
              {/* Metadata Editor */}
              <section className="gov-card">
                <div className="gov-card-header">
                  <h2 className="gov-card-title">Edit Dataset Metadata ({selectedDataset.layer_id})</h2>
                </div>
                <form onSubmit={handleSaveMetadata} style={{ display: "flex", flexDirection: "column", gap: 11 }}>
                  <div>
                    <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Custodian</label>
                    <input
                      type="text"
                      className="gov-input"
                      style={{ width: "100%" }}
                      value={metaCustodian}
                      onChange={(e) => setMetaCustodian(e.target.value)}
                    />
                  </div>
                  <div className="gov-grid-2" style={{ gap: 10 }}>
                    <div>
                      <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Vintage</label>
                      <input
                        type="text"
                        className="gov-input"
                        style={{ width: "100%" }}
                        value={metaVintage}
                        onChange={(e) => setMetaVintage(e.target.value)}
                      />
                    </div>
                    <div>
                      <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>CRS</label>
                      <input
                        type="text"
                        className="gov-input"
                        style={{ width: "100%" }}
                        value={metaCrs}
                        onChange={(e) => setMetaCrs(e.target.value)}
                      />
                    </div>
                  </div>
                  <div className="gov-grid-2" style={{ gap: 10 }}>
                    <div>
                      <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Confidence</label>
                      <select
                        className="gov-select"
                        style={{ width: "100%" }}
                        value={metaConfidence}
                        onChange={(e) => setMetaConfidence(e.target.value as "high" | "medium" | "low")}
                      >
                        <option value="high">High</option>
                        <option value="medium">Medium</option>
                        <option value="low">Low</option>
                      </select>
                    </div>
                    <div>
                      <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Contact Email</label>
                      <input
                        type="text"
                        className="gov-input"
                        style={{ width: "100%" }}
                        placeholder="custodian@ema.co.zw"
                        value={metaContact}
                        onChange={(e) => setMetaContact(e.target.value)}
                      />
                    </div>
                  </div>
                  <div>
                    <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Abstract / Notes</label>
                    <textarea
                      className="gov-textarea"
                      style={{ width: "100%", minHeight: 84 }}
                      value={metaAbstract}
                      onChange={(e) => setMetaAbstract(e.target.value)}
                    />
                  </div>
                  <div>
                    <button type="submit" className="gov-btn gov-btn-primary" disabled={metaSaving}>
                      {metaSaving ? "Saving…" : "Save Metadata"}
                    </button>
                  </div>
                </form>
              </section>

              {/* Supporting Report Uploader */}
              <section className="gov-card">
                <div className="gov-card-header">
                  <h2 className="gov-card-title">Attach Supporting Report</h2>
                </div>
                <form onSubmit={handleUploadReport} style={{ display: "flex", flexDirection: "column", gap: 11 }}>
                  <div>
                    <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                      Report Title *
                    </label>
                    <input
                      type="text"
                      className="gov-input"
                      style={{ width: "100%" }}
                      placeholder="e.g. 2026 Soil Organic Carbon Lab Assay Report"
                      value={rptTitle}
                      onChange={(e) => setRptTitle(e.target.value)}
                      required
                    />
                  </div>
                  <div>
                    <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                      Document Type
                    </label>
                    <select
                      className="gov-select"
                      style={{ width: "100%" }}
                      value={rptType}
                      onChange={(e) => setRptType(e.target.value)}
                    >
                      <option>Technical / Field Report</option>
                      <option>Methodology &amp; QA Protocol</option>
                      <option>Laboratory Assay Report</option>
                      <option>UNCCD PRAIS 4 Supporting Annex</option>
                      <option>Dataset File (CSV / GeoJSON / ZIP)</option>
                    </select>
                  </div>
                  <div>
                    <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                      File (PDF, DOCX, XLSX, CSV, ZIP — max 15 MB) *
                    </label>
                    <input
                      type="file"
                      className="gov-input"
                      style={{ width: "100%" }}
                      onChange={(e) => setRptFile(e.target.files?.[0] ?? null)}
                      required
                    />
                  </div>
                  <div>
                    <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                      Summary Notes (Optional)
                    </label>
                    <textarea
                      className="gov-textarea"
                      style={{ width: "100%", minHeight: 62 }}
                      placeholder="Key findings or validation notes…"
                      value={rptNotes}
                      onChange={(e) => setRptNotes(e.target.value)}
                    />
                  </div>
                  <div>
                    <button type="submit" className="gov-btn gov-btn-primary" disabled={rptUploading}>
                      {rptUploading ? "Uploading…" : "Upload Supporting Report"}
                    </button>
                  </div>
                </form>
              </section>
            </div>
          )}

          {/* Attached Reports Table for Selected Dataset */}
          {selectedDataset && (
            <section>
              <div className="gov-card-header" style={{ borderBottom: "2px solid #1a1f24", marginBottom: 0 }}>
                <h2 className="gov-card-title">
                  Attached Supporting Reports for {selectedDataset.layer_id} ({selectedDataset.supporting_reports.length})
                </h2>
              </div>
              <div className="gov-table-wrap" style={{ borderTop: "none", borderRadius: "0 0 4px 4px" }}>
                <table className="gov-table">
                  <thead>
                    <tr>
                      <th>Ref</th>
                      <th>Report Title</th>
                      <th>Document Type</th>
                      <th>Uploaded By</th>
                      <th>Date</th>
                      <th>Size</th>
                      <th>Download</th>
                    </tr>
                  </thead>
                  <tbody>
                    {selectedDataset.supporting_reports.length === 0 ? (
                      <tr>
                        <td colSpan={7} style={{ textAlign: "center", padding: 20, color: "#52606d" }}>
                          No supporting reports attached to this dataset yet.
                        </td>
                      </tr>
                    ) : (
                      selectedDataset.supporting_reports.map((r) => (
                        <tr key={r.id}>
                          <td className="gov-mono">{r.id}</td>
                          <td>
                            <strong>{r.title}</strong>
                            {r.notes && <div style={{ fontSize: 11, color: "#52606d" }}>{r.notes}</div>}
                          </td>
                          <td>{r.report_type}</td>
                          <td>{r.uploaded_by}</td>
                          <td>{new Date(r.uploaded_at).toLocaleDateString()}</td>
                          <td className="gov-mono">{formatBytes(r.size_bytes)}</td>
                          <td>
                            <a href={r.url} target="_blank" rel="noreferrer" className="gov-btn gov-btn-sm">
                              Open / Download
                            </a>
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
            </section>
          )}
        </div>
      )}

      {/* TAB 3: QUICK WEB FIELD RECORD ENTRY */}
      {activeTab === "field_record" && (
        <section className="gov-card">
          <div className="gov-card-header">
            <h2 className="gov-card-title">Add Field Observation Record</h2>
            <span className="gov-badge gov-badge-green">Feeds Evidence Registry &amp; Spatial Map</span>
          </div>
          <form onSubmit={handleSubmitFieldRecord} style={{ display: "flex", flexDirection: "column", gap: 14 }}>
            <div className="gov-grid-3">
              <div>
                <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Module *</label>
                <select
                  className="gov-select"
                  style={{ width: "100%" }}
                  value={recModule}
                  onChange={(e) => {
                    const next = e.target.value as "pressures" | "so4_interventions";
                    setRecModule(next);
                    setRecCategory(
                      next === "so4_interventions"
                        ? "Reforestation / Afforestation"
                        : "Invasive Alien Species"
                    );
                  }}
                >
                  <option value="so4_interventions">Restoration Intervention / Bright Spot (SO4)</option>
                  <option value="pressures">Degradation Pressure (Invasive / Gully / Mining / Fire)</option>
                </select>
              </div>
              <div>
                <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Province *</label>
                <select
                  className="gov-select"
                  style={{ width: "100%" }}
                  value={recProvince}
                  onChange={(e) => {
                    setRecProvince(e.target.value);
                    setRecDistrict("");
                  }}
                >
                  {Object.keys(ZIM_PROVINCE_DISTRICTS).map((p) => (
                    <option key={p} value={p}>{p}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>District *</label>
                <select
                  className="gov-select"
                  style={{ width: "100%" }}
                  value={recDistrict}
                  onChange={(e) => setRecDistrict(e.target.value)}
                  required
                >
                  <option value="">-- Select District --</option>
                  {(ZIM_PROVINCE_DISTRICTS[recProvince] ?? []).map((d) => (
                    <option key={d} value={d}>{d}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Ward</label>
                <input
                  type="text"
                  className="gov-input"
                  style={{ width: "100%" }}
                  placeholder="e.g. 14"
                  value={recWard}
                  onChange={(e) => setRecWard(e.target.value)}
                />
              </div>
              <div>
                <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                  Site / Project Name *
                </label>
                <input
                  type="text"
                  className="gov-input"
                  style={{ width: "100%" }}
                  placeholder="e.g. Bikita Ward 14 Gully Reclamation"
                  value={recSiteName}
                  onChange={(e) => setRecSiteName(e.target.value)}
                  required
                />
              </div>
              <div>
                <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                  Category / Practice *
                </label>
                <select
                  className="gov-select"
                  style={{ width: "100%" }}
                  value={recCategory}
                  onChange={(e) => setRecCategory(e.target.value)}
                >
                  {(recModule === "so4_interventions" ? RESTORATION_PRACTICES : PRESSURE_CATEGORIES).map(
                    (opt) => (
                      <option key={opt} value={opt}>
                        {opt}
                      </option>
                    )
                  )}
                </select>
              </div>
              <div>
                <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                  Latitude (Zimbabwe: -22.5 to -15.5) *
                </label>
                <input
                  type="number"
                  step="any"
                  className="gov-input"
                  style={{ width: "100%" }}
                  placeholder="e.g. -20.083"
                  value={recLat}
                  onChange={(e) => setRecLat(e.target.value)}
                  required
                />
              </div>
              <div>
                <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                  Longitude (Zimbabwe: 25.2 to 33.1) *
                </label>
                <input
                  type="number"
                  step="any"
                  className="gov-input"
                  style={{ width: "100%" }}
                  placeholder="e.g. 31.617"
                  value={recLng}
                  onChange={(e) => setRecLng(e.target.value)}
                  required
                />
              </div>
              <div>
                <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                  Area (Hectares)
                </label>
                <input
                  type="number"
                  step="any"
                  className="gov-input"
                  style={{ width: "100%" }}
                  placeholder="e.g. 12.5"
                  value={recAreaHa}
                  onChange={(e) => setRecAreaHa(e.target.value)}
                />
              </div>
            </div>

            <div>
              <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                Field Notes
              </label>
              <textarea
                className="gov-textarea"
                style={{ width: "100%", minHeight: 72 }}
                placeholder="Additional site observations…"
                value={recNotes}
                onChange={(e) => setRecNotes(e.target.value)}
              />
            </div>

            <div>
              <button type="submit" className="gov-btn gov-btn-primary" disabled={recSubmitting}>
                {recSubmitting ? "Submitting…" : "Submit Field Record"}
              </button>
            </div>
          </form>
        </section>
      )}
    </>
  );
}

export default function SubmitDataPage() {
  return (
    <RequireOfficerGate
      title="Submit Field Data, Spatial Layers & Reports"
      description="Submitting LDN field observations, Annex II spatial datasets, or supporting institutional reports requires an approved EMA officer account."
      allowedRoles={["ict_dba", "national_reporting_officer", "gis_lead", "district_verifier"]}
    >
      <SubmitDataPageInner />
    </RequireOfficerGate>
  );
}
