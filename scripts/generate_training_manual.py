#!/usr/bin/env python3
"""
Zimbabwe EMA Land Degradation Neutrality (LDN) National Platform
World-Class Microsoft Word (.docx) Operational Training Manual Generator

Generates a publication-grade Word training manual that mirrors the 10-chapter,
74-beat 1080p training video word-for-word:
  - Extracts click-highlighted 1080p screenshots directly from each beat clip
    at the exact moment the cursor, EMA Gold spotlight ring, and click ripple appear.
  - Embeds verbatim spoken training narration paired with exact UI action badges.
  - Styled in institutional EMA Forest Green (#043016) + Gold (#C9A227) FAO/UNCCD
    editorial typography with cover page, chapter map, role matrix, running headers,
    automatic Page X of Y footers, and field officer appendix.

Usage:
  python scripts/generate_training_manual.py
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image, ImageOps
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from training_beats import (  # noqa: E402
    CHAPTER_BEATS,
    INTRO_SPEECH,
    OUTRO_SPEECH,
    Beat,
    ChapterBeats,
)

CLIPS_DIR = ROOT_DIR / "exports" / "training_beats_1080p_build" / "clips"
SHOTS_DIR = ROOT_DIR / "exports" / "manual_screenshots"
EMA_LOGO = ROOT_DIR / "public" / "ema-logo.png"

OUT_DOCX_MAIN = ROOT_DIR / "LDN Database Princeples" / "EMA_Zimbabwe_LDN_Operational_Training_Manual.docx"
OUT_DOCX_EXPORTS = ROOT_DIR / "exports" / "EMA_Zimbabwe_LDN_Operational_Training_Manual.docx"

# Institutional Color Palette (EMA Zimbabwe × FAO × UNCCD PRAIS 4)
HEX_GREEN = "043016"       # Primary EMA Forest Green
HEX_EMERALD = "0B5D2D"     # Accent Emerald
HEX_GOLD = "C9A227"        # Institutional Gold
HEX_DARK = "111827"        # Editorial Ink
HEX_MUTED = "4B5563"       # Secondary Slate
HEX_SAGE_BG = "F4F8F5"     # Soft Sage Callout Fill
HEX_GOLD_BG = "FDF9EC"     # Soft Gold Tint
HEX_LIGHT_GRAY = "F9FAFB"  # Table Zebra
HEX_BORDER = "D1D5DB"      # Hairline Gray Border

RGB_GREEN = RGBColor(0x04, 0x30, 0x16)
RGB_EMERALD = RGBColor(0x0B, 0x5D, 0x2D)
RGB_GOLD = RGBColor(0xC9, 0xA2, 0x27)
RGB_DARK = RGBColor(0x11, 0x18, 0x27)
RGB_MUTED = RGBColor(0x4B, 0x55, 0x63)
RGB_WHITE = RGBColor(0xFF, 0xFF, 0xFF)


CHAPTER_META: Dict[int, Tuple[str, str, str]] = {
    1: ("Country Profile & Navigation Overview", "/national-overview", "All EMA Staff & Leadership"),
    2: ("Submit Data, Metadata & Supporting Reports", "/submit-data", "Provincial Officers & Partners"),
    3: ("Spatial Layers & National GIS Mapping", "/layers", "GIS Specialists & Analysts"),
    4: ("Core Field Datasets (LDN, Soil, Restoration, Drylands, Gallery, Explorer)", "/ldn -> /database", "Field Teams & Soil Scientists"),
    5: ("EMA Zimbabwe Android Mobile Field Suite (SO1–SO5)", "Android APK (Offline)", "District Environmental Officers"),
    6: ("Evidence Registry & Provincial Verification Queue", "/evidence/registry, /verification", "Provincial & National QA Reviewers"),
    7: ("SDG 15.3.1 Analytics & PRAIS 4 Reporting Desk", "/analytics, /reporting-desk", "UNCCD National Focal Point"),
    8: ("Access & Settings, Role Governance & System Admin", "/settings, /admin", "EMA IT Administrators"),
    9: ("Contact Administrator, Helpdesk & Submitted Messages", "/support", "All Users & EMA Helpdesk"),
    10: ("Mobile Field App APK Distribution & Rollout", "/mobile-app", "Provincial IT & District Leads"),
}


# ---------------------------------------------------------------------------
# Screenshot Extraction from 1080p Beat Clips (at Exact Click-Highlight Moment)
# ---------------------------------------------------------------------------

def pick_capture_time(beat: Beat) -> float:
    """Returns the exact timestamp (seconds) in beat_X_Y.mp4 where the highlight/action is clearest."""
    if beat.op in ("click_btn", "click_link", "map_zoom", "click_btn_then_scroll"):
        return 1.85   # Cursor dead-center + EMA Gold spotlight box + double click-ripple active!
    if beat.op == "phone_tap":
        return 2.35   # Cursor dead-center on Android screen button + gold spotlight + tap ripple!
    if beat.op in ("goto", "spotlight_text", "phone_stage"):
        return 1.75   # Spotlight box + ripple glowing cleanly on target
    if beat.op == "sweep_sidebar":
        return 2.80   # Actively spotlighting sidebar link mid-sweep
    if beat.op == "select_cascade":
        return 3.40   # Masvingo -> Bikita selected and highlighted
    if beat.op in ("scroll", "phone_scroll"):
        return 2.60   # Scrolled cleanly into view
    return 1.80


def format_action_pill(beat: Beat) -> str:
    op = beat.op
    t = beat.target
    if op == "goto":
        return f"OPEN PAGE: {t}"
    if op == "click_btn":
        return f"CLICK BUTTON: {t}"
    if op == "click_link":
        return f"CLICK MENU: {t}"
    if op == "click_btn_then_scroll":
        return f"CLICK & SCROLL: {t}"
    if op == "spotlight_text":
        return f"INSPECT: {t}"
    if op == "sweep_sidebar":
        return f"SIDEBAR SECTION: {t.upper()}"
    if op == "select_cascade":
        return f"SELECT CASCADE: {t} -> District"
    if op == "map_zoom":
        return "MAP CONTROL: Zoom In (+)"
    if op == "scroll":
        return "SCROLL PAGE VIEW"
    if op == "phone_stage":
        return "ANDROID APP: Home Screen"
    if op == "phone_tap":
        return f"ANDROID TAP: {t}"
    if op == "phone_scroll":
        return "ANDROID SCROLL FORM"
    return "DEMONSTRATION"


def extract_all_screenshots() -> Dict[str, Path]:
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    results: Dict[str, Path] = {}
    total = sum(len(ch.beats) for ch in CHAPTER_BEATS)
    done = 0

    print(f"[1/2] Extracting {total} click-highlighted screenshots from 1080p beat clips...", flush=True)
    for ch in CHAPTER_BEATS:
        for beat in ch.beats:
            safe_id = beat.beat_id.replace(".", "_")
            clip_path = CLIPS_DIR / f"beat_{safe_id}.mp4"
            raw_png = SHOTS_DIR / f"raw_{safe_id}.png"
            framed_jpg = SHOTS_DIR / f"shot_{safe_id}.jpg"

            if not clip_path.exists():
                raise FileNotFoundError(f"Missing beat clip: {clip_path}")

            ts = pick_capture_time(beat)
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-ss", f"{ts:.2f}",
                    "-i", str(clip_path),
                    "-frames:v", "1",
                    str(raw_png),
                ],
                check=True,
            )

            # Downscale smoothly to razor-sharp 1440x810 and add crisp 2px institutional border
            with Image.open(raw_png) as img:
                img = img.convert("RGB")
                img = img.resize((1440, 810), Image.Resampling.LANCZOS)
                framed = ImageOps.expand(img, border=2, fill="#CBD5E1")
                framed.save(framed_jpg, "JPEG", quality=92, optimize=True)
            raw_png.unlink(missing_ok=True)

            results[beat.beat_id] = framed_jpg
            done += 1

    print(f"      Extracted and framed {done} screenshots cleanly.", flush=True)
    return results


# ---------------------------------------------------------------------------
# python-docx XML Styling Helpers
# ---------------------------------------------------------------------------

def set_cell_bg(cell, hex_color: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=100, bottom=100, left=140, right=140) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_borders(cell, **kwargs) -> None:
    """kwargs: top/bottom/left/right = (val, sz, color)"""
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        if edge in kwargs:
            val, sz, color = kwargs[edge]
            el = OxmlElement(f"w:{edge}")
            el.set(qn("w:val"), val)
            el.set(qn("w:sz"), str(sz))
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), color)
            tcBorders.append(el)
    tcPr.append(tcBorders)


def set_table_borders_none(table) -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)


def set_table_width(table, inches: float) -> None:
    tblPr = table._tbl.tblPr
    tblW = OxmlElement("w:tblW")
    tblW.set(qn("w:w"), str(int(inches * 1440)))
    tblW.set(qn("w:type"), "dxa")
    tblPr.append(tblW)


def add_page_number_field(run) -> None:
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def add_numpages_field(run) -> None:
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> NUMPAGES </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def add_para_bottom_border(paragraph, color=HEX_GOLD, sz="12") -> None:
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="{sz}" w:space="4" w:color="{color}"/></w:pBdr>'
    )
    pPr.append(pBdr)


def prevent_row_split(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


# ---------------------------------------------------------------------------
# Document Builders
# ---------------------------------------------------------------------------

def configure_document() -> Document:
    doc = Document()
    section = doc.sections[0]
    section.orientation = WD_ORIENT.PORTRAIT
    section.page_width = Inches(8.27)     # A4 Portrait
    section.page_height = Inches(11.69)
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)
    section.different_first_page_header_footer = True

    # Base Normal style
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGB_DARK
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.18

    # Running Header (pages 2+)
    header = section.header
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hrun1 = hp.add_run("REPUBLIC OF ZIMBABWE  |  ENVIRONMENTAL MANAGEMENT AGENCY (EMA)   ")
    hrun1.font.name = "Calibri"
    hrun1.font.size = Pt(8.5)
    hrun1.font.bold = True
    hrun1.font.color.rgb = RGB_GREEN
    hrun2 = hp.add_run("LDN National Platform Training Manual")
    hrun2.font.name = "Calibri"
    hrun2.font.size = Pt(8.5)
    hrun2.font.color.rgb = RGB_MUTED
    add_para_bottom_border(hp, color=HEX_GOLD, sz="8")

    # Running Footer (pages 2+)
    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fr1 = fp.add_run("UNCCD PRAIS 4 Operational Training Manual (Companion to 10-Chapter Video)   |   Page ")
    fr1.font.name = "Calibri"
    fr1.font.size = Pt(8.5)
    fr1.font.color.rgb = RGB_MUTED
    fr_pg = fp.add_run()
    fr_pg.font.name = "Calibri"
    fr_pg.font.size = Pt(8.5)
    fr_pg.font.bold = True
    fr_pg.font.color.rgb = RGB_GREEN
    add_page_number_field(fr_pg)
    fr2 = fp.add_run(" of ")
    fr2.font.name = "Calibri"
    fr2.font.size = Pt(8.5)
    fr2.font.color.rgb = RGB_MUTED
    fr_tot = fp.add_run()
    fr_tot.font.name = "Calibri"
    fr_tot.font.size = Pt(8.5)
    fr_tot.font.bold = True
    fr_tot.font.color.rgb = RGB_GREEN
    add_numpages_field(fr_tot)

    return doc


def build_cover_page(doc: Document) -> None:
    # Top Forest Green Institutional Banner
    banner = doc.add_table(rows=1, cols=2)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_none(banner)
    set_table_width(banner, 6.77)

    c_logo, c_text = banner.rows[0].cells
    c_logo.width = Inches(1.25)
    c_text.width = Inches(5.52)
    for c in (c_logo, c_text):
        set_cell_bg(c, HEX_GREEN)
        set_cell_margins(c, top=220, bottom=220, left=180, right=180)
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_borders(c, bottom=("single", 24, HEX_GOLD))

    p_logo = c_logo.paragraphs[0]
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if EMA_LOGO.exists():
        p_logo.add_run().add_picture(str(EMA_LOGO), width=Inches(0.92))

    p_org = c_text.paragraphs[0]
    p_org.paragraph_format.space_after = Pt(2)
    r_rep = p_org.add_run("REPUBLIC OF ZIMBABWE\n")
    r_rep.font.size = Pt(10)
    r_rep.font.bold = True
    r_rep.font.color.rgb = RGB_GOLD

    r_ema = p_org.add_run("Environmental Management Agency (EMA)\n")
    r_ema.font.size = Pt(16)
    r_ema.font.bold = True
    r_ema.font.color.rgb = RGB_WHITE

    r_unccd = p_org.add_run("UNCCD PRAIS 4 National Reporting System  •  SDG Indicator 15.3.1")
    r_unccd.font.size = Pt(9.5)
    r_unccd.font.color.rgb = RGBColor(0xD1, 0xFA, 0xE5)

    # Generous vertical breathing space
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(34)
    sp.paragraph_format.space_after = Pt(6)
    rk = sp.add_run("OFFICIAL OPERATIONAL & FIELD TRAINING MANUAL")
    rk.font.size = Pt(11)
    rk.font.bold = True
    rk.font.color.rgb = RGB_EMERALD

    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_after = Pt(10)
    rt = p_title.add_run("Zimbabwe Land Degradation Neutrality\nNational Platform & Mobile Field Suite")
    rt.font.size = Pt(28)
    rt.font.bold = True
    rt.font.color.rgb = RGB_GREEN

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(18)
    add_para_bottom_border(p_sub, color=HEX_GOLD, sz="18")
    rs = p_sub.add_run(
        "Complete Step-by-Step Illustrated User Guide with Click-Highlighted 1080p Screenshots "
        "and Verbatim Video Training Narration Across All 10 Operational Chapters (Web Portal + Android APK)"
    )
    rs.font.size = Pt(12.5)
    rs.font.color.rgb = RGB_MUTED

    # Cover Executive Summary Callout
    intro_box = doc.add_table(rows=1, cols=1)
    intro_box.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_none(intro_box)
    set_table_width(intro_box, 6.77)
    ic = intro_box.rows[0].cells[0]
    set_cell_bg(ic, HEX_SAGE_BG)
    set_cell_margins(ic, top=160, bottom=160, left=220, right=200)
    set_cell_borders(ic, left=("single", 24, HEX_GREEN), top=("single", 4, HEX_BORDER), right=("single", 4, HEX_BORDER), bottom=("single", 4, HEX_BORDER))

    ip = ic.paragraphs[0]
    ip.paragraph_format.space_after = Pt(4)
    ir1 = ip.add_run("COMPANION GUIDE TO THE 10-CHAPTER TRAINING VIDEO\n")
    ir1.font.size = Pt(9.5)
    ir1.font.bold = True
    ir1.font.color.rgb = RGB_GREEN
    ir2 = ip.add_run(INTRO_SPEECH)
    ir2.font.size = Pt(10.5)
    ir2.font.color.rgb = RGB_DARK

    # Spacer
    doc.add_paragraph().paragraph_format.space_before = Pt(20)

    # Document Control Metadata Table
    meta = doc.add_table(rows=6, cols=2)
    meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_none(meta)
    set_table_width(meta, 6.77)

    meta_rows = [
        ("Document Reference", "EMA-LDN-MAN-2026-V2  (Companion to EMA_LDN_Synced_Master_1080p.mp4)"),
        ("Custodian Agency", "Environmental Management Agency (EMA), Republic of Zimbabwe"),
        ("Reporting Alignment", "UNCCD PRAIS 4  |  SDG Indicator 15.3.1  |  Strategic Objectives SO1–SO5"),
        ("Covered Platforms", "National LDN Web Portal (17 Workspaces) + Offline Android Mobile App (APK)"),
        ("Training Structure", "10 Chapters  •  74 Illustrated Click-Highlighted Steps  •  Verbatim Narration"),
        ("Target Audience", "EMA Leadership, Focal Points, Provincial Reviewers, GIS Specialists & District Officers"),
    ]
    for idx, (k, v) in enumerate(meta_rows):
        row = meta.rows[idx]
        prevent_row_split(row)
        c0, c1 = row.cells
        c0.width = Inches(2.05)
        c1.width = Inches(4.72)
        bg = HEX_LIGHT_GRAY if idx % 2 == 0 else "FFFFFF"
        set_cell_bg(c0, bg)
        set_cell_bg(c1, bg)
        set_cell_margins(c0, top=90, bottom=90, left=140, right=120)
        set_cell_margins(c1, top=90, bottom=90, left=140, right=120)
        set_cell_borders(c0, bottom=("single", 4, HEX_BORDER), top=("single", 4, HEX_BORDER))
        set_cell_borders(c1, bottom=("single", 4, HEX_BORDER), top=("single", 4, HEX_BORDER))

        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(0)
        rk0 = p0.add_run(k)
        rk0.font.bold = True
        rk0.font.size = Pt(9.5)
        rk0.font.color.rgb = RGB_GREEN

        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(0)
        rv1 = p1.add_run(v)
        rv1.font.size = Pt(9.5)
        rv1.font.color.rgb = RGB_DARK

    doc.add_page_break()


def build_overview_and_toc_page(doc: Document) -> None:
    h = doc.add_paragraph()
    h.paragraph_format.space_after = Pt(8)
    add_para_bottom_border(h, color=HEX_GOLD, sz="12")
    rh = h.add_run("Training Curriculum & Chapter Map")
    rh.font.size = Pt(18)
    rh.font.bold = True
    rh.font.color.rgb = RGB_GREEN

    p_intro = doc.add_paragraph(
        "Every chapter and numbered step in this manual corresponds directly to the official "
        "1080p Beat-Synced Training Video (EMA_LDN_Synced_Master_1080p.mp4). Golden spotlight boxes "
        "and circular click ripples inside each screenshot indicate the exact button, tab, dropdown, "
        "or smartphone control referenced in the narration text below it."
    )
    p_intro.paragraph_format.space_after = Pt(10)

    # 10-Chapter Map Table
    tbl = doc.add_table(rows=11, cols=4)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_none(tbl)
    set_table_width(tbl, 6.77)

    headers = [("Ch.", 0.55), ("Chapter Title", 2.72), ("Steps", 0.90), ("Primary Audience", 2.60)]
    hdr_row = tbl.rows[0]
    prevent_row_split(hdr_row)
    for idx, (title, w) in enumerate(headers):
        cell = hdr_row.cells[idx]
        cell.width = Inches(w)
        set_cell_bg(cell, HEX_GREEN)
        set_cell_margins(cell, top=100, bottom=100, left=100, right=100)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(title)
        r.font.bold = True
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGB_WHITE

    for r_idx, ch in enumerate(CHAPTER_BEATS, start=1):
        row = tbl.rows[r_idx]
        prevent_row_split(row)
        title, _route, audience = CHAPTER_META[ch.index]
        step_range = f"{ch.beats[0].beat_id} – {ch.beats[-1].beat_id}"
        vals = [f"{ch.index:02d}", title, step_range, audience]
        bg = HEX_LIGHT_GRAY if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(vals):
            cell = row.cells[c_idx]
            cell.width = Inches(headers[c_idx][1])
            set_cell_bg(cell, bg)
            set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
            set_cell_borders(cell, bottom=("single", 4, HEX_BORDER))
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.size = Pt(9.2)
            if c_idx == 0:
                r.font.bold = True
                r.font.color.rgb = RGB_GREEN
            elif c_idx == 1:
                r.font.bold = True
                r.font.color.rgb = RGB_DARK
            else:
                r.font.color.rgb = RGB_MUTED

    # Role-Based Access Matrix
    h2 = doc.add_paragraph()
    h2.paragraph_format.space_before = Pt(18)
    h2.paragraph_format.space_after = Pt(8)
    add_para_bottom_border(h2, color=HEX_GOLD, sz="12")
    rh2 = h2.add_run("Institutional Role & Access Matrix")
    rh2.font.size = Pt(15)
    rh2.font.bold = True
    rh2.font.color.rgb = RGB_GREEN

    rtbl = doc.add_table(rows=5, cols=3)
    rtbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_none(rtbl)
    set_table_width(rtbl, 6.77)

    rheaders = [("EMA Role", 1.85), ("Key Responsibilities", 3.22), ("Primary Chapters", 1.70)]
    for idx, (title, w) in enumerate(rheaders):
        cell = rtbl.rows[0].cells[idx]
        cell.width = Inches(w)
        set_cell_bg(cell, HEX_EMERALD)
        set_cell_margins(cell, top=90, bottom=90, left=100, right=100)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(title)
        r.font.bold = True
        r.font.size = Pt(9.2)
        r.font.color.rgb = RGB_WHITE

    roles = [
        ("System Administrator", "User provisioning, role assignment, security audit logs, CEID reconciliation, Admin Inbox.", "All (esp. Ch. 8, 9, 10)"),
        ("National Reporting Officer", "PRAIS 4 submission exports, SDG 15.3.1 analytics, final verification locks, dataset approvals.", "Ch. 1, 2, 6, 7"),
        ("GIS Specialist", "Multi-layer spatial analysis, Soil Core & LDN mapping, polygon review, GeoJSON/KML exports.", "Ch. 3, 4, 6, 7"),
        ("District Field Officer", "Offline Android APK field capture (SO1–SO5), GPS & Polygon Walk, web submissions, support tickets.", "Ch. 2, 5, 9, 10"),
    ]
    for r_idx, (role, resp, chs) in enumerate(roles, start=1):
        row = rtbl.rows[r_idx]
        prevent_row_split(row)
        bg = HEX_LIGHT_GRAY if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate((role, resp, chs)):
            cell = row.cells[c_idx]
            cell.width = Inches(rheaders[c_idx][1])
            set_cell_bg(cell, bg)
            set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
            set_cell_borders(cell, bottom=("single", 4, HEX_BORDER))
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.size = Pt(9.2)
            if c_idx == 0:
                r.font.bold = True
                r.font.color.rgb = RGB_GREEN

    # Visual Legend Callout
    leg = doc.add_table(rows=1, cols=1)
    leg.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_none(leg)
    set_table_width(leg, 6.77)
    lc = leg.rows[0].cells[0]
    set_cell_bg(lc, HEX_GOLD_BG)
    set_cell_margins(lc, top=120, bottom=120, left=180, right=180)
    set_cell_borders(lc, left=("single", 24, HEX_GOLD), top=("single", 4, HEX_BORDER), right=("single", 4, HEX_BORDER), bottom=("single", 4, HEX_BORDER))
    lp = lc.paragraphs[0]
    lp.paragraph_format.space_after = Pt(0)
    lr1 = lp.add_run("HOW TO READ SCREENSHOT HIGHLIGHTS:  ")
    lr1.font.bold = True
    lr1.font.size = Pt(9.5)
    lr1.font.color.rgb = RGB_GREEN
    lr2 = lp.add_run(
        "Each screenshot shows (1) the white-and-green training pointer cursor, (2) a glowing EMA Gold "
        "spotlight box around the exact target control, (3) expanding click ripples at the click point, "
        "and (4) a bottom-left dark-green Step Caption Bar matching the manual heading."
    )
    lr2.font.size = Pt(9.5)
    lr2.font.color.rgb = RGB_DARK


def build_chapter(doc: Document, ch: ChapterBeats, shots: Dict[str, Path]) -> None:
    doc.add_page_break()
    ch_title, ch_route, ch_audience = CHAPTER_META[ch.index]

    # Chapter Banner Table
    banner = doc.add_table(rows=1, cols=2)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_none(banner)
    set_table_width(banner, 6.77)

    c_num, c_info = banner.rows[0].cells
    c_num.width = Inches(1.15)
    c_info.width = Inches(5.62)
    set_cell_bg(c_num, HEX_GREEN)
    set_cell_bg(c_info, HEX_GREEN)
    set_cell_margins(c_num, top=160, bottom=160, left=140, right=100)
    set_cell_margins(c_info, top=160, bottom=160, left=140, right=160)
    c_num.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c_info.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    set_cell_borders(c_num, right=("single", 18, HEX_GOLD), bottom=("single", 18, HEX_GOLD))
    set_cell_borders(c_info, bottom=("single", 18, HEX_GOLD))

    p_num = c_num.paragraphs[0]
    p_num.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_num.paragraph_format.space_after = Pt(0)
    r_ch_lbl = p_num.add_run("CHAPTER\n")
    r_ch_lbl.font.size = Pt(8.5)
    r_ch_lbl.font.bold = True
    r_ch_lbl.font.color.rgb = RGB_GOLD
    r_ch_num = p_num.add_run(f"{ch.index:02d}")
    r_ch_num.font.size = Pt(28)
    r_ch_num.font.bold = True
    r_ch_num.font.color.rgb = RGB_WHITE

    p_info = c_info.paragraphs[0]
    p_info.paragraph_format.space_after = Pt(0)
    r_t = p_info.add_run(f"{ch_title}\n")
    r_t.font.size = Pt(15.5)
    r_t.font.bold = True
    r_t.font.color.rgb = RGB_WHITE
    r_m = p_info.add_run(f"Workspace: {ch_route}   |   Audience: {ch_audience}   |   {len(ch.beats)} Steps")
    r_m.font.size = Pt(9)
    r_m.font.color.rgb = RGBColor(0xD1, 0xFA, 0xE5)

    doc.add_paragraph().paragraph_format.space_after = Pt(4)

    # Render each atomic Beat cleanly
    for idx, beat in enumerate(ch.beats):
        # Put 2 steps cleanly per page when space allows; avoid awkward splits
        # Step Header Bar
        st_hdr = doc.add_table(rows=1, cols=3)
        st_hdr.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders_none(st_hdr)
        set_table_width(st_hdr, 6.77)
        prevent_row_split(st_hdr.rows[0])

        c_id, c_cap, c_act = st_hdr.rows[0].cells
        c_id.width = Inches(0.92)
        c_cap.width = Inches(3.80)
        c_act.width = Inches(2.05)

        set_cell_bg(c_id, HEX_GOLD)
        set_cell_bg(c_cap, HEX_LIGHT_GRAY)
        set_cell_bg(c_act, HEX_LIGHT_GRAY)
        for c in (c_id, c_cap, c_act):
            set_cell_margins(c, top=70, bottom=70, left=95, right=95)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_borders(c, top=("single", 6, HEX_GREEN), bottom=("single", 4, HEX_BORDER))

        p_id = c_id.paragraphs[0]
        p_id.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_id.paragraph_format.space_after = Pt(0)
        p_id.paragraph_format.keep_with_next = True
        r_id = p_id.add_run(f"STEP {beat.beat_id}")
        r_id.font.size = Pt(9)
        r_id.font.bold = True
        r_id.font.color.rgb = RGB_GREEN

        p_cap = c_cap.paragraphs[0]
        p_cap.paragraph_format.space_after = Pt(0)
        p_cap.paragraph_format.keep_with_next = True
        r_cap = p_cap.add_run(beat.caption)
        r_cap.font.size = Pt(10.5)
        r_cap.font.bold = True
        r_cap.font.color.rgb = RGB_DARK

        p_act = c_act.paragraphs[0]
        p_act.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_act.paragraph_format.space_after = Pt(0)
        p_act.paragraph_format.keep_with_next = True
        r_act = p_act.add_run(format_action_pill(beat))
        r_act.font.size = Pt(8)
        r_act.font.bold = True
        r_act.font.color.rgb = RGB_EMERALD

        # Click-Highlighted 1080p Screenshot
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(5)
        p_img.paragraph_format.space_after = Pt(4)
        p_img.paragraph_format.keep_with_next = True
        shot_path = shots[beat.beat_id]
        p_img.add_run().add_picture(str(shot_path), width=Inches(6.45))

        # Verbatim Video Narration Box
        nar_tbl = doc.add_table(rows=1, cols=1)
        nar_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders_none(nar_tbl)
        set_table_width(nar_tbl, 6.77)
        prevent_row_split(nar_tbl.rows[0])

        nc = nar_tbl.rows[0].cells[0]
        set_cell_bg(nc, HEX_SAGE_BG)
        set_cell_margins(nc, top=95, bottom=95, left=160, right=140)
        set_cell_borders(
            nc,
            left=("single", 18, HEX_GREEN),
            top=("single", 4, HEX_BORDER),
            right=("single", 4, HEX_BORDER),
            bottom=("single", 4, HEX_BORDER),
        )

        np = nc.paragraphs[0]
        np.paragraph_format.space_after = Pt(0)
        rn_lbl = np.add_run("Trainer Narration:  ")
        rn_lbl.font.bold = True
        rn_lbl.font.size = Pt(9.5)
        rn_lbl.font.color.rgb = RGB_GREEN

        rn_txt = np.add_run(beat.speech)
        rn_txt.font.size = Pt(10)
        rn_txt.font.color.rgb = RGB_DARK

        # Clean spacing after each step; page break after every 2nd step so every page has
        # 2 perfectly balanced illustrated training steps with zero cramped overflow!
        if idx % 2 == 1 and idx < len(ch.beats) - 1:
            doc.add_page_break()
        else:
            sp = doc.add_paragraph()
            sp.paragraph_format.space_before = Pt(6)
            sp.paragraph_format.space_after = Pt(4)


def build_appendix_page(doc: Document) -> None:
    doc.add_page_break()

    h = doc.add_paragraph()
    h.paragraph_format.space_after = Pt(8)
    add_para_bottom_border(h, color=HEX_GOLD, sz="12")
    rh = h.add_run("Appendix: Field Officer Rollout Checklist & Conclusion")
    rh.font.size = Pt(18)
    rh.font.bold = True
    rh.font.color.rgb = RGB_GREEN

    # Closing Narration Box
    close_tbl = doc.add_table(rows=1, cols=1)
    close_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_none(close_tbl)
    set_table_width(close_tbl, 6.77)
    cc = close_tbl.rows[0].cells[0]
    set_cell_bg(cc, HEX_SAGE_BG)
    set_cell_margins(cc, top=140, bottom=140, left=200, right=180)
    set_cell_borders(cc, left=("single", 24, HEX_GREEN), top=("single", 4, HEX_BORDER), right=("single", 4, HEX_BORDER), bottom=("single", 4, HEX_BORDER))
    cp = cc.paragraphs[0]
    cp.paragraph_format.space_after = Pt(0)
    cr1 = cp.add_run("TRAINING SUMMARY (VIDEO OUTRO)\n")
    cr1.font.bold = True
    cr1.font.size = Pt(9.5)
    cr1.font.color.rgb = RGB_GREEN
    cr2 = cp.add_run(OUTRO_SPEECH)
    cr2.font.size = Pt(10.5)
    cr2.font.color.rgb = RGB_DARK

    h2 = doc.add_paragraph()
    h2.paragraph_format.space_before = Pt(16)
    h2.paragraph_format.space_after = Pt(6)
    r2 = h2.add_run("District Field Officer Quick-Start Checklist (Android APK)")
    r2.font.size = Pt(13.5)
    r2.font.bold = True
    r2.font.color.rgb = RGB_GREEN

    checklist = [
        "1. Open Mobile Field App (/mobile-app) on your Android 10+ tablet or smartphone and tap Download Android APK (32 MB).",
        "2. Allow installation from your browser when prompted, install EMA LDN Field, and verify the official EMA crest icon appears on your home screen.",
        "3. Open the app while connected to Wi-Fi or 4G, tap Set Officer Profile, and save your Name, Province, District, and Station.",
        "4. In remote wards without signal, open any of the 5 modules (Land Cover & Degradation, Soil Core & Lab SOC, Degradation Pressures, Restoration & Bright Spots, or Drylands & ILUP).",
        "5. Choose Point GPS for single sampling sites or Polygon Walk to trace gully/woodlot perimeters with live geodesic hectare calculation.",
        "6. For soil cores, always record both the physical Sample Bag Tag and EMA Laboratory Reference ID.",
        "7. Tap Save Observation to store safely in the local offline queue. Once back in network coverage, open the Queue tab and tap Sync to upload to the EMA National Portal.",
        "8. If you encounter any login, dataset, or APK issue, use Contact Admin & Help (/support) in the web portal to log a tracked support inquiry.",
    ]
    for item in checklist:
        p = doc.add_paragraph(item)
        p.paragraph_format.left_indent = Inches(0.2)
        p.paragraph_format.space_after = Pt(5)

    # Institutional Sign-off Banner
    doc.add_paragraph().paragraph_format.space_before = Pt(14)
    end_tbl = doc.add_table(rows=1, cols=1)
    end_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_none(end_tbl)
    set_table_width(end_tbl, 6.77)
    ec = end_tbl.rows[0].cells[0]
    set_cell_bg(ec, HEX_GREEN)
    set_cell_margins(ec, top=140, bottom=140, left=180, right=180)
    set_cell_borders(ec, top=("single", 18, HEX_GOLD))
    ep = ec.paragraphs[0]
    ep.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ep.paragraph_format.space_after = Pt(0)
    er1 = ep.add_run("Environmental Management Agency (EMA) — Republic of Zimbabwe\n")
    er1.font.bold = True
    er1.font.size = Pt(11.5)
    er1.font.color.rgb = RGB_WHITE
    er2 = ep.add_run("Advancing Land Degradation Neutrality (SDG 15.3.1) & UNCCD PRAIS 4 Reporting Nationwide")
    er2.font.size = Pt(9.5)
    er2.font.color.rgb = RGB_GOLD


def main() -> None:
    shots = extract_all_screenshots()

    print("[2/2] Assembling Word (.docx) Operational Training Manual...", flush=True)
    doc = configure_document()
    build_cover_page(doc)
    build_overview_and_toc_page(doc)

    for ch in CHAPTER_BEATS:
        build_chapter(doc, ch, shots)

    build_appendix_page(doc)

    OUT_DOCX_MAIN.parent.mkdir(parents=True, exist_ok=True)
    OUT_DOCX_EXPORTS.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX_MAIN))
    shutil.copy2(OUT_DOCX_MAIN, OUT_DOCX_EXPORTS)

    size_mb = OUT_DOCX_MAIN.stat().st_size / (1024 * 1024)
    print(f"\nSUCCESS! World-class Word Training Manual generated:")
    print(f"  Primary: {OUT_DOCX_MAIN}")
    print(f"  Copy:    {OUT_DOCX_EXPORTS}")
    print(f"  Size:    {size_mb:.2f} MB  (10 Chapters, 74 Click-Highlighted Screenshots)")


if __name__ == "__main__":
    main()
