#!/usr/bin/env python3
"""
Zimbabwe EMA Land Degradation Neutrality (LDN) National Platform
Print-Ready, World-Class Microsoft Word (.docx) Operational Training Manual Generator

Key Features:
  - 100% standalone institutional User Manual tone (zero video/narration jargon).
  - Direct 2x Retina Playwright capture (1280x720 logical @ device_scale_factor=2
    = 2560x1440 physical pixels) for razor-sharp 300 DPI print readability.
  - Dynamic close-up zooming: tightly crops active UI regions (tabs, dropdowns,
    sidebar groups, map controls, tables, and the Android handset) so every button
    and label is large and legible even when printed on A4 paper.
  - Bold crimson-red + gold callout circles/ovals and numbered callout badges
    drawn directly around every target button, tab, dropdown, or mobile control.

Usage:
  python -u scripts/generate_training_manual.py
"""

from __future__ import annotations

import math
import shutil
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont, ImageOps
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor
from playwright.sync_api import Page, sync_playwright

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from training_beats import CHAPTER_BEATS, Beat, ChapterBeats  # noqa: E402

PHONE_STAGE_HTML = SCRIPT_DIR / "mobile_phone_stage.html"
SHOTS_DIR = ROOT_DIR / "exports" / "manual_retina_shots"
EMA_LOGO = ROOT_DIR / "public" / "ema-logo.png"

OUT_DOCX_MAIN = ROOT_DIR / "LDN Database Princeples" / "EMA_Zimbabwe_LDN_Operational_Training_Manual.docx"
OUT_DOCX_EXPORTS = ROOT_DIR / "exports" / "EMA_Zimbabwe_LDN_Operational_Training_Manual.docx"

WEB_URL = "http://localhost:3001"
MOBILE_URL = "http://localhost:5173"

# Logical viewport for Web (1280x720 @ 2x Retina = 2560x1440 crisp print resolution!)
LOGICAL_W = 1280
LOGICAL_H = 720
SCALE = 2

# Institutional Palette
HEX_GREEN = "043016"
HEX_EMERALD = "0B5D2D"
HEX_GOLD = "C9A227"
HEX_DARK = "111827"
HEX_MUTED = "4B5563"
HEX_SAGE_BG = "F4F8F5"
HEX_GOLD_BG = "FDF9EC"
HEX_LIGHT_GRAY = "F9FAFB"
HEX_BORDER = "D1D5DB"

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


MANUAL_ABOUT_TEXT = (
    "This Operational & Field Training Manual provides step-by-step instructions for operating the "
    "Zimbabwe Land Degradation Neutrality (LDN) National Platform and the offline-first Android Mobile "
    "Field Suite, developed for the Environmental Management Agency (EMA) in alignment with UNCCD "
    "PRAIS 4 and SDG Indicator 15.3.1 reporting requirements. Covering all ten operational modules across "
    "seventy-four illustrated procedures, this guide serves both as a classroom training handbook and as "
    "a desk and field reference for district officers, provincial QA reviewers, GIS specialists, and "
    "national reporting focal points."
)

MANUAL_CLOSING_TEXT = (
    "By following the ten operational chapters in this manual, EMA staff across all ten provinces and "
    "sixty-three districts can execute the complete Land Degradation Neutrality lifecycle — from offline "
    "ward-level GPS and polygon data collection on Android devices, through provincial quality assurance "
    "and national multi-layer GIS mapping, to verified SDG 15.3.1 analytics and UNCCD PRAIS 4 submission. "
    "For account provisioning, district onboarding, or technical assistance, submit a tracked inquiry "
    "through Contact Admin & Help inside the platform."
)


def clean_manual_prose(text: str) -> str:
    """Ensures every procedure reads as crisp standalone institutional manual prose (zero video jargon)."""
    replacements = [
        ("Thank you for watching.", ""),
        ("In this step-by-step walkthrough, ", ""),
        ("Watch as we ", "Observe how to "),
        ("Watch the ", "Observe the "),
        ("Now let us train on ", "This section covers "),
        ("Now let us ", "Next, "),
        ("Let us begin with ", "Begin with "),
        ("Let us ", "Proceed to "),
    ]
    out = text.strip()
    for old, new in replacements:
        out = out.replace(old, new)
    return out.strip()


def format_action_pill(beat: Beat) -> str:
    op = beat.op
    t = beat.target
    if op == "goto":
        return f"OPEN: {t}"
    if op == "click_btn":
        return f"CLICK: {t}"
    if op == "click_link":
        return f"SELECT MENU: {t}"
    if op == "click_btn_then_scroll":
        return f"CLICK & SCROLL: {t}"
    if op == "spotlight_text":
        return f"INSPECT: {t}"
    if op == "sweep_sidebar":
        return f"SIDEBAR: {t.upper()}"
    if op == "select_cascade":
        return f"SELECT: {t} -> District"
    if op == "map_zoom":
        return "MAP CONTROL: Zoom In (+)"
    if op == "scroll":
        return "SCROLL VIEW"
    if op == "phone_stage":
        return "ANDROID: Home Screen"
    if op == "phone_tap":
        return f"ANDROID TAP: {t}"
    if op == "phone_scroll":
        return "ANDROID: Scroll Form"
    return "PROCEDURE"


