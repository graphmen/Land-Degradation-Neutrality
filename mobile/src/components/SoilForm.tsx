import { useState, useEffect } from "react";
import {
  ChevronLeft,
  ChevronRight,
  Plus,
  Save,
  Trash,
} from "lucide-react";
import { saveSoilDraft, getSoilDraft } from "../lib/db";
import type { SoilDraft, SoilCoreDraft } from "../lib/db";
import {
  CODE_LIST_VERSION,
  getSoilMoistureCode,
  getSoilMoistureLabel,
  getSoilMoistureOptions,
  getSoilSampleLocationOptions,
  getSoilTextureOptions,
} from "../lib/code-lists";
import { loadEnumeratorProfile } from "../lib/enumerator-profile";
import GpsPolygonCapture from "./GpsPolygonCapture";
import MobilePickList from "./MobilePickList";
import MunsellColorSelector from "./MunsellColorSelector";
import type { SpatialGeometry } from "../lib/submission-envelope";

interface SoilFormProps {
  onSuccess: (message: string) => void;
  onError: (message: string) => void;
  onNavigateToQueue: () => void;
  editingDraftId?: string | null;
  onClearEdit?: () => void;
}

const PROVINCE_DISTRICTS: Record<string, string[]> = {
  "Bulawayo": ["Bulawayo"],
  "Harare": ["Harare", "Chitungwiza", "Epworth"],
  "Manicaland": ["Buhera", "Chimanimani", "Chipinge", "Makoni", "Mutare", "Mutasa", "Nyanga"],
  "Mashonaland Central": ["Bindura", "Mbire", "Guruve", "Mazowe", "Mount Darwin", "Rushinga", "Shamva", "Muzarabani"],
  "Mashonaland East": ["Chikomba", "Goromonzi", "Hwedza", "Marondera", "Mudzi", "Murehwa", "Mutoko", "Seke", "Uzumba-Maramba-Pfungwe"],
  "Mashonaland West": ["Chegutu", "Hurungwe", "Kariba", "Makonde", "Mhondoro-Ngezi", "Sanyati", "Zvimba"],
  "Masvingo": ["Bikita", "Chiredzi", "Chivi", "Gutu", "Masvingo", "Mwenezi", "Zaka"],
  "Matabeleland North": ["Binga", "Bubi", "Hwange", "Lupane", "Nkayi", "Tsholotsho", "Umguza"],
  "Matabeleland South": ["Beitbridge", "Bulilima", "Mangwe", "Gwanda", "Insiza", "Matobo", "Umzingwane"],
  "Midlands": ["Chirumhanzu", "Gokwe North", "Gokwe South", "Gweru", "Kwekwe", "Mberengwa", "Shurugwi", "Zvishavane"]
};

const LOCATIONS = getSoilSampleLocationOptions().map((o) => ({ val: o.code, label: o.label }));
const MOISTURE_LEVELS = getSoilMoistureOptions();

