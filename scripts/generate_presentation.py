#!/usr/bin/env python3
"""
Zimbabwe EMA Land Degradation Neutrality (LDN) National Platform
Executive & Operational PowerPoint Presentation Generator (.pptx)

Creates a boardroom-ready 16-slide Widescreen (16:9) PowerPoint presentation
aligned with the EMA Zimbabwe × FAO × UNCCD PRAIS 4 institutional identity:
  - Uses crisp 2x Retina close-up circled screenshots from exports/manual_retina_shots/
  - Clean typography, native KPI cards, architecture flow diagram, RBAC matrix,
    Android smartphone showcases, and full presenter speaker notes on every slide.

Usage:
  python scripts/generate_presentation.py
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import List, Optional, Tuple

from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent
SHOTS_DIR = ROOT_DIR / "exports" / "manual_retina_shots"
EMA_LOGO = ROOT_DIR / "public" / "ema-logo.png"

OUT_PPTX_MAIN = ROOT_DIR / "LDN Database Princeples" / "EMA_Zimbabwe_LDN_Platform_Presentation.pptx"
OUT_PPTX_EXPORTS = ROOT_DIR / "exports" / "EMA_Zimbabwe_LDN_Platform_Presentation.pptx"
CIRCULAR_LOGO_PATH = ROOT_DIR / "exports" / "ema_logo_circle.png"


def make_circular_ema_logo() -> Optional[Path]:
    """Renders public/ema-logo.png into a crisp anti-aliased circular PNG with transparent corners & gold border."""
    if not EMA_LOGO.exists():
        return None
    CIRCULAR_LOGO_PATH.parent.mkdir(parents=True, exist_ok=True)
    size = 640
    # 2x supersampling for razor-sharp anti-aliased circle edge
    ss = size * 2
    canvas = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    # Outer gold ring + white circular mat
    draw.ellipse([0, 0, ss - 1, ss - 1], fill=(201, 162, 39, 255))
    ring_w = 24
    draw.ellipse([ring_w, ring_w, ss - 1 - ring_w, ss - 1 - ring_w], fill=(255, 255, 255, 255))

    # Fit EMA logo cleanly inside inner white circle (trim whitespace & upscale smoothly)
    inner_pad = ring_w + 56
    inner_size = ss - inner_pad * 2
    with Image.open(EMA_LOGO) as src:
        logo = src.convert("RGBA")
        # Trim outer near-white border so the circular EMA seal fills the badge generously
        bg = Image.new("RGBA", logo.size, (255, 255, 255, 255))
        from PIL import ImageChops
        diff = ImageChops.difference(logo.convert("RGB"), bg.convert("RGB"))
        bbox = diff.getbbox()
        if bbox:
            logo = logo.crop(bbox)
        scale = min(inner_size / logo.width, inner_size / logo.height)
        new_w = max(1, int(round(logo.width * scale)))
        new_h = max(1, int(round(logo.height * scale)))
        logo = logo.resize((new_w, new_h), Image.Resampling.LANCZOS)

    lx = (ss - logo.width) // 2
    ly = (ss - logo.height) // 2
    # Fill inner layer with SOLID PURE WHITE so zero dark-green slivers appear inside the gold ring
    logo_layer = Image.new("RGBA", (ss, ss), (255, 255, 255, 255))
    logo_layer.paste(logo, (lx, ly), logo)

    mask = Image.new("L", (ss, ss), 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.ellipse([ring_w, ring_w, ss - 1 - ring_w, ss - 1 - ring_w], fill=255)
    canvas.paste(logo_layer, (0, 0), mask)

    final = canvas.resize((size, size), Image.Resampling.LANCZOS)
    final.save(CIRCULAR_LOGO_PATH, "PNG")
    return CIRCULAR_LOGO_PATH

# Institutional Color Palette
C_GREEN = RGBColor(0x04, 0x30, 0x16)       # EMA Forest Green
C_EMERALD = RGBColor(0x0B, 0x5D, 0x2D)     # Accent Emerald
C_GOLD = RGBColor(0xC9, 0xA2, 0x27)        # Institutional Gold
C_INK = RGBColor(0x11, 0x18, 0x27)         # Dark Charcoal Ink
C_MUTED = RGBColor(0x4B, 0x55, 0x63)       # Secondary Slate
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_BG_SOFT = RGBColor(0xF6, 0xF9, 0xF7)     # Soft Sage Canvas
C_CARD_BG = RGBColor(0xF9, 0xFA, 0xFB)     # Subtle Card Fill
C_MINT = RGBColor(0xD1, 0xFA, 0xE5)        # Light Mint on Dark Green
C_BORDER = RGBColor(0xD1, 0xD5, 0xDB)      # Hairline Border
C_CRIMSON = RGBColor(0xC8, 0x1E, 0x1E)     # Callout Highlight Red

FONT_HEAD = "Segoe UI"
FONT_BODY = "Calibri"


# ---------------------------------------------------------------------------
# Slide Layout & Component Helpers
# ---------------------------------------------------------------------------

def set_slide_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, left, top, width, height, fill_color: RGBColor, line_color: Optional[RGBColor] = None, line_pt: float = 1.0):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(line_pt)
    else:
        shape.line.fill.background()
    return shape


def add_round_rect(slide, left, top, width, height, fill_color: RGBColor, line_color: Optional[RGBColor] = None, line_pt: float = 1.0):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.adjustments[0] = 0.06
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(line_pt)
    else:
        shape.line.fill.background()
    return shape


def add_textbox(
    slide, left, top, width, height, text: str,
    font_name: str = FONT_BODY, font_size: float = 14,
    bold: bool = False, color: RGBColor = C_INK,
    align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = font_name
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.color.rgb = color
    return tb


def add_bullets(
    slide, left, top, width, height, items: List[Tuple[str, str]],
    font_size: float = 13.5, space_after: float = 10,
):
    """Adds clean institutional bullet points with bold lead-in phrases (zero messy symbols)."""
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.18

        r_dot = p.add_run()
        r_dot.text = "▪  "
        r_dot.font.name = FONT_BODY
        r_dot.font.size = Pt(font_size)
        r_dot.font.bold = True
        r_dot.font.color.rgb = C_GOLD

        if lead:
            r_lead = p.add_run()
            r_lead.text = lead + " "
            r_lead.font.name = FONT_BODY
            r_lead.font.size = Pt(font_size)
            r_lead.font.bold = True
            r_lead.font.color.rgb = C_GREEN

        r_body = p.add_run()
        r_body.text = body
        r_body.font.name = FONT_BODY
        r_body.font.size = Pt(font_size)
        r_body.font.color.rgb = C_INK
    return tb


def add_picture_fit(slide, img_path: Path, left: float, top: float, max_w: float, max_h: float, border: bool = True):
    """Places an image preserving its exact native aspect ratio centered inside (max_w x max_h)."""
    if not img_path.exists():
        return None
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    box_ratio = max_w / max_h
    if ratio > box_ratio:
        w = max_w
        h = w / ratio
    else:
        h = max_h
        w = h * ratio
    x = left + (max_w - w) / 2.0
    y = top + (max_h - h) / 2.0

    if border:
        add_rect(slide, x - 0.04, y - 0.04, w + 0.08, h + 0.08, C_WHITE, line_color=C_BORDER, line_pt=1.0)
    return slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def set_notes(slide, notes_text: str) -> None:
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = notes_text


def add_content_chrome(slide, kicker: str, title: str, slide_num: int, total_slides: int, route_badge: str = "") -> None:
    """Adds clean institutional top bar, kicker, title, gold divider, and running footer."""
    set_slide_bg(slide, C_WHITE)

    # Top thin EMA Forest Green accent bar + Gold underline
    add_rect(slide, 0, 0, 13.333, 0.12, C_GREEN)
    add_rect(slide, 0, 0.12, 13.333, 0.04, C_GOLD)

    # Kicker
    add_textbox(slide, 0.60, 0.28, 8.5, 0.28, kicker.upper(), font_name=FONT_HEAD, font_size=10.5, bold=True, color=C_EMERALD)

    # Route pill top-right
    if route_badge:
        pill = add_round_rect(slide, 9.75, 0.28, 2.98, 0.34, C_BG_SOFT, line_color=C_BORDER, line_pt=0.75)
        tf = pill.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = route_badge
        r.font.name = "Consolas"
        r.font.size = Pt(9.5)
        r.font.bold = True
        r.font.color.rgb = C_GREEN

    # Main Title
    add_textbox(slide, 0.60, 0.56, 12.1, 0.52, title, font_name=FONT_HEAD, font_size=24, bold=True, color=C_GREEN)
    # Hairline rule
    add_rect(slide, 0.60, 1.14, 12.13, 0.02, C_BORDER)

    # Running Footer
    add_rect(slide, 0.60, 7.05, 12.13, 0.015, C_BORDER)
    add_textbox(
        slide, 0.60, 7.10, 9.5, 0.28,
        "Republic of Zimbabwe  |  Environmental Management Agency (EMA)  •  UNCCD PRAIS 4 National LDN Platform",
        font_name=FONT_BODY, font_size=9, color=C_MUTED,
    )
    add_textbox(
        slide, 11.4, 7.10, 1.33, 0.28,
        f"{slide_num:02d} / {total_slides:02d}",
        font_name=FONT_HEAD, font_size=9.5, bold=True, color=C_GREEN, align=PP_ALIGN.RIGHT,
    )


# ---------------------------------------------------------------------------
# Individual Slide Builders (16 Slides)
# ---------------------------------------------------------------------------

def build_presentation() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    TOTAL = 16

    # =========================================================================
    # SLIDE 1: Cover Slide
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, C_WHITE)
    # Left Forest Green Spine + Gold Divider
    add_rect(s1, 0, 0, 4.65, 7.5, C_GREEN)
    add_rect(s1, 4.65, 0, 0.08, 7.5, C_GOLD)

    circle_logo = make_circular_ema_logo()
    if circle_logo:
        s1.shapes.add_picture(str(circle_logo), Inches(1.42), Inches(1.15), width=Inches(1.80), height=Inches(1.80))

    add_textbox(s1, 0.45, 3.25, 3.75, 0.35, "REPUBLIC OF ZIMBABWE", FONT_HEAD, 11.5, True, C_GOLD, PP_ALIGN.CENTER)
    add_textbox(s1, 0.45, 3.60, 3.75, 0.85, "Environmental Management\nAgency (EMA)", FONT_HEAD, 19, True, C_WHITE, PP_ALIGN.CENTER)
    add_rect(s1, 1.25, 4.70, 2.15, 0.025, C_GOLD)
    add_textbox(s1, 0.45, 4.95, 3.75, 1.10, "UNCCD PRAIS 4\nNational Reporting System\nSDG Indicator 15.3.1", FONT_BODY, 12.5, False, C_MINT, PP_ALIGN.CENTER)

    # Right Editorial Area
    add_textbox(s1, 5.30, 1.35, 7.4, 0.35, "EXECUTIVE & TECHNICAL SYSTEM PRESENTATION", FONT_HEAD, 12, True, C_EMERALD)
    add_textbox(
        s1, 5.30, 1.80, 7.45, 1.85,
        "Zimbabwe Land Degradation\nNeutrality (LDN)\nNational Platform",
        FONT_HEAD, 36, True, C_GREEN,
    )
    add_rect(s1, 5.30, 3.85, 2.20, 0.06, C_GOLD)
    add_textbox(
        s1, 5.30, 4.10, 7.30, 1.20,
        "Unified National Web Portal, Multi-Layer Spatial GIS Explorer, "
        "Offline-First Android Mobile Field Suite (SO1–SO5), Provincial Quality "
        "Assurance Workflow, and UNCCD PRAIS 4 Reporting Desk.",
        FONT_BODY, 15.5, False, C_MUTED,
    )

    # Bottom Metadata Strip
    box = add_round_rect(s1, 5.30, 5.65, 7.35, 1.15, C_BG_SOFT, line_color=C_BORDER, line_pt=0.75)
    add_textbox(s1, 5.50, 5.78, 3.3, 0.25, "COVERAGE", FONT_HEAD, 9, True, C_EMERALD)
    add_textbox(s1, 5.50, 6.03, 3.3, 0.55, "10 Provinces • 63 Districts\nAll UNCCD SO1–SO5 Modules", FONT_BODY, 11.5, True, C_INK)
    add_textbox(s1, 9.05, 5.78, 3.4, 0.25, "DELIVERABLE SUITE", FONT_HEAD, 9, True, C_EMERALD)
    add_textbox(s1, 9.05, 6.03, 3.4, 0.55, "Web Portal • Android APK (32 MB)\nTraining Video & Print Manual", FONT_BODY, 11.5, True, C_INK)

    set_notes(s1, (
        "Welcome everyone. Today we present the Zimbabwe Land Degradation Neutrality (LDN) National Platform "
        "and Android Mobile Field Suite developed for the Environmental Management Agency (EMA) in full alignment "
        "with UNCCD PRAIS 4 and SDG Indicator 15.3.1."
    ))

    # =========================================================================
    # SLIDE 2: Executive Summary & National Impact KPIs
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_content_chrome(s2, "Strategic Context & Mandate", "Executive Summary: Sovereign LDN Monitoring for Zimbabwe", 2, TOTAL, "UNCCD PRAIS 4")

    kpis = [
        ("10 / 63", "Provinces & Districts", "Full national administrative coverage with cascading geographic validation."),
        ("596", "Georeferenced Soil Cores", "Tier-2 Soil Organic Carbon, pH, texture, and EMA Lab chain-of-custody."),
        ("5 Modules", "Offline Android Suite", "SO1–SO5 field capture with Point GPS and live Walk Polygon (ha) mode."),
        ("100%", "PRAIS 4 Ready Exports", "Verified SDG 15.3.1 7×7 matrix, CSV, JSON, GeoJSON & KML packages."),
    ]
    for i, (big, label, desc) in enumerate(kpis):
        x = 0.60 + i * 3.09
        add_round_rect(s2, x, 1.40, 2.86, 2.05, C_BG_SOFT, line_color=C_BORDER, line_pt=0.8)
        add_rect(s2, x, 1.40, 2.86, 0.08, C_GREEN if i % 2 == 0 else C_GOLD)
        add_textbox(s2, x + 0.16, 1.58, 2.54, 0.55, big, FONT_HEAD, 28, True, C_GREEN)
        add_textbox(s2, x + 0.16, 2.15, 2.54, 0.32, label, FONT_HEAD, 12, True, C_EMERALD)
        add_textbox(s2, x + 0.16, 2.48, 2.54, 0.85, desc, FONT_BODY, 10.5, False, C_MUTED)

    add_textbox(s2, 0.60, 3.72, 12.1, 0.35, "Core Operational Challenges Solved", FONT_HEAD, 15, True, C_GREEN)
    add_bullets(s2, 0.60, 4.15, 5.85, 2.75, [
        ("Fragmented Field Collection:", "Replaces ad-hoc spreadsheets with a single offline Android app syncing directly to the national database."),
        ("Spatial & Lab Linkage:", "Unifies LDN field plots, 596 soil horizon cores, 51 restoration projects, drylands, and illegal mining on one GIS map."),
        ("Metadata & Documentation:", "Captures ISO 19115 / UNCCD Annex II metadata alongside downloadable PDF, Word, Excel, and GeoJSON reports."),
    ], font_size=13)
    add_bullets(s2, 6.80, 4.15, 5.90, 2.75, [
        ("Provincial Quality Assurance:", "Enforces role-gated Verification Queues so unverified field drafts never corrupt national UNCCD figures."),
        ("Audit-Ready Governance:", "Real server-side authentication (scrypt + HttpOnly sessions), 4 EMA roles, and live security audit logs."),
        ("Zero-Friction Rollout:", "Direct 32 MB Android APK distribution from the portal plus built-in Contact Admin & Helpdesk ticketing."),
    ], font_size=13)

    set_notes(s2, (
        "This slide summarizes why EMA built a unified sovereign LDN platform. Previously, field validation, soil lab "
        "samples, restoration tracking, and UNCCD reporting lived in disconnected files. Now all 10 provinces and 63 "
        "districts operate on a single auditable pipeline from ward-level Android capture to PRAIS 4 submission."
    ))

    # =========================================================================
    # SLIDE 3: End-to-End Architecture Flow
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_content_chrome(s3, "System Architecture", "End-to-End Operational Pipeline: Field to UNCCD PRAIS 4", 3, TOTAL, "ARCHITECTURE")

    stages = [
        ("01", "Offline Capture", "Android APK (SO1–SO5)\nPoint GPS & Walk Polygon\nSoil Lab Bag Tagging\nLocal Encrypted Queue", C_GREEN),
        ("02", "Ingestion & Metadata", "POST /api/submit/modular\nWeb Submit Data Portal\nAnnex II Metadata\nSupporting PDF/XLSX", C_EMERALD),
        ("03", "Provincial QA Gate", "Evidence Registry\nVerification Workspace\nApprove / Revise / Lock\nFull Reviewer Audit Trail", C_GREEN),
        ("04", "National GIS & Lab", "13 Spatial Datasets\n596 Soil Horizon Cores\nLive Mobile Polygons\nIllegal Mining Overlay", C_EMERALD),
        ("05", "PRAIS 4 Reporting", "SDG 15.3.1 7×7 Matrix\nLPD, Tier-2 SOC, 1OAO\nCSV / JSON / GeoJSON\nNational Sign-Off", C_GREEN),
    ]
    for i, (num, st_title, desc, col) in enumerate(stages):
        x = 0.55 + i * 2.50
        add_round_rect(s3, x, 1.65, 2.22, 3.20, C_BG_SOFT, line_color=col, line_pt=1.5)
        add_rect(s3, x, 1.65, 2.22, 0.72, col)
        add_textbox(s3, x + 0.12, 1.72, 0.55, 0.55, num, FONT_HEAD, 20, True, C_GOLD)
        add_textbox(s3, x + 0.65, 1.76, 1.48, 0.55, st_title, FONT_HEAD, 12, True, C_WHITE, valign=MSO_ANCHOR.MIDDLE)
        add_textbox(s3, x + 0.14, 2.52, 1.94, 2.20, desc, FONT_BODY, 11.5, False, C_INK)
        if i < 4:
            arr = s3.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 2.26), Inches(3.02), Inches(0.20), Inches(0.32))
            arr.fill.solid()
            arr.fill.fore_color.rgb = C_GOLD
            arr.line.fill.background()

    # Governance Cross-Cutting Foundation Bar
    add_round_rect(s3, 0.55, 5.20, 12.22, 1.45, C_GREEN)
    add_rect(s3, 0.55, 5.20, 12.22, 0.06, C_GOLD)
    add_textbox(s3, 0.80, 5.36, 11.7, 0.32, "CROSS-CUTTING INSTITUTIONAL GOVERNANCE & SUPPORT LAYER", FONT_HEAD, 11.5, True, C_GOLD)
    add_textbox(
        s3, 0.80, 5.74, 11.7, 0.78,
        "Server-Side scrypt Authentication & HttpOnly Sessions   •   4-Tier EMA Role-Based Access Control (Admin, Reporting, GIS, District)\n"
        "Security Audit Logs & CEID Reconciliation   •   Contact Administrator Helpdesk & Admin Inbox   •   Direct Android APK Distribution",
        FONT_BODY, 12, False, C_WHITE,
    )

    set_notes(s3, (
        "Walk through the five connected operational stages from left to right. Every stage is backed by the "
        "cross-cutting institutional security, audit logging, and helpdesk support foundation shown at the bottom."
    ))

    # Helper for standard split Screenshot + Key Points slides
    def add_split_slide(
        slide_num: int, kicker: str, title: str, route: str,
        shot_name: str, bullets: List[Tuple[str, str]],
        callout_title: str, callout_text: str, notes: str,
        img_left: bool = False,
    ) -> None:
        sl = prs.slides.add_slide(blank)
        add_content_chrome(sl, kicker, title, slide_num, TOTAL, route)
        shot_path = SHOTS_DIR / shot_name

        if img_left:
            add_picture_fit(sl, shot_path, 0.60, 1.38, 7.65, 5.35, border=True)
            add_bullets(sl, 8.55, 1.45, 4.20, 3.85, bullets, font_size=12.5, space_after=10)
            add_round_rect(sl, 8.55, 5.42, 4.20, 1.30, C_BG_SOFT, line_color=C_GOLD, line_pt=1.2)
            add_textbox(sl, 8.72, 5.52, 3.86, 0.28, callout_title.upper(), FONT_HEAD, 9.5, True, C_EMERALD)
            add_textbox(sl, 8.72, 5.80, 3.86, 0.85, callout_text, FONT_BODY, 11, False, C_INK)
        else:
            add_bullets(sl, 0.60, 1.45, 4.35, 3.85, bullets, font_size=12.5, space_after=10)
            add_round_rect(sl, 0.60, 5.42, 4.35, 1.30, C_BG_SOFT, line_color=C_GOLD, line_pt=1.2)
            add_textbox(sl, 0.77, 5.52, 4.00, 0.28, callout_title.upper(), FONT_HEAD, 9.5, True, C_EMERALD)
            add_textbox(sl, 0.77, 5.80, 4.00, 0.85, callout_text, FONT_BODY, 11, False, C_INK)
            add_picture_fit(sl, shot_path, 5.20, 1.38, 7.53, 5.35, border=True)

        set_notes(sl, notes)

    # =========================================================================
    # SLIDE 4: Chapter 01 — Country Profile & Navigation
    # =========================================================================
    add_split_slide(
        4, "Chapter 01 • National Executive Dashboard",
        "Country Profile & Three-Pillar Institutional Navigation",
        "/national-overview", "manual_1_1.jpg",
        [
            ("Three-Pillar Sidebar:", "Cleanly separates Reporting workflows, Field Datasets, and System & Support for intuitive daily navigation."),
            ("Live SDG 15.3.1 Scorecard:", "Tracks Degraded Land %, Field Evidence Records, Verified & Locked totals, and PRAIS 4 Readiness."),
            ("National Spatial Corpus:", "Monitors all 13 national datasets and highlights active PRAIS 4 submission priorities."),
            ("Mobile-Responsive Shell:", "Editorial FAO × UNCCD layout adapts cleanly to tablets and smartphones in the field."),
        ],
        "Executive Visibility",
        "Every KPI updates dynamically as provincial reviewers verify and lock incoming field submissions.",
        "Chapter 1 introduces the Country Profile landing screen. Leadership can read Zimbabwe's live SDG 15.3.1 posture at a glance and navigate cleanly across Reporting, Field Datasets, and System & Support.",
    )

    # =========================================================================
    # SLIDE 5: Chapter 02 — Submit Data, Metadata & Supporting Reports
    # =========================================================================
    add_split_slide(
        5, "Chapter 02 • Institutional Data Contribution",
        "Submit Data, Annex II Metadata & Supporting Reports",
        "/submit-data", "manual_2_7.jpg",
        [
            ("1. Register New Dataset:", "Captures ISO 19115 / UNCCD Annex II metadata, custodian agency, CRS, confidence level, and methodology."),
            ("2. Supporting Reports:", "Attach downloadable PDF technical reports, Word briefs, Excel annexes, or GeoJSON files to any dataset."),
            ("3. Add Field Record (Web):", "Structured browser form feeding directly into the Evidence Registry and National Layers map."),
            ("Cascading Validation:", "Selecting a Province (e.g., Masvingo) automatically filters Districts (e.g., Bikita) to eliminate spelling errors."),
        ],
        "Built from EMA Feedback",
        "Directly addresses EMA's requirement to upload datasets with formal metadata and primary supporting reports.",
        "Chapter 2 demonstrates the 3-tab Submit Data workspace. Notice the close-up callouts highlighting cascading Province-to-District validation from Masvingo to Bikita.",
        img_left=True,
    )

    # =========================================================================
    # SLIDE 6: Chapter 03 — National Spatial Layers & GIS Hub
    # =========================================================================
    add_split_slide(
        6, "Chapter 03 • Multi-Layer GIS Explorer",
        "National Spatial Layers & Live Mobile Polygon Mapping",
        "/layers", "manual_3_5.jpg",
        [
            ("Unified National Map:", "Opens framed squarely on Zimbabwe with independent toggle pills for all thematic and administrative layers."),
            ("Full Admin Hierarchy:", "Toggle 10 Provinces, 91 Districts, and 1,961 Wards over satellite or topographic basemaps."),
            ("Illegal Mining Unlocked:", "Visible to all users to overlay mining disturbance pressures directly against degraded zones."),
            ("Live Mobile Field Sync:", "Renders GPS points and walked GeoJSON polygons synced from Android devices with hectare attributes."),
        ],
        "Tabular & GIS Export",
        "Switch to Tabular View or export filtered spatial layers directly from the top map toolbar.",
        "Chapter 3 showcases the National Spatial Layers hub. All core datasets and live mobile-walked polygons converge on one interactive map framed cleanly on Zimbabwe.",
    )

    # =========================================================================
    # SLIDE 7: Chapter 04 — Core Field Datasets (Dual Visual Showcase)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_content_chrome(s7, "Chapter 04 • Thematic Monitoring Suite", "Core Field Datasets: Six Dedicated Monitoring Workspaces", 7, TOTAL, "/ldn  •  /soil  •  /interventions")

    add_picture_fit(s7, SHOTS_DIR / "manual_4_3.jpg", 0.60, 1.38, 5.95, 3.65, border=True)
    add_textbox(s7, 0.60, 5.08, 5.95, 0.30, "Soil Core Lab (/soil) — All 596 Georeferenced Horizon Cores", FONT_HEAD, 11, True, C_GREEN, PP_ALIGN.CENTER)

    add_picture_fit(s7, SHOTS_DIR / "manual_4_4.jpg", 6.78, 1.38, 5.95, 3.65, border=True)
    add_textbox(s7, 6.78, 5.08, 5.95, 0.30, "Restoration Projects Hub (/interventions) — 51 Reclamation Projects", FONT_HEAD, 11, True, C_GREEN, PP_ALIGN.CENTER)

    # 6 Dataset Summary Chips along bottom
    ds_chips = [
        ("LDN Field Map", "SDG 15.3.1 map + dashboard"),
        ("Soil Core Lab", "596 cores: SOC, pH & texture"),
        ("Restoration Projects", "51 projects + Zoom to Layer"),
        ("Drylands (ILUP)", "Arid erosion & drought risk"),
        ("Field Gallery", "169 searchable field photos"),
        ("Data Explorer", "Paginated master tables"),
    ]
    for i, (d_t, d_s) in enumerate(ds_chips):
        x = 0.60 + i * 2.04
        add_round_rect(s7, x, 5.55, 1.92, 1.25, C_BG_SOFT, line_color=C_BORDER, line_pt=0.75)
        add_rect(s7, x, 5.55, 1.92, 0.06, C_GOLD if i % 2 else C_GREEN)
        add_textbox(s7, x + 0.08, 5.68, 1.76, 0.35, d_t, FONT_HEAD, 10, True, C_GREEN, PP_ALIGN.CENTER)
        add_textbox(s7, x + 0.08, 6.06, 1.76, 0.65, d_s, FONT_BODY, 9.5, False, C_MUTED, PP_ALIGN.CENTER)

    set_notes(s7, (
        "Chapter 4 covers all six dedicated Field Dataset workspaces. On the left is the Soil Core Lab plotting all "
        "596 georeferenced soil horizon cores across Zimbabwe; on the right is the Interventions and Reclamation Hub "
        "tracking 51 active restoration projects cleanly framed on Zimbabwe."
    ))

    # =========================================================================
    # SLIDE 8: Chapter 04B — National Data Explorer & Exports
    # =========================================================================
    add_split_slide(
        8, "Chapter 04 • Master Tabular Governance",
        "National Data Explorer: Stationary Headers, Pagination & Exports",
        "/database", "manual_4_10.jpg",
        [
            ("Three Master Tabs:", "Switch seamlessly between Land Degradation (LDN), Soil Core Samples, and Drylands Observations."),
            ("Stationary Sticky Headers:", "Column headers and toolbar controls remain locked in place during vertical scrolling across all tables."),
            ("Full Pagination:", "Browse every single record in the national database without artificial 100-row cutoffs."),
            ("One-Click Multi-Format Export:", "Download filtered datasets immediately in CSV, JSON, GeoJSON, or KML alongside Overrides tracking."),
        ],
        "Data Integrity Controls",
        "Includes Add Record, live Refresh, customizable Column visibility, and tracked manual Override history.",
        "The National Data Explorer gives data managers full tabular control across LDN, Soil Core, and Drylands datasets with stationary sticky headers, full pagination, and four export formats.",
        img_left=True,
    )

    # =========================================================================
    # SLIDE 9: Chapter 05 — Offline Android Mobile Field Suite (Phone Showcase)
    # =========================================================================
    add_split_slide(
        9, "Chapter 05 • Offline Android Field Suite",
        "EMA Zimbabwe LDN Mobile App: Built for Zero-Connectivity Wards",
        "Android APK (SO1–SO5)", "manual_5_1.jpg",
        [
            ("100% Offline-First:", "District officers capture complete georeferenced observations in remote rural wards without cellular signal."),
            ("High-Contrast Daylight UI:", "Clean white and forest-green interface designed specifically for outdoor sunlight readability."),
            ("5 UNCCD Modules:", "Land Cover & Degradation, Soil Core & Lab SOC, Degradation Pressures, Restoration & Bright Spots, Drylands."),
            ("Local Queue & Batch Sync:", "Encrypted on-device queue uploads all pending records in one tap when 4G or Wi-Fi returns."),
        ],
        "Officer Profile Pre-Fill",
        "Set Officer Profile saves default province, district, and team ID so ward data entry is fast and error-free.",
        "Chapter 5 showcases the Android Mobile Field Suite inside a smartphone frame. It is built for bright outdoor daylight and works 100% offline across all five UNCCD Strategic Objective modules.",
    )

    # =========================================================================
    # SLIDE 10: Chapter 05B — Dual Spatial Capture: Point GPS & Walk Polygon
    # =========================================================================
    add_split_slide(
        10, "Chapter 05 • Precision Field Spatial Capture",
        "Point GPS, Live Polygon Walk (ha) & Soil Lab Chain-of-Custody",
        "Mobile Spatial Engine", "manual_5_4.jpg",
        [
            ("Point GPS Mode:", "Locks single site coordinates with real-time horizontal accuracy in meters for rapid plot validation."),
            ("Walk Polygon (ha) Mode:", "Officers walk the boundary of gullies, mining pits, or woodlots with Auto-Walk (5s) or + Add Vertex."),
            ("Live Geodesic Math:", "Computes closed area in hectares (ha) and perimeter in meters (m) on-device before syncing to GIS."),
            ("Soil Lab Chain-of-Custody:", "SO2 Soil Core module links physical Sample Bag Tags and EMA Lab IDs directly to GPS coordinates."),
        ],
        "Direct GIS Integration",
        "Walked polygons automatically render on the National Spatial Layers map upon synchronization.",
        "Notice the circled Walk Polygon (ha) toggle inside the Android handset. Officers can switch seamlessly between Point GPS and walking a perimeter boundary with real-time geodesic hectare calculation.",
        img_left=True,
    )

    # =========================================================================
    # SLIDE 11: Chapter 06 — Evidence Registry & Provincial Verification Queue
    # =========================================================================
    add_split_slide(
        11, "Chapter 06 • Multi-Tier Quality Assurance",
        "Evidence Registry & Provincial Verification Workspace",
        "/evidence/registry • /verification", "manual_6_4.jpg",
        [
            ("Unified Evidence Registry:", "Every web submission and synced Android observation lands automatically in one searchable national ledger."),
            ("Detail Inspection Drawer:", "Reviewers inspect complete attributes, GPS points or walked polygons, lab tags, and officer metadata."),
            ("Provincial QA Gate:", "Authorized reviewers Approve & Lock records for PRAIS 4, Request Field Revision, or Reject invalid entries."),
            ("Immutable Audit Trail:", "Every review decision is permanently stamped with reviewer identity and timestamp for UNCCD audits."),
        ],
        "Zero Unverified Leakage",
        "Only verified and locked field records flow into official national UNCCD PRAIS 4 reporting totals.",
        "Chapter 6 explains Zimbabwe's quality assurance gate. Incoming mobile and web submissions pass through the Evidence Registry and Verification Workspace before locking into official national indicators.",
    )

    # =========================================================================
    # SLIDE 12: Chapter 07 — SDG 15.3.1 Analytics & PRAIS 4 Reporting Desk
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    add_content_chrome(s12, "Chapter 07 • UNCCD PRAIS 4 Compliance", "SDG 15.3.1 Analytics & Official PRAIS 4 Reporting Desk", 12, TOTAL, "/analytics • /reporting-desk")

    add_picture_fit(s12, SHOTS_DIR / "manual_7_1.jpg", 0.60, 1.38, 5.95, 3.65, border=True)
    add_textbox(s12, 0.60, 5.08, 5.95, 0.30, "SDG 15.3.1 Analytics — UNCCD 7×7 Land Cover Transition Matrix", FONT_HEAD, 11, True, C_GREEN, PP_ALIGN.CENTER)

    add_picture_fit(s12, SHOTS_DIR / "manual_7_7.jpg", 6.78, 1.38, 5.95, 3.65, border=True)
    add_textbox(s12, 6.78, 5.08, 5.95, 0.30, "PRAIS 4 Reporting Desk — Readiness Checklists & Exports", FONT_HEAD, 11, True, C_GREEN, PP_ALIGN.CENTER)

    so_cards = [
        ("SO1-1 Land Cover", "Interactive 7×7 matrix: 18 degradation, 19 stable, 12 improvement rules."),
        ("SO1-2 Productivity", "5-class Land Productivity Dynamics (LPD) trend classification."),
        ("SO1-3 Soil Carbon", "Tier-2 Soil Organic Carbon baselines from 596 Zimbabwe cores."),
        ("SO1-4 Combined 1OAO", "Official UNCCD One-Out All-Out integration + PRAIS 4 export packs."),
    ]
    for i, (st, sd) in enumerate(so_cards):
        x = 0.60 + i * 3.09
        add_round_rect(s12, x, 5.52, 2.86, 1.28, C_BG_SOFT, line_color=C_BORDER, line_pt=0.75)
        add_rect(s12, x, 5.52, 2.86, 0.06, C_GREEN if i % 2 == 0 else C_GOLD)
        add_textbox(s12, x + 0.12, 5.64, 2.62, 0.30, st, FONT_HEAD, 10.5, True, C_GREEN)
        add_textbox(s12, x + 0.12, 5.96, 2.62, 0.78, sd, FONT_BODY, 9.8, False, C_MUTED)

    set_notes(s12, (
        "Chapter 7 translates verified field data into UNCCD PRAIS 4 outputs. Analysts inspect all four SDG 15.3.1 "
        "sub-indicators — the 7×7 Land Cover transition matrix, Productivity Dynamics, Tier-2 Soil Organic Carbon, "
        "and One-Out All-Out Combined Status — and export submission-ready tables from the PRAIS 4 Reporting Desk."
    ))

    # =========================================================================
    # SLIDE 13: Chapter 08 — Access, Security & System Administration
    # =========================================================================
    add_split_slide(
        13, "Chapter 08 • Security & Institutional Governance",
        "Authentication, Role-Based Access & System Administration",
        "/settings • /admin", "manual_8_1.jpg",
        [
            ("Hardened Authentication:", "Server-side scrypt password hashing and HMAC-SHA256 signed HttpOnly session cookies."),
            ("4 Institutional EMA Roles:", "System Administrator, National Reporting Officer, GIS Specialist, and District Field Officer."),
            ("Security Audit Log:", "Live timestamped log tracking sign-ins, password updates, user creation, and role changes."),
            ("System Governance (/admin):", "Monitors Database Migrations, CEID Reconciliation, Annex F Code Lists, and System Readiness."),
        ],
        "Least-Privilege Governance",
        "Administrators manage accounts in User Directory & Roles while field officers access only approved modules.",
        "Chapter 8 covers institutional security and governance. Access and Settings manages user profiles, roles, permissions, and security audit logs, while System Administration monitors CEID reconciliation and Annex F code lists.",
        img_left=True,
    )

    # =========================================================================
    # SLIDE 14: Chapter 09 — Contact Administrator & Stakeholder Support
    # =========================================================================
    add_split_slide(
        14, "Chapter 09 • Stakeholder Helpdesk",
        "Contact Administrator, Help & Q&A, and Admin Support Inbox",
        "/support", "manual_9_1.jpg",
        [
            ("Direct Admin Channel:", "District officers and external partners submit categorized inquiries, dataset corrections, or account requests."),
            ("Tracked Submissions:", "Every message generates an immediate tracking record with province, category, and priority."),
            ("Built-In Help & Q&A:", "Provides instant operational guidance on offline mobile setup, Annex II metadata, and PRAIS 4 rules."),
            ("Submitted Messages Inbox:", "Signed-in EMA Administrators review, respond to, and resolve incoming tickets inside the portal."),
        ],
        "Closed Feedback Loop",
        "Eliminates lost emails or WhatsApp messages by centralizing all technical and dataset support.",
        "Chapter 9 highlights Contact Administrator and Help, built directly from EMA stakeholder feedback to connect district officers and partners straight to EMA system administrators.",
    )

    # =========================================================================
    # SLIDE 15: Chapter 10 — National Rollout & Android APK Distribution
    # =========================================================================
    add_split_slide(
        15, "Chapter 10 • Nationwide Deployment",
        "Direct Android APK Distribution & District Onboarding Roadmap",
        "/mobile-app", "manual_10_1.jpg",
        [
            ("Self-Hosted Android APK:", "Signed 32 MB installer bearing the official EMA crest downloads directly from /mobile-app — no app store needed."),
            ("Step 1 — Install:", "Download APK onto any Android 10+ tablet or smartphone and confirm installation."),
            ("Step 2 — Configure:", "Set Officer Profile once (Name, Province, District, Team) while connected to Wi-Fi or 4G."),
            ("Step 3 — Capture & Sync:", "Collect SO1–SO5 observations offline in rural wards and tap Sync upon returning to network coverage."),
        ],
        "5-Minute Field Onboarding",
        "Any newly deployed district officer can install the app and start capturing verified LDN data in under five minutes.",
        "Chapter 10 concludes the operational tour with direct Android APK distribution from /mobile-app, making nationwide deployment across all 63 districts fast and self-reliant.",
        img_left=True,
    )

    # =========================================================================
    # SLIDE 16: Closing & Complete Deliverable Suite
    # =========================================================================
    s16 = prs.slides.add_slide(blank)
    set_slide_bg(s16, C_GREEN)
    add_rect(s16, 0, 0, 13.333, 0.10, C_GOLD)
    add_rect(s16, 0, 7.40, 13.333, 0.10, C_GOLD)

    if circle_logo:
        s16.shapes.add_picture(str(circle_logo), Inches(5.86), Inches(0.65), width=Inches(1.60), height=Inches(1.60))

    add_textbox(s16, 0.80, 2.48, 11.73, 0.35, "ENVIRONMENTAL MANAGEMENT AGENCY (EMA) — REPUBLIC OF ZIMBABWE", FONT_HEAD, 11.5, True, C_GOLD, PP_ALIGN.CENTER)
    add_textbox(s16, 0.80, 2.88, 11.73, 0.80, "Advancing Land Degradation Neutrality Across Zimbabwe", FONT_HEAD, 30, True, C_WHITE, PP_ALIGN.CENTER)
    add_textbox(s16, 1.50, 3.72, 10.33, 0.55, "Complete National Operational & Capacity-Building Package Ready for Deployment", FONT_BODY, 15, False, C_MINT, PP_ALIGN.CENTER)

    deliverables = [
        ("National Web Platform", "17 operational workspaces\nUNCCD PRAIS 4 & SDG 15.3.1"),
        ("Android Mobile Suite", "Offline SO1–SO5 APK (32 MB)\nPoint GPS & Walk Polygon (ha)"),
        ("1080p Training Video", "10 chapters • 74 synced beats\nDynamic zoom & HD voiceover"),
        ("Print-Ready Word Manual", "10 chapters • 74 Retina steps\nNumbered callout circles"),
    ]
    for i, (dt, dd) in enumerate(deliverables):
        x = 0.72 + i * 3.04
        card = add_round_rect(s16, x, 4.55, 2.78, 1.55, RGBColor(0x07, 0x42, 0x20), line_color=C_GOLD, line_pt=1.0)
        add_textbox(s16, x + 0.14, 4.72, 2.50, 0.35, dt, FONT_HEAD, 12.5, True, C_GOLD, PP_ALIGN.CENTER)
        add_textbox(s16, x + 0.14, 5.14, 2.50, 0.80, dd, FONT_BODY, 11, False, C_WHITE, PP_ALIGN.CENTER)

    add_textbox(
        s16, 0.80, 6.48, 11.73, 0.55,
        "Thank You  •  For account provisioning, district workshops, or technical support, use Contact Admin & Help (/support)",
        FONT_BODY, 12.5, False, C_MINT, PP_ALIGN.CENTER,
    )

    set_notes(s16, (
        "Thank you for your attention. Zimbabwe's complete LDN operational package — the Web Platform, Android Mobile "
        "Field APK, 1080p Training Video, Print-Ready Word Manual, and this Presentation — is ready for national rollout. "
        "We welcome your questions."
    ))

    return prs


def main() -> None:
    print("Building 16-slide EMA Zimbabwe LDN PowerPoint Presentation...", flush=True)
    prs = build_presentation()

    OUT_PPTX_MAIN.parent.mkdir(parents=True, exist_ok=True)
    OUT_PPTX_EXPORTS.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX_MAIN))
    try:
        shutil.copy2(OUT_PPTX_MAIN, OUT_PPTX_EXPORTS)
    except PermissionError:
        alt = OUT_PPTX_EXPORTS.with_name("EMA_Zimbabwe_LDN_Platform_Presentation_v2.pptx")
        shutil.copy2(OUT_PPTX_MAIN, alt)

    size_mb = OUT_PPTX_MAIN.stat().st_size / (1024 * 1024)
    print(f"\nSUCCESS! 16-Slide Widescreen PowerPoint Presentation generated:")
    print(f"  Primary: {OUT_PPTX_MAIN}")
    print(f"  Copy:    {OUT_PPTX_EXPORTS}")
    print(f"  Slides:  {len(prs.slides)} (16:9 Widescreen + Speaker Notes)")
    print(f"  Size:    {size_mb:.2f} MB")


if __name__ == "__main__":
    main()