# ---------------------------------------------------------------------------
# Crisp Print-Quality Annotation & Dynamic Close-Up Cropping (Pillow)
# ---------------------------------------------------------------------------

def load_bold_font(size: int):
    for name in ("segoeuib.ttf", "arialbd.ttf", "calibrib.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            pass
    return ImageFont.load_default()


def annotate_and_zoom_image(
    raw_png: Path,
    out_jpg: Path,
    boxes_px: List[Tuple[float, float, float, float]],
    zoom_mode: str = "smart",
    is_phone: bool = False,
) -> None:
    """
    Takes a 2x Retina PNG (2560x1440), draws bold crimson-red + gold callout circles/rounded
    boxes with numbered badges around every target control, and applies a smart dynamic
    close-up crop so UI labels are LARGE and crystal-clear when printed on A4 paper.
    """
    with Image.open(raw_png) as src:
        img = src.convert("RGBA")
    W, H = img.size

    # Overlay layer for crisp anti-aliased circles & callout badges
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    font_badge = load_bold_font(30)

    for idx, (x, y, w, h) in enumerate(boxes_px, start=1):
        # Expand padding generously around the target control
        pad_x = max(18, int(w * 0.10))
        pad_y = max(14, int(h * 0.22))
        x1 = max(8, int(x - pad_x))
        y1 = max(8, int(y - pad_y))
        x2 = min(W - 8, int(x + w + pad_x))
        y2 = min(H - 8, int(y + h + pad_y))

        # Use bold oval circle for compact buttons/tabs, or bold rounded highlight box for wide regions
        if (x2 - x1) < 520 and (y2 - y1) < 180:
            # Soft gold tint fill inside the oval
            draw.ellipse([x1, y1, x2, y2], fill=(201, 162, 39, 36))
            # Outer white halo for contrast on dark or light backgrounds
            draw.ellipse([x1 - 3, y1 - 3, x2 + 3, y2 + 3], outline=(255, 255, 255, 235), width=11)
            # Bold crimson-red training callout circle
            draw.ellipse([x1, y1, x2, y2], outline=(200, 30, 30, 255), width=7)
        else:
            draw.rounded_rectangle([x1, y1, x2, y2], radius=18, fill=(201, 162, 39, 26))
            draw.rounded_rectangle([x1 - 3, y1 - 3, x2 + 3, y2 + 3], radius=20, outline=(255, 255, 255, 235), width=11)
            draw.rounded_rectangle([x1, y1, x2, y2], radius=18, outline=(200, 30, 30, 255), width=7)

        # Numbered callout badge (1, 2...) pinned cleanly to top-left corner of circle
        bx = max(24, x1 - 6)
        by = max(24, y1 - 6)
        r = 22
        draw.ellipse([bx - r - 2, by - r - 2, bx + r + 2, by + r + 2], fill=(255, 255, 255, 255))
        draw.ellipse([bx - r, by - r, bx + r, by + r], fill=(200, 30, 30, 255))
        txt = str(idx)
        tb = draw.textbbox((0, 0), txt, font=font_badge)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        draw.text((bx - tw / 2, by - th / 2 - 4), txt, fill=(255, 255, 255, 255), font=font_badge)

    composed = Image.alpha_composite(img, overlay).convert("RGB")

    # Dynamic Close-Up Crop (16:9 aspect ratio) centered intelligently around target control!
    if is_phone:
        # For Android Phone stage (1920x1080 @ 1.5x or 1280x720 @ 2x):
        # Crop cleanly around the Android handset + key step callout (no wasted empty margin)
        crop_box = (int(W * 0.03), int(H * 0.04), int(W * 0.97), int(H * 0.96))
        cropped = composed.crop(crop_box)
    elif zoom_mode == "closeup" and boxes_px:
        # Compute union of all target boxes
        ux1 = min(b[0] for b in boxes_px)
        uy1 = min(b[1] for b in boxes_px)
        ux2 = max(b[0] + b[2] for b in boxes_px)
        uy2 = max(b[1] + b[3] for b in boxes_px)
        cx = (ux1 + ux2) / 2.0
        cy = (uy1 + uy2) / 2.0

        # Zoom in to ~68% of full width (~1.47x magnification) keeping 16:9 ratio
        cw = int(W * 0.70)
        ch = int(cw * 9 / 16)
        # Ensure the union box fits with comfortable surrounding context
        need_w = int((ux2 - ux1) + 460)
        need_h = int((uy2 - uy1) + 320)
        if need_w > cw or need_h > ch:
            cw = min(W, max(cw, need_w, int(need_h * 16 / 9)))
            ch = min(H, int(cw * 9 / 16))

        left = int(max(0, min(W - cw, cx - cw / 2.0)))
        top = int(max(0, min(H - ch, cy - ch * 0.42)))
        cropped = composed.crop((left, top, left + cw, top + ch))
    elif zoom_mode == "sidebar" and boxes_px:
        # Zoom in tightly on the left sidebar + adjacent workspace context (1.55x zoom)
        cw = int(W * 0.62)
        ch = int(cw * 9 / 16)
        uy1 = min(b[1] for b in boxes_px)
        uy2 = max(b[1] + b[3] for b in boxes_px)
        cy = (uy1 + uy2) / 2.0
        top = int(max(0, min(H - ch, cy - ch / 2.0)))
        cropped = composed.crop((0, top, cw, top + ch))
    else:
        # Full overview shot (already 1.5x larger UI because captured at 1280x720 @ 2x Retina!)
        cropped = composed

    # High-resolution print-ready export (1920x1080 crisp JPEG q=95 with subtle editorial frame)
    final_w = 1920
    final_h = int(round(final_w * cropped.height / cropped.width))
    resized = cropped.resize((final_w, final_h), Image.Resampling.LANCZOS)
    framed = ImageOps.expand(resized, border=3, fill="#CBD5E1")
    framed.save(out_jpg, "JPEG", quality=95, optimize=True)


# ---------------------------------------------------------------------------
# Live Playwright 2x Retina Capture Engine (All 74 Steps)
# ---------------------------------------------------------------------------

def wait_page_ready(page: Page, wait_extra: float = 1.0) -> None:
    try:
        page.wait_for_load_state("networkidle", timeout=6000)
    except Exception:
        pass
    try:
        page.wait_for_selector("h1, h2, button, .leaflet-container, #mobile-iframe", timeout=6000)
    except Exception:
        pass
    time.sleep(wait_extra)


def get_bbox_scaled(locator, scale: float = SCALE) -> Optional[Tuple[float, float, float, float]]:
    try:
        if not locator.is_visible(timeout=2200):
            return None
        try:
            locator.scroll_into_view_if_needed(timeout=1800)
            time.sleep(0.12)
        except Exception:
            pass
        box = locator.bounding_box()
        if not box:
            return None
        return (box["x"] * scale, box["y"] * scale, box["width"] * scale, box["height"] * scale)
    except Exception:
        return None


def capture_all_retina_screenshots() -> Dict[str, Path]:
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    results: Dict[str, Path] = {}
    total = sum(len(ch.beats) for ch in CHAPTER_BEATS)
    print(f"[1/2] Capturing {total} print-ready 2x Retina screenshots with dynamic close-ups & callout circles...", flush=True)

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)

        # Web context: 1280x720 logical @ device_scale_factor=2 -> 2560x1440 Retina!
        web_ctx = browser.new_context(
            viewport={"width": LOGICAL_W, "height": LOGICAL_H},
            device_scale_factor=SCALE,
        )
        page = web_ctx.new_page()

        # Sign in as EMA System Administrator
        page.goto(f"{WEB_URL}/national-overview", wait_until="domcontentloaded", timeout=20000)
        page.evaluate(
            """async () => {
                await fetch('/api/auth/login', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ email: 'admin@ema.co.zw', password: 'EmaAdmin@2026' })
                });
            }"""
        )
        time.sleep(0.4)

        # Separate Phone Studio context (1920x1080 logical @ 1x -> crisp phone bezel)
        phone_ctx = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            device_scale_factor=1,
        )
        phone_page = phone_ctx.new_page()

        for ch in CHAPTER_BEATS:
            print(f"  Chapter {ch.index:02d}: {CHAPTER_META[ch.index][0]}", flush=True)
            for beat in ch.beats:
                safe_id = beat.beat_id.replace(".", "_")
                raw_png = SHOTS_DIR / f"raw_{safe_id}.png"
                out_jpg = SHOTS_DIR / f"manual_{safe_id}.jpg"

                is_phone = beat.op.startswith("phone_")
                p = phone_page if is_phone else page
                sc = 1.0 if is_phone else float(SCALE)
                boxes: List[Tuple[float, float, float, float]] = []
                zoom_mode = "full"

                if beat.op == "goto":
                    p.goto(f"{WEB_URL}{beat.target}", wait_until="domcontentloaded", timeout=25000)
                    wait_page_ready(p, wait_extra=1.8 if beat.target in ("/layers", "/ldn", "/soil", "/interventions", "/drylands") else 0.9)
                    h_loc = p.locator("h1, h2").first
                    b = get_bbox_scaled(h_loc, sc)
                    if b:
                        boxes.append(b)
                    zoom_mode = "full"

                elif beat.op == "sweep_sidebar":
                    groups = {
                        "reporting": ["Country Profile", "Submit Data", "PRAIS 4 Reporting"],
                        "datasets": ["LDN Field Map", "Soil Core Lab", "Data Explorer"],
                        "system": ["Mobile Field App", "Access & Settings", "Contact Admin & Help"],
                    }
                    items = groups.get(beat.target, [])
                    group_boxes = []
                    for item in items:
                        loc = p.locator("aside, nav").get_by_text(item, exact=False).first
                        b = get_bbox_scaled(loc, sc)
                        if b:
                            group_boxes.append(b)
                    if group_boxes:
                        # Combine into one crisp tall bounding box circling the entire sidebar section!
                        gx1 = min(x[0] for x in group_boxes)
                        gy1 = min(x[1] for x in group_boxes)
                        gx2 = max(x[0] + x[2] for x in group_boxes)
                        gy2 = max(x[1] + x[3] for x in group_boxes)
                        boxes.append((gx1, gy1, gx2 - gx1, gy2 - gy1))
                    zoom_mode = "sidebar"

                elif beat.op == "spotlight_text":
                    loc = p.get_by_text(beat.target, exact=False).first
                    b = get_bbox_scaled(loc, sc)
                    if b:
                        boxes.append(b)
                    zoom_mode = "closeup"

                elif beat.op == "click_btn":
                    loc = p.get_by_role("button", name=beat.target, exact=False).first
                    if not (loc.count() > 0 and get_bbox_scaled(loc, sc)):
                        loc = p.get_by_text(beat.target, exact=False).first
                    # Click first so the resulting tab/panel is visible, then circle the active button!
                    try:
                        loc.scroll_into_view_if_needed(timeout=1800)
                        loc.click(timeout=3500)
                        time.sleep(0.9)
                    except Exception:
                        pass
                    b = get_bbox_scaled(loc, sc)
                    if b:
                        boxes.append(b)
                    # Keep full view on maps so user sees the toggled map layer, close-up on tabs/buttons!
                    zoom_mode = "full" if "/layers" in p.url or "/ldn" in p.url or "/interventions" in p.url else "closeup"

                elif beat.op == "click_link":
                    loc = p.get_by_role("link", name=beat.target, exact=False).first
                    b = get_bbox_scaled(loc, sc)
                    if b:
                        boxes.append(b)
                    zoom_mode = "sidebar"
                    # Capture BEFORE navigating so the circled sidebar link is shown, then navigate
                    p.screenshot(path=str(raw_png), full_page=False)
                    annotate_and_zoom_image(raw_png, out_jpg, boxes, zoom_mode=zoom_mode, is_phone=False)
                    raw_png.unlink(missing_ok=True)
                    results[beat.beat_id] = out_jpg
                    try:
                        loc.click(timeout=3500)
                        wait_page_ready(p, wait_extra=0.8)
                    except Exception:
                        pass
                    continue

                elif beat.op == "click_btn_then_scroll":
                    loc = p.get_by_role("button", name=beat.target, exact=False).first
                    try:
                        loc.click(timeout=3500)
                        time.sleep(0.6)
                    except Exception:
                        pass
                    p.evaluate(f"window.scrollBy(0, {int(beat.extra.get('dy', 380))})")
                    time.sleep(0.5)
                    b = get_bbox_scaled(loc, sc)
                    if b:
                        boxes.append(b)
                    zoom_mode = "full"

                elif beat.op == "scroll":
                    p.evaluate(f"window.scrollBy(0, {int(beat.target or '360')})")
                    time.sleep(0.5)
                    zoom_mode = "full"

                elif beat.op == "select_cascade":
                    selects = p.locator("select")
                    try:
                        cnt = selects.count()
                        prov_idx = -1
                        for i in range(cnt):
                            opts = selects.nth(i).locator("option").all_text_contents()
                            if any("Masvingo" in o for o in opts):
                                prov_idx = i
                                break
                        if prov_idx >= 0:
                            prov = selects.nth(prov_idx)
                            prov.select_option(label=beat.target)
                            time.sleep(0.5)
                            bp = get_bbox_scaled(prov, sc)
                            if bp:
                                boxes.append(bp)
                            if prov_idx + 1 < cnt:
                                dist = selects.nth(prov_idx + 1)
                                dopts = dist.locator("option").all_text_contents()
                                if len(dopts) > 1:
                                    dist.select_option(index=1)
                                time.sleep(0.3)
                                bd = get_bbox_scaled(dist, sc)
                                if bd:
                                    boxes.append(bd)
                    except Exception:
                        pass
                    zoom_mode = "closeup"

                elif beat.op == "map_zoom":
                    loc = p.locator(".leaflet-control-zoom-in").first
                    try:
                        loc.click(timeout=3000)
                        time.sleep(0.7)
                    except Exception:
                        pass
                    b = get_bbox_scaled(loc, sc)
                    if b:
                        boxes.append(b)
                    zoom_mode = "closeup"

                elif beat.op == "phone_stage":
                    stage_url = f"{PHONE_STAGE_HTML.as_uri()}?url={MOBILE_URL}"
                    p.goto(stage_url, wait_until="domcontentloaded", timeout=20000)
                    time.sleep(2.2)
                    if beat.extra:
                        p.evaluate(
                            "([b, t, d, bl, n]) => window.setPhoneStep && window.setPhoneStep(b, t, d, bl, n)",
                            [
                                beat.extra.get("badge", ""),
                                beat.extra.get("title", ""),
                                beat.extra.get("desc", ""),
                                beat.extra.get("bullets", []),
                                beat.extra.get("net", "OFFLINE READY"),
                            ],
                        )
                    # Circle the top profile/queue strip on the Android handset
                    floc = p.frame_locator("#mobile-iframe")
                    b = get_bbox_scaled(floc.get_by_text("All Submissions Synced", exact=False).first, sc)
                    if b:
                        boxes.append(b)
                    zoom_mode = "phone"

                elif beat.op == "phone_tap":
                    if beat.extra:
                        p.evaluate(
                            "([b, t, d, bl, n]) => window.setPhoneStep && window.setPhoneStep(b, t, d, bl, n)",
                            [
                                beat.extra.get("badge", ""),
                                beat.extra.get("title", ""),
                                beat.extra.get("desc", ""),
                                beat.extra.get("bullets", []),
                                beat.extra.get("net", "OFFLINE READY"),
                            ],
                        )
                    floc = p.frame_locator("#mobile-iframe")
                    target = floc.get_by_role("button", name=beat.target, exact=False).first
                    if not get_bbox_scaled(target, sc):
                        target = floc.get_by_text(beat.target, exact=False).first
                    b = get_bbox_scaled(target, sc)
                    if b:
                        boxes.append(b)
                    # For tab switches or form cards: circle BEFORE tapping on cards so user sees what to tap,
                    # OR tap first for Polygon Walk so active state is shown!
                    if beat.target in ("Polygon", "Restore", "Queue"):
                        try:
                            target.click(timeout=3500)
                            time.sleep(0.8)
                        except Exception:
                            pass
                        b2 = get_bbox_scaled(target, sc)
                        if b2:
                            boxes = [b2]
                        p.screenshot(path=str(raw_png), full_page=False)
                        annotate_and_zoom_image(raw_png, out_jpg, boxes, zoom_mode="phone", is_phone=True)
                        raw_png.unlink(missing_ok=True)
                        results[beat.beat_id] = out_jpg
                        continue
                    else:
                        # Screenshot the circled card to tap, THEN perform tap for next step!
                        p.screenshot(path=str(raw_png), full_page=False)
                        annotate_and_zoom_image(raw_png, out_jpg, boxes, zoom_mode="phone", is_phone=True)
                        raw_png.unlink(missing_ok=True)
                        results[beat.beat_id] = out_jpg
                        try:
                            target.click(timeout=3500)
                            time.sleep(0.8)
                        except Exception:
                            pass
                        continue

                elif beat.op == "phone_scroll":
                    frame = p.frame(url="*localhost:5173*") or (p.frames[1] if len(p.frames) > 1 else None)
                    if frame:
                        frame.evaluate(f"window.scrollBy(0, {int(beat.target or '360')})")
                        time.sleep(0.5)
                    zoom_mode = "phone"

                # Capture & annotate
                p.screenshot(path=str(raw_png), full_page=False)
                annotate_and_zoom_image(raw_png, out_jpg, boxes, zoom_mode=zoom_mode, is_phone=is_phone)
                raw_png.unlink(missing_ok=True)
                results[beat.beat_id] = out_jpg

        web_ctx.close()
        phone_ctx.close()
        browser.close()

    print(f"      Captured and annotated {len(results)} print-ready Retina screenshots.", flush=True)
    return results