export default function SoilForm({ onSuccess, onError, onNavigateToQueue, editingDraftId, onClearEdit }: SoilFormProps) {
  const [step, setStep] = useState(1);

  // Form Fields State
  const [province, setProvince] = useState("");
  const [dist, setDist] = useState("");
  const [ward, setWard] = useState("");
  const [team, setTeam] = useState("");
  const [ceid, setCeid] = useState("");
  
  // Repeatable core samples state
  const [cores, setCores] = useState<SoilCoreDraft[]>([]);

  // Load draft data if editing
  useEffect(() => {
    if (editingDraftId) {
      getSoilDraft(editingDraftId).then((draft) => {
        if (draft) {
          const foundProvince = Object.keys(PROVINCE_DISTRICTS).find(prov => 
            PROVINCE_DISTRICTS[prov].includes(draft.dist)
          ) || "";
          
          setProvince(foundProvince);
          setDist(draft.dist || "");
          setWard(draft.ward || "");
          setTeam(draft.Team || "");
          setCeid(draft.ceid || "");
          setCores(draft.cores || []);
          
          // Go directly to step 1 when editing
          setStep(1);
        }
      });
    } else {
      loadEnumeratorProfile().then((p) => {
        if (p.province) setProvince((cur) => cur || p.province);
        if (p.district) setDist((cur) => cur || p.district);
        if (p.ward) setWard((cur) => cur || p.ward);
        if (p.team || p.enumeratorName) setTeam((cur) => cur || p.team || p.enumeratorName);
      });
    }
  }, [editingDraftId]);

  // Core item being edited state
  const [samloc, setSamloc] = useState("");
  const [coreGps, setCoreGps] = useState("");
  const [coreGeom, setCoreGeom] = useState<SpatialGeometry>({
    mode: "point",
    point: null,
    polygon: null,
  });
  const [dep, setDep] = useState(30);
  const [moisture, setMoisture] = useState("");
  const [col, setCol] = useState("");
  const [tex, setTex] = useState("");
  const [sampleRef, setSampleRef] = useState("");
  const [labNumber, setLabNumber] = useState("");

  const handleCoreGeomChange = (next: SpatialGeometry) => {
    setCoreGeom(next);
    if (next.point) {
      setCoreGps(
        `${next.point.lat} ${next.point.lng} ${next.point.altitude ?? 0} ${next.point.accuracy_m ?? 0}`
      );
    } else {
      setCoreGps("");
    }
  };

  // Add Core to repeatable list
  const addCoreSample = () => {
    if (!samloc || !coreGps || !tex) {
      onError("Please fill in the core Sample Location, GPS, and Texture fields first.");
      return;
    }

    const newCore: SoilCoreDraft = {
      samloc,
      poin: coreGps,
      dep: Number(dep),
      moisture: moisture ? getSoilMoistureCode(moisture) : "",
      col,
      tex,
      sample_ref: sampleRef.trim() || undefined,
      lab_number: labNumber.trim() || undefined,
    };

    setCores(prev => [...prev, newCore]);
    onSuccess("Soil core sample added to repeatable list.");

    // Reset core fields
    setSamloc("");
    setCoreGps("");
    setCoreGeom({ mode: "point", point: null, polygon: null });
    setDep(30);
    setMoisture("");
    setCol("");
    setTex("");
    setSampleRef("");
    setLabNumber("");
  };

  // Remove Core from repeatable list
  const removeCoreSample = (index: number) => {
    setCores(prev => prev.filter((_, idx) => idx !== index));
    onSuccess("Soil core sample removed.");
  };

  // Save Soil Draft Submission
  const handleSave = async () => {
    if (!province || !dist || !team) {
      onError("Please fill in Province, District, and Team ID.");
      setStep(1);
      return;
    }

    if (cores.length === 0) {
      onError("You must record at least one soil core sample in the repeatable list.");
      return;
    }

    const siteRef = ceid.trim() || `SOIL_${Date.now().toString().slice(-6)}`;

    const draft: SoilDraft = {
      id: editingDraftId || `soil_${Date.now()}`,
      measurement_date: new Date().toISOString().split("T")[0],
      dist,
      ward,
      Team: team,
      ceid: siteRef,
      cores,
      code_list_version: CODE_LIST_VERSION,
      synced: false,
      createdAt: Date.now()
    };

    try {
      await saveSoilDraft(draft);
      onSuccess(`Soil core survey (${siteRef}, ${cores.length} cores) ${editingDraftId ? "updated" : "saved"} locally.`);
      onClearEdit?.();
      onNavigateToQueue();
    } catch (e: any) {
      onError(`Failed to save draft: ${e.message}`);
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "10px" }}>

      {/* Progress Wizard */}
      <div className="wizard-steps" style={{ gridTemplateColumns: "1fr 1fr" }}>
        <div className={`wizard-step ${step === 1 ? "active" : step > 1 ? "completed" : ""}`} style={{ margin: "0 auto 0 0" }}>1</div>
        <div className={`wizard-step ${step === 2 ? "active" : step > 2 ? "completed" : ""}`} style={{ margin: "0 0 0 auto" }}>2</div>
      </div>

      {/* Step Panels */}
      {step === 1 && (
        <div className="mobile-card">
          <h3 style={{ color: "#133a27" }}>
            Soil Site Info — SO1-3 (Step 1/2)
          </h3>
          <p className="card-desc">Record administrative location and sampling team details.</p>
          
          <MobilePickList
            label="Province"
            value={province}
            required
            placeholder="Select Province..."
            options={Object.keys(PROVINCE_DISTRICTS)}
            onChange={(val) => {
              setProvince(val);
              setDist("");
            }}
          />

          <MobilePickList
            label="District"
            value={dist}
            required
            disabled={!province}
            placeholder={province ? "Select District..." : "Select Province First"}
            options={province ? PROVINCE_DISTRICTS[province] : []}
            onChange={setDist}
          />

          <div className="form-group">
            <label className="form-label">Ward Number</label>
            <input type="number" className="form-input" placeholder="e.g. 12" value={ward} onChange={(e) => setWard(e.target.value)} />
          </div>

          <div className="form-group">
            <label className="form-label">Team ID *</label>
            <input type="text" className="form-input" placeholder="e.g. Team Beta" value={team} onChange={(e) => setTeam(e.target.value)} />
          </div>

          <div className="form-group">
            <label className="form-label">Site / Plot Reference ID (Optional)</label>
            <input type="text" className="form-input" placeholder="e.g. SOIL_WARD12_01 (auto-generated if blank)" value={ceid} onChange={(e) => setCeid(e.target.value)} />
          </div>
        </div>
      )}

      {step === 2 && (
        <div className="mobile-card" style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
          <div>
            <h3 style={{ color: "#133a27" }}>
              Soil Cores &amp; Lab SOC Tags (Step 2/2)
            </h3>
            <p className="card-desc">Add one or more 0–30 cm soil cores and bag tags for EMA Lab SOC linkage.</p>
          </div>

          {/* Repeatable Cores List */}
          {cores.length > 0 && (
            <div className="repeatable-list">
              <label className="form-label">Recorded Soil Cores ({cores.length})</label>
              {cores.map((c, index) => {
                const locObj = LOCATIONS.find(l => l.val === c.samloc);
                const locLabel = locObj ? locObj.label : c.samloc;
                return (
                  <div key={index} className="repeatable-item">
                    <div className="repeatable-item-header">
                      <span className="repeatable-item-title">Core #{index + 1} ({locLabel})</span>
                      <button className="btn-danger" style={{ padding: "4px 8px", fontSize: "10px" }} onClick={() => removeCoreSample(index)}>
                        <Trash size={12} /> Remove
                      </button>
                    </div>
                    <div style={{ fontSize: "11px", color: "var(--text-muted)", display: "grid", gridTemplateColumns: "1fr 1fr", gap: "6px" }}>
                      <div>Depth: <strong>{c.dep} cm</strong></div>
                      <div>Texture: <strong>{c.tex}</strong></div>
                      <div>Moisture: <strong>{c.moisture ? getSoilMoistureLabel(c.moisture) : "—"}</strong></div>
                      <div>Color: <strong>{c.col || "—"}</strong></div>
                      {c.sample_ref && <div>Bag Tag: <strong>{c.sample_ref}</strong></div>}
                      {c.lab_number && <div>EMA Lab #: <strong>{c.lab_number}</strong></div>}
                    </div>
                  </div>
                );
              })}
            </div>
          )}

          {/* New Core Input Section */}
          <div style={{ padding: "14px", border: "1px solid var(--border-color)", borderRadius: "var(--radius-md)", background: "rgba(255,255,255,0.01)", display: "flex", flexDirection: "column", gap: "12px" }}>
            <div style={{ fontSize: "12px", fontWeight: 700, color: "var(--text-primary)" }}>Add New Soil Core</div>
            
            <MobilePickList
              label="Sample Location"
              value={samloc}
              required
              placeholder="Select Location..."
              options={LOCATIONS.map((l) => ({ value: l.val, label: l.label }))}
              onChange={setSamloc}
            />

            <div className="form-group" style={{ marginBottom: 0 }}>
              <label className="form-label">Core GPS Coordinates *</label>
              <GpsPolygonCapture
                value={coreGeom}
                onChange={handleCoreGeomChange}
                allowPolygon={false}
              />
            </div>

            <div className="form-grid-2">
              <div className="form-group" style={{ marginBottom: 0 }}>
                <label className="form-label">Lab Bag Tag / Ref</label>
                <input
                  type="text"
                  className="form-input"
                  placeholder="e.g. ZWE-SOC-042"
                  value={sampleRef}
                  onChange={(e) => setSampleRef(e.target.value)}
                />
              </div>
              <div className="form-group" style={{ marginBottom: 0 }}>
                <label className="form-label">EMA Lab # (Optional)</label>
                <input
                  type="text"
                  className="form-input"
                  placeholder="e.g. LAB-2026-108"
                  value={labNumber}
                  onChange={(e) => setLabNumber(e.target.value)}
                />
              </div>
            </div>

            <div className="form-group" style={{ marginBottom: 0 }}>
              <label className="form-label">Depth of Core (cm)</label>
              <input type="number" className="form-input" value={dep} onChange={(e) => setDep(Number(e.target.value))} />
            </div>

            <MunsellColorSelector
              value={col}
              onChange={setCol}
              onError={onError}
            />

            <MobilePickList
              label="Moisture Status"
              value={moisture}
              placeholder="Select Moisture..."
              options={MOISTURE_LEVELS.map((m) => ({ value: m.code, label: m.label }))}
              onChange={setMoisture}
            />

            <MobilePickList
              label="Soil Texture"
              value={tex}
              required
              placeholder="Select Texture..."
              options={getSoilTextureOptions().map((t) => ({ value: t.code, label: t.label }))}
              onChange={setTex}
            />

            <button className="btn-secondary" style={{ marginTop: "6px", gap: "6px", display: "flex", alignItems: "center", justifyContent: "center", border: "1px solid var(--border-active)", color: "var(--text-accent)" }} onClick={addCoreSample}>
              <Plus size={14} /> Add Core to List
            </button>
          </div>
        </div>
      )}

      {/* Navigation Buttons */}
      <div style={{ display: "flex", gap: "12px", marginTop: "10px" }}>
        {step > 1 && (
          <button className="btn-secondary" style={{ flex: 1 }} onClick={() => setStep(s => s - 1)}>
            <ChevronLeft size={16} /> Back
          </button>
        )}
        
        {step < 2 ? (
          <button 
            className="btn-primary" 
            style={{ flex: 2 }} 
            onClick={() => setStep(s => s + 1)}
            disabled={!province || !dist || !team}
          >
            Next <ChevronRight size={16} />
          </button>
        ) : (
          <button className="btn-primary" style={{ flex: 2 }} onClick={handleSave}>
            <Save size={16} /> {editingDraftId ? "Update Soil Core Survey" : "Save Soil Core Survey"}
          </button>
        )}
      </div>

    </div>
  );
}
