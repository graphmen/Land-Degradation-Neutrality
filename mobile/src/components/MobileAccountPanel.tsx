import { useState } from "react";
import { LogIn, LogOut, Save, ShieldCheck, UserPlus } from "lucide-react";
import MobilePickList from "./MobilePickList";
import {
  DEFAULT_API_BASE_URL,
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
  const [regProvince, setRegProvince] = useState(profile.province || "");
  const [regDistrict, setRegDistrict] = useState(profile.district || "");
  const [regStation, setRegStation] = useState("");
  const [regRole, setRegRole] = useState("district_verifier");
  const [regPw, setRegPw] = useState("");
  const [regConfirmPw, setRegConfirmPw] = useState("");
  const [registering, setRegistering] = useState(false);

  const serverUrl = DEFAULT_API_BASE_URL.replace(/\/$/, "");

  const handleSignIn = async (e: React.FormEvent) => {
    e.preventDefault();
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
        onError(json.error || "Sign-in failed. Please check your email and password.");
        return;
      }

      const next: EnumeratorProfile = {
        ...profile,
        apiBaseUrl: DEFAULT_API_BASE_URL,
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
      onSuccess(`Welcome, ${next.enumeratorName}. You are signed in.`);
    } catch {
      onError("Unable to reach EMA services. Please check your mobile data or Wi-Fi connection.");
    } finally {
      setSigningIn(false);
    }
  };

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!regProvince) {
      onError("Please select your Province.");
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
          station: regStation.trim() || "EMA District Office",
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
        onError(json.error || "Could not complete registration. Please try again.");
        return;
      }

      setEmail(regEmail.trim().toLowerCase());
      setRegName("");
      setRegEmail("");
      setRegPhone("");
      setRegTeam("");
      setRegStation("");
      setRegPw("");
      setRegConfirmPw("");
      setAuthMode("signin");
      onSuccess(
        json.message ||
          "Registration submitted! You can sign in once the EMA Administrator approves your account."
      );
    } catch {
      onError("Unable to reach EMA services. Please check your mobile data or Wi-Fi connection.");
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
    onSuccess("Signed out.");
  };

  const handleSaveFieldDefaults = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavingDefaults(true);
    try {
      const next = { ...profile, apiBaseUrl: DEFAULT_API_BASE_URL };
      await saveEnumeratorProfile(next);
      onProfileChange(next);
      onSuccess("Field defaults saved.");
    } finally {
      setSavingDefaults(false);
    }
  };

  return (
    <div style={{ maxWidth: 560, margin: "0 auto", display: "flex", flexDirection: "column", gap: 14 }}>
      {/* 1. ACCOUNT SIGN IN / REGISTER */}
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
                Active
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
              You can collect field observations offline and sync automatically whenever mobile data or Wi-Fi is available.
            </p>

            <button type="button" className="btn-secondary" onClick={handleSignOut}>
              <LogOut size={14} /> Sign Out
            </button>
          </div>
        ) : (
          <div>
            <h2 style={{ fontSize: 16, marginBottom: 4 }}>Officer Account</h2>
            <p className="card-desc" style={{ marginBottom: 12 }}>
              Sign in with your EMA account, or register below for administrator approval.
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
                  <label className="form-label">Email Address *</label>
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
                  {signingIn ? "Signing In..." : "Sign In"}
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
                  <label className="form-label">Email Address *</label>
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
                <MobilePickList
                  label="Province"
                  value={regProvince}
                  required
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
                  <label className="form-label">Office / Organization</label>
                  <input
                    type="text"
                    className="form-input"
                    placeholder="e.g. EMA District Office / AGRITEX"
                    value={regStation}
                    onChange={(e) => setRegStation(e.target.value)}
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">Field Team ID (Optional)</label>
                  <input
                    type="text"
                    className="form-input"
                    placeholder="e.g. EMA-MAN-02"
                    value={regTeam}
                    onChange={(e) => setRegTeam(e.target.value)}
                  />
                </div>
                <MobilePickList
                  label="Requested Role"
                  value={regRole}
                  required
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
                  {registering ? "Submitting..." : "Create Account"}
                </button>
              </form>
            )}
          </div>
        )}
      </div>

      {/* 2. OFFLINE FIELD DEFAULTS */}
      <form onSubmit={handleSaveFieldDefaults} className="mobile-card" style={{ padding: 16 }}>
        <h2 style={{ fontSize: 15, marginBottom: 4 }}>Field Form Defaults</h2>
        <p className="card-desc">
          Pre-filled automatically when you open a new survey form.
        </p>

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