# ---------------------------------------------------------------------------
# Word (.docx) XML Helpers & Builders (Pure Institutional Manual — Zero Video Jargon)
# ---------------------------------------------------------------------------

def set_cell_bg(cell, hex_color: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))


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
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        "</w:tblBorders>"
    ))


def set_table_width(table, inches: float) -> None:
    tblPr = table._tbl.tblPr
    tblW = OxmlElement("w:tblW")
    tblW.set(qn("w:w"), str(int(inches * 1440)))
    tblW.set(qn("w:type"), "dxa")
    tblPr.append(tblW)


def add_field(run, field_name: str) -> None:
    run._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w")))
    run._r.append(parse_xml(r'<w:instrText %s xml:space="preserve"> %s </w:instrText>' % (nsdecls("w"), field_name)))
    run._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w")))
    run._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w")))


def add_para_bottom_border(paragraph, color=HEX_GOLD, sz="12") -> None:
    pPr = paragraph._p.get_or_add_pPr()
    pPr.append(parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="{sz}" w:space="4" w:color="{color}"/></w:pBdr>'
    ))


def prevent_row_split(row) -> None:
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))


def configure_document() -> Document:
    doc = Document()
    section = doc.sections[0]
    section.orientation = WD_ORIENT.PORTRAIT
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(0.70)
    section.bottom_margin = Inches(0.70)
    section.left_margin = Inches(0.68)
    section.right_margin = Inches(0.68)
    section.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGB_DARK
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.18

    # Clean institutional running header
    hp = section.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    h1 = hp.add_run("REPUBLIC OF ZIMBABWE  |  ENVIRONMENTAL MANAGEMENT AGENCY (EMA)   ")
    h1.font.name = "Calibri"
    h1.font.size = Pt(8.5)
    h1.font.bold = True
    h1.font.color.rgb = RGB_GREEN
    h2 = hp.add_run("LDN National Platform User Manual")
    h2.font.name = "Calibri"
    h2.font.size = Pt(8.5)
    h2.font.color.rgb = RGB_MUTED
    add_para_bottom_border(hp, color=HEX_GOLD, sz="8")

    # Clean institutional running footer
    fp = section.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    f1 = fp.add_run("UNCCD PRAIS 4 Operational & Field Training Manual   |   Page ")
    f1.font.name = "Calibri"
    f1.font.size = Pt(8.5)
    f1.font.color.rgb = RGB_MUTED
    fpg = fp.add_run()
    fpg.font.name = "Calibri"
    fpg.font.size = Pt(8.5)
    fpg.font.bold = True
    fpg.font.color.rgb = RGB_GREEN
    add_field(fpg, "PAGE")
    f2 = fp.add_run(" of ")
    f2.font.name = "Calibri"
    f2.font.size = Pt(8.5)
    f2.font.color.rgb = RGB_MUTED
    ftot = fp.add_run()
    ftot.font.name = "Calibri"
    ftot.font.size = Pt(8.5)
    ftot.font.bold = True
    ftot.font.color.rgb = RGB_GREEN
    add_field(ftot, "NUMPAGES")

    return doc


