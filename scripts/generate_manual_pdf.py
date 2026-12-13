#!/usr/bin/env python3
"""
Zimbabwe EMA Land Degradation Neutrality (LDN) National Platform
Print-Ready PDF Operational & Field User Manual Generator

Renders a world-class A4 PDF manual directly via Playwright Chromium (Skia PDF)
using the 74 already-captured 2x Retina close-up circled screenshots and
institutional EMA Forest Green (#043016) + Gold (#C9A227) typography.
Zero Word/LibreOffice dependency; executes in ~6 seconds.
"""

from __future__ import annotations

import html
import shutil
import sys
from pathlib import Path
from typing import Dict, Tuple

from playwright.sync_api import sync_playwright

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from training_beats import CHAPTER_BEATS, Beat  # noqa: E402
from generate_training_manual import (  # noqa: E402
    CHAPTER_META,
    MANUAL_ABOUT_TEXT,
    MANUAL_CLOSING_TEXT,
    clean_manual_prose,
    format_action_pill,
)

SHOTS_DIR = ROOT_DIR / "exports" / "manual_retina_shots"
EMA_LOGO = ROOT_DIR / "public" / "ema-logo.png"
TEMP_HTML = ROOT_DIR / "exports" / "manual_pdf_source.html"

OUT_PDF_MAIN = ROOT_DIR / "LDN Database Princeples" / "EMA_Zimbabwe_LDN_Operational_Training_Manual.pdf"
OUT_PDF_PUBLIC = ROOT_DIR / "public" / "training" / "EMA_Zimbabwe_LDN_Operational_Training_Manual.pdf"
OUT_PDF_EXPORTS = ROOT_DIR / "exports" / "EMA_Zimbabwe_LDN_Operational_Training_Manual.pdf"


