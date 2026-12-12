"use client";

import React, { useEffect, useState } from "react";
import type { FeedbackEntry } from "@/app/api/support/feedback/route";
import { useGovPlatform } from "@/components/GovPlatformContext";

type SupportTab = "contact" | "faq" | "inbox";

const FAQ_ITEMS = [
  {
    q: "How do I add a new dataset, metadata, or supporting report?",
    a: "Open 'Submit Data' in the left navigation. You can register a new dataset with ISO 19115 / UNCCD Annex II metadata, attach a data package (CSV, GeoJSON, ZIP) and supporting PDF/Word/Excel reports, or update metadata on any existing national layer.",
  },
  {
    q: "How is SDG Indicator 15.3.1 (Proportion of degraded land) calculated?",
    a: "Zimbabwe follows UNCCD Good Practice Guidance (GPG v2) using the One-Out-All-Out (1OAO) rule across Land Cover change (7-class transition matrix), Land Productivity Dynamics (LPD), and Soil Organic Carbon (SOC 0–30 cm).",
  },
  {
    q: "Which field records are eligible for official UNCCD PRAIS 4 submission?",
    a: "Only field records that complete the Annex E verification workflow (Submitted → District Review → National Review → Approved → Locked) and are assigned to the active reporting cycle are included in locked PRAIS 4 packages.",
  },
  {
    q: "How do mobile field submissions sync to the National Platform?",
    a: "Officers capture Land Cover, Soil Cores, Degradation Pressures, Restoration (SO4) polygons, or Drylands assessments offline in the EMA LDN Mobile Suite (gov.zw.ema.ldn) and tap Sync when online to upload to POST /api/submit/modular.",
  },
];

