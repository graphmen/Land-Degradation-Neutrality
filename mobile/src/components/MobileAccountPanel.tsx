import { useState } from "react";
import { LogIn, LogOut, Save, ShieldCheck, UserPlus, Wifi } from "lucide-react";
import MobilePickList from "./MobilePickList";
import {
  ZIMBABWE_PROVINCE_DISTRICTS,
  saveEnumeratorProfile,
  type EnumeratorProfile,
} from "../lib/enumerator-profile";

interface MobileAccountPanelProps {
  profile: EnumeratorProfile;
  onProfileChange: (next: EnumeratorProfile) => void;
  onSuccess: (msg: string) => void;
  onError: (msg: string) => void;
}

const ROLE_OPTIONS = [
  { value: "district_verifier", label: "District Verifier / Field Officer" },
  { value: "national_reporting_officer", label: "National Reporting Officer" },
  { value: "gis_lead", label: "GIS & Remote Sensing Lead" },
  { value: "public_donor", label: "Partner / Observer (Read-only)" },
];

const ROLE_LABELS: Record<string, string> = {
  ict_dba: "ICT / System Administrator",
  national_reporting_officer: "National Reporting Officer",
  gis_lead: "GIS Lead",
  district_verifier: "District Verifier / Field Officer",
  public_donor: "Public / Donor",
};

