"use client";

import React from "react";
import Link from "next/link";

const MODULES = [
  {
    name: "Land Cover & Degradation",
    tag: "UNCCD SO1-1 / SO1-2",
    spatial: "Point GPS & Polygon Walk (ha)",
    summary: "UNCCD 7-class land cover, land use, erosion signs, tree loss drivers, and site photos.",
  },
  {
    name: "Soil Health & Lab SOC",
    tag: "UNCCD SO1-3 (Tier-2)",
    spatial: "Point GPS (0–30 cm cores)",
    summary: "Repeatable soil horizon cores with texture, moisture, Munsell colour, Lab Bag Tag, and EMA Lab #.",
  },
  {
    name: "Degradation Pressures",
    tag: "SO1-2 / SO2 Drivers",
    spatial: "Point GPS & Polygon Walk (ha)",
    summary: "Invasive alien species, illegal mining, gully erosion, deforestation, and veld fire scars.",
  },
  {
    name: "Restoration & Bright Spots",
    tag: "UNCCD SO4 / SO5",
    spatial: "Point GPS & Polygon Walk (ha)",
    summary: "Avoid / Reduce / Reverse hierarchy, SLM practices, restored hectares, and gender/youth beneficiaries.",
  },
  {
    name: "Drylands & ILUP",
    tag: "SO2 / SO3 Vulnerability",
    spatial: "Point GPS & Multi-Photo",
    summary: "Integrated land use planning, water/wetland hazards, drought stress, and priority interventions.",
  },
];