export default function ContactAdminAndSupportPage() {
  const { user } = useGovPlatform();
  const isAdmin = user?.role === "ict_dba";

  const [activeTab, setActiveTab] = useState<SupportTab>("contact");
  const [openIdx, setOpenIdx] = useState<number | null>(0);
  const [entries, setEntries] = useState<FeedbackEntry[]>([]);

  const [category, setCategory] = useState("Data Access / Dataset Request");
  const [moduleName, setModuleName] = useState("National Platform");
  const [subject, setSubject] = useState("");
  const [officerName, setOfficerName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [station, setStation] = useState("");
  const [message, setMessage] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [notice, setNotice] = useState<{ type: "ok" | "err"; text: string } | null>(null);

  const loadMessages = async () => {
    try {
      const res = await fetch("/api/support/feedback", { cache: "no-store" });
      if (res.ok) {
        const json = (await res.json()) as { entries?: FeedbackEntry[] };
        setEntries(json.entries ?? []);
      }
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    loadMessages();
  }, []);

  useEffect(() => {
    if (user) {
      setOfficerName((cur) => cur || user.full_name);
      setEmail((cur) => cur || user.email);
      setStation((cur) => cur || user.station);
    }
  }, [user]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!message.trim()) return;
    setSubmitting(true);
    setNotice(null);
    try {
      const res = await fetch("/api/support/feedback", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          category,
          module: moduleName,
          subject: subject.trim() || category,
          officer_name: officerName,
          email,
          phone,
          station,
          message,
        }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      setSubject("");
      setMessage("");
      setNotice({
        type: "ok",
        text: "Your message has been delivered to the EMA LDN Platform Administrator.",
      });
      await loadMessages();
    } catch (err: unknown) {
      setNotice({
        type: "err",
        text: err instanceof Error ? err.message : "Failed to send message.",
      });
    } finally {
      setSubmitting(false);
    }
  };

  const handleUpdateStatus = async (id: string, status: "open" | "reviewed" | "resolved") => {
    const res = await fetch("/api/support/feedback", {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id, status }),
    });
    if (res.ok) {
      await loadMessages();
    }
  };

  return (
    <>
      <div className="gov-page-header">
        <div>
          <div className="gov-page-kicker">System &amp; Support</div>
          <h1 className="gov-page-title">Contact Administrator &amp; Help</h1>
          <p className="gov-page-subtitle">
            Contact the EMA National LDN Platform Administrator, request dataset access, or review UNCCD reporting guidance.
          </p>
        </div>
      </div>

      {/* Tabs */}
      <div className="gov-tabs-bar" style={{ marginTop: -6 }}>
        {(
          [
            { id: "contact", label: "Contact Administrator" },
            { id: "faq", label: "Help & Q&A" },
            { id: "inbox", label: `Submitted Messages (${entries.length})` },
          ] as Array<{ id: SupportTab; label: string }>
        ).map((t) => {
          const active = activeTab === t.id;
          return (
            <button
              key={t.id}
              type="button"
              onClick={() => setActiveTab(t.id)}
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

      {/* TAB 1: CONTACT ADMINISTRATOR */}
      {activeTab === "contact" && (
        <div className="gov-grid-2">
          <section className="gov-card">
            <div className="gov-card-header">
              <h2 className="gov-card-title">Send a Message to EMA Administration</h2>
            </div>

            {notice && (
              <div
                className={`gov-alert ${notice.type === "ok" ? "gov-alert-green" : "gov-alert-red"}`}
                style={{ marginBottom: 12 }}
              >
                {notice.text}
              </div>
            )}

            <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", gap: 12 }}>
              <div className="gov-grid-2" style={{ gap: 10 }}>
                <div>
                  <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                    Enquiry Category
                  </label>
                  <select
                    className="gov-select"
                    style={{ width: "100%" }}
                    value={category}
                    onChange={(e) => setCategory(e.target.value)}
                  >
                    <option>Data Access / Dataset Request</option>
                    <option>Dataset &amp; Report Submission Query</option>
                    <option>Account / Password Assistance</option>
                    <option>Mobile App / Field Sync Support</option>
                    <option>PRAIS 4 Reporting Question</option>
                    <option>Bug / Technical Issue</option>
                  </select>
                </div>
                <div>
                  <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                    Related Section
                  </label>
                  <select
                    className="gov-select"
                    style={{ width: "100%" }}
                    value={moduleName}
                    onChange={(e) => setModuleName(e.target.value)}
                  >
                    <option>National Platform</option>
                    <option>Submit Data &amp; Metadata</option>
                    <option>Spatial Layers &amp; Maps</option>
                    <option>Evidence Registry &amp; Verification</option>
                    <option>Mobile Field Suite</option>
                    <option>PRAIS 4 Reporting Desk</option>
                  </select>
                </div>
              </div>

              <div>
                <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                  Subject *
                </label>
                <input
                  type="text"
                  className="gov-input"
                  style={{ width: "100%" }}
                  placeholder="Brief summary of your request or question"
                  value={subject}
                  onChange={(e) => setSubject(e.target.value)}
                  required
                />
              </div>

              <div className="gov-grid-2" style={{ gap: 10 }}>
                <div>
                  <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                    Your Name *
                  </label>
                  <input
                    type="text"
                    className="gov-input"
                    style={{ width: "100%" }}
                    placeholder="e.g. T. Moyo"
                    value={officerName}
                    onChange={(e) => setOfficerName(e.target.value)}
                    required
                  />
                </div>
                <div>
                  <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                    Email Address *
                  </label>
                  <input
                    type="email"
                    className="gov-input"
                    style={{ width: "100%" }}
                    placeholder="name@ema.co.zw"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                  />
                </div>
              </div>

              <div className="gov-grid-2" style={{ gap: 10 }}>
                <div>
                  <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                    Phone (Optional)
                  </label>
                  <input
                    type="tel"
                    className="gov-input"
                    style={{ width: "100%" }}
                    placeholder="+263 ..."
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                  />
                </div>
                <div>
                  <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                    Organisation / Provincial Office
                  </label>
                  <input
                    type="text"
                    className="gov-input"
                    style={{ width: "100%" }}
                    placeholder="e.g. EMA Masvingo / Ministry of Environment"
                    value={station}
                    onChange={(e) => setStation(e.target.value)}
                  />
                </div>
              </div>

              <div>
                <label className="gov-kv-label" style={{ display: "block", marginBottom: 4 }}>
                  Message *
                </label>
                <textarea
                  className="gov-textarea"
                  style={{ width: "100%", minHeight: 100, resize: "vertical" }}
                  placeholder="Provide details of your request, dataset reference, or technical issue…"
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                  required
                />
              </div>

              <div>
                <button type="submit" className="gov-btn gov-btn-primary" disabled={submitting}>
                  {submitting ? "Sending…" : "Send Message to Administrator"}
                </button>
              </div>
            </form>
          </section>

          {/* Direct EMA Contact Details Card */}
          <section>
            <div className="gov-card-header" style={{ borderBottom: "2px solid #1a1f24", marginBottom: 0 }}>
              <h2 className="gov-card-title">EMA National LDN Administration Desk</h2>
            </div>
            <table className="gov-table" style={{ border: "1px solid #dcdfe2", borderTop: "none" }}>
              <tbody>
                <tr>
                  <td style={{ color: "#52606d", width: "42%" }}>Custodian Agency</td>
                  <td><strong>Environmental Management Agency (EMA), Zimbabwe</strong></td>
                </tr>
                <tr>
                  <td style={{ color: "#52606d" }}>Head Office</td>
                  <td>Makombe Complex, Corner Harare St &amp; Josiah Tongogara Ave, Harare</td>
                </tr>
                <tr>
                  <td style={{ color: "#52606d" }}>ICT &amp; Platform Admin</td>
                  <td className="gov-mono">admin@ema.co.zw</td>
                </tr>
                <tr>
                  <td style={{ color: "#52606d" }}>UNCCD Focal Point / PRAIS 4</td>
                  <td className="gov-mono">reporting@ema.co.zw</td>
                </tr>
                <tr>
                  <td style={{ color: "#52606d" }}>GIS &amp; Spatial Data Unit</td>
                  <td className="gov-mono">gis@ema.co.zw</td>
                </tr>
                <tr>
                  <td style={{ color: "#52606d" }}>Response Window</td>
                  <td>1–2 working days (Mon–Fri, 08:00–16:30 CAT)</td>
                </tr>
              </tbody>
            </table>
          </section>
        </div>
      )}

      {/* TAB 2: FAQ */}
      {activeTab === "faq" && (
        <section>
          <div className="gov-card-header" style={{ borderBottom: "2px solid #1a1f24", marginBottom: 0 }}>
            <h2 className="gov-card-title">Frequently Asked Questions (Q&amp;A)</h2>
          </div>
          <div style={{ border: "1px solid #dcdfe2", borderTop: "none", background: "#ffffff" }}>
            {FAQ_ITEMS.map((item, idx) => {
              const isOpen = openIdx === idx;
              return (
                <div key={item.q} style={{ borderBottom: idx < FAQ_ITEMS.length - 1 ? "1px solid #e8ecef" : "none" }}>
                  <button
                    type="button"
                    onClick={() => setOpenIdx(isOpen ? null : idx)}
                    style={{
                      width: "100%",
                      textAlign: "left",
                      background: isOpen ? "#f8faf9" : "#ffffff",
                      border: "none",
                      padding: "13px 16px",
                      fontSize: 13,
                      fontWeight: 600,
                      color: "#11181c",
                      cursor: "pointer",
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "center",
                      gap: 12,
                    }}
                  >
                    <span>{item.q}</span>
                    <span style={{ color: "#005a2b", fontWeight: 700, fontSize: 15 }}>
                      {isOpen ? "−" : "+"}
                    </span>
                  </button>
                  {isOpen && (
                    <div
                      style={{
                        padding: "0 16px 14px",
                        fontSize: 13,
                        color: "#3e4c59",
                        lineHeight: 1.55,
                        background: "#f8faf9",
                      }}
                    >
                      {item.a}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </section>
      )}

      {/* TAB 3: ADMIN INBOX / SUBMITTED MESSAGES */}
      {activeTab === "inbox" && (
        <section>
          <div className="gov-card-header" style={{ borderBottom: "2px solid #1a1f24", marginBottom: 0 }}>
            <h2 className="gov-card-title">Administrator Inbox ({entries.length})</h2>
            <button type="button" className="gov-btn gov-btn-sm" onClick={loadMessages}>
              Refresh
            </button>
          </div>
          <div className="gov-table-wrap" style={{ borderTop: "none", borderRadius: "0 0 4px 4px" }}>
            <table className="gov-table">
              <thead>
                <tr>
                  <th>Ref</th>
                  <th>Date</th>
                  <th>Subject &amp; Category</th>
                  <th>Sender</th>
                  <th>Message</th>
                  <th>Status</th>
                  {isAdmin && <th>Admin Action</th>}
                </tr>
              </thead>
              <tbody>
                {entries.length === 0 ? (
                  <tr>
                    <td colSpan={isAdmin ? 7 : 6} style={{ textAlign: "center", padding: 20, color: "#52606d" }}>
                      No messages submitted yet.
                    </td>
                  </tr>
                ) : (
                  entries.map((e) => (
                    <tr key={e.id}>
                      <td className="gov-mono">{e.id}</td>
                      <td>{new Date(e.created_at).toLocaleDateString()}</td>
                      <td>
                        <strong>{e.subject || e.category}</strong>
                        <div style={{ fontSize: 11, color: "#52606d" }}>{e.category} · {e.module}</div>
                      </td>
                      <td>
                        {e.officer_name}
                        {e.email && <div className="gov-mono" style={{ fontSize: 11, color: "#52606d" }}>{e.email}</div>}
                        <div style={{ fontSize: 11, color: "#52606d" }}>{e.station}</div>
                      </td>
                      <td style={{ maxWidth: 320 }}>{e.message}</td>
                      <td>
                        <span
                          className={`gov-badge ${
                            e.status === "resolved"
                              ? "gov-badge-green"
                              : e.status === "reviewed"
                                ? "gov-badge-blue"
                                : "gov-badge-amber"
                          }`}
                        >
                          {e.status}
                        </span>
                      </td>
                      {isAdmin && (
                        <td>
                          <div style={{ display: "flex", gap: 6 }}>
                            {e.status !== "reviewed" && (
                              <button
                                type="button"
                                className="gov-btn gov-btn-sm"
                                onClick={() => handleUpdateStatus(e.id, "reviewed")}
                              >
                                Mark Reviewed
                              </button>
                            )}
                            {e.status !== "resolved" && (
                              <button
                                type="button"
                                className="gov-btn gov-btn-sm gov-btn-primary"
                                onClick={() => handleUpdateStatus(e.id, "resolved")}
                              >
                                Resolve
                              </button>
                            )}
                          </div>
                        </td>
                      )}
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </>
  );
}
