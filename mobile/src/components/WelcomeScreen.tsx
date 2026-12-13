import { ChevronRight, ClipboardList, User } from "lucide-react";
import type { EnumeratorProfile } from "../lib/enumerator-profile";
import type { ModuleId } from "../lib/submission-envelope";

interface WelcomeScreenProps {
  profile: EnumeratorProfile;
  online: boolean;
  totalPending: number;
  onEnterWorkspace: () => void;
  onOpenModule: (moduleId: ModuleId) => void;
  onOpenQueue: () => void;
  onOpenProfile: () => void;
}

const QUICK_MODULES: Array<{ id: ModuleId; label: string; code: string }> = [
  { id: "so1_land_cover", label: "Land Cover & Degradation", code: "SO1" },
  { id: "so1_soil_soc", label: "Soil Core & Lab SOC", code: "SO2" },
  { id: "pressures", label: "Degradation Pressures", code: "SO3" },
  { id: "so4_interventions", label: "Restoration Projects", code: "SO4" },
  { id: "drylands_ilup", label: "Drylands & ILUP", code: "SO5" },
];

export default function WelcomeScreen({
  profile,
  online,
  totalPending,
  onEnterWorkspace,
  onOpenModule,
  onOpenQueue,
  onOpenProfile,
}: WelcomeScreenProps) {
  const initials = (profile.enumeratorName || "")
    .trim()
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((p) => p[0]?.toUpperCase())
    .join("");

  return (
    <div className="welcome-screen">
      {/* Native App Top Bar with Account Management on Top-Right */}
      <header className="welcome-topbar">
        <div className="welcome-topbar-brand">
          <img src="/ema-logo.png" alt="EMA" className="welcome-topbar-logo" />
          <span>EMA Zimbabwe LDN</span>
        </div>

        <button
          type="button"
          className="account-corner-btn"
          onClick={onOpenProfile}
          aria-label="Account & Settings"
          title="Account & Settings"
        >
          {initials ? (
            <span className="account-initials">{initials}</span>
          ) : (
            <User size={18} />
          )}
        </button>
      </header>

      {/* Clean Minimal Identity Header */}
      <div className="welcome-hero">
        <div className="welcome-crest-ring">
          <img src="/ema-logo.png" alt="EMA Crest" className="welcome-crest-img" />
        </div>
        <h1 className="welcome-title">LDN Field Collector</h1>
        <div className="welcome-meta-line">
          <span>
            {profile.district && profile.province
              ? `${profile.district}, ${profile.province}`
              : profile.enumeratorName || "Environmental Management Agency"}
          </span>
          <span className="welcome-sep">·</span>
          <span className={`welcome-conn ${online ? "is-online" : "is-offline"}`}>
            {online ? "Online" : "Offline"}
          </span>
        </div>
      </div>

      {/* Direct Action Body */}
      <div className="welcome-body">
        <button
          type="button"
          className="btn-primary welcome-btn-main"
          onClick={onEnterWorkspace}
        >
          <span>Open All Field Forms</span>
          <ChevronRight size={18} />
        </button>

        <div className="welcome-section-label">Direct Form Access</div>
        <div className="field-list">
          {QUICK_MODULES.map((m) => (
            <button
              key={m.id}
              type="button"
              className="field-list-row"
              onClick={() => onOpenModule(m.id)}
            >
              <span className="welcome-mod-code">{m.code}</span>
              <span className="welcome-mod-name">{m.label}</span>
              <ChevronRight size={16} color="#7d8f85" />
            </button>
          ))}
        </div>

        <button
          type="button"
          className="welcome-queue-bar"
          onClick={onOpenQueue}
        >
          <span style={{ display: "inline-flex", alignItems: "center", gap: 8 }}>
            <ClipboardList size={17} color="#133a27" />
            <span>Sync Queue</span>
          </span>
          <span className="welcome-queue-count">
            {totalPending === 0 ? "All synced" : `${totalPending} pending`}
            <ChevronRight size={15} />
          </span>
        </button>
      </div>
    </div>
  );
}
