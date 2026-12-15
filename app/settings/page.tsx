"use client";

import React, { useCallback, useEffect, useMemo, useState } from "react";
import {
  EMA_ROLE_META,
  useGovPlatform,
  type AccountStatus,
  type EmaRole,
  type ReportingPeriodOption,
  type SessionUser,
} from "@/components/GovPlatformContext";
import type { AccessLogEvent } from "@/lib/auth";

type TabId = "account" | "users" | "permissions" | "audit";

const ZIM_PROVINCE_DISTRICTS: Record<string, string[]> = {
  Bulawayo: ["Bulawayo"],
  Harare: ["Harare", "Chitungwiza", "Epworth"],
  Manicaland: ["Buhera", "Chimanimani", "Chipinge", "Makoni", "Mutare", "Mutasa", "Nyanga"],
  "Mashonaland Central": ["Bindura", "Guruve", "Mazowe", "Mbire", "Mount Darwin", "Muzarabani", "Rushinga", "Shamva"],
  "Mashonaland East": ["Chikomba", "Goromonzi", "Hwedza", "Marondera", "Mudzi", "Murehwa", "Mutoko", "Seke", "UMP"],
  "Mashonaland West": ["Chegutu", "Hurungwe", "Kariba", "Makonde", "Mhondoro-Ngezi", "Sanyati", "Zvimba"],
  Masvingo: ["Bikita", "Chiredzi", "Chivi", "Gutu", "Masvingo", "Mwenezi", "Zaka"],
  "Matabeleland North": ["Binga", "Bubi", "Hwange", "Lupane", "Nkayi", "Tsholotsho", "Umguza"],
  "Matabeleland South": ["Beitbridge", "Bulilima", "Gwanda", "Insiza", "Mangwe", "Matobo", "Umzingwane"],
  Midlands: ["Chirumhanzu", "Gokwe North", "Gokwe South", "Gweru", "Kwekwe", "Mberengwa", "Shurugwi", "Zvishavane"],
};

const ZIM_PROVINCES = Object.keys(ZIM_PROVINCE_DISTRICTS);

const SELF_REG_ROLES: Array<{ value: EmaRole; label: string }> = [
  { value: "district_verifier", label: "District Verifier / Field Officer" },
  { value: "national_reporting_officer", label: "National Reporting Officer" },
  { value: "gis_lead", label: "GIS & Remote Sensing Lead" },
  { value: "public_donor", label: "Partner / Observer (Read-only)" },
];

