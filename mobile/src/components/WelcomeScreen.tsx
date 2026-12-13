import { ChevronRight } from "lucide-react";
import type { EnumeratorProfile } from "../lib/enumerator-profile";

interface WelcomeScreenProps {
  profile: EnumeratorProfile;
  online: boolean;
  totalPending: number;
  onEnterWorkspace: () => void;
  onOpenProfile: () => void;
}

export default function WelcomeScreen({
  profile,
  online,
  totalPending,
  onEnterWorkspace,
  onOpenProfile,
}: WelcomeScreenProps) {
  const officerConfigured = Boolean(profile.enumeratorName && profile.province && profile.district);

  return (
    <div className="welcome-screen">
      {/* Top Institutional Band */}
      <div className="welcome-header">
        <div className="welcome-crest-ring">
          <img src="/ema-logo.png" alt="EMA Zimbabwe Crest" className="welcome-crest-img" />
        </div>
        <div className="welcome-org-rep">REPUBLIC OF ZIMBABWE</div>
        <h1 className="welcome-org-name">Environmental Management Agency</h1>
        <div className="welcome-app-title">
          Land Degradation Neutrality (LDN) Field Data Collector
        </div>
        <div className="welcome-standard">UNCCD PRAIS 4 · SDG Indicator 15.3.1</div>
      </div>

      {/* Main Content */}
      <div className="welcome-body">
        <div className="welcome-info-card">
          <div className="welcome-info-row">
            <span className="welcome-info-label">Field Officer</span>
            <span className="welcome-info-val">
              {profile.enumeratorName || "Not configured"}
            </span>
          </div>
          <div className="welcome-info-row">
            <span className="welcome-info-label">Station / Area</span>
            <span className="welcome-info-val">
              {profile.district && profile.province
                ? `${profile.district}, ${profile.province}`
                : "Not assigned"}
            </span>
          </div>
          <div className="welcome-info-row">
            <span className="welcome-info-label">Connection</span>
            <span className={`welcome-status-dot ${online ? "is-online" : "is-offline"}`}>
              {online ? "Online" : "Offline (Local Capture Ready)"}
            </span>
          </div>
          <div className="welcome-info-row">
            <span className="welcome-info-label">Pending Sync Queue</span>
            <span className="welcome-info-val">
              {totalPending === 0 ? "0 records pending" : `${totalPending} record(s) awaiting upload`}
            </span>
          </div>
        </div>

        <div className="welcome-actions">
          <button
            type="button"
            className="btn-primary welcome-btn-main"
            onClick={onEnterWorkspace}
          >
            <span>Open Field Data Forms</span>
            <ChevronRight size={18} />
          </button>

          <button
            type="button"
            className="btn-secondary"
            onClick={onOpenProfile}
          >
            {officerConfigured
              ? "Officer Profile & Server Settings"
              : "Set Up Officer Profile & Server URL"}
          </button>
        </div>

        <div className="welcome-footer-note">
          All observations are stored locally on this device and synchronize to the
          EMA National LDN Platform when network connectivity is available.
        </div>
      </div>
    </div>
  );
}