export default function MobileAppDownloadPage() {
  return (
    <>
      <div className="gov-page-header">
        <div>
          <div className="gov-page-kicker">EMA Field Data Collection · Android Release 2.0</div>
          <h1 className="gov-page-title">EMA Zimbabwe LDN Mobile Application</h1>
          <p className="gov-page-subtitle">
            Official offline-first Android field reporting suite for UNCCD SDG Indicator 15.3.1, Soil SOC, Degradation Pressures, and Restoration (SO4).
          </p>
        </div>
        <div className="gov-page-actions">
          <a
            href="/EMA_Zimbabwe_LDN_Mobile.apk"
            download="EMA_Zimbabwe_LDN_Mobile.apk"
            className="gov-btn gov-btn-primary"
          >
            Download Android APK (6.8 MB)
          </a>
          <Link href="/submit-data" className="gov-btn">
            Submit Data on Web
          </Link>
        </div>
      </div>

      {/* Release Summary Strip */}
      <div className="gov-kpi-strip">
        <div className="gov-kpi-cell">
          <span className="gov-metric-label">Package</span>
          <span className="gov-metric-value" style={{ fontSize: 18 }}>
            gov.zw.ema.ldn.field
          </span>
          <span className="gov-metric-sub">Android 8.0+ (APK)</span>
        </div>
        <div className="gov-kpi-cell">
          <span className="gov-metric-label">Release Version</span>
          <span className="gov-metric-value" style={{ fontSize: 18 }}>
            v3.5 Release
          </span>
          <span className="gov-metric-sub">5 SO1–SO5 field modules</span>
        </div>
        <div className="gov-kpi-cell">
          <span className="gov-metric-label">Spatial Capture</span>
          <span className="gov-metric-value" style={{ fontSize: 18 }}>
            Point + Polygon
          </span>
          <span className="gov-metric-sub">Auto-Walk geodesic hectares</span>
        </div>
        <div className="gov-kpi-cell">
          <span className="gov-metric-label">Offline Storage</span>
          <span className="gov-metric-value" style={{ fontSize: 18 }}>
            Offline-First
          </span>
          <span className="gov-metric-sub">Syncs to POST /api/submit/modular</span>
        </div>
      </div>

      {/* 2-Column: Installation Steps & Technical Specs */}
      <div className="gov-grid-2">
        <section className="gov-card">
          <div className="gov-card-header">
            <h2 className="gov-card-title">Android Installation &amp; Setup Guide</h2>
          </div>
          <ol style={{ paddingLeft: 18, display: "flex", flexDirection: "column", gap: 10, fontSize: 13, color: "#1a1f24", lineHeight: 1.5 }}>
            <li>
              <strong>Download the APK:</strong> Tap{" "}
              <a
                href="/EMA_Zimbabwe_LDN_Mobile.apk"
                download="EMA_Zimbabwe_LDN_Mobile.apk"
                style={{ color: "#005a2b", fontWeight: 600 }}
              >
                EMA_Zimbabwe_LDN_Mobile.apk
              </a>{" "}
              on your Android phone or tablet.
            </li>
            <li>
              <strong>Allow Installation:</strong> Open the downloaded file. If prompted by Android, enable{" "}
              <em>Install unknown apps</em> for your browser or file manager, then tap <strong>Install</strong>.
            </li>
            <li>
              <strong>Sign In or Register:</strong> Open <strong>EMA Zimbabwe LDN</strong>, tap{" "}
              <strong>Account</strong> in the top right, and sign in with your approved EMA email and password (or submit a new account registration for administrator approval).
            </li>
            <li>
              <strong>Capture Offline &amp; Sync:</strong> Collect observations, GPS points, walked polygons, and site photos anywhere in the field. When back in network coverage, open <strong>Queue</strong> and tap <strong>Sync</strong>.
            </li>
          </ol>
        </section>

        <section>
          <div className="gov-card-header" style={{ borderBottom: "2px solid #1a1f24", marginBottom: 0 }}>
            <h2 className="gov-card-title">Release Specifications</h2>
          </div>
          <table className="gov-table" style={{ border: "1px solid #dcdfe2", borderTop: "none" }}>
            <tbody>
              <tr>
                <td style={{ color: "#52606d", width: "44%" }}>File Name</td>
                <td className="gov-mono">EMA_Zimbabwe_LDN_Mobile.apk</td>
              </tr>
              <tr>
                <td style={{ color: "#52606d" }}>File Size</td>
                <td className="gov-mono">6.84 MB</td>
              </tr>
              <tr>
                <td style={{ color: "#52606d" }}>Application ID</td>
                <td className="gov-mono">gov.zw.ema.ldn.field</td>
              </tr>
              <tr>
                <td style={{ color: "#52606d" }}>Device Permissions</td>
                <td>GPS Location (High Accuracy), Camera, Local Storage</td>
              </tr>
              <tr>
                <td style={{ color: "#52606d" }}>Sync Endpoint</td>
                <td className="gov-mono">POST /api/submit/modular</td>
              </tr>
              <tr>
                <td style={{ color: "#52606d" }}>Support &amp; Issues</td>
                <td>
                  <Link href="/support" style={{ color: "#005a2b", fontWeight: 600, textDecoration: "none" }}>
                    Contact EMA Administrator →
                  </Link>
                </td>
              </tr>
            </tbody>
          </table>
        </section>
      </div>

      {/* Included Field Modules Table */}
      <section>
        <div className="gov-card-header" style={{ borderBottom: "2px solid #1a1f24", marginBottom: 0 }}>
          <h2 className="gov-card-title">Included Field Data Collection Modules (5)</h2>
        </div>
        <div className="gov-table-wrap" style={{ borderTop: "none", borderRadius: "0 0 4px 4px" }}>
          <table className="gov-table">
            <thead>
              <tr>
                <th>Module</th>
                <th>UNCCD Alignment</th>
                <th>Spatial Capture</th>
                <th>Captured Data</th>
              </tr>
            </thead>
            <tbody>
              {MODULES.map((m) => (
                <tr key={m.name}>
                  <td><strong>{m.name}</strong></td>
                  <td><span className="gov-badge gov-badge-slate">{m.tag}</span></td>
                  <td>{m.spatial}</td>
                  <td style={{ color: "#3e4c59" }}>{m.summary}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </>
  );
}