export default function AccessAndSettingsPage() {
  const { period, setPeriod, user, role, setRole, refreshSession, logout } =
    useGovPlatform();

  const [activeTab, setActiveTab] = useState<TabId>("account");
  const [notice, setNotice] = useState<{ type: "ok" | "err"; text: string } | null>(null);

  // Sign-in form state
  const [loginEmail, setLoginEmail] = useState("");
  const [loginPassword, setLoginPassword] = useState("");
  const [loginBusy, setLoginBusy] = useState(false);

  // Self-registration form state
  const [regName, setRegName] = useState("");
  const [regEmail, setRegEmail] = useState("");
  const [regPhone, setRegPhone] = useState("");
  const [regTeamId, setRegTeamId] = useState("");
  const [regProvince, setRegProvince] = useState("Harare");
  const [regDistrict, setRegDistrict] = useState("Harare");
  const [regStation, setRegStation] = useState("EMA Provincial Office");
  const [regRole, setRegRole] = useState<EmaRole>("district_verifier");
  const [regPassword, setRegPassword] = useState("");
  const [regConfirmPw, setRegConfirmPw] = useState("");
  const [regNotes, setRegNotes] = useState("");
  const [regBusy, setRegBusy] = useState(false);

  // My Profile edit state
  const [profName, setProfName] = useState("");
  const [profPhone, setProfPhone] = useState("");
  const [profStation, setProfStation] = useState("");
  const [profProvince, setProfProvince] = useState("Harare");
  const [profDistrict, setProfDistrict] = useState("");
  const [profTeamId, setProfTeamId] = useState("");
  const [profBusy, setProfBusy] = useState(false);

  // Change password state
  const [curPw, setCurPw] = useState("");
  const [newPw, setNewPw] = useState("");
  const [confirmNewPw, setConfirmNewPw] = useState("");
  const [pwBusy, setPwBusy] = useState(false);

  // Admin: User directory state
  const [users, setUsers] = useState<SessionUser[]>([]);
  const [usersLoading, setUsersLoading] = useState(false);
  const [storageMode, setStorageMode] = useState<string>("local_file");
  const [searchQuery, setSearchQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState<"all" | AccountStatus>("all");

  // Admin: Direct provision form
  const [newFullName, setNewFullName] = useState("");
  const [newEmail, setNewEmail] = useState("");
  const [newPhone, setNewPhone] = useState("");
  const [newTeamId, setNewTeamId] = useState("");
  const [newRole, setNewRole] = useState<EmaRole>("district_verifier");
  const [newProvince, setNewProvince] = useState("Harare");
  const [newDistrict, setNewDistrict] = useState("Harare");
  const [newStation, setNewStation] = useState("EMA Provincial Office");
  const [newUserPw, setNewUserPw] = useState("");
  const [creatingUser, setCreatingUser] = useState(false);

  // Admin: Audit log state
  const [auditEvents, setAuditEvents] = useState<AccessLogEvent[]>([]);
  const [auditLoading, setAuditLoading] = useState(false);

  const isSuperUser = user?.role === "ict_dba";
  const isMaster = Boolean(user?.is_master);
  const [approveRoleOverrides, setApproveRoleOverrides] = useState<Record<string, EmaRole>>({});
  const [selectedSecondaryId, setSelectedSecondaryId] = useState("");
  const [copiedSql, setCopiedSql] = useState(false);

  // If a non-super-user ever has a restricted tab active (e.g. after sign-out), revert to "account"
  useEffect(() => {
    if (!isSuperUser && (activeTab === "users" || activeTab === "audit")) {
      setActiveTab("account");
    }
  }, [isSuperUser, activeTab]);

  const flash = (type: "ok" | "err", text: string) => {
    setNotice({ type, text });
  };

  useEffect(() => {
    if (user) {
      setProfName(user.full_name || "");
      setProfPhone(user.phone || "");
      setProfStation(user.station || "");
      setProfProvince(user.province || "Harare");
      setProfDistrict(user.district || "");
      setProfTeamId(user.team_id || "");
    }
  }, [user]);

  const loadUsers = useCallback(async () => {
    if (!isSuperUser) return;
    setUsersLoading(true);
    try {
      const res = await fetch("/api/admin/users", { cache: "no-store" });
      if (res.ok) {
        const json = (await res.json()) as {
          users?: SessionUser[];
          storage_mode?: string;
        };
        setUsers(json.users ?? []);
        if (json.storage_mode) setStorageMode(json.storage_mode);
      }
    } finally {
      setUsersLoading(false);
    }
  }, [isSuperUser]);

  const loadAudit = useCallback(async () => {
    if (!isSuperUser) return;
    setAuditLoading(true);
    try {
      const res = await fetch("/api/admin/access-log", { cache: "no-store" });
      if (res.ok) {
        const json = (await res.json()) as { events?: AccessLogEvent[] };
        setAuditEvents(json.events ?? []);
      }
    } finally {
      setAuditLoading(false);
    }
  }, [isSuperUser]);

  useEffect(() => {
    if (isSuperUser) {
      loadUsers();
    }
  }, [isSuperUser, loadUsers]);

  useEffect(() => {
    if (activeTab === "users" && isSuperUser) loadUsers();
    if (activeTab === "audit" && isSuperUser) loadAudit();
  }, [activeTab, isSuperUser, loadUsers, loadAudit]);

  const pendingUsers = useMemo(
    () => users.filter((u) => (u.status ?? (u.active ? "active" : "suspended")) === "pending"),
    [users]
  );

  const filteredUsers = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return users.filter((u) => {
      const st = (u.status ?? (u.active ? "active" : "suspended")) as AccountStatus;
      if (statusFilter !== "all" && st !== statusFilter) return false;
      if (!q) return true;
      return (
        u.full_name.toLowerCase().includes(q) ||
        u.email.toLowerCase().includes(q) ||
        u.province.toLowerCase().includes(q) ||
        (u.district ?? "").toLowerCase().includes(q) ||
        (u.team_id ?? "").toLowerCase().includes(q)
      );
    });
  }, [users, searchQuery, statusFilter]);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoginBusy(true);
    setNotice(null);
    try {
      const res = await fetch("/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email: loginEmail, password: loginPassword, client: "web" }),
      });
      const json = (await res.json()) as { error?: string; user?: SessionUser };
      if (!res.ok) {
        flash("err", json.error ?? "Sign-in failed.");
        return;
      }
      setLoginPassword("");
      await refreshSession();
      flash(
        "ok",
        `Signed in as ${json.user?.full_name} (${EMA_ROLE_META[json.user?.role ?? "public_donor"].label}).`
      );
    } catch (err: unknown) {
      flash("err", err instanceof Error ? err.message : "Network error during sign-in.");
    } finally {
      setLoginBusy(false);
    }
  };

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setNotice(null);
    if (regPassword !== regConfirmPw) {
      flash("err", "Passwords do not match.");
      return;
    }
    if (regPassword.length < 8) {
      flash("err", "Password must be at least 8 characters.");
      return;
    }
    setRegBusy(true);
    try {
      const res = await fetch("/api/auth/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          full_name: regName,
          email: regEmail,
          phone: regPhone,
          team_id: regTeamId,
          province: regProvince,
          district: regDistrict,
          station: regStation,
          role: regRole,
          password: regPassword,
          registration_notes: regNotes,
        }),
      });
      const json = (await res.json()) as { error?: string; message?: string };
      if (!res.ok) {
        flash("err", json.error ?? "Registration failed.");
        return;
      }
      setRegName("");
      setRegEmail("");
      setRegPhone("");
      setRegTeamId("");
      setRegPassword("");
      setRegConfirmPw("");
      setRegNotes("");
      flash(
        "ok",
        json.message ??
          "Account request submitted. An EMA ICT Administrator will review and activate your account."
      );
    } catch (err: unknown) {
      flash("err", err instanceof Error ? err.message : "Network error during registration.");
    } finally {
      setRegBusy(false);
    }
  };

  const handleUpdateMyProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setProfBusy(true);
    setNotice(null);
    try {
      const res = await fetch("/api/auth/profile", {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          full_name: profName,
          phone: profPhone,
          station: profStation,
          province: profProvince,
          district: profDistrict,
          team_id: profTeamId,
        }),
      });
      const json = (await res.json()) as { error?: string };
      if (!res.ok) {
        flash("err", json.error ?? "Could not update profile.");
        return;
      }
      await refreshSession();
      flash("ok", "Officer profile updated.");
    } finally {
      setProfBusy(false);
    }
  };

  const handleChangePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setNotice(null);
    if (newPw !== confirmNewPw) {
      flash("err", "New passwords do not match.");
      return;
    }
    setPwBusy(true);
    try {
      const res = await fetch("/api/auth/change-password", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ currentPassword: curPw, newPassword: newPw }),
      });
      const json = (await res.json()) as { error?: string };
      if (!res.ok) {
        flash("err", json.error ?? "Could not change password.");
        return;
      }
      setCurPw("");
      setNewPw("");
      setConfirmNewPw("");
      flash("ok", "Password updated successfully.");
    } finally {
      setPwBusy(false);
    }
  };

  const handleCreateUser = async (e: React.FormEvent) => {
    e.preventDefault();
    setCreatingUser(true);
    setNotice(null);
    try {
      const res = await fetch("/api/admin/users", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          full_name: newFullName,
          email: newEmail,
          phone: newPhone,
          team_id: newTeamId,
          role: newRole,
          province: newProvince,
          district: newDistrict,
          station: newStation,
          password: newUserPw,
        }),
      });
      const json = (await res.json()) as { error?: string };
      if (!res.ok) {
        flash("err", json.error ?? "Failed to create officer account.");
        return;
      }
      setNewFullName("");
      setNewEmail("");
      setNewPhone("");
      setNewTeamId("");
      setNewUserPw("");
      flash("ok", "New EMA officer account provisioned and activated.");
      await loadUsers();
    } finally {
      setCreatingUser(false);
    }
  };

  const handleUpdateUser = async (id: string, patch: Record<string, unknown>, successMsg: string) => {
    setNotice(null);
    const res = await fetch("/api/admin/users", {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id, ...patch }),
    });
    const json = (await res.json()) as { error?: string };
    if (!res.ok) {
      flash("err", json.error ?? "Update failed.");
      return;
    }
    flash("ok", successMsg);
    await loadUsers();
  };

  const handleDeleteUser = async (u: SessionUser) => {
    if (!window.confirm(`Remove officer account ${u.full_name} (${u.email})?`)) return;
    setNotice(null);
    const res = await fetch(`/api/admin/users?id=${encodeURIComponent(u.id)}`, {
      method: "DELETE",
    });
    const json = (await res.json()) as { error?: string };
    if (!res.ok) {
      flash("err", json.error ?? "Delete failed.");
      return;
    }
    flash("ok", `Removed ${u.email}.`);
    await loadUsers();
  };

  const handleResetPasswordPrompt = async (u: SessionUser) => {
    const temp = window.prompt(`Enter new temporary password (min 8 chars) for ${u.email}:`);
    if (!temp) return;
    if (temp.length < 8) {
      flash("err", "Temporary password must be at least 8 characters.");
      return;
    }
    await handleUpdateUser(u.id, { reset_password: temp }, `Password reset for ${u.email}.`);
  };

  const renderStatusBadge = (u: SessionUser) => {
    const st = (u.status ?? (u.active ? "active" : "suspended")) as AccountStatus;
    if (st === "active") return <span className="gov-badge gov-badge-green">Active</span>;
    if (st === "pending") return <span className="gov-badge gov-badge-amber">Pending Approval</span>;
    if (st === "rejected") return <span className="gov-badge gov-badge-red">Declined</span>;
    return <span className="gov-badge gov-badge-red">Suspended</span>;
  };

  return (
    <>
      <div className="gov-page-header">
        <div>
          <div className="gov-page-kicker">System &amp; Support</div>
          <h1 className="gov-page-title">Access &amp; Account Management</h1>
          <p className="gov-page-subtitle">
            EMA officer registration, role-based access control, administrator approvals, mobile sync credentials, and security audit trail.
          </p>
        </div>
        {user && (
          <div className="gov-page-actions">
            <span className="gov-badge gov-badge-green">
              {user.email}
            </span>
            <button
              type="button"
              className="gov-btn"
              onClick={async () => {
                await logout();
                flash("ok", "Signed out. Platform reverted to Public / Donor read-only access.");
              }}
            >
              Sign Out
            </button>
          </div>
        )}
      </div>

      {/* Underlined Navigation Tabs — Account Management & Audit Log are visible ONLY to the Super User */}
      <div className="gov-tabs-bar" style={{ marginTop: -6 }}>
        {(
          [
            { id: "account" as TabId, label: user ? "My Account & Profile" : "Sign In / Register" },
            ...(isSuperUser
              ? [
                  {
                    id: "users" as TabId,
                    label:
                      pendingUsers.length > 0
                        ? `Account Management (${pendingUsers.length} Pending)`
                        : "Account Management",
                  },
                ]
              : []),
            { id: "permissions" as TabId, label: "Permissions & Reporting Cycle" },
            ...(isSuperUser
              ? [{ id: "audit" as TabId, label: "Security Audit Log" }]
              : []),
          ]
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

      {/* TAB 1: SIGN IN / REGISTER OR MY ACCOUNT */}
      {activeTab === "account" && (
        <div className="gov-grid-2">
          {!user ? (
            <>
              <section className="gov-card">
                <div className="gov-card-header">
                  <h2 className="gov-card-title">EMA Officer Sign In</h2>
                  <span className="gov-badge gov-badge-slate">Web &amp; Mobile Account</span>
                </div>
                <p style={{ fontSize: 12.5, color: "#52606d", marginBottom: 14, lineHeight: 1.5 }}>
                  Sign in with your approved EMA account. The same email and password work on both the National Web Portal and the Android Field App.
                </p>
                <form onSubmit={handleLogin} style={{ display: "flex", flexDirection: "column", gap: 12 }}>
                  <div>
                    <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                      Official Email Address
                    </label>
                    <input
                      type="email"
                      className="gov-input"
                      style={{ width: "100%" }}
                      placeholder="name@ema.co.zw"
                      value={loginEmail}
                      onChange={(e) => setLoginEmail(e.target.value)}
                      required
                    />
                  </div>
                  <div>
                    <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                      Password
                    </label>
                    <input
                      type="password"
                      className="gov-input"
                      style={{ width: "100%" }}
                      placeholder="Enter your password"
                      value={loginPassword}
                      onChange={(e) => setLoginPassword(e.target.value)}
                      required
                    />
                  </div>
                  <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 10, marginTop: 4 }}>
                    <button type="submit" className="gov-btn gov-btn-primary" disabled={loginBusy}>
                      {loginBusy ? "Verifying…" : "Sign In"}
                    </button>
                    <span style={{ fontSize: 12, color: "#52606d" }}>
                      Forgot password? Contact ICT Admin.
                    </span>
                  </div>
                </form>

                <div
                  style={{
                    marginTop: 18,
                    paddingTop: 14,
                    borderTop: "1px solid #e5e7eb",
                    fontSize: 12,
                    color: "#52606d",
                    lineHeight: 1.55,
                  }}
                >
                  <strong>Security Notice:</strong> Passwords are protected with salted <code>scrypt</code> hashing. Sessions use signed <code>HttpOnly</code> cookies on Web and signed Bearer tokens on Android Mobile. All sign-in and account changes are logged.
                </div>
              </section>

              <section className="gov-card">
                <div className="gov-card-header">
                  <h2 className="gov-card-title">Register New Officer Account</h2>
                  <span className="gov-badge gov-badge-amber">Requires ICT Approval</span>
                </div>
                <p style={{ fontSize: 12.5, color: "#52606d", marginBottom: 14, lineHeight: 1.5 }}>
                  Provincial officers, district verifiers, and field enumerators can request an account below. Once approved by the ICT Administrator, you can sign in on both Web and Android Mobile.
                </p>
                <form onSubmit={handleRegister} style={{ display: "flex", flexDirection: "column", gap: 11 }}>
                  <div className="gov-grid-2" style={{ gap: 10 }}>
                    <div>
                      <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Full Name *</label>
                      <input
                        type="text"
                        className="gov-input"
                        style={{ width: "100%" }}
                        placeholder="e.g. Tatenda Moyo"
                        value={regName}
                        onChange={(e) => setRegName(e.target.value)}
                        required
                      />
                    </div>
                    <div>
                      <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Official Email *</label>
                      <input
                        type="email"
                        className="gov-input"
                        style={{ width: "100%" }}
                        placeholder="tmoyo@ema.co.zw"
                        value={regEmail}
                        onChange={(e) => setRegEmail(e.target.value)}
                        required
                      />
                    </div>
                  </div>

                  <div className="gov-grid-2" style={{ gap: 10 }}>
                    <div>
                      <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Phone Number</label>
                      <input
                        type="tel"
                        className="gov-input"
                        style={{ width: "100%" }}
                        placeholder="+263 77 ..."
                        value={regPhone}
                        onChange={(e) => setRegPhone(e.target.value)}
                      />
                    </div>
                    <div>
                      <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Field Team ID</label>
                      <input
                        type="text"
                        className="gov-input"
                        style={{ width: "100%" }}
                        placeholder="e.g. EMA-MAN-02"
                        value={regTeamId}
                        onChange={(e) => setRegTeamId(e.target.value)}
                      />
                    </div>
                  </div>

                  <div className="gov-grid-2" style={{ gap: 10 }}>
                    <div>
                      <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Province *</label>
                      <select
                        className="gov-select"
                        style={{ width: "100%" }}
                        value={regProvince}
                        onChange={(e) => {
                          const p = e.target.value;
                          setRegProvince(p);
                          setRegDistrict(ZIM_PROVINCE_DISTRICTS[p]?.[0] ?? "");
                        }}
                      >
                        {ZIM_PROVINCES.map((p) => (
                          <option key={p} value={p}>{p}</option>
                        ))}
                      </select>
                    </div>
                    <div>
                      <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>District</label>
                      <select
                        className="gov-select"
                        style={{ width: "100%" }}
                        value={regDistrict}
                        onChange={(e) => setRegDistrict(e.target.value)}
                      >
                        {(ZIM_PROVINCE_DISTRICTS[regProvince] ?? []).map((d) => (
                          <option key={d} value={d}>{d}</option>
                        ))}
                      </select>
                    </div>
                  </div>

                  <div className="gov-grid-2" style={{ gap: 10 }}>
                    <div>
                      <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Office / Station</label>
                      <input
                        type="text"
                        className="gov-input"
                        style={{ width: "100%" }}
                        value={regStation}
                        onChange={(e) => setRegStation(e.target.value)}
                      />
                    </div>
                    <div>
                      <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Requested Role *</label>
                      <select
                        className="gov-select"
                        style={{ width: "100%" }}
                        value={regRole}
                        onChange={(e) => setRegRole(e.target.value as EmaRole)}
                      >
                        {SELF_REG_ROLES.map((r) => (
                          <option key={r.value} value={r.value}>{r.label}</option>
                        ))}
                      </select>
                    </div>
                  </div>

                  <div className="gov-grid-2" style={{ gap: 10 }}>
                    <div>
                      <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Password (min 8 chars) *</label>
                      <input
                        type="password"
                        className="gov-input"
                        style={{ width: "100%" }}
                        minLength={8}
                        value={regPassword}
                        onChange={(e) => setRegPassword(e.target.value)}
                        required
                      />
                    </div>
                    <div>
                      <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Confirm Password *</label>
                      <input
                        type="password"
                        className="gov-input"
                        style={{ width: "100%" }}
                        minLength={8}
                        value={regConfirmPw}
                        onChange={(e) => setRegConfirmPw(e.target.value)}
                        required
                      />
                    </div>
                  </div>

                  <div>
                    <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Duty / Justification (Optional)</label>
                    <input
                      type="text"
                      className="gov-input"
                      style={{ width: "100%" }}
                      placeholder="e.g. District LDN field data collection and verification"
                      value={regNotes}
                      onChange={(e) => setRegNotes(e.target.value)}
                    />
                  </div>

                  <div style={{ marginTop: 4 }}>
                    <button type="submit" className="gov-btn gov-btn-primary" disabled={regBusy}>
                      {regBusy ? "Submitting Request…" : "Submit Account Registration"}
                    </button>
                  </div>
                </form>
              </section>
            </>
          ) : (
            <>
              <section className="gov-card">
                <div className="gov-card-header">
                  <h2 className="gov-card-title">My Officer Profile</h2>
                  <span className="gov-badge gov-badge-green">{EMA_ROLE_META[user.role].label}</span>
                </div>
                <form onSubmit={handleUpdateMyProfile} style={{ display: "flex", flexDirection: "column", gap: 11 }}>
                  <div className="gov-grid-2" style={{ gap: 10 }}>
                    <div>
                      <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Full Name</label>
                      <input
                        type="text"
                        className="gov-input"
                        style={{ width: "100%" }}
                        value={profName}
                        onChange={(e) => setProfName(e.target.value)}
                        required
                      />
                    </div>
                    <div>
                      <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Official Email</label>
                      <input
                        type="email"
                        className="gov-input"
                        style={{ width: "100%", background: "#f4f6f8" }}
                        value={user.email}
                        disabled
                      />
                    </div>
                  </div>

                  <div className="gov-grid-2" style={{ gap: 10 }}>
                    <div>
                      <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Phone Number</label>
                      <input
                        type="tel"
                        className="gov-input"
                        style={{ width: "100%" }}
                        value={profPhone}
                        onChange={(e) => setProfPhone(e.target.value)}
                      />
                    </div>
                    <div>
                      <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Field Team ID</label>
                      <input
                        type="text"
                        className="gov-input"
                        style={{ width: "100%" }}
                        value={profTeamId}
                        onChange={(e) => setProfTeamId(e.target.value)}
                      />
                    </div>
                  </div>

                  <div className="gov-grid-2" style={{ gap: 10 }}>
                    <div>
                      <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Province</label>
                      <select
                        className="gov-select"
                        style={{ width: "100%" }}
                        value={profProvince}
                        onChange={(e) => {
                          const p = e.target.value;
                          setProfProvince(p);
                          setProfDistrict(ZIM_PROVINCE_DISTRICTS[p]?.[0] ?? "");
                        }}
                      >
                        {ZIM_PROVINCES.map((p) => (
                          <option key={p} value={p}>{p}</option>
                        ))}
                      </select>
                    </div>
                    <div>
                      <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>District</label>
                      <select
                        className="gov-select"
                        style={{ width: "100%" }}
                        value={profDistrict}
                        onChange={(e) => setProfDistrict(e.target.value)}
                      >
                        <option value="">-- Select District --</option>
                        {(ZIM_PROVINCE_DISTRICTS[profProvince] ?? []).map((d) => (
                          <option key={d} value={d}>{d}</option>
                        ))}
                      </select>
                    </div>
                  </div>

                  <div>
                    <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Office / Station</label>
                    <input
                      type="text"
                      className="gov-input"
                      style={{ width: "100%" }}
                      value={profStation}
                      onChange={(e) => setProfStation(e.target.value)}
                    />
                  </div>

                  <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginTop: 4 }}>
                    <button type="submit" className="gov-btn gov-btn-primary" disabled={profBusy}>
                      {profBusy ? "Saving…" : "Save Profile Changes"}
                    </button>
                    <span style={{ fontSize: 12, color: "#52606d" }}>
                      Last login: {user.last_login_at ? new Date(user.last_login_at).toLocaleString() : "Current session"}
                    </span>
                  </div>
                </form>

                {isSuperUser && (
                  <div style={{ marginTop: 16, paddingTop: 14, borderTop: "1px solid #e8ecef" }}>
                    <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                      Administrator Role Preview (Inspect UI as another role)
                    </label>
                    <select
                      className="gov-select"
                      style={{ width: "100%" }}
                      value={role}
                      onChange={(e) => setRole(e.target.value as EmaRole)}
                    >
                      {(Object.keys(EMA_ROLE_META) as EmaRole[]).map((k) => (
                        <option key={k} value={k}>
                          {EMA_ROLE_META[k].label}
                        </option>
                      ))}
                    </select>
                  </div>
                )}
              </section>

              <section className="gov-card">
                <div className="gov-card-header">
                  <h2 className="gov-card-title">Change Password</h2>
                </div>
                <form onSubmit={handleChangePassword} style={{ display: "flex", flexDirection: "column", gap: 12 }}>
                  <div>
                    <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                      Current Password
                    </label>
                    <input
                      type="password"
                      className="gov-input"
                      style={{ width: "100%" }}
                      value={curPw}
                      onChange={(e) => setCurPw(e.target.value)}
                      required
                    />
                  </div>
                  <div>
                    <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                      New Password (minimum 8 characters)
                    </label>
                    <input
                      type="password"
                      className="gov-input"
                      style={{ width: "100%" }}
                      minLength={8}
                      value={newPw}
                      onChange={(e) => setNewPw(e.target.value)}
                      required
                    />
                  </div>
                  <div>
                    <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                      Confirm New Password
                    </label>
                    <input
                      type="password"
                      className="gov-input"
                      style={{ width: "100%" }}
                      minLength={8}
                      value={confirmNewPw}
                      onChange={(e) => setConfirmNewPw(e.target.value)}
                      required
                    />
                  </div>
                  <div>
                    <button type="submit" className="gov-btn gov-btn-primary" disabled={pwBusy}>
                      {pwBusy ? "Updating…" : "Update Password"}
                    </button>
                  </div>
                </form>
              </section>
            </>
          )}
        </div>
      )}

      {/* TAB 2: SUPER USER ACCOUNT MANAGEMENT CONSOLE */}
      {activeTab === "users" && isSuperUser && (
        <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
          {/* Super User KPI Summary Strip */}
          <div className="gov-kpi-strip">
            <div className="gov-kpi-cell">
              <span className="gov-metric-label">Total Accounts</span>
              <span className="gov-metric-value">{users.length}</span>
              <span className="gov-metric-sub">Registered Web &amp; Mobile</span>
            </div>
            <div className="gov-kpi-cell">
              <span className="gov-metric-label">Pending Approval</span>
              <span className="gov-metric-value" style={{ color: pendingUsers.length > 0 ? "#b45309" : "#133a27" }}>
                {pendingUsers.length}
              </span>
              <span className="gov-metric-sub">Awaiting Super User review</span>
            </div>
            <div className="gov-kpi-cell">
              <span className="gov-metric-label">Active Officers</span>
              <span className="gov-metric-value">
                {users.filter((u) => (u.status ?? (u.active ? "active" : "suspended")) === "active").length}
              </span>
              <span className="gov-metric-sub">Authorized for Web &amp; Mobile</span>
            </div>
            <div className="gov-kpi-cell">
              <span className="gov-metric-label">Suspended / Declined</span>
              <span className="gov-metric-value">
                {users.filter((u) => {
                  const st = u.status ?? (u.active ? "active" : "suspended");
                  return st === "suspended" || st === "rejected";
                }).length}
              </span>
              <span className="gov-metric-sub">Blocked from sign-in</span>
            </div>
          </div>

          {/* Super User Governance Panel — visible ONLY to the Master Super User */}
          {isMaster && (() => {
            const masterUser = users.find((u) => u.is_master) || users.find((u) => u.role === "ict_dba");
            const secondarySuper = users.find(
              (u) => u.role === "ict_dba" && u.id !== masterUser?.id && (u.status ?? (u.active ? "active" : "suspended")) === "active"
            );
            const eligibleForSecondary = users.filter(
              (u) => u.role !== "ict_dba" && (u.status ?? (u.active ? "active" : "suspended")) === "active"
            );

            return (
              <section className="gov-card">
                <div className="gov-card-header">
                  <h2 className="gov-card-title">Super User Governance (2-Slot Cap)</h2>
                  <span className="gov-badge gov-badge-green">
                    {secondarySuper ? "2 of 2 Slots Filled" : "1 of 2 Slots Filled"}
                  </span>
                </div>
                <div className="gov-grid-2" style={{ gap: 14 }}>
                  <div style={{ padding: 12, border: "1px solid #d5dce0", borderRadius: 4, background: "#f8fafc" }}>
                    <div className="gov-kv-label" style={{ marginBottom: 4 }}>
                      Slot 1 · Master Super User (Primary Developer)
                    </div>
                    <div style={{ fontWeight: 700, fontSize: 14, color: "#111827" }}>
                      {masterUser?.full_name ?? "Manuel Ndebele"}
                    </div>
                    <div className="gov-mono" style={{ fontSize: 12, color: "#52606d" }}>
                      {masterUser?.email ?? "manuza3993@gmail.com"}
                    </div>
                    <div style={{ fontSize: 11.5, color: "#133a27", marginTop: 6, fontWeight: 600 }}>
                      Protected · Assigns &amp; oversees Secondary Super User
                    </div>
                  </div>

                  <div style={{ padding: 12, border: "1px solid #d5dce0", borderRadius: 4, background: "#ffffff" }}>
                    <div className="gov-kv-label" style={{ marginBottom: 4 }}>
                      Slot 2 · Secondary Super User (EMA Co-Administrator)
                    </div>
                    {secondarySuper ? (
                      <>
                        <div style={{ fontWeight: 700, fontSize: 14, color: "#111827" }}>
                          {secondarySuper.full_name}
                        </div>
                        <div className="gov-mono" style={{ fontSize: 12, color: "#52606d" }}>
                          {secondarySuper.email}
                        </div>
                        <div style={{ marginTop: 8, display: "flex", alignItems: "center", justifyContent: "space-between", gap: 8 }}>
                          <span style={{ fontSize: 11.5, color: "#52606d" }}>
                            Full approval &amp; account oversight
                          </span>
                          {isMaster && (
                            <button
                              type="button"
                              className="gov-btn gov-btn-sm"
                              onClick={() =>
                                handleUpdateUser(
                                  secondarySuper.id,
                                  { role: "national_reporting_officer" },
                                  `Revoked Secondary Super User role from ${secondarySuper.email} (reassigned to National Reporting Officer).`
                                )
                              }
                            >
                              Revoke Slot 2
                            </button>
                          )}
                        </div>
                      </>
                    ) : (
                      <>
                        <div style={{ fontSize: 12.5, color: "#52606d", marginBottom: 8 }}>
                          Unassigned — Master Super User may promote 1 active officer to share full oversight.
                        </div>
                        {isMaster ? (
                          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                            <select
                              className="gov-select"
                              style={{ flex: 1, minWidth: 180, fontSize: 12 }}
                              value={selectedSecondaryId}
                              onChange={(e) => setSelectedSecondaryId(e.target.value)}
                            >
                              <option value="">Select active officer…</option>
                              {eligibleForSecondary.map((u) => (
                                <option key={u.id} value={u.id}>
                                  {u.full_name} ({u.email})
                                </option>
                              ))}
                            </select>
                            <button
                              type="button"
                              className="gov-btn gov-btn-primary gov-btn-sm"
                              disabled={!selectedSecondaryId}
                              onClick={async () => {
                                if (!selectedSecondaryId) return;
                                await handleUpdateUser(
                                  selectedSecondaryId,
                                  { role: "ict_dba" },
                                  "Assigned Secondary Super User (Slot 2)."
                                );
                                setSelectedSecondaryId("");
                              }}
                            >
                              Assign Slot 2
                            </button>
                          </div>
                        ) : (
                          <div style={{ fontSize: 11.5, color: "#64748b" }}>
                            Only the Master Super User can assign Slot 2.
                          </div>
                        )}
                      </>
                    )}
                  </div>
                </div>
              </section>
            );
          })()}

          {storageMode !== "supabase" && (
            <div className="gov-alert gov-alert-amber" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12, flexWrap: "wrap" }}>
              <div>
                <strong>Cloud Persistence Notice:</strong> Accounts are currently using temporary server storage. Run <code>backend/migrations/006_ema_accounts_and_sync.sql</code> once in Supabase SQL Editor so all mobile &amp; web registrations persist permanently across deployments.
              </div>
              <button
                type="button"
                className="gov-btn gov-btn-sm"
                onClick={async () => {
                  const sql = `CREATE SCHEMA IF NOT EXISTS ldn;
CREATE TABLE IF NOT EXISTS ldn.ema_users (id TEXT PRIMARY KEY, email TEXT UNIQUE NOT NULL, full_name TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'district_verifier', status TEXT NOT NULL DEFAULT 'active', active BOOLEAN NOT NULL DEFAULT TRUE, station TEXT NOT NULL DEFAULT 'EMA Zimbabwe', province TEXT NOT NULL DEFAULT 'Harare', district TEXT NOT NULL DEFAULT '', team_id TEXT NOT NULL DEFAULT '', phone TEXT NOT NULL DEFAULT '', password_hash TEXT NOT NULL, registration_notes TEXT NOT NULL DEFAULT '', approved_by TEXT, approved_at TIMESTAMPTZ, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), last_login_at TIMESTAMPTZ);
CREATE TABLE IF NOT EXISTS ldn.ema_access_log (id TEXT PRIMARY KEY, timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(), action TEXT NOT NULL, actor_email TEXT NOT NULL, actor_role TEXT NOT NULL, target TEXT, detail TEXT NOT NULL DEFAULT '');
CREATE TABLE IF NOT EXISTS ldn.modular_submissions (submission_id TEXT PRIMARY KEY, module_id TEXT NOT NULL, submitted_by TEXT, province TEXT, district TEXT, verification_status TEXT NOT NULL DEFAULT 'submitted', payload JSONB NOT NULL, received_at TIMESTAMPTZ NOT NULL DEFAULT NOW());`;
                  await navigator.clipboard.writeText(sql);
                  setCopiedSql(true);
                  setTimeout(() => setCopiedSql(false), 2500);
                }}
              >
                {copiedSql ? "SQL Copied!" : "Copy Supabase SQL"}
              </button>
            </div>
          )}

          {/* Pending Approval Requests */}
          {pendingUsers.length > 0 && (
            <section className="gov-card" style={{ borderColor: "#005a2b" }}>
              <div className="gov-card-header">
                <h2 className="gov-card-title">
                  Pending Account Registration Requests ({pendingUsers.length})
                </h2>
                <span className="gov-badge gov-badge-amber">Super User Review Required</span>
              </div>
              <div className="gov-table-wrap">
                <table className="gov-table">
                  <thead>
                    <tr>
                      <th>Applicant</th>
                      <th>Province / District / Station</th>
                      <th>Assign Role</th>
                      <th>Submitted</th>
                      <th>Decision</th>
                    </tr>
                  </thead>
                  <tbody>
                    {pendingUsers.map((u) => {
                      const chosenRole = approveRoleOverrides[u.id] ?? u.role;
                      return (
                        <tr key={u.id}>
                          <td>
                            <div style={{ fontWeight: 600 }}>{u.full_name}</div>
                            <div className="gov-mono" style={{ fontSize: 11.5, color: "#52606d" }}>{u.email}</div>
                            {u.phone && <div style={{ fontSize: 11.5, color: "#52606d" }}>{u.phone}</div>}
                          </td>
                          <td>
                            <div>{u.province}{u.district ? ` / ${u.district}` : ""}</div>
                            <div style={{ fontSize: 11.5, color: "#52606d" }}>
                              {u.station}{u.team_id ? ` · ${u.team_id}` : ""}
                            </div>
                            {u.registration_notes && (
                              <div style={{ fontSize: 11.5, color: "#334155", marginTop: 2 }}>
                                {u.registration_notes}
                              </div>
                            )}
                          </td>
                          <td>
                            <select
                              className="gov-select"
                              style={{ fontSize: 12, padding: "4px 8px" }}
                              value={chosenRole}
                              onChange={(e) =>
                                setApproveRoleOverrides((prev) => ({
                                  ...prev,
                                  [u.id]: e.target.value as EmaRole,
                                }))
                              }
                            >
                              {(Object.keys(EMA_ROLE_META) as EmaRole[]).map((k) => (
                                <option key={k} value={k}>{EMA_ROLE_META[k].label}</option>
                              ))}
                            </select>
                          </td>
                          <td className="gov-mono" style={{ fontSize: 11.5 }}>
                            {new Date(u.created_at).toLocaleDateString()}
                          </td>
                          <td>
                            <div style={{ display: "flex", gap: 6 }}>
                              <button
                                type="button"
                                className="gov-btn gov-btn-primary gov-btn-sm"
                                onClick={() =>
                                  handleUpdateUser(
                                    u.id,
                                    { status: "active", role: chosenRole },
                                    `Approved ${u.full_name} (${u.email}) as ${EMA_ROLE_META[chosenRole].label}.`
                                  )
                                }
                              >
                                Approve
                              </button>
                              <button
                                type="button"
                                className="gov-btn gov-btn-sm"
                                onClick={() =>
                                  handleUpdateUser(
                                    u.id,
                                    { status: "rejected" },
                                    `Declined registration for ${u.email}.`
                                  )
                                }
                              >
                                Decline
                              </button>
                            </div>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </section>
          )}

            {/* Direct Provision Officer Form */}
            <section className="gov-card">
              <div className="gov-card-header">
                <h2 className="gov-card-title">Provision New EMA Officer Account (Instant Activation)</h2>
                <span className="gov-badge gov-badge-slate">
                  Store: {storageMode === "supabase" ? "Supabase Persistent DB" : "Local Store (Run 006 SQL for DB)"}
                </span>
              </div>
              <form onSubmit={handleCreateUser} className="gov-grid-3" style={{ gap: 12 }}>
                <div>
                  <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Full Name *</label>
                  <input
                    type="text"
                    className="gov-input"
                    style={{ width: "100%" }}
                    placeholder="e.g. R. Ncube"
                    value={newFullName}
                    onChange={(e) => setNewFullName(e.target.value)}
                    required
                  />
                </div>
                <div>
                  <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Official Email *</label>
                  <input
                    type="email"
                    className="gov-input"
                    style={{ width: "100%" }}
                    placeholder="rncube@ema.co.zw"
                    value={newEmail}
                    onChange={(e) => setNewEmail(e.target.value)}
                    required
                  />
                </div>
                <div>
                  <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Temporary Password *</label>
                  <input
                    type="password"
                    className="gov-input"
                    style={{ width: "100%" }}
                    minLength={8}
                    placeholder="Min 8 characters"
                    value={newUserPw}
                    onChange={(e) => setNewUserPw(e.target.value)}
                    required
                  />
                </div>
                <div>
                  <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Role</label>
                  <select
                    className="gov-select"
                    style={{ width: "100%" }}
                    value={newRole}
                    onChange={(e) => setNewRole(e.target.value as EmaRole)}
                  >
                    {(Object.keys(EMA_ROLE_META) as EmaRole[]).map((k) => (
                      <option key={k} value={k}>{EMA_ROLE_META[k].label}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Province</label>
                  <select
                    className="gov-select"
                    style={{ width: "100%" }}
                    value={newProvince}
                    onChange={(e) => {
                      const p = e.target.value;
                      setNewProvince(p);
                      setNewDistrict(ZIM_PROVINCE_DISTRICTS[p]?.[0] ?? "");
                    }}
                  >
                    {ZIM_PROVINCES.map((p) => <option key={p} value={p}>{p}</option>)}
                  </select>
                </div>
                <div>
                  <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>District</label>
                  <select
                    className="gov-select"
                    style={{ width: "100%" }}
                    value={newDistrict}
                    onChange={(e) => setNewDistrict(e.target.value)}
                  >
                    {(ZIM_PROVINCE_DISTRICTS[newProvince] ?? []).map((d) => (
                      <option key={d} value={d}>{d}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Field Team ID</label>
                  <input
                    type="text"
                    className="gov-input"
                    style={{ width: "100%" }}
                    placeholder="e.g. EMA-MID-01"
                    value={newTeamId}
                    onChange={(e) => setNewTeamId(e.target.value)}
                  />
                </div>
                <div>
                  <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Phone</label>
                  <input
                    type="tel"
                    className="gov-input"
                    style={{ width: "100%" }}
                    placeholder="+263 ..."
                    value={newPhone}
                    onChange={(e) => setNewPhone(e.target.value)}
                  />
                </div>
                <div>
                  <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>Office / Station</label>
                  <input
                    type="text"
                    className="gov-input"
                    style={{ width: "100%" }}
                    value={newStation}
                    onChange={(e) => setNewStation(e.target.value)}
                  />
                </div>
                <div style={{ gridColumn: "1 / -1" }}>
                  <button type="submit" className="gov-btn gov-btn-primary" disabled={creatingUser}>
                    {creatingUser ? "Creating…" : "Create & Activate Officer Account"}
                  </button>
                </div>
              </form>
            </section>

            {/* User Directory Table */}
            <section>
              <div
                className="gov-card-header"
                style={{ borderBottom: "2px solid #1a1f24", marginBottom: 0, flexWrap: "wrap", gap: 10 }}
              >
                <h2 className="gov-card-title">EMA User Directory ({filteredUsers.length} of {users.length})</h2>
                <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
                  <input
                    type="search"
                    className="gov-input"
                    placeholder="Search name, email, province, team…"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    style={{ minWidth: 220 }}
                  />
                  <select
                    className="gov-select"
                    value={statusFilter}
                    onChange={(e) => setStatusFilter(e.target.value as "all" | AccountStatus)}
                  >
                    <option value="all">All Statuses</option>
                    <option value="active">Active</option>
                    <option value="pending">Pending Approval</option>
                    <option value="suspended">Suspended</option>
                    <option value="rejected">Declined</option>
                  </select>
                  <button type="button" className="gov-btn gov-btn-sm" onClick={loadUsers} disabled={usersLoading}>
                    Refresh
                  </button>
                </div>
              </div>
              <div className="gov-table-wrap" style={{ borderTop: "none", borderRadius: "0 0 4px 4px" }}>
                <table className="gov-table">
                  <thead>
                    <tr>
                      <th>Officer</th>
                      <th>Station / Location</th>
                      <th>Assigned Role</th>
                      <th>Status</th>
                      <th>Last Sign In</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredUsers.map((u) => {
                      const st = (u.status ?? (u.active ? "active" : "suspended")) as AccountStatus;
                      return (
                        <tr key={u.id}>
                          <td>
                            <div style={{ fontWeight: 600 }}>{u.full_name}</div>
                            <div className="gov-mono" style={{ fontSize: 11.5, color: "#52606d" }}>{u.email}</div>
                            {u.team_id && (
                              <div style={{ fontSize: 11, color: "#52606d" }}>Team: {u.team_id}</div>
                            )}
                          </td>
                          <td>
                            <div>{u.province}{u.district ? ` / ${u.district}` : ""}</div>
                            <div style={{ fontSize: 11.5, color: "#52606d" }}>{u.station}</div>
                          </td>
                          <td>
                            <select
                              className="gov-select"
                              style={{ fontSize: 12, padding: "4px 8px" }}
                              value={u.role}
                              disabled={u.id === user?.id}
                              onChange={(e) =>
                                handleUpdateUser(
                                  u.id,
                                  { role: e.target.value },
                                  `Updated role for ${u.email}.`
                                )
                              }
                            >
                              {(Object.keys(EMA_ROLE_META) as EmaRole[]).map((k) => (
                                <option key={k} value={k}>{EMA_ROLE_META[k].label}</option>
                              ))}
                            </select>
                          </td>
                          <td>{renderStatusBadge(u)}</td>
                          <td className="gov-mono" style={{ fontSize: 11.5 }}>
                            {u.last_login_at ? new Date(u.last_login_at).toLocaleString() : "Never"}
                          </td>
                          <td>
                            <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                              {st === "pending" ? (
                                <button
                                  type="button"
                                  className="gov-btn gov-btn-primary gov-btn-sm"
                                  onClick={() =>
                                    handleUpdateUser(u.id, { status: "active" }, `Approved ${u.email}.`)
                                  }
                                >
                                  Approve
                                </button>
                              ) : (
                                <button
                                  type="button"
                                  className="gov-btn gov-btn-sm"
                                  disabled={u.id === user?.id}
                                  onClick={() =>
                                    handleUpdateUser(
                                      u.id,
                                      { status: st === "active" ? "suspended" : "active" },
                                      `${st === "active" ? "Suspended" : "Activated"} ${u.email}.`
                                    )
                                  }
                                >
                                  {st === "active" ? "Suspend" : "Activate"}
                                </button>
                              )}
                              <button
                                type="button"
                                className="gov-btn gov-btn-sm"
                                onClick={() => handleResetPasswordPrompt(u)}
                              >
                                Reset PW
                              </button>
                              {u.id !== user?.id && (
                                <button
                                  type="button"
                                  className="gov-btn gov-btn-sm"
                                  style={{ color: "#b42318" }}
                                  onClick={() => handleDeleteUser(u)}
                                >
                                  Remove
                                </button>
                              )}
                            </div>
                          </td>
                        </tr>
                      );
                    })}
                    {filteredUsers.length === 0 && (
                      <tr>
                        <td colSpan={6} style={{ textAlign: "center", color: "#52606d", padding: 20 }}>
                          No officer accounts match the current filter.
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            </section>
          </div>
      )}

      {/* TAB 3: PERMISSIONS & DATA SYNC */}
      {activeTab === "permissions" && (
        <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
          <section className="gov-card">
            <div className="gov-card-header">
              <h2 className="gov-card-title">UNCCD Active Reporting Cycle</h2>
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: 16, flexWrap: "wrap" }}>
              <select
                className="gov-select"
                value={period}
                onChange={(e) => setPeriod(e.target.value as ReportingPeriodOption)}
                style={{ minWidth: 260 }}
              >
                <option value="2020-2023">2020–2023 (PRAIS 4 Active Reporting)</option>
                <option value="2000-2015">2000–2015 (UNCCD Baseline Period)</option>
                <option value="2022-2025">2022–2025 (Interim Monitoring)</option>
              </select>
              <span style={{ fontSize: 12.5, color: "#52606d" }}>
                Applies across Country Profile, Spatial Layers, Verification Queues, and UNCCD Exports.
              </span>
            </div>
          </section>

          <section>
            <div className="gov-card-header" style={{ borderBottom: "2px solid #1a1f24", marginBottom: 0 }}>
              <h2 className="gov-card-title">Role-Based Access Control Matrix</h2>
            </div>
            <div className="gov-table-wrap" style={{ borderTop: "none", borderRadius: "0 0 4px 4px" }}>
              <table className="gov-table">
                <thead>
                  <tr>
                    <th>EMA Role</th>
                    <th>District Verify</th>
                    <th>National Lock</th>
                    <th>Restricted Layers</th>
                    <th>Reporting Desk</th>
                    <th>User Admin</th>
                  </tr>
                </thead>
                <tbody>
                  {(Object.keys(EMA_ROLE_META) as EmaRole[]).map((k) => {
                    const m = EMA_ROLE_META[k];
                    return (
                      <tr key={k}>
                        <td style={{ fontWeight: 600 }}>{m.label}</td>
                        <td>{m.canVerifyDistrict ? "Yes" : "—"}</td>
                        <td>{m.canApproveOrLock ? "Yes" : "—"}</td>
                        <td>{m.canViewRestrictedLayers ? "Yes" : "—"}</td>
                        <td>{m.canAccessReportingDesk ? "Yes" : "—"}</td>
                        <td>{m.canAccessAdmin ? "Yes" : "—"}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </section>

          <section>
            <div className="gov-card-header" style={{ borderBottom: "2px solid #1a1f24", marginBottom: 0 }}>
              <h2 className="gov-card-title">Mobile &amp; Web Data Synchronization Endpoints</h2>
            </div>
            <div className="gov-table-wrap" style={{ borderTop: "none", borderRadius: "0 0 4px 4px" }}>
              <table className="gov-table">
                <thead>
                  <tr>
                    <th>Dataset / Channel</th>
                    <th>Endpoint</th>
                    <th>Authentication</th>
                    <th>Persistence Target</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td>Officer Sign-In &amp; Registration</td>
                    <td className="gov-mono">POST /api/auth/login · /register</td>
                    <td>HttpOnly Cookie + Mobile Bearer Token</td>
                    <td>Supabase ldn.ema_users + Local fallback</td>
                  </tr>
                  <tr>
                    <td>Land Cover &amp; Degradation (SO1)</td>
                    <td className="gov-mono">POST /api/submit/ldn</td>
                    <td>CORS + Optional Bearer Attribution</td>
                    <td>Supabase ldn.ldn_validations + Cache</td>
                  </tr>
                  <tr>
                    <td>Soil Core &amp; Lab SOC (SO1-3)</td>
                    <td className="gov-mono">POST /api/submit/soil</td>
                    <td>CORS + Optional Bearer Attribution</td>
                    <td>Supabase ldn.soil_samples + Cache</td>
                  </tr>
                  <tr>
                    <td>Drylands &amp; ILUP (SO2/SO3)</td>
                    <td className="gov-mono">POST /api/submit/drylands</td>
                    <td>CORS + Optional Bearer Attribution</td>
                    <td>Supabase ldn.drylands_observations + Cache</td>
                  </tr>
                  <tr>
                    <td>Pressures &amp; Restoration (SO4/SO5)</td>
                    <td className="gov-mono">POST /api/submit/modular</td>
                    <td>CORS + Optional Bearer Attribution</td>
                    <td>Supabase ldn.modular_submissions + Cache</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>
        </div>
      )}

      {/* TAB 4: SECURITY AUDIT LOG (SUPER USER ONLY) */}
      {activeTab === "audit" && isSuperUser && (
          <section>
            <div className="gov-card-header" style={{ borderBottom: "2px solid #1a1f24", marginBottom: 0 }}>
              <h2 className="gov-card-title">Security &amp; Sync Audit Trail ({auditEvents.length})</h2>
              <button type="button" className="gov-btn gov-btn-sm" onClick={loadAudit} disabled={auditLoading}>
                Refresh
              </button>
            </div>
            <div className="gov-table-wrap" style={{ borderTop: "none", borderRadius: "0 0 4px 4px" }}>
              <table className="gov-table">
                <thead>
                  <tr>
                    <th>Timestamp</th>
                    <th>Event</th>
                    <th>Actor</th>
                    <th>Target</th>
                    <th>Detail</th>
                  </tr>
                </thead>
                <tbody>
                  {auditEvents.map((ev) => (
                    <tr key={ev.id}>
                      <td className="gov-mono" style={{ fontSize: 11.5 }}>
                        {new Date(ev.timestamp).toLocaleString()}
                      </td>
                      <td className="gov-mono" style={{ fontSize: 11.5 }}>{ev.action}</td>
                      <td>
                        <div className="gov-mono" style={{ fontSize: 11.5 }}>{ev.actor_email}</div>
                        <div style={{ fontSize: 11, color: "#52606d" }}>{ev.actor_role}</div>
                      </td>
                      <td className="gov-mono" style={{ fontSize: 11.5 }}>{ev.target ?? "—"}</td>
                      <td style={{ fontSize: 12.5 }}>{ev.detail}</td>
                    </tr>
                  ))}
                  {auditEvents.length === 0 && (
                    <tr>
                      <td colSpan={5} style={{ textAlign: "center", color: "#52606d", padding: 20 }}>
                        No audit events recorded yet.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </section>
      )}
    </>
  );
}
