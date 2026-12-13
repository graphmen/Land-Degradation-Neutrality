"use client";

import React, { useEffect, useRef, useState } from "react";
import Link from "next/link";
import {
  BookOpen,
  Download,
  FileText,
  Presentation,
  PlayCircle,
  ExternalLink,
  Smartphone,
  HelpCircle,
  CheckCircle2,
} from "lucide-react";

interface ChapterItem {
  num: string;
  title: string;
  steps: string;
  audience: string;
  route: string;
  routeLabel: string;
  startSec: number;
}

const CHAPTERS: ChapterItem[] = [
  {
    num: "01",
    title: "Country Profile & Navigation Overview",
    steps: "Steps 1.1 – 1.8",
    audience: "All EMA Staff & Leadership",
    route: "/national-overview",
    routeLabel: "Country Profile",
    startSec: 24,
  },
  {
    num: "02",
    title: "Submit Data, Annex II Metadata & Supporting Reports",
    steps: "Steps 2.1 – 2.8",
    audience: "Provincial Officers & Partners",
    route: "/submit-data",
    routeLabel: "Submit Data",
    startSec: 124,
  },
  {
    num: "03",
    title: "Spatial Layers & National GIS Mapping Hub",
    steps: "Steps 3.1 – 3.8",
    audience: "GIS Specialists & Analysts",
    route: "/layers",
    routeLabel: "Spatial Layers",
    startSec: 235,
  },
  {
    num: "04",
    title: "Core Field Datasets (LDN, Soil Lab, Restoration, Drylands, Gallery, Explorer)",
    steps: "Steps 4.1 – 4.11",
    audience: "Field Teams & Soil Scientists",
    route: "/database",
    routeLabel: "Data Explorer",
    startSec: 320,
  },
  {
    num: "05",
    title: "EMA Zimbabwe Android Mobile Field Suite (SO1–SO5)",
    steps: "Steps 5.1 – 5.9",
    audience: "District Environmental Officers",
    route: "/mobile-app",
    routeLabel: "Mobile Field App",
    startSec: 452,
  },
  {
    num: "06",
    title: "Evidence Registry & Provincial Verification Queue",
    steps: "Steps 6.1 – 6.6",
    audience: "Provincial & National QA Reviewers",
    route: "/verification",
    routeLabel: "Verification Queue",
    startSec: 556,
  },
  {
    num: "07",
    title: "SDG 15.3.1 Analytics & UNCCD PRAIS 4 Reporting Desk",
    steps: "Steps 7.1 – 7.8",
    audience: "UNCCD National Focal Point",
    route: "/analytics",
    routeLabel: "SDG 15.3.1 Analytics",
    startSec: 625,
  },
  {
    num: "08",
    title: "Access & Settings, Role Governance & System Administration",
    steps: "Steps 8.1 – 8.8",
    audience: "EMA IT Administrators",
    route: "/settings",
    routeLabel: "Access & Settings",
    startSec: 724,
  },
  {
    num: "09",
    title: "Contact Administrator, Helpdesk & Submitted Messages",
    steps: "Steps 9.1 – 9.4",
    audience: "All Users & EMA Helpdesk",
    route: "/support",
    routeLabel: "Contact Admin",
    startSec: 822,
  },
  {
    num: "10",
    title: "Android APK Distribution & National Rollout",
    steps: "Steps 10.1 – 10.4",
    audience: "Provincial IT & District Leads",
    route: "/mobile-app",
    routeLabel: "Mobile Field App",
    startSec: 874,
  },
];

const ROLE_PATHS = [
  {
    role: "District Environmental Officers",
    chapters: "Chapters 02, 05, 09, 10",
    focus: "Install Android APK, configure Officer Profile, capture offline SO1–SO5 GPS & walked polygons, sync to national server, and submit web observations.",
  },
  {
    role: "Provincial QA Reviewers",
    chapters: "Chapters 01, 02, 06",
    focus: "Inspect incoming mobile and web records in the Evidence Registry, verify coordinates and lab bag tags, and approve or request field revisions.",
  },
  {
    role: "GIS Specialists & Soil Scientists",
    chapters: "Chapters 03, 04, 07",
    focus: "Operate National Spatial Layers, inspect 596 georeferenced soil horizon cores and live mobile polygons, and export GeoJSON / KML / CSV tables.",
  },
  {
    role: "National Reporting & IT Admins",
    chapters: "Chapters 01, 07, 08, 09",
    focus: "Compile SDG 15.3.1 7×7 matrices and PRAIS 4 submission packages, manage user accounts & security audit logs, and resolve Admin Inbox inquiries.",
  },
];