def build_html() -> str:
    logo_uri = EMA_LOGO.resolve().as_uri() if EMA_LOGO.exists() else ""

    toc_rows = []
    for ch in CHAPTER_BEATS:
        title, _route, audience = CHAPTER_META[ch.index]
        steps = f"{ch.beats[0].beat_id} – {ch.beats[-1].beat_id}"
        toc_rows.append(
            f"<tr>"
            f"<td class='ch-num'>{ch.index:02d}</td>"
            f"<td class='ch-title'>{html.escape(title)}</td>"
            f"<td>{html.escape(steps)}</td>"
            f"<td class='muted'>{html.escape(audience)}</td>"
            f"</tr>"
        )

    chapters_html = []
    for ch in CHAPTER_BEATS:
        ch_title, ch_route, ch_audience = CHAPTER_META[ch.index]
        blocks = []
        for idx, beat in enumerate(ch.beats):
            safe_id = beat.beat_id.replace(".", "_")
            shot = SHOTS_DIR / f"manual_{safe_id}.jpg"
            shot_uri = shot.resolve().as_uri()
            action = format_action_pill(beat)
            prose = clean_manual_prose(beat.speech)

            page_break = "<div class='page-break'></div>" if (idx % 2 == 1 and idx < len(ch.beats) - 1) else ""
            blocks.append(f"""
            <div class="step-card">
              <div class="step-head">
                <span class="step-badge">STEP {html.escape(beat.beat_id)}</span>
                <span class="step-cap">{html.escape(beat.caption)}</span>
                <span class="step-act">{html.escape(action)}</span>
              </div>
              <div class="shot-wrap">
                <img src="{shot_uri}" alt="Step {html.escape(beat.beat_id)}" />
              </div>
              <div class="proc-box">
                <strong>Operational Procedure:</strong> {html.escape(prose)}
              </div>
            </div>
            {page_break}
            """)

        chapters_html.append(f"""
        <section class="chapter-section">
          <div class="chapter-banner">
            <div class="cb-num">
              <div class="cb-kicker">CHAPTER</div>
              <div class="cb-digit">{ch.index:02d}</div>
            </div>
            <div class="cb-info">
              <h2>{html.escape(ch_title)}</h2>
              <div class="cb-meta">Workspace: {html.escape(ch_route)} &nbsp;|&nbsp; Audience: {html.escape(ch_audience)} &nbsp;|&nbsp; {len(ch.beats)} Procedures</div>
            </div>
          </div>
          {''.join(blocks)}
        </section>
        """)

    checklist_items = [
        "Open Mobile Field App (/mobile-app) on your Android 10+ tablet or smartphone and tap Download Android APK.",
        "Allow installation from your browser when prompted, install EMA Zimbabwe LDN, and confirm the official EMA crest icon appears on your home screen.",
        "Open the application while connected to Wi-Fi or 4G, tap Set Officer Profile, and save your Name, Province, District, and Duty Station.",
        "In remote wards without cellular signal, open any of the five UNCCD modules (Land Cover & Degradation, Soil Core & Lab SOC, Degradation Pressures, Restoration & Bright Spots, or Drylands & ILUP).",
        "Choose Point GPS for single sampling sites or Walk Polygon (ha) to trace gully or woodlot perimeters with live geodesic area calculation.",
        "For soil horizon cores, always record both the physical Sample Bag Tag and EMA Laboratory Reference ID.",
        "Tap Save Observation to store safely in the local offline queue. Upon returning to network coverage, open the Queue tab and tap Sync to upload directly to the EMA National Portal.",
        "For account requests, dataset corrections, or technical assistance, open Contact Admin & Help (/support) in the web portal to submit a tracked inquiry.",
    ]
    checklist_li = "".join(f"<li>{html.escape(x)}</li>" for x in checklist_items)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>EMA Zimbabwe LDN Operational &amp; Field User Manual</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 16mm 14mm 16mm 14mm;
  }}
  @page :first {{
    margin: 14mm 14mm 14mm 14mm;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: "Segoe UI", Calibri, -apple-system, Arial, sans-serif;
    color: #111827;
    background: #ffffff;
    font-size: 10pt;
    line-height: 1.42;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .page-break {{ page-break-after: always; break-after: page; }}

  /* Cover Page */
  .cover-banner {{
    background: #043016;
    color: #ffffff;
    padding: 20px 24px;
    border-bottom: 5px solid #c9a227;
    display: flex;
    align-items: center;
    gap: 20px;
    border-radius: 4px 4px 0 0;
  }}
  .cover-logo {{
    width: 74px;
    height: 74px;
    border-radius: 50%;
    background: #ffffff;
    padding: 4px;
    border: 2px solid #c9a227;
    object-fit: contain;
    flex-shrink: 0;
  }}
  .cover-org .rep {{ font-size: 9pt; font-weight: 700; letter-spacing: 0.14em; color: #c9a227; }}
  .cover-org .ema {{ font-size: 16pt; font-weight: 800; color: #ffffff; margin: 2px 0; }}
  .cover-org .sub {{ font-size: 9pt; color: #d1fae5; }}

  .cover-body {{ padding-top: 34px; }}
  .cover-kicker {{ font-size: 10pt; font-weight: 700; letter-spacing: 0.12em; color: #0b5d2d; margin-bottom: 8px; }}
  .cover-title {{ font-size: 26pt; font-weight: 800; line-height: 1.15; color: #043016; margin-bottom: 12px; }}
  .cover-sub {{
    font-size: 11.5pt;
    color: #4b5563;
    padding-bottom: 16px;
    border-bottom: 3px solid #c9a227;
    margin-bottom: 22px;
  }}
  .about-box {{
    background: #f4f8f5;
    border: 1px solid #d1d5db;
    border-left: 5px solid #043016;
    padding: 14px 18px;
    margin-bottom: 24px;
    border-radius: 3px;
  }}
  .about-box h3 {{ font-size: 9pt; letter-spacing: 0.1em; color: #043016; margin-bottom: 6px; }}
  .about-box p {{ font-size: 10pt; color: #1f2937; }}

  table.meta-tbl {{ width: 100%; border-collapse: collapse; margin-top: 10px; }}
  table.meta-tbl td {{ padding: 8px 12px; border-top: 1px solid #d1d5db; border-bottom: 1px solid #d1d5db; font-size: 9.2pt; }}
  table.meta-tbl tr:nth-child(odd) {{ background: #f9fafb; }}
  table.meta-tbl td.k {{ width: 30%; font-weight: 700; color: #043016; }}

  /* Section Headings & Tables */
  h1.sec-h {{
    font-size: 16pt;
    font-weight: 800;
    color: #043016;
    padding-bottom: 6px;
    border-bottom: 2.5px solid #c9a227;
    margin-bottom: 10px;
  }}
  .lead {{ font-size: 9.6pt; color: #374151; margin-bottom: 12px; }}
  table.data-tbl {{ width: 100%; border-collapse: collapse; font-size: 8.8pt; margin-bottom: 18px; }}
  table.data-tbl th {{ background: #043016; color: #ffffff; text-align: left; padding: 7px 9px; font-weight: 700; }}
  table.data-tbl td {{ padding: 6.5px 9px; border-bottom: 1px solid #e5e7eb; vertical-align: top; }}
  table.data-tbl tr:nth-child(even) td {{ background: #f9fafb; }}
  td.ch-num {{ font-weight: 800; color: #043016; width: 38px; }}
  td.ch-title {{ font-weight: 700; color: #111827; }}
  td.muted {{ color: #4b5563; }}

  .legend-box {{
    background: #fdf9ec;
    border: 1px solid #e5d5a3;
    border-left: 5px solid #c9a227;
    padding: 10px 14px;
    font-size: 9pt;
    border-radius: 3px;
  }}

  /* Chapters */
  .chapter-section {{ page-break-before: always; break-before: page; }}
  .chapter-banner {{
    background: #043016;
    color: #ffffff;
    border-bottom: 4px solid #c9a227;
    display: flex;
    align-items: center;
    margin-bottom: 12px;
    border-radius: 4px;
    overflow: hidden;
  }}
  .cb-num {{
    padding: 10px 16px;
    text-align: center;
    border-right: 3px solid #c9a227;
    min-width: 78px;
  }}
  .cb-kicker {{ font-size: 7.5pt; font-weight: 700; letter-spacing: 0.12em; color: #c9a227; }}
  .cb-digit {{ font-size: 22pt; font-weight: 800; line-height: 1.05; }}
  .cb-info {{ padding: 10px 16px; }}
  .cb-info h2 {{ font-size: 13.5pt; font-weight: 800; color: #ffffff; margin-bottom: 3px; }}
  .cb-meta {{ font-size: 8.4pt; color: #d1fae5; }}

  /* Step Cards (2 per page cleanly) */
  .step-card {{
    margin-bottom: 12px;
    break-inside: avoid;
    page-break-inside: avoid;
  }}
  .step-head {{
    display: flex;
    align-items: center;
    background: #f9fafb;
    border: 1px solid #d1d5db;
    border-top: 2.5px solid #043016;
    border-radius: 3px 3px 0 0;
    overflow: hidden;
  }}
  .step-badge {{
    background: #c9a227;
    color: #043016;
    font-weight: 800;
    font-size: 8.4pt;
    padding: 6px 10px;
    flex-shrink: 0;
  }}
  .step-cap {{
    font-weight: 700;
    font-size: 9.6pt;
    color: #111827;
    padding: 5px 10px;
    flex: 1;
  }}
  .step-act {{
    font-size: 7.8pt;
    font-weight: 700;
    color: #0b5d2d;
    padding: 5px 10px;
    text-align: right;
    flex-shrink: 0;
  }}
  .shot-wrap {{
    border-left: 1px solid #d1d5db;
    border-right: 1px solid #d1d5db;
    padding: 6px;
    background: #ffffff;
    text-align: center;
  }}
  .shot-wrap img {{
    width: 100%;
    max-height: 95mm;
    object-fit: contain;
    display: block;
    margin: 0 auto;
    border: 1px solid #cbd5e1;
  }}
  .proc-box {{
    background: #f4f8f5;
    border: 1px solid #d1d5db;
    border-left: 4px solid #043016;
    padding: 8px 12px;
    font-size: 9.2pt;
    color: #1f2937;
    border-radius: 0 0 3px 3px;
  }}
  .proc-box strong {{ color: #043016; }}

  /* Appendix */
  .checklist {{ padding-left: 18px; margin: 10px 0 18px; }}
  .checklist li {{ margin-bottom: 6px; font-size: 9.6pt; color: #1f2937; }}
  .closing-bar {{
    background: #043016;
    color: #ffffff;
    border-top: 4px solid #c9a227;
    padding: 14px 18px;
    text-align: center;
    border-radius: 4px;
    margin-top: 16px;
  }}
  .closing-bar strong {{ display: block; font-size: 11pt; margin-bottom: 3px; }}
  .closing-bar span {{ font-size: 9pt; color: #c9a227; }}
</style>
</head>
<body>
  <!-- COVER PAGE -->
  <div class="cover-banner">
    <img class="cover-logo" src="{logo_uri}" alt="EMA Logo" />
    <div class="cover-org">
      <div class="rep">REPUBLIC OF ZIMBABWE</div>
      <div class="ema">Environmental Management Agency (EMA)</div>
      <div class="sub">UNCCD PRAIS 4 National Reporting System &bull; SDG Indicator 15.3.1</div>
    </div>
  </div>

  <div class="cover-body">
    <div class="cover-kicker">OFFICIAL OPERATIONAL &amp; FIELD USER MANUAL</div>
    <div class="cover-title">Zimbabwe Land Degradation Neutrality<br/>National Platform &amp; Mobile Field Suite</div>
    <div class="cover-sub">
      Complete Step-by-Step Illustrated User Manual Covering All 10 Operational Modules
      Across the National Web Portal and Offline Android Mobile Field Application
    </div>

    <div class="about-box">
      <h3>ABOUT THIS OPERATIONAL MANUAL</h3>
      <p>{html.escape(MANUAL_ABOUT_TEXT)}</p>
    </div>

    <table class="meta-tbl">
      <tr><td class="k">Document Reference</td><td>EMA-LDN-MAN-2026-V2.0 (Official Print &amp; Digital PDF Edition)</td></tr>
      <tr><td class="k">Custodian Institution</td><td>Environmental Management Agency (EMA), Republic of Zimbabwe</td></tr>
      <tr><td class="k">Reporting Framework</td><td>UNCCD PRAIS 4 | SDG Indicator 15.3.1 | Strategic Objectives SO1–SO5</td></tr>
      <tr><td class="k">Covered Systems</td><td>National LDN Web Platform (17 Workspaces) + Offline Android Mobile App (APK)</td></tr>
      <tr><td class="k">Manual Coverage</td><td>10 Chapters &bull; 74 Illustrated Step-by-Step Procedures &bull; Retina Callouts</td></tr>
      <tr><td class="k">Target Users</td><td>EMA Leadership, Focal Points, Provincial Reviewers, GIS Specialists &amp; District Officers</td></tr>
    </table>
  </div>

  <div class="page-break"></div>

  <!-- CONTENTS & ROLE MATRIX -->
  <h1 class="sec-h">Contents &amp; Operational Chapter Map</h1>
  <p class="lead">
    This manual is organized into ten sequential chapters covering every operational module of the
    Zimbabwe LDN National Platform and Android Mobile Field Suite. Each procedure includes a
    high-resolution close-up screenshot with bold numbered crimson callout circles identifying the
    exact button, tab, menu, or dropdown to operate.
  </p>

  <table class="data-tbl">
    <thead>
      <tr><th>Ch.</th><th>Chapter Title</th><th>Procedures</th><th>Primary Audience</th></tr>
    </thead>
    <tbody>
      {''.join(toc_rows)}
    </tbody>
  </table>

  <h1 class="sec-h" style="margin-top: 14px; font-size: 13.5pt;">Institutional Role &amp; Access Matrix</h1>
  <table class="data-tbl">
    <thead>
      <tr><th>EMA Role</th><th>Key Operational Responsibilities</th><th>Primary Chapters</th></tr>
    </thead>
    <tbody>
      <tr><td class="ch-title" style="color:#043016;">System Administrator</td><td>User provisioning, role assignment, security audit logs, CEID reconciliation, Admin Inbox.</td><td class="muted">All (esp. Ch. 8, 9, 10)</td></tr>
      <tr><td class="ch-title" style="color:#043016;">National Reporting Officer</td><td>PRAIS 4 submission exports, SDG 15.3.1 analytics, final verification locks, dataset approvals.</td><td class="muted">Ch. 1, 2, 6, 7</td></tr>
      <tr><td class="ch-title" style="color:#043016;">GIS Specialist</td><td>Multi-layer spatial analysis, Soil Core &amp; LDN mapping, polygon review, GeoJSON/KML exports.</td><td class="muted">Ch. 3, 4, 6, 7</td></tr>
      <tr><td class="ch-title" style="color:#043016;">District Field Officer</td><td>Offline Android APK field capture (SO1–SO5), GPS &amp; Polygon Walk, web submissions, support tickets.</td><td class="muted">Ch. 2, 5, 9, 10</td></tr>
    </tbody>
  </table>

  <div class="legend-box">
    <strong style="color:#043016;">HOW TO READ VISUAL CALLOUTS:</strong>
    Numbered crimson callout circles (1, 2) highlight the exact button, tab, dropdown, sidebar section,
    or smartphone control referenced in each step. Detail-heavy procedures are zoomed in closely for
    clear legibility both on screen and in printed copies.
  </div>

  <!-- ALL 10 CHAPTERS -->
  {''.join(chapters_html)}

  <!-- APPENDIX -->
  <section class="chapter-section">
    <h1 class="sec-h">Appendix: Field Officer Quick-Start Checklist &amp; Summary</h1>
    <div class="about-box">
      <h3>OPERATIONAL SUMMARY</h3>
      <p>{html.escape(MANUAL_CLOSING_TEXT)}</p>
    </div>

    <h2 style="font-size: 12pt; color: #043016; margin: 14px 0 6px;">District Field Officer Quick-Start Checklist (Android APK)</h2>
    <ol class="checklist">
      {checklist_li}
    </ol>

    <div class="closing-bar">
      <strong>Environmental Management Agency (EMA) — Republic of Zimbabwe</strong>
      <span>Advancing Land Degradation Neutrality (SDG 15.3.1) &amp; UNCCD PRAIS 4 Reporting Nationwide</span>
    </div>
  </section>
</body>
</html>
"""


def main() -> None:
    print("Building HTML source for Print-Ready PDF Manual...", flush=True)
    TEMP_HTML.parent.mkdir(parents=True, exist_ok=True)
    TEMP_HTML.write_text(build_html(), encoding="utf-8")

    OUT_PDF_MAIN.parent.mkdir(parents=True, exist_ok=True)
    OUT_PDF_PUBLIC.parent.mkdir(parents=True, exist_ok=True)
    OUT_PDF_EXPORTS.parent.mkdir(parents=True, exist_ok=True)

    header_tpl = (
        '<div style="width:100%; font-family:Segoe UI,Arial,sans-serif; font-size:7.5pt; '
        'color:#4b5563; padding:0 14mm; display:flex; justify-content:space-between; '
        'border-bottom:0.6pt solid #c9a227; padding-bottom:3px;">'
        '<span style="font-weight:700; color:#043016;">REPUBLIC OF ZIMBABWE | ENVIRONMENTAL MANAGEMENT AGENCY (EMA)</span>'
        '<span>LDN National Platform User Manual</span>'
        '</div>'
    )
    footer_tpl = (
        '<div style="width:100%; font-family:Segoe UI,Arial,sans-serif; font-size:7.5pt; '
        'color:#4b5563; padding:0 14mm; display:flex; justify-content:space-between;">'
        '<span>UNCCD PRAIS 4 Operational &amp; Field User Manual</span>'
        '<span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span>'
        '</div>'
    )

    print("Rendering A4 PDF via Playwright Chromium (Skia)...", flush=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(TEMP_HTML.resolve().as_uri(), wait_until="load")
        page.pdf(
            path=str(OUT_PDF_MAIN),
            format="A4",
            print_background=True,
            display_header_footer=True,
            header_template=header_tpl,
            footer_template=footer_tpl,
            margin={"top": "18mm", "bottom": "16mm", "left": "13mm", "right": "13mm"},
        )
        browser.close()

    shutil.copy2(OUT_PDF_MAIN, OUT_PDF_PUBLIC)
    shutil.copy2(OUT_PDF_MAIN, OUT_PDF_EXPORTS)
    TEMP_HTML.unlink(missing_ok=True)

    # Remove old .docx from public/training so portal serves only the crisp PDF
    old_docx = ROOT_DIR / "public" / "training" / "EMA_Zimbabwe_LDN_Operational_Training_Manual.docx"
    old_docx.unlink(missing_ok=True)

    size_mb = OUT_PDF_MAIN.stat().st_size / (1024 * 1024)
    print(f"\nSUCCESS! Print-Ready PDF Operational Manual generated:")
    print(f"  Primary: {OUT_PDF_MAIN}")
    print(f"  Portal:  {OUT_PDF_PUBLIC}")
    print(f"  Exports: {OUT_PDF_EXPORTS}")
    print(f"  Size:    {size_mb:.2f} MB")


if __name__ == "__main__":
    main()