def build_cover_page(doc: Document) -> None:
    banner = doc.add_table(rows=1, cols=2)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_none(banner)
    set_table_width(banner, 6.91)

    c_logo, c_text = banner.rows[0].cells
    c_logo.width = Inches(1.25)
    c_text.width = Inches(5.66)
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
    r_ema.font.size = Pt(16.5)
    r_ema.font.bold = True
    r_ema.font.color.rgb = RGB_WHITE

    r_unccd = p_org.add_run("UNCCD PRAIS 4 National Reporting System  •  SDG Indicator 15.3.1")
    r_unccd.font.size = Pt(9.5)
    r_unccd.font.color.rgb = RGBColor(0xD1, 0xFA, 0xE5)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(36)
    sp.paragraph_format.space_after = Pt(6)
    rk = sp.add_run("OFFICIAL OPERATIONAL & FIELD USER MANUAL")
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
        "Complete Step-by-Step Illustrated User Manual Covering All 10 Operational Modules "
        "Across the National Web Portal and Offline Android Mobile Field Application"
    )
    rs.font.size = Pt(12.5)
    rs.font.color.rgb = RGB_MUTED

    intro_box = doc.add_table(rows=1, cols=1)
    intro_box.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_none(intro_box)
    set_table_width(intro_box, 6.91)
    ic = intro_box.rows[0].cells[0]
    set_cell_bg(ic, HEX_SAGE_BG)
    set_cell_margins(ic, top=160, bottom=160, left=220, right=200)
    set_cell_borders(ic, left=("single", 24, HEX_GREEN), top=("single", 4, HEX_BORDER), right=("single", 4, HEX_BORDER), bottom=("single", 4, HEX_BORDER))

    ip = ic.paragraphs[0]
    ip.paragraph_format.space_after = Pt(4)
    ir1 = ip.add_run("ABOUT THIS OPERATIONAL MANUAL\n")
    ir1.font.size = Pt(9.5)
    ir1.font.bold = True
    ir1.font.color.rgb = RGB_GREEN
    ir2 = ip.add_run(MANUAL_ABOUT_TEXT)
    ir2.font.size = Pt(10.5)
    ir2.font.color.rgb = RGB_DARK

    doc.add_paragraph().paragraph_format.space_before = Pt(20)

    meta = doc.add_table(rows=6, cols=2)
    meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_none(meta)
    set_table_width(meta, 6.91)

    meta_rows = [
        ("Document Reference", "EMA-LDN-MAN-2026-V2.0  (Print & Digital Edition)"),
        ("Custodian Institution", "Environmental Management Agency (EMA), Republic of Zimbabwe"),
        ("Reporting Framework", "UNCCD PRAIS 4  |  SDG Indicator 15.3.1  |  Strategic Objectives SO1–SO5"),
        ("Covered Systems", "National LDN Web Platform (17 Workspaces) + Offline Android Mobile App (APK)"),
        ("Manual Coverage", "10 Chapters  •  74 Illustrated Step-by-Step Procedures  •  Annotated Callouts"),
        ("Target Users", "EMA Leadership, Focal Points, Provincial Reviewers, GIS Specialists & District Officers"),
    ]
    for idx, (k, v) in enumerate(meta_rows):
        row = meta.rows[idx]
        prevent_row_split(row)
        c0, c1 = row.cells
        c0.width = Inches(2.05)
        c1.width = Inches(4.86)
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
    rh = h.add_run("Contents & Operational Chapter Map")
    rh.font.size = Pt(18)
    rh.font.bold = True
    rh.font.color.rgb = RGB_GREEN

    p_intro = doc.add_paragraph(
        "This manual is organized into ten sequential chapters covering every operational module of the "
        "Zimbabwe LDN National Platform and Android Mobile Field Suite. Each numbered procedure includes "
        "a high-resolution close-up screenshot with bold numbered crimson callout circles identifying the "
        "exact button, tab, menu, or dropdown to operate."
    )
    p_intro.paragraph_format.space_after = Pt(10)

    tbl = doc.add_table(rows=11, cols=4)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_none(tbl)
    set_table_width(tbl, 6.91)

    headers = [("Ch.", 0.55), ("Chapter Title", 2.86), ("Procedures", 0.90), ("Primary Audience", 2.60)]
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
    set_table_width(rtbl, 6.91)

    rheaders = [("EMA Role", 1.85), ("Key Operational Responsibilities", 3.36), ("Primary Chapters", 1.70)]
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

    leg = doc.add_table(rows=1, cols=1)
    leg.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_none(leg)
    set_table_width(leg, 6.91)
    lc = leg.rows[0].cells[0]
    set_cell_bg(lc, HEX_GOLD_BG)
    set_cell_margins(lc, top=120, bottom=120, left=180, right=180)
    set_cell_borders(lc, left=("single", 24, HEX_GOLD), top=("single", 4, HEX_BORDER), right=("single", 4, HEX_BORDER), bottom=("single", 4, HEX_BORDER))
    lp = lc.paragraphs[0]
    lp.paragraph_format.space_after = Pt(0)
    lr1 = lp.add_run("HOW TO READ VISUAL CALLOUTS:  ")
    lr1.font.bold = True
    lr1.font.size = Pt(9.5)
    lr1.font.color.rgb = RGB_GREEN
    lr2 = lp.add_run(
        "Numbered crimson callout circles (1, 2) highlight the exact button, tab, dropdown, sidebar section, "
        "or smartphone control referenced in each step. Detail-heavy procedures are zoomed in closely for "
        "clear legibility both on screen and in printed copies."
    )
    lr2.font.size = Pt(9.5)
    lr2.font.color.rgb = RGB_DARK