export default function MobileAccountPanel({
  profile,
  onProfileChange,
  onSuccess,
  onError,
}: MobileAccountPanelProps) {
  const [authMode, setAuthMode] = useState<"signin" | "register">("signin");
  const [testingConn, setTestingConn] = useState(false);
  const [savingDefaults, setSavingDefaults] = useState(false);

  // Sign-in form
  const [email, setEmail] = useState(profile.email || "");
  const [password, setPassword] = useState("");
  const [signingIn, setSigningIn] = useState(false);

  // Registration form
  const [regName, setRegName] = useState("");
  const [regEmail, setRegEmail] = useState("");
  const [regPhone, setRegPhone] = useState("");
  const [regTeam, setRegTeam] = useState("");
  const [regProvince, setRegProvince] = useState(profile.province || "Harare");
  const [regDistrict, setRegDistrict] = useState(profile.district || "");
  const [regStation, setRegStation] = useState("EMA District Office");
  const [regRole, setRegRole] = useState("district_verifier");
  const [regPw, setRegPw] = useState("");
  const [regConfirmPw, setRegConfirmPw] = useState("");
  const [registering, setRegistering] = useState(false);

  const serverUrl = (profile.apiBaseUrl || "").trim().replace(/\/$/, "");

  const handleTestConnection = async () => {
    if (!serverUrl) {
      onError("Enter the EMA National Server URL first.");
      return;
    }
    setTestingConn(true);
    try {
      const headers: Record<string, string> = {};
      if (profile.authToken) headers.Authorization = `Bearer ${profile.authToken}`;
      const res = await fetch(`${serverUrl}/api/auth/session`, { method: "GET", headers });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const json = (await res.json()) as { authenticated?: boolean; user?: { email?: string } };
      if (json.authenticated && json.user?.email) {
        onSuccess(`Connected to EMA server. Signed in as ${json.user.email}.`);
      } else {
        onSuccess(`Connected to EMA server (${serverUrl}).`);
      }
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Network unreachable";
      onError(`Cannot reach ${serverUrl} (${msg}). Verify internet and HTTPS portal URL.`);
    } finally {
      setTestingConn(false);
    }
  };

  const handleSignIn = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!serverUrl) {
      onError("Set the EMA National Server URL first.");
      return;
    }
    setSigningIn(true);
    try {
      const res = await fetch(`${serverUrl}/api/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email: email.trim().toLowerCase(),
          password,
          client: "mobile",
        }),
      });
      const json = (await res.json().catch(() => ({}))) as {
        error?: string;
        token?: string;
        user?: {
          full_name?: string;
          email?: string;
          role?: string;
          station?: string;
          province?: string;
          district?: string;
          team_id?: string;
          phone?: string;
        };
      };
      if (!res.ok || !json.token || !json.user) {
        onError(json.error || `Sign-in failed (HTTP ${res.status}).`);
        return;
      }

      const next: EnumeratorProfile = {
        ...profile,
        enumeratorName: json.user.full_name || profile.enumeratorName,
        email: json.user.email || email.trim().toLowerCase(),
        role: json.user.role || "district_verifier",
        station: json.user.station || "",
        phone: json.user.phone || profile.phone,
        team: json.user.team_id || profile.team,
        province: json.user.province || profile.province,
        district: json.user.district || profile.district,
        authToken: json.token,
        authenticated: true,
      };
      await saveEnumeratorProfile(next);
      onProfileChange(next);
      setPassword("");
      onSuccess(`Signed in as ${next.enumeratorName}. Ready for offline capture & sync.`);
    } catch (err: unknown) {
      onError(err instanceof Error ? err.message : "Network error while signing in.");
    } finally {
      setSigningIn(false);
    }
  };

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!serverUrl) {
      onError("Set the EMA National Server URL first.");
      return;
    }
    if (regPw !== regConfirmPw) {
      onError("Passwords do not match.");
      return;
    }
    if (regPw.length < 8) {
      onError("Password must be at least 8 characters.");
      return;
    }

    setRegistering(true);
    try {
      const res = await fetch(`${serverUrl}/api/auth/register`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          full_name: regName.trim(),
          email: regEmail.trim().toLowerCase(),
          phone: regPhone.trim(),
          team_id: regTeam.trim(),
          province: regProvince,
          district: regDistrict,
          station: regStation.trim(),
          role: regRole,
          password: regPw,
          registration_notes: "Registered via EMA Android Field App",
        }),
      });
      const json = (await res.json().catch(() => ({}))) as {
        error?: string;
        message?: string;
      };
      if (!res.ok) {
        onError(json.error || `Registration failed (HTTP ${res.status}).`);
        return;
      }

      setEmail(regEmail.trim().toLowerCase());
      setRegName("");
      setRegEmail("");
      setRegPhone("");
      setRegTeam("");
      setRegPw("");
      setRegConfirmPw("");
      setAuthMode("signin");
      onSuccess(
        json.message ||
          "Account request submitted. Once approved by EMA ICT Admin, sign in here."
      );
    } catch (err: unknown) {
      onError(err instanceof Error ? err.message : "Network error during registration.");
    } finally {
      setRegistering(false);
    }
  };

  const handleSignOut = async () => {
    const next: EnumeratorProfile = {
      ...profile,
      authToken: "",
      authenticated: false,
    };
    await saveEnumeratorProfile(next);
    onProfileChange(next);
    onSuccess("Signed out on this device. Local field defaults preserved.");
  };

  const handleSaveFieldDefaults = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavingDefaults(true);
    try {
      await saveEnumeratorProfile(profile);
      onProfileChange(profile);
      onSuccess("Field defaults and server URL saved.");
    } finally {
      setSavingDefaults(false);
    }
  };

  return (
    <div style={{ maxWidth: 560, margin: "0 auto", display: "flex", flexDirection: "column", gap: 14 }}>
      {/* 1. EMA OFFICER ACCOUNT STATUS / SIGN IN / REGISTER */}
      <div className="mobile-card" style={{ padding: 16 }}>
        {profile.authenticated && profile.authToken ? (
          <div>
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 10, marginBottom: 12 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <ShieldCheck size={20} color="#133a27" />
                <div>
                  <div style={{ fontSize: 15, fontWeight: 700, color: "#111827" }}>
                    {profile.enumeratorName || "EMA Officer"}
                  </div>
                  <div style={{ fontSize: 12, color: "#52606d" }}>
                    {profile.email}
                  </div>
                </div>
              </div>
              <span
                style={{
                  fontSize: 11,
                  fontWeight: 700,
                  color: "#133a27",
                  border: "1px solid #cbd5e1",
                  padding: "3px 8px",
                  borderRadius: 4,
                  background: "#f8fafc",
                }}
              >
                Signed In
              </span>
            </div>

            <div
              style={{
                display: "grid",
                gridTemplateColumns: "1fr 1fr",
                gap: 8,
                padding: "10px 12px",
                background: "#f8fafc",
                border: "1px solid #e2e8f0",
                borderRadius: 6,
                fontSize: 12,
                marginBottom: 12,
              }}
            >
              <div>
                <div style={{ color: "#64748b", fontSize: 10.5, textTransform: "uppercase" }}>Role</div>
                <div style={{ fontWeight: 600, color: "#111827" }}>
                  {ROLE_LABELS[profile.role] || profile.role || "Field Officer"}
                </div>
              </div>
              <div>
                <div style={{ color: "#64748b", fontSize: 10.5, textTransform: "uppercase" }}>Station</div>
                <div style={{ fontWeight: 600, color: "#111827" }}>
                  {profile.station || profile.province || "EMA Zimbabwe"}
                </div>
              </div>
            </div>

            <p style={{ fontSize: 11.5, color: "#52606d", margin: "0 0 12px", lineHeight: 1.45 }}>
              Your authenticated token is stored securely on this device. You can collect data offline and sync directly to the EMA National Platform when back in coverage.
            </p>

            <button type="button" className="btn-secondary" onClick={handleSignOut}>
              <LogOut size={14} /> Sign Out of Account
            </button>
          </div>
        ) : (
          <div>
            <h2 style={{ fontSize: 16, marginBottom: 4 }}>EMA Officer Account</h2>
            <p className="card-desc" style={{ marginBottom: 12 }}>
              Sign in with your EMA National Platform account, or register a new officer account for ICT approval.
            </p>

            {/* Clean Mode Switch */}
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8, marginBottom: 14 }}>
              <button
                type="button"
                onClick={() => setAuthMode("signin")}
                style={{
                  padding: "10px 12px",
                  borderRadius: 6,
                  border: authMode === "signin" ? "1.5px solid #133a27" : "1px solid #cbd5e1",
                  background: authMode === "signin" ? "#133a27" : "#ffffff",
                  color: authMode === "signin" ? "#ffffff" : "#1f2937",
                  fontSize: 13,
                  fontWeight: 700,
                  cursor: "pointer",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  gap: 6,
                }}
              >
                <LogIn size={14} /> Sign In
              </button>
              <button
                type="button"
                onClick={() => setAuthMode("register")}
                style={{
                  padding: "10px 12px",
                  borderRadius: 6,
                  border: authMode === "register" ? "1.5px solid #133a27" : "1px solid #cbd5e1",
                  background: authMode === "register" ? "#133a27" : "#ffffff",
                  color: authMode === "register" ? "#ffffff" : "#1f2937",
                  fontSize: 13,
                  fontWeight: 700,
                  cursor: "pointer",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  gap: 6,
                }}
              >
                <UserPlus size={14} /> Register
              </button>
            </div>

            {authMode === "signin" ? (
              <form onSubmit={handleSignIn}>
                <div className="form-group">
                  <label className="form-label">Official EMA Email *</label>
                  <input
                    type="email"
                    className="form-input"
                    placeholder="name@ema.co.zw"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">Password *</label>
                  <input
                    type="password"
                    className="form-input"
                    placeholder="Enter password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    required
                  />
                </div>
                <button type="submit" className="btn-primary" disabled={signingIn}>
                  <LogIn size={15} />
                  {signingIn ? "Signing In..." : "Sign In to EMA Platform"}
                </button>
              </form>
            ) : (
              <form onSubmit={handleRegister}>
                <div className="form-group">
                  <label className="form-label">Full Name *</label>
                  <input
                    type="text"
                    className="form-input"
                    placeholder="e.g. Tatenda Moyo"
                    value={regName}
                    onChange={(e) => setRegName(e.target.value)}
                    required
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">Official Email *</label>
                  <input
                    type="email"
                    className="form-input"
                    placeholder="tmoyo@ema.co.zw"
                    value={regEmail}
                    onChange={(e) => setRegEmail(e.target.value)}
                    required
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">Phone Number</label>
                  <input
                    type="tel"
                    className="form-input"
                    placeholder="+263 77 ..."
                    value={regPhone}
                    onChange={(e) => setRegPhone(e.target.value)}
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">Field Team ID</label>
                  <input
                    type="text"
                    className="form-input"
                    placeholder="e.g. EMA-MAN-02"
                    value={regTeam}
                    onChange={(e) => setRegTeam(e.target.value)}
                  />
                </div>
                <MobilePickList
                  label="Province *"
                  value={regProvince}
                  options={Object.keys(ZIMBABWE_PROVINCE_DISTRICTS)}
                  placeholder="Select province..."
                  onChange={(val) => {
                    setRegProvince(val);
                    setRegDistrict("");
                  }}
                />
                <MobilePickList
                  label="District"
                  value={regDistrict}
                  options={ZIMBABWE_PROVINCE_DISTRICTS[regProvince] ?? []}
                  placeholder={regProvince ? "Select district..." : "Select province first"}
                  disabled={!regProvince}
                  onChange={setRegDistrict}
                />
                <div className="form-group">
                  <label className="form-label">Office / Station</label>
                  <input
                    type="text"
                    className="form-input"
                    value={regStation}
                    onChange={(e) => setRegStation(e.target.value)}
                  />
                </div>
                <MobilePickList
                  label="Requested Role *"
                  value={regRole}
                  options={ROLE_OPTIONS}
                  onChange={setRegRole}
                />
                <div className="form-group">
                  <label className="form-label">Password (min 8 characters) *</label>
                  <input
                    type="password"
                    className="form-input"
                    minLength={8}
                    value={regPw}
                    onChange={(e) => setRegPw(e.target.value)}
                    required
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">Confirm Password *</label>
                  <input
                    type="password"
                    className="form-input"
                    minLength={8}
                    value={regConfirmPw}
                    onChange={(e) => setRegConfirmPw(e.target.value)}
                    required
                  />
                </div>
                <button type="submit" className="btn-primary" disabled={registering}>
                  <UserPlus size={15} />
                  {registering ? "Submitting Request..." : "Submit Account Request"}
                </button>
              </form>
            )}
          </div>
        )}
      </div>

      {/* 2. SERVER URL & OFFLINE FIELD DEFAULTS */}
      <form onSubmit={handleSaveFieldDefaults} className="mobile-card" style={{ padding: 16 }}>
        <h2 style={{ fontSize: 15, marginBottom: 4 }}>Server Connection &amp; Field Defaults</h2>
        <p className="card-desc">
          Pre-filled automatically on new field forms and used when syncing offline drafts.
        </p>

        <div className="form-group">
          <label className="form-label">EMA National Server URL (HTTPS)</label>
          <input
            type="url"
            className="form-input"
            placeholder="https://land-degradation-neutrality.vercel.app"
            value={profile.apiBaseUrl}
            onChange={(e) => onProfileChange({ ...profile, apiBaseUrl: e.target.value })}
          />
          <button
            type="button"
            className="btn-secondary"
            style={{ marginTop: 6 }}
            disabled={testingConn}
            onClick={handleTestConnection}
          >
            <Wifi size={14} />
            {testingConn ? "Testing Connection..." : "Test Server Connection"}
          </button>
        </div>

        <div className="form-group">
          <label className="form-label">Officer Display Name</label>
          <input
            type="text"
            className="form-input"
            placeholder="e.g. T. Moyo"
            value={profile.enumeratorName}
            onChange={(e) => onProfileChange({ ...profile, enumeratorName: e.target.value })}
          />
        </div>

        <div className="form-group">
          <label className="form-label">Field Team ID</label>
          <input
            type="text"
            className="form-input"
            placeholder="e.g. EMA-MAN-02"
            value={profile.team}
            onChange={(e) => onProfileChange({ ...profile, team: e.target.value })}
          />
        </div>

        <MobilePickList
          label="Default Province"
          value={profile.province}
          options={Object.keys(ZIMBABWE_PROVINCE_DISTRICTS)}
          placeholder="Select province..."
          onChange={(val) => onProfileChange({ ...profile, province: val, district: "" })}
        />

        <MobilePickList
          label="Default District"
          value={profile.district}
          options={ZIMBABWE_PROVINCE_DISTRICTS[profile.province] ?? []}
          placeholder={profile.province ? "Select district..." : "Select province first"}
          disabled={!profile.province}
          onChange={(val) => onProfileChange({ ...profile, district: val })}
        />

        <div className="form-group">
          <label className="form-label">Default Ward (Optional)</label>
          <input
            type="text"
            className="form-input"
            placeholder="e.g. Ward 8"
            value={profile.ward}
            onChange={(e) => onProfileChange({ ...profile, ward: e.target.value })}
          />
        </div>

        <button type="submit" className="btn-primary" disabled={savingDefaults}>
          <Save size={15} />
          {savingDefaults ? "Saving..." : "Save Defaults"}
        </button>
      </form>
    </div>
  );
}