function formatTime(sec: number): string {
  const m = Math.floor(sec / 60);
  const s = sec % 60;
  return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
}

export default function TrainingResourcesPage() {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const [videoAvailable, setVideoAvailable] = useState<boolean | null>(null);
  const [activeChapter, setActiveChapter] = useState<string>("01");

  useEffect(() => {
    let active = true;
    fetch("/api/training/video", { method: "HEAD" })
      .then((res) => {
        if (active) setVideoAvailable(res.ok);
      })
      .catch(() => {
        if (active) setVideoAvailable(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const jumpToChapter = (ch: ChapterItem) => {
    setActiveChapter(ch.num);
    if (videoRef.current) {
      videoRef.current.currentTime = ch.startSec;
      videoRef.current.play().catch(() => {});
      videoRef.current.scrollIntoView({ behavior: "smooth", block: "center" });
    }
  };

  return (
    <div style={{ maxWidth: 1180, margin: "0 auto", paddingBottom: 40 }}>
      {/* Institutional Page Header */}
      <div className="gov-page-head" style={{ marginBottom: 22 }}>
        <div>
          <div className="gov-eyebrow">SYSTEM &amp; SUPPORT · CAPACITY BUILDING</div>
          <h1 className="gov-page-title">Training Resources &amp; Operational Documentation</h1>
          <p className="gov-page-sub">
            Official user manual, executive presentation deck, facilitator guide, and 10-chapter
            operational walkthrough for the Zimbabwe LDN National Platform and Android Mobile Field Suite.
          </p>
        </div>
        <div style={{ display: "flex", gap: 10, flexWrap: "wrap", alignItems: "center" }}>
          <Link href="/mobile-app" className="gov-btn">
            <Smartphone size={15} />
            Mobile Field App
          </Link>
          <Link href="/support" className="gov-btn">
            <HelpCircle size={15} />
            Contact Admin
          </Link>
        </div>
      </div>

      {/* Downloadable Training Package Cards */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))",
          gap: 16,
          marginBottom: 24,
        }}
      >
        {/* Card 1: Operational User Manual (PDF) */}
        <div
          style={{
            background: "#ffffff",
            borderWidth: 1,
            borderStyle: "solid",
            borderColor: "#d1d5db",
            borderRadius: 6,
            padding: 20,
            display: "flex",
            flexDirection: "column",
            justifyContent: "space-between",
            gap: 14,
          }}
        >
          <div>
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 8 }}>
              <span
                style={{
                  fontSize: 11,
                  fontWeight: 700,
                  letterSpacing: "0.08em",
                  color: "#0b5d2d",
                  background: "#ecfdf3",
                  border: "1px solid #bbf7d0",
                  padding: "3px 8px",
                  borderRadius: 4,
                }}
              >
                USER MANUAL (PDF)
              </span>
              <FileText size={18} color="#043016" />
            </div>
            <h2 style={{ fontSize: 17, fontWeight: 700, color: "#111827", margin: "0 0 6px" }}>
              Operational &amp; Field User Manual
            </h2>
            <p style={{ fontSize: 13.5, color: "#4b5563", lineHeight: 1.5, margin: 0 }}>
              Print-ready PDF institutional handbook covering all 10 chapters and 74 illustrated procedures
              with 2× Retina close-up screenshots and numbered callout circles.
            </p>
          </div>
          <div style={{ borderTop: "1px solid #e5e7eb", paddingTop: 12, display: "flex", alignItems: "center", justifyContent: "space-between", gap: 8, flexWrap: "wrap" }}>
            <span style={{ fontSize: 12, color: "#6b7280" }}>PDF · 10 Chapters · 74 Steps</span>
            <div style={{ display: "flex", gap: 8 }}>
              <a
                href="/training/EMA_Zimbabwe_LDN_Operational_Training_Manual.pdf"
                target="_blank"
                rel="noopener noreferrer"
                className="gov-btn"
                style={{ textDecoration: "none" }}
              >
                <ExternalLink size={14} />
                View PDF
              </a>
              <a
                href="/training/EMA_Zimbabwe_LDN_Operational_Training_Manual.pdf"
                download="EMA_Zimbabwe_LDN_Operational_Training_Manual.pdf"
                className="gov-btn gov-btn-primary"
                style={{ textDecoration: "none" }}
              >
                <Download size={14} />
                Download
              </a>
            </div>
          </div>
        </div>

        {/* Card 2: PowerPoint Presentation */}
        <div
          style={{
            background: "#ffffff",
            borderWidth: 1,
            borderStyle: "solid",
            borderColor: "#d1d5db",
            borderRadius: 6,
            padding: 20,
            display: "flex",
            flexDirection: "column",
            justifyContent: "space-between",
            gap: 14,
          }}
        >
          <div>
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 8 }}>
              <span
                style={{
                  fontSize: 11,
                  fontWeight: 700,
                  letterSpacing: "0.08em",
                  color: "#854d0e",
                  background: "#fefce8",
                  border: "1px solid #fde68a",
                  padding: "3px 8px",
                  borderRadius: 4,
                }}
              >
                PRESENTATION (.PPTX)
              </span>
              <Presentation size={18} color="#92400e" />
            </div>
            <h2 style={{ fontSize: 17, fontWeight: 700, color: "#111827", margin: "0 0 6px" }}>
              Executive &amp; Technical Slide Deck
            </h2>
            <p style={{ fontSize: 13.5, color: "#4b5563", lineHeight: 1.5, margin: 0 }}>
              16-slide widescreen (16:9) PowerPoint presentation for ministerial briefings, UNCCD
              stakeholder meetings, and provincial workshops, complete with presenter speaker notes.
            </p>
          </div>
          <div style={{ borderTop: "1px solid #e5e7eb", paddingTop: 12, display: "flex", alignItems: "center", justifyContent: "space-between", gap: 10 }}>
            <span style={{ fontSize: 12, color: "#6b7280" }}>5.0 MB · 16 Slides · Speaker Notes</span>
            <a
              href="/training/EMA_Zimbabwe_LDN_Platform_Presentation.pptx"
              download="EMA_Zimbabwe_LDN_Platform_Presentation.pptx"
              className="gov-btn gov-btn-primary"
              style={{ textDecoration: "none" }}
            >
              <Download size={14} />
              Download Slides
            </a>
          </div>
        </div>

        {/* Card 3: Workshop Facilitator Script */}
        <div
          style={{
            background: "#ffffff",
            borderWidth: 1,
            borderStyle: "solid",
            borderColor: "#d1d5db",
            borderRadius: 6,
            padding: 20,
            display: "flex",
            flexDirection: "column",
            justifyContent: "space-between",
            gap: 14,
          }}
        >
          <div>
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 8 }}>
              <span
                style={{
                  fontSize: 11,
                  fontWeight: 700,
                  letterSpacing: "0.08em",
                  color: "#043016",
                  background: "#f3f4f6",
                  border: "1px solid #d1d5db",
                  padding: "3px 8px",
                  borderRadius: 4,
                }}
              >
                FACILITATOR GUIDE (.MD)
              </span>
              <BookOpen size={18} color="#0b5d2d" />
            </div>
            <h2 style={{ fontSize: 17, fontWeight: 700, color: "#111827", margin: "0 0 6px" }}>
              Workshop Script &amp; Demo Runbook
            </h2>
            <p style={{ fontSize: 13.5, color: "#4b5563", lineHeight: 1.5, margin: 0 }}>
              Timecoded 30-minute live demonstration runbook with click-paths, sample training
              inputs, and workshop preparation checklist for provincial EMA trainers.
            </p>
          </div>
          <div style={{ borderTop: "1px solid #e5e7eb", paddingTop: 12, display: "flex", alignItems: "center", justifyContent: "space-between", gap: 10 }}>
            <span style={{ fontSize: 12, color: "#6b7280" }}>18 KB · 10 Chapters · Runbook</span>
            <a
              href="/training/EMA_LDN_30MIN_VIDEO_SCRIPT.md"
              download="EMA_LDN_Workshop_Demo_Runbook.md"
              className="gov-btn"
              style={{ textDecoration: "none" }}
            >
              <Download size={14} />
              Download Guide
            </a>
          </div>
        </div>
      </div>

      {/* 1080p Operational Training Video Section */}
      <div
        style={{
          background: "#ffffff",
          border: "1px solid #d1d5db",
          borderRadius: 6,
          padding: 22,
          marginBottom: 24,
        }}
      >
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            flexWrap: "wrap",
            gap: 12,
            borderBottom: "1px solid #e5e7eb",
            paddingBottom: 14,
            marginBottom: 18,
          }}
        >
          <div>
            <div style={{ fontSize: 11, fontWeight: 700, letterSpacing: "0.08em", color: "#0b5d2d", textTransform: "uppercase" }}>
              1080P FULL HD WALKTHROUGH
            </div>
            <h2 style={{ fontSize: 19, fontWeight: 700, color: "#043016", margin: "2px 0 0" }}>
              Interactive Operational Training Video (10 Chapters)
            </h2>
          </div>
          {videoAvailable && (
            <a
              href="/api/training/video?download=1"
              className="gov-btn gov-btn-primary"
              style={{ textDecoration: "none" }}
            >
              <Download size={14} />
              Download 1080p MP4 (75 MB)
            </a>
          )}
        </div>

        {videoAvailable === true ? (
          <div style={{ display: "grid", gridTemplateColumns: "minmax(0, 1.75fr) minmax(260px, 1fr)", gap: 20, alignItems: "start" }}>
            <div>
              <video
                ref={videoRef}
                controls
                preload="metadata"
                style={{
                  width: "100%",
                  borderRadius: 6,
                  border: "1px solid #cbd5e1",
                  background: "#043016",
                  display: "block",
                }}
                src="/api/training/video"
              />
            </div>

            <div style={{ maxHeight: 420, overflowY: "auto", border: "1px solid #e5e7eb", borderRadius: 6 }}>
              <div
                style={{
                  padding: "10px 14px",
                  background: "#f8faf9",
                  borderBottom: "1px solid #e5e7eb",
                  fontSize: 12,
                  fontWeight: 700,
                  color: "#043016",
                  letterSpacing: "0.06em",
                  textTransform: "uppercase",
                }}
              >
                Jump to Chapter
              </div>
              {CHAPTERS.map((ch) => {
                const isSel = activeChapter === ch.num;
                return (
                  <button
                    key={ch.num}
                    type="button"
                    onClick={() => jumpToChapter(ch)}
                    style={{
                      width: "100%",
                      textAlign: "left",
                      padding: "10px 14px",
                      border: "none",
                      borderBottom: "1px solid #f1f5f9",
                      background: isSel ? "#ecfdf3" : "#ffffff",
                      cursor: "pointer",
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "space-between",
                      gap: 10,
                    }}
                  >
                    <div style={{ display: "flex", alignItems: "center", gap: 10, minWidth: 0 }}>
                      <PlayCircle size={15} color={isSel ? "#0b5d2d" : "#6b7280"} style={{ flexShrink: 0 }} />
                      <span
                        style={{
                          fontSize: 13,
                          fontWeight: isSel ? 700 : 500,
                          color: isSel ? "#043016" : "#1f2937",
                          overflow: "hidden",
                          textOverflow: "ellipsis",
                          whiteSpace: "nowrap",
                        }}
                      >
                        {ch.num}. {ch.title}
                      </span>
                    </div>
                    <span
                      style={{
                        fontFamily: "Consolas, monospace",
                        fontSize: 11.5,
                        color: "#0b5d2d",
                        flexShrink: 0,
                      }}
                    >
                      {formatTime(ch.startSec)}
                    </span>
                  </button>
                );
              })}
            </div>
          </div>
        ) : (
          <div
            style={{
              background: "#f8faf9",
              border: "1px solid #d1d5db",
              borderRadius: 6,
              padding: "16px 18px",
              fontSize: 13.5,
              color: "#374151",
              lineHeight: 1.55,
            }}
          >
            <strong style={{ color: "#043016" }}>Offline / Local Training Video Package:</strong>{" "}
            {videoAvailable === null
              ? "Checking local training video stream..."
              : "The 75 MB 1080p MP4 training video is distributed via the EMA headquarters server and USB training kits. Use the downloadable Illustrated PDF Operational Manual (.pdf) and 16-Slide PowerPoint Deck (.pptx) above for full step-by-step coverage."}
          </div>
        )}
      </div>

      {/* 10-Chapter Curriculum & Direct Workspace Practice Table */}
      <div
        style={{
          background: "#ffffff",
          border: "1px solid #d1d5db",
          borderRadius: 6,
          overflow: "hidden",
          marginBottom: 24,
        }}
      >
        <div style={{ padding: "16px 20px", borderBottom: "1px solid #e5e7eb", background: "#f8faf9" }}>
          <h2 style={{ fontSize: 17, fontWeight: 700, color: "#043016", margin: 0 }}>
            10-Chapter Curriculum &amp; Live Practice Links
          </h2>
          <p style={{ fontSize: 13, color: "#4b5563", margin: "4px 0 0" }}>
            Follow the Operational Manual alongside each live platform workspace below.
          </p>
        </div>

        <div style={{ overflowX: "auto" }}>
          <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13.5 }}>
            <thead>
              <tr style={{ background: "#043016", color: "#ffffff", textAlign: "left" }}>
                <th style={{ padding: "10px 14px", width: 64 }}>Ch.</th>
                <th style={{ padding: "10px 14px" }}>Training Module</th>
                <th style={{ padding: "10px 14px", width: 130 }}>Procedures</th>
                <th style={{ padding: "10px 14px", width: 220 }}>Target Audience</th>
                <th style={{ padding: "10px 14px", width: 175, textAlign: "right" }}>Live Workspace</th>
              </tr>
            </thead>
            <tbody>
              {CHAPTERS.map((ch, idx) => (
                <tr
                  key={ch.num}
                  style={{
                    borderBottom: "1px solid #e5e7eb",
                    background: idx % 2 === 0 ? "#ffffff" : "#f9fafb",
                  }}
                >
                  <td style={{ padding: "11px 14px", fontWeight: 700, color: "#043016" }}>{ch.num}</td>
                  <td style={{ padding: "11px 14px", fontWeight: 600, color: "#111827" }}>{ch.title}</td>
                  <td style={{ padding: "11px 14px", color: "#4b5563" }}>{ch.steps}</td>
                  <td style={{ padding: "11px 14px", color: "#4b5563" }}>{ch.audience}</td>
                  <td style={{ padding: "11px 14px", textAlign: "right" }}>
                    <Link
                      href={ch.route}
                      style={{
                        display: "inline-flex",
                        alignItems: "center",
                        gap: 6,
                        fontSize: 12.5,
                        fontWeight: 600,
                        color: "#0b5d2d",
                        textDecoration: "none",
                      }}
                    >
                      {ch.routeLabel}
                      <ExternalLink size={13} />
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Role-Based Onboarding Paths */}
      <div
        style={{
          background: "#ffffff",
          border: "1px solid #d1d5db",
          borderRadius: 6,
          padding: 20,
        }}
      >
        <h2 style={{ fontSize: 17, fontWeight: 700, color: "#043016", margin: "0 0 14px" }}>
          Recommended Learning Paths by EMA Role
        </h2>
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(250px, 1fr))",
            gap: 14,
          }}
        >
          {ROLE_PATHS.map((rp) => (
            <div
              key={rp.role}
              style={{
                background: "#f8faf9",
                borderWidth: 1,
                borderStyle: "solid",
                borderColor: "#d1d5db",
                borderRadius: 6,
                padding: 14,
              }}
            >
              <div style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 4 }}>
                <CheckCircle2 size={15} color="#0b5d2d" />
                <strong style={{ fontSize: 14, color: "#043016" }}>{rp.role}</strong>
              </div>
              <div style={{ fontSize: 12, fontWeight: 700, color: "#0b5d2d", marginBottom: 6 }}>
                {rp.chapters}
              </div>
              <p style={{ fontSize: 12.8, color: "#4b5563", lineHeight: 1.48, margin: 0 }}>
                {rp.focus}
              </p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