def build_chapter(doc: Document, ch: ChapterBeats, shots: Dict[str, Path]) -> None:
    doc.add_page_break()
    ch_title, ch_route, ch_audience = CHAPTER_META[ch.index]

    banner = doc.add_table(rows=1, cols=2)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_none(banner)
    set_table_width(banner, 6.91)

    c_num, c_info = banner.rows[0].cells
    c_num.width = Inches(1.15)
    c_info.width = Inches(5.76)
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
    r_m = p_info.add_run(f"Workspace: {ch_route}   |   Audience: {ch_audience}   |   {len(ch.beats)} Procedures")
    r_m.font.size = Pt(9)
    r_m.font.color.rgb = RGBColor(0xD1, 0xFA, 0xE5)

    doc.add_paragraph().paragraph_format.space_after = Pt(4)

    for idx, beat in enumerate(ch.beats):
        st_hdr = doc.add_table(rows=1, cols=3)
        st_hdr.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders_none(st_hdr)
        set_table_width(st_hdr, 6.91)
        prevent_row_split(st_hdr.rows[0])

        c_id, c_cap, c_act = st_hdr.rows[0].cells
        c_id.width = Inches(0.92)
        c_cap.width = Inches(3.94)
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

        # Full-Width Print-Ready Retina Screenshot (6.75 inches wide for maximum legibility!)
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(5)
        p_img.paragraph_format.space_after = Pt(4)
        p_img.paragraph_format.keep_with_next = True
        p_img.add_run().add_picture(str(shots[beat.beat_id]), width=Inches(6.75))

        # Operational Procedure Box (Pure Manual Tone)
        nar_tbl = doc.add_table(rows=1, cols=1)
        nar_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders_none(nar_tbl)
        set_table_width(nar_tbl, 6.91)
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
        rn_lbl = np.add_run("Operational Procedure:  ")
        rn_lbl.font.bold = True
        rn_lbl.font.size = Pt(9.5)
        rn_lbl.font.color.rgb = RGB_GREEN

        rn_txt = np.add_run(clean_manual_prose(beat.speech))
        rn_txt.font.size = Pt(10)
        rn_txt.font.color.rgb = RGB_DARK

        # 2 balanced procedures per page with clean pagination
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
    rh = h.add_run("Appendix: Field Officer Quick-Start Checklist & Summary")
    rh.font.size = Pt(18)
    rh.font.bold = True
    rh.font.color.rgb = RGB_GREEN

    close_tbl = doc.add_table(rows=1, cols=1)
    close_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_none(close_tbl)
    set_table_width(close_tbl, 6.91)
    cc = close_tbl.rows[0].cells[0]
    set_cell_bg(cc, HEX_SAGE_BG)
    set_cell_margins(cc, top=140, bottom=140, left=200, right=180)
    set_cell_borders(cc, left=("single", 24, HEX_GREEN), top=("single", 4, HEX_BORDER), right=("single", 4, HEX_BORDER), bottom=("single", 4, HEX_BORDER))
    cp = cc.paragraphs[0]
    cp.paragraph_format.space_after = Pt(0)
    cr1 = cp.add_run("OPERATIONAL SUMMARY\n")
    cr1.font.bold = True
    cr1.font.size = Pt(9.5)
    cr1.font.color.rgb = RGB_GREEN
    cr2 = cp.add_run(MANUAL_CLOSING_TEXT)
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
        "2. Allow installation from your browser when prompted, install EMA LDN Field, and confirm the official EMA crest icon appears on your home screen.",
        "3. Open the application while connected to Wi-Fi or 4G, tap Set Officer Profile, and save your Name, Province, District, and Duty Station.",
        "4. In remote wards without cellular signal, open any of the five UNCCD modules (Land Cover & Degradation, Soil Core & Lab SOC, Degradation Pressures, Restoration & Bright Spots, or Drylands & ILUP).",
        "5. Choose Point GPS for single sampling sites or Walk Polygon (ha) to trace gully or woodlot perimeters with live geodesic area calculation.",
        "6. For soil horizon cores, always record both the physical Sample Bag Tag and EMA Laboratory Reference ID.",
        "7. Tap Save Observation to store safely in the local offline queue. Upon returning to network coverage, open the Queue tab and tap Sync to upload directly to the EMA National Portal.",
        "8. For account requests, dataset corrections, or technical assistance, open Contact Admin & Help (/support) in the web portal to submit a tracked inquiry.",
    ]
    for item in checklist:
        p = doc.add_paragraph(item)
        p.paragraph_format.left_indent = Inches(0.2)
        p.paragraph_format.space_after = Pt(5)

    doc.add_paragraph().paragraph_format.space_before = Pt(14)
    end_tbl = doc.add_table(rows=1, cols=1)
    end_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_none(end_tbl)
    set_table_width(end_tbl, 6.91)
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
    shots = capture_all_retina_screenshots()

    print("[2/2] Assembling Print-Ready Word (.docx) Operational Manual...", flush=True)
    doc = configure_document()
    build_cover_page(doc)
    build_overview_and_toc_page(doc)

    for ch in CHAPTER_BEATS:
        build_chapter(doc, ch, shots)

    build_appendix_page(doc)

    OUT_DOCX_MAIN.parent.mkdir(parents=True, exist_ok=True)
    OUT_DOCX_EXPORTS.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX_MAIN))
    try:
        shutil.copy2(OUT_DOCX_MAIN, OUT_DOCX_EXPORTS)
    except PermissionError:
        alt_copy = OUT_DOCX_EXPORTS.with_name("EMA_Zimbabwe_LDN_Operational_Training_Manual_v2.docx")
        shutil.copy2(OUT_DOCX_MAIN, alt_copy)
        print(f"  [Note] {OUT_DOCX_EXPORTS.name} is open in Word; saved copy to {alt_copy.name}")

    size_mb = OUT_DOCX_MAIN.stat().st_size / (1024 * 1024)
    print(f"\nSUCCESS! Print-Ready Word Operational Manual generated:")
    print(f"  Primary: {OUT_DOCX_MAIN}")
    print(f"  Copy:    {OUT_DOCX_EXPORTS}")
    print(f"  Size:    {size_mb:.2f} MB  (10 Chapters, 74 Retina Close-Up Circled Screenshots)")


if __name__ == "__main__":
    main()
