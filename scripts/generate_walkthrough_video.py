#!/usr/bin/env python3
"""
Zimbabwe EMA Land Degradation Neutrality (LDN) National Platform
Automated Narrated Walkthrough Video Generator

Produces a broadcast-ready MP4 walkthrough video combining:
  1. EMA-branded HTML Chapter Title Slides (scripts/video_title_slides.html)
  2. Live Playwright browser recordings of the Web Platform (localhost:3001)
     and Mobile Field Suite (localhost:5173)
  3. Neural voiceover narration synthesized via edge-tts
  4. Normalized H.264 + AAC stitching via ffmpeg

Usage:
  # Fast ~6-minute executive cut (all 10 chapters + intro/outro):
  python scripts/generate_walkthrough_video.py --mode executive

  # Full ~28-30 minute comprehensive training walkthrough:
  python scripts/generate_walkthrough_video.py --mode full

  # Custom output or 1080p:
  python scripts/generate_walkthrough_video.py --mode full --fullhd --output exports/EMA_LDN_30min_Full.mp4
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional

import edge_tts
from playwright.sync_api import Page, sync_playwright

ROOT_DIR = Path(__file__).resolve().parent.parent
SLIDES_HTML = ROOT_DIR / "scripts" / "video_title_slides.html"
DEFAULT_BUILD_DIR = ROOT_DIR / "exports" / "video_build"
DEFAULT_OUTPUT = ROOT_DIR / "exports" / "EMA_LDN_System_Walkthrough.mp4"


# ---------------------------------------------------------------------------
# Narration Scripts (Executive vs Full 30-Minute Mode)
# ---------------------------------------------------------------------------

INTRO_NARRATION = {
    "executive": (
        "Welcome to the official system walkthrough of the Zimbabwe Land Degradation Neutrality "
        "National Platform, developed for the Environmental Management Agency of Zimbabwe in "
        "alignment with UNCCD PRAIS 4 reporting standards. Over the next several minutes, we will "
        "walk through every operational layer of the platform: the National LDN Overview, institutional "
        "data and metadata submission, national spatial GIS layers, six core field datasets, the "
        "offline-first Android Mobile Field Suite, provincial verification queues, PRAIS 4 analytics, "
        "role-based security, and stakeholder support."
    ),
    "full": (
        "Good day, and welcome to the comprehensive operational training walkthrough for the Zimbabwe "
        "Land Degradation Neutrality National Platform, built for the Environmental Management Agency "
        "of Zimbabwe. This platform serves as Zimbabwe's unified digital backbone for monitoring "
        "Sustainable Development Goal indicator fifteen point three point one, coordinating district "
        "field teams across all ten provinces and sixty-three districts, verifying spatial and soil "
        "laboratory evidence, and compiling submission-ready national reports for the UNCCD PRAIS 4 "
        "reporting portal. Across ten structured chapters, we will demonstrate the entire lifecycle of "
        "data — from offline GPS and polygon capture in remote rural wards, through provincial technical "
        "verification and interactive national mapping, all the way to executive analytics, role-based "
        "governance, and stakeholder helpdesk management."
    ),
}

OUTRO_NARRATION = {
    "executive": (
        "That concludes our walkthrough of the Zimbabwe Land Degradation Neutrality National Platform "
        "and Android Mobile Field Suite. From offline district capture to provincial quality assurance, "
        "spatial mapping, and UNCCD PRAIS 4 reporting, EMA Zimbabwe now operates a unified, auditable "
        "national pipeline for land restoration and neutrality. Thank you for watching."
    ),
    "full": (
        "We have now completed the full ten-chapter operational walkthrough of the Zimbabwe Land "
        "Degradation Neutrality National Platform. Together, we examined the national executive "
        "scorecard, formal dataset registration with metadata and supporting reports, multi-layer "
        "national GIS mapping, all six baseline field datasets, the offline-first Android mobile "
        "field suite for UNCCD Strategic Objectives one through five, provincial verification queues, "
        "PRAIS 4 analytics and reporting exports, institutional authentication and audit logs, the "
        "stakeholder support desk, and direct Android APK deployment. For account provisioning, "
        "district officer training, or technical support, please use the built-in Contact Administrator "
        "portal inside the platform. Thank you for your commitment to advancing Land Degradation "
        "Neutrality across Zimbabwe."
    ),
}


@dataclass
class ChapterSpec:
    index: int
    slide_index: int
    title_announcement: str
    narration_executive: str
    narration_full: str
    is_mobile: bool = False


CHAPTERS: List[ChapterSpec] = [
    ChapterSpec(
        index=1,
        slide_index=1,
        title_announcement="Chapter One. System Overview and National LDN Scorecard.",
        narration_executive=(
            "We begin on the National Overview dashboard. The platform follows a clean institutional "
            "layout organized into three sidebar sections: Reporting, Field Datasets, and System and Support. "
            "At the top, executive scorecard metrics summarize Zimbabwe's baseline land area, degraded and "
            "improving zones, soil carbon coverage, and active district reporting progress across all ten "
            "provinces. Scrolling down reveals the provincial breakdown and strategic objective indicators "
            "aligned with UNCCD PRAIS 4."
        ),
        narration_full=(
            "We begin our walkthrough on the National Overview page, which serves as the executive landing "
            "screen for Environmental Management Agency leadership, provincial focal points, and national "
            "UNCCD reporting officers. Notice the clean, distraction-free editorial layout modeled after "
            "international environmental reporting portals. On the left, the navigation sidebar is clearly "
            "organized into three institutional pillars. First, Reporting — covering the National Overview, "
            "Submit Data and Metadata, Evidence Registry, Verification Queues, National Layers, Analytics, "
            "and the UNCCD Reporting Desk. Second, Field Datasets — providing direct access to the six core "
            "monitoring repositories: LDN Framework, Soil Core Monitoring, Interventions and Reclamation, "
            "Drylands Vulnerability, Field Photo Gallery, and the National Data Explorer. Third, System and "
            "Support — housing the Mobile Field App download center, Account Settings, System Administration, "
            "and the Contact Administrator helpdesk. On the main canvas, live national indicators summarize "
            "SDG fifteen point three point one performance across Zimbabwe's ten provinces and sixty-three "
            "districts, distinguishing degraded, stable, and improving land classes so leadership can "
            "immediately track progress toward Zimbabwe's Land Degradation Neutrality targets."
        ),
    ),
    ChapterSpec(
        index=2,
        slide_index=2,
        title_announcement="Chapter Two. Submit Data, Metadata, and Supporting Reports.",
        narration_executive=(
            "Next is the Submit Data, Metadata, and Supporting Reports workspace, built directly from EMA "
            "stakeholder feedback. Here, officers can submit an individual field observation, register a "
            "formal dataset with structured UNCCD metadata, or attach supporting PDF, Word, Excel, and "
            "GeoJSON reports. Province selection automatically cascades to valid Zimbabwean districts, "
            "and every registered dataset immediately appears in the Dataset Catalogue."
        ),
        narration_full=(
            "In Chapter Two, we explore the Submit Data, Metadata, and Supporting Reports workspace. "
            "This module was designed directly in response to EMA technical feedback requiring a structured "
            "way for provincial officers and partner institutions to contribute datasets alongside complete "
            "metadata and supporting documentation. At the top, three focused tabs organize the workflow. "
            "Under Submit Field Data, officers can log a structured observation for any of the five UNCCD "
            "modules directly from the web browser. Notice the cascading geographic validation: selecting "
            "a province such as Masvingo or Midlands automatically populates the district dropdown with "
            "only the official districts belonging to that province, eliminating spelling inconsistencies "
            "in national reporting. Under Register Dataset and Metadata, data custodians record the dataset "
            "title, thematic domain, custodian agency, spatial coverage, temporal reference period, "
            "methodology, and access classification, while uploading supporting PDF technical reports, "
            "Excel annexes, or GeoJSON boundaries. Finally, the Dataset Catalogue tab displays all "
            "registered national datasets with downloadable supporting reports and full audit metadata."
        ),
    ),
    ChapterSpec(
        index=3,
        slide_index=3,
        title_announcement="Chapter Three. National Spatial Layers and Mapping Hub.",
        narration_executive=(
            "The National Spatial Layers hub brings every geospatial dataset in Zimbabwe onto one interactive "
            "map. Analysts can toggle LDN monitoring sites, five hundred and ninety-six soil quality cores, "
            "restoration interventions, drylands vulnerability zones, and illegal mining pressures. "
            "Mobile-walked GPS polygons submitted from the Android field app also render live on this map "
            "with instant attribute inspection popups."
        ),
        narration_full=(
            "Chapter Three showcases the National Spatial Layers and Mapping Hub, the geospatial heart of "
            "the platform. Upon opening the page, the interactive map frames the full national extent of "
            "Zimbabwe. Using the layer controls, GIS specialists and provincial officers can toggle multiple "
            "thematic layers simultaneously: LDN baseline field points, five hundred and ninety-six "
            "georeferenced soil quality cores, land reclamation and reforestation interventions, drylands "
            "monitoring sites, and illegal mining disturbance hotspots. Crucially, this map is also directly "
            "connected to our modular mobile ingestion pipeline. Whenever a district officer walks the "
            "perimeter of a gulley reclamation site or wetland buffer using the Android mobile app, the "
            "resulting GeoJSON polygon is rendered directly onto the National Layers map in real time, "
            "complete with calculated geodesic area in hectares and perimeter in meters. Clicking any "
            "marker or polygon opens an institutional attribute card displaying ward, district, land cover "
            "status, and verification state, while basemap controls allow switching between satellite "
            "imagery and topographic reference maps."
        ),
    ),
    ChapterSpec(
        index=4,
        slide_index=4,
        title_announcement="Chapter Four. Core Field Datasets: LDN, Soil, Interventions, Drylands, and Data Explorer.",
        narration_executive=(
            "Under Field Datasets, each national monitoring program has its own dedicated spatial and "
            "analytical workspace. We view the LDN Framework map, the Soil Quality Core Monitoring map "
            "displaying all five hundred and ninety-six horizon samples, the Interventions and Reclamation "
            "Hub framed cleanly on Zimbabwe with Zoom-to-Layer controls, the Drylands Vulnerability map, "
            "the one hundred and sixty-nine photo Field Evidence Gallery, and the paginated National Data "
            "Explorer with sticky table headers."
        ),
        narration_full=(
            "In Chapter Four, we walk through the six dedicated workspaces inside the Field Datasets section. "
            "First, the Land Degradation Neutrality Framework view presents national SDG fifteen point three "
            "point one field assessments with both a Spatial Map View and a Project Dashboard summarizing "
            "land cover transitions and degradation drivers. Second, Soil Quality Core Monitoring plots all "
            "five hundred and ninety-six georeferenced soil horizon cores across Zimbabwe, linking physical "
            "and chemical laboratory metrics such as soil organic carbon, pH, and bulk density to exact "
            "sampling coordinates. Third, the Interventions and Reclamation Hub tracks reforestation, gully "
            "rehabilitation, and sustainable land management projects, opening cleanly framed to Zimbabwe "
            "with a dedicated Zoom-to-Layer button. Fourth, Drylands Monitoring and Vulnerability highlights "
            "erosion and desertification risk in arid and semi-arid districts. Fifth, the Field Evidence "
            "Photo Gallery catalogues one hundred and sixty-nine georeferenced ground photographs searchable "
            "by district, ward, and land cover. Finally, the National Data Explorer provides full tabular "
            "access across LDN, Soil Core, and Drylands records with instant search, pagination, sticky "
            "headers during vertical scrolling, and controlled override tracking."
        ),
    ),
    ChapterSpec(
        index=5,
        slide_index=5,
        title_announcement="Chapter Five. EMA LDN Offline Android Mobile Field Suite.",
        narration_executive=(
            "Now we switch to the EMA LDN Mobile Field Suite, designed for rural Zimbabwean wards where "
            "cellular connectivity is unavailable. Built in a high-contrast daylight interface, it provides "
            "five UNCCD Strategic Objective modules: LDN Land Condition, Soil Sampling with Lab Bag Tagging, "
            "Degradation Pressures, Restoration Interventions, and Drylands Vulnerability. Officers can "
            "capture either a single GPS point or walk a live boundary polygon with automatic hectare "
            "calculation, queue submissions offline, and sync with one tap when back in network coverage."
        ),
        narration_full=(
            "Chapter Five demonstrates the offline-first EMA Zimbabwe LDN Mobile Field Suite, packaged as "
            "a native Android APK for district environmental officers working in remote rural wards without "
            "internet coverage. Designed specifically for bright outdoor daylight conditions, the mobile "
            "home screen displays the officer's current offline sync queue status alongside five dedicated "
            "UNCCD Strategic Objective modules: SO1 Land Degradation Condition, SO2 Soil Organic Carbon "
            "and Core Sampling, SO3 Pressures and Illegal Mining, SO4 Restoration and SLM Interventions, "
            "and SO5 Drylands and Drought Vulnerability. Inside each module, structured dropdowns enforce "
            "national data standards, while the Soil module tracks physical sample chain-of-custody through "
            "Lab Bag Tag numbers and EMA Laboratory reference IDs. At the core of the app is our dual "
            "spatial capture engine: officers can lock a single GPS coordinate with live accuracy meters, "
            "or switch to Polygon Walk Mode to trace the perimeter of a degraded gully or rehabilitated "
            "woodlot on foot, watching real-time geodesic area in hectares and perimeter in meters update "
            "as they walk. Every saved record is stored safely on the device until connectivity returns, "
            "at which point one tap synchronizes the entire queue directly to the national web platform."
        ),
        is_mobile=True,
    ),
    ChapterSpec(
        index=6,
        slide_index=6,
        title_announcement="Chapter Six. Evidence Registry and Provincial Verification Queues.",
        narration_executive=(
            "Every record submitted from the mobile field app or web portal flows into the Evidence Registry "
            "and Provincial Verification Queues. Here, provincial and national QA reviewers inspect submitted "
            "attributes, photo evidence, and spatial geometries before approving, requesting revisions, or "
            "rejecting entries — maintaining a complete, auditable verification trail for UNCCD compliance."
        ),
        narration_full=(
            "In Chapter Six, we trace what happens the moment field observations arrive from the Android "
            "mobile app or the web submission portal. First, the Evidence Registry provides a unified, "
            "searchable ledger of all incoming observations across all five Strategic Objective modules, "
            "showing submission source, district, officer identity, spatial geometry type — point or "
            "walked polygon — and current review status. Next, we open the Verification Queues workspace. "
            "This is where Zimbabwe's multi-tier quality assurance workflow operates. Provincial reviewers "
            "filter pending submissions by province, module, or status, inspect the full attribute record "
            "and coordinate accuracy, and execute formal review decisions: Approve for National Reporting, "
            "Request Field Revision with specific comments back to the district officer, or Reject duplicate "
            "or invalid records. Every status transition is permanently stamped with the reviewer's identity "
            "and timestamp, guaranteeing full data lineage and auditability during UNCCD PRAIS 4 review."
        ),
    ),
    ChapterSpec(
        index=7,
        slide_index=7,
        title_announcement="Chapter Seven. Provincial Analytics and UNCCD PRAIS 4 Reporting Desk.",
        narration_executive=(
            "Verified records power the Analytics workspace and the UNCCD PRAIS 4 Reporting Desk. "
            "Analysts compare degradation and restoration performance across provinces, review SDG 15.3.1 "
            "indicator balances, and generate export-ready CSV, JSON, and GeoJSON reporting packages "
            "formatted for national UNCCD submission."
        ),
        narration_full=(
            "Chapter Seven moves from verified field records to national synthesis and international "
            "reporting. Inside the Analytics workspace, interactive charts and provincial comparison tables "
            "break down land degradation neutrality metrics across Zimbabwe's ten provinces, comparing "
            "degraded hectares against rehabilitated and improved areas, highlighting dominant degradation "
            "drivers, and tracking soil organic carbon sampling density. Moving to the UNCCD PRAIS 4 "
            "Reporting Desk, the National Focal Point reviews readiness checklists across Strategic "
            "Objectives one through five, inspects aggregated indicator tables formatted for PRAIS 4 "
            "entry, and downloads structured national export packages in CSV, JSON, and GeoJSON formats "
            "alongside linked technical dossier reports."
        ),
    ),
    ChapterSpec(
        index=8,
        slide_index=8,
        title_announcement="Chapter Eight. Authentication, Role-Based Access, and System Administration.",
        narration_executive=(
            "Security and institutional governance are managed through Account Settings and System "
            "Administration. The platform uses scrypt password hashing and signed HttpOnly sessions across "
            "four EMA roles: System Administrator, National Reporting Officer, GIS Specialist, and District "
            "Officer. Administrators can provision accounts, adjust role permissions, and inspect the live "
            "authentication and access audit log."
        ),
        narration_full=(
            "In Chapter Eight, we examine institutional security, authentication, and governance. "
            "The platform implements real server-side authentication using scrypt cryptographic password "
            "hashing and signed HttpOnly session cookies, supporting four distinct EMA institutional roles: "
            "System Administrator, National Reporting Officer, GIS Specialist, and District Field Officer. "
            "Inside the four-tab Settings workspace, signed-in staff manage their Account overview, "
            "institutional Profile details including province and station assignment, Security password "
            "updates, and operational Notification preferences. Switching to the System Administration "
            "panel — restricted exclusively to Administrators — IT leads can view all active EMA accounts, "
            "create new provincial or district users, update role assignments, and monitor the live "
            "Authentication and Governance Access Log recording sign-ins, role changes, and administrative "
            "events."
        ),
    ),
    ChapterSpec(
        index=9,
        slide_index=9,
        title_announcement="Chapter Nine. Contact Administrator, Helpdesk, and Field Support.",
        narration_executive=(
            "To close the communication loop between district officers, external stakeholders, and EMA "
            "headquarters, the Contact Administrator and Support portal provides a structured helpdesk. "
            "Users submit categorized support requests or dataset correction inquiries, receive an instant "
            "ticket reference, and administrators manage and resolve tickets directly from the built-in "
            "Admin Inbox."
        ),
        narration_full=(
            "Chapter Nine highlights the Contact Administrator and Helpdesk portal — another key feature "
            "implemented directly from EMA stakeholder feedback. Whether a district officer needs assistance "
            "installing the Android mobile app, a partner institution wishes to clarify metadata standards, "
            "or a reviewer needs to flag a spatial boundary correction, anyone can submit a structured "
            "inquiry specifying category, priority level, province, and contact details. Upon submission, "
            "the system generates a unique tracking reference number and logs the ticket immediately. "
            "For signed-in EMA Administrators, the built-in Admin Inbox tab appears on the same page, "
            "enabling support staff to filter open tickets, update resolution status, and keep field teams "
            "supported nationwide alongside quick-reference operational FAQs."
        ),
    ),
    ChapterSpec(
        index=10,
        slide_index=10,
        title_announcement="Chapter Ten. Android APK Distribution and National Rollout Summary.",
        narration_executive=(
            "Finally, the Mobile Field App download page distributes the signed EMA Zimbabwe LDN Android "
            "APK directly from the national portal — complete with the official EMA crest launcher icon, "
            "version specifications, and step-by-step installation instructions for district tablets and "
            "smartphones. Together, the web platform and mobile suite deliver a complete, sovereign "
            "LDN monitoring system for Zimbabwe."
        ),
        narration_full=(
            "We conclude in Chapter Ten on the Mobile Field App distribution page. Rather than relying on "
            "external app stores that may be restricted on government devices, EMA distributes the official "
            "thirty-two megabyte Android APK directly from this portal. Field officers simply open this "
            "page on their Android tablet or smartphone, tap Download Android APK, install the app bearing "
            "the official Environmental Management Agency crest, and follow the on-screen onboarding "
            "checklist to connect their station credentials. With that, the complete operational loop is "
            "closed: offline field capture in the ward, automated synchronization to the national server, "
            "provincial technical verification, national GIS mapping, and UNCCD PRAIS 4 reporting for "
            "Zimbabwe."
        ),
    ),
]


# ---------------------------------------------------------------------------
# Helpers: ffmpeg, ffprobe, edge-tts
# ---------------------------------------------------------------------------

def run_cmd(cmd: List[str], check: bool = True) -> subprocess.CompletedProcess:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if check and proc.returncode != 0:
        raise RuntimeError(
            f"Command failed ({proc.returncode}): {' '.join(cmd)}\nSTDERR:\n{proc.stderr[-1500:]}"
        )
    return proc


def get_media_duration(path: Path) -> float:
    proc = run_cmd([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path),
    ])
    return float(proc.stdout.strip())


async def _tts_async(text: str, out_mp3: Path, voice: str, rate: str = "+0%") -> None:
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    await communicate.save(str(out_mp3))


def _run_coro_isolated(coro) -> None:
    """Runs an asyncio coroutine in a fresh thread with its own event loop (safe inside sync_playwright)."""
    import concurrent.futures
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        pool.submit(asyncio.run, coro).result()


def synthesize_tts(text: str, out_mp3: Path, voice: str, rate: str = "+0%") -> float:
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    try:
        _run_coro_isolated(_tts_async(text, out_mp3, voice, rate))
    except Exception as exc:
        print(f"  [TTS] Primary voice '{voice}' failed ({exc}); falling back to en-GB-RyanNeural")
        _run_coro_isolated(_tts_async(text, out_mp3, "en-GB-RyanNeural", rate))
    return get_media_duration(out_mp3)


def build_slide_clip(
    png_path: Path,
    audio_path: Path,
    out_mp4: Path,
    width: int,
    height: int,
    pad_seconds: float = 0.7,
) -> float:
    audio_dur = get_media_duration(audio_path)
    total_dur = audio_dur + pad_seconds
    run_cmd([
        "ffmpeg", "-y",
        "-loop", "1", "-framerate", "30", "-i", str(png_path),
        "-i", str(audio_path),
        "-filter_complex",
        f"[0:v]scale={width}:{height}:force_original_aspect_ratio=decrease,"
        f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=white,format=yuv420p[v];"
        f"[1:a]apad=pad_dur={pad_seconds:.2f},aresample=48000[a]",
        "-map", "[v]", "-map", "[a]",
        "-t", f"{total_dur:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-r", "30", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        str(out_mp4),
    ])
    return total_dur


def merge_demo_clip(
    video_webm: Path,
    audio_path: Path,
    out_mp4: Path,
    width: int,
    height: int,
    pad_seconds: float = 0.8,
) -> float:
    audio_dur = get_media_duration(audio_path)
    video_dur = get_media_duration(video_webm)
    target_dur = audio_dur + pad_seconds

    extra_hold = max(0.0, target_dur - video_dur + 0.5)
    vfilter = (
        f"[0:v]scale={width}:{height}:force_original_aspect_ratio=decrease,"
        f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=white,"
        f"fps=30,tpad=stop_mode=clone:stop_duration={extra_hold:.2f},format=yuv420p[v];"
        f"[1:a]apad=pad_dur={pad_seconds:.2f},aresample=48000[a]"
    )

    run_cmd([
        "ffmpeg", "-y",
        "-i", str(video_webm),
        "-i", str(audio_path),
        "-filter_complex", vfilter,
        "-map", "[v]", "-map", "[a]",
        "-t", f"{target_dur:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-r", "30", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        str(out_mp4),
    ])
    return target_dur


# ---------------------------------------------------------------------------
# Playwright Choreography Helpers
# ---------------------------------------------------------------------------

def smooth_scroll(page: Page, distance: int, steps: int = 12, delay: float = 0.12) -> None:
    step = distance / max(steps, 1)
    for _ in range(steps):
        try:
            page.evaluate(f"window.scrollBy(0, {step:.1f})")
        except Exception:
            pass
        time.sleep(delay)


def safe_goto(page: Page, url: str, wait_sec: float = 2.5) -> None:
    try:
        page.goto(url, wait_until="domcontentloaded", timeout=25000)
    except Exception:
        pass
    try:
        page.wait_for_load_state("networkidle", timeout=6000)
    except Exception:
        pass
    time.sleep(wait_sec)


def safe_click_text(page: Page, text: str, wait_sec: float = 1.5) -> bool:
    try:
        loc = page.get_by_text(text, exact=False).first
        if loc.is_visible(timeout=2500):
            loc.click(timeout=3000)
            time.sleep(wait_sec)
            return True
    except Exception:
        pass
    return False


def ensure_signed_in(page: Page, web_url: str) -> None:
    """Signs in as EMA System Administrator via /api/auth/login so Admin/Settings/Inbox views work."""
    safe_goto(page, f"{web_url}/national-overview", wait_sec=1.5)
    try:
        page.evaluate(
            """async () => {
                await fetch('/api/auth/login', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        email: 'admin@ema.co.zw',
                        password: 'EmaAdmin@2026'
                    })
                });
            }"""
        )
        time.sleep(0.5)
    except Exception:
        pass


def pace_remaining(start_ts: float, target_dur: float, page: Optional[Page] = None) -> None:
    elapsed = time.time() - start_ts
    remaining = target_dur - elapsed
    if remaining > 1.0:
        # Gentle scroll settle while letting narration finish cleanly
        if page and remaining > 4.0:
            time.sleep(remaining * 0.45)
            try:
                page.evaluate("window.scrollTo({ top: 0, behavior: 'smooth' })")
            except Exception:
                pass
            time.sleep(max(0.5, target_dur - (time.time() - start_ts)))
        else:
            time.sleep(remaining)


def run_chapter_choreography(
    chapter_idx: int,
    page: Page,
    web_url: str,
    mobile_url: str,
    target_dur: float,
) -> None:
    t0 = time.time()
    scale = max(1.0, target_dur / 26.0)

    if chapter_idx == 1:
        # National Overview
        safe_goto(page, f"{web_url}/national-overview", wait_sec=2.5 * min(scale, 1.5))
        smooth_scroll(page, 480, steps=14, delay=0.14 * min(scale, 1.8))
        time.sleep(2.5 * min(scale, 1.8))
        smooth_scroll(page, 520, steps=14, delay=0.14 * min(scale, 1.8))
        time.sleep(2.5 * min(scale, 1.8))
        smooth_scroll(page, -1000, steps=12, delay=0.1)

    elif chapter_idx == 2:
        # Submit Data, Metadata & Supporting Reports
        safe_goto(page, f"{web_url}/submit-data", wait_sec=2.5)
        smooth_scroll(page, 420, steps=12, delay=0.14)
        time.sleep(2.0 * min(scale, 1.8))
        safe_click_text(page, "Register Dataset", wait_sec=2.2 * min(scale, 1.5))
        smooth_scroll(page, 460, steps=12, delay=0.14)
        time.sleep(2.2 * min(scale, 1.8))
        safe_click_text(page, "Dataset Catalogue", wait_sec=2.2 * min(scale, 1.5))
        smooth_scroll(page, 380, steps=10, delay=0.14)

    elif chapter_idx == 3:
        # National Spatial Layers
        safe_goto(page, f"{web_url}/layers", wait_sec=4.0)
        time.sleep(2.5 * min(scale, 1.8))
        safe_click_text(page, "Soil", wait_sec=2.0)
        safe_click_text(page, "Illegal Mining", wait_sec=2.5)
        time.sleep(3.0 * min(scale, 2.0))

    elif chapter_idx == 4:
        # Core Field Datasets tour
        routes = [
            ("/ldn", 3.5),
            ("/soil", 3.8),
            ("/interventions", 3.5),
            ("/drylands", 3.2),
            ("/gallery", 2.8),
            ("/database", 3.2),
        ]
        per_route_extra = max(0.0, (target_dur - 22.0) / len(routes))
        for route, base_wait in routes:
            safe_goto(page, f"{web_url}{route}", wait_sec=base_wait)
            if route in ("/gallery", "/database"):
                smooth_scroll(page, 360, steps=10, delay=0.12)
            time.sleep(per_route_extra)

    elif chapter_idx == 5:
        # Mobile Field Suite (hosted on localhost:5173)
        safe_goto(page, mobile_url, wait_sec=3.0)
        time.sleep(2.0 * min(scale, 1.6))
        smooth_scroll(page, 320, steps=10, delay=0.14)
        time.sleep(1.8 * min(scale, 1.6))
        # Open Soil or LDN module if clickable
        if not safe_click_text(page, "SO1", wait_sec=2.5):
            safe_click_text(page, "Land Degradation", wait_sec=2.5)
        smooth_scroll(page, 420, steps=12, delay=0.15)
        time.sleep(2.2 * min(scale, 1.8))
        safe_click_text(page, "Polygon", wait_sec=2.2)
        smooth_scroll(page, 350, steps=10, delay=0.14)
        time.sleep(2.0 * min(scale, 1.8))

    elif chapter_idx == 6:
        # Evidence Registry & Verification Queues
        safe_goto(page, f"{web_url}/evidence/registry", wait_sec=3.0)
        smooth_scroll(page, 460, steps=12, delay=0.14)
        time.sleep(3.0 * min(scale, 2.0))
        safe_goto(page, f"{web_url}/verification", wait_sec=3.0)
        smooth_scroll(page, 460, steps=12, delay=0.14)
        time.sleep(3.0 * min(scale, 2.0))

    elif chapter_idx == 7:
        # Analytics & UNCCD PRAIS 4 Reporting Desk
        safe_goto(page, f"{web_url}/analytics", wait_sec=3.2)
        smooth_scroll(page, 520, steps=14, delay=0.14)
        time.sleep(3.0 * min(scale, 2.0))
        safe_goto(page, f"{web_url}/reporting-desk", wait_sec=3.2)
        smooth_scroll(page, 520, steps=14, delay=0.14)
        time.sleep(3.0 * min(scale, 2.0))

    elif chapter_idx == 8:
        # Settings & System Admin
        safe_goto(page, f"{web_url}/settings", wait_sec=2.8)
        time.sleep(2.0 * min(scale, 1.6))
        safe_click_text(page, "Profile", wait_sec=1.8)
        safe_click_text(page, "Security", wait_sec=1.8)
        safe_goto(page, f"{web_url}/admin", wait_sec=3.0)
        smooth_scroll(page, 520, steps=14, delay=0.14)
        time.sleep(2.5 * min(scale, 1.8))

    elif chapter_idx == 9:
        # Contact Administrator & Helpdesk
        safe_goto(page, f"{web_url}/support", wait_sec=2.8)
        smooth_scroll(page, 480, steps=12, delay=0.14)
        time.sleep(2.2 * min(scale, 1.8))
        safe_click_text(page, "Admin Inbox", wait_sec=2.5)
        smooth_scroll(page, 380, steps=10, delay=0.14)

    elif chapter_idx == 10:
        # Mobile App APK Distribution & Rollout Summary
        safe_goto(page, f"{web_url}/mobile-app", wait_sec=3.0)
        smooth_scroll(page, 520, steps=14, delay=0.14)
        time.sleep(2.5 * min(scale, 1.8))
        smooth_scroll(page, 520, steps=14, delay=0.14)
        time.sleep(2.0 * min(scale, 1.8))

    pace_remaining(t0, target_dur, page)


# ---------------------------------------------------------------------------
# Main Pipeline
# ---------------------------------------------------------------------------

def capture_title_slides(
    pw,
    build_dir: Path,
    width: int,
    height: int,
    total_slides: int = 12,
) -> List[Path]:
    slides_dir = build_dir / "slides"
    slides_dir.mkdir(parents=True, exist_ok=True)
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": width, "height": height})
    paths: List[Path] = []
    file_url = SLIDES_HTML.as_uri()
    for i in range(total_slides):
        out_png = slides_dir / f"slide_{i:02d}.png"
        page.goto(f"{file_url}?slide={i}&capture=1", wait_until="load")
        time.sleep(0.25)
        page.screenshot(path=str(out_png), full_page=False)
        paths.append(out_png)
    browser.close()
    return paths


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate narrated EMA LDN walkthrough MP4 video.")
    parser.add_argument("--mode", choices=["executive", "full"], default="executive",
                        help="'executive' (~5-6 min all-chapter cut) or 'full' (~20-30 min deep training cut)")
    parser.add_argument("--voice", default="en-ZA-LukeNeural",
                        help="Edge-TTS neural voice (e.g., en-ZA-LukeNeural, en-GB-RyanNeural)")
    parser.add_argument("--rate", default="-4%",
                        help="Speech rate adjustment (e.g., -4%% for measured institutional pacing)")
    parser.add_argument("--fullhd", action="store_true", help="Render at 1920x1080 instead of 1280x720")
    parser.add_argument("--web-url", default="http://localhost:3001", help="Running Next.js web app URL")
    parser.add_argument("--mobile-url", default="http://localhost:5173", help="Running Mobile Vite app URL")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="Final MP4 output path")
    parser.add_argument("--chapters", default="", help="Optional comma-separated subset of chapters e.g. 1,2,3")
    args = parser.parse_args()

    width, height = (1920, 1080) if args.fullhd else (1280, 720)
    output_path = Path(args.output).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    build_dir = DEFAULT_BUILD_DIR / args.mode
    if build_dir.exists():
        shutil.rmtree(build_dir, ignore_errors=True)
    build_dir.mkdir(parents=True, exist_ok=True)

    selected_chapters = CHAPTERS
    if args.chapters.strip():
        wanted = {int(x.strip()) for x in args.chapters.split(",") if x.strip()}
        selected_chapters = [c for c in CHAPTERS if c.index in wanted]

    print(f"=== EMA Zimbabwe LDN Walkthrough Video Generator ===")
    print(f"Mode:       {args.mode}")
    print(f"Resolution: {width}x{height} @ 30fps")
    print(f"Voice:      {args.voice} (rate {args.rate})")
    print(f"Chapters:   {[c.index for c in selected_chapters]}")
    print(f"Output:     {output_path}\n")

    segments: List[Path] = []
    audio_dir = build_dir / "audio"
    clips_dir = build_dir / "clips"
    raw_dir = build_dir / "raw_video"
    for d in (audio_dir, clips_dir, raw_dir):
        d.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as pw:
        print("[1/4] Rendering EMA chapter title slides...")
        slide_pngs = capture_title_slides(pw, build_dir, width, height, total_slides=12)

        # --- Intro Slide ---
        print("[2/4] Generating Intro title card & voiceover...")
        intro_mp3 = audio_dir / "00_intro.mp3"
        synthesize_tts(INTRO_NARRATION[args.mode], intro_mp3, args.voice, args.rate)
        intro_mp4 = clips_dir / "00_intro.mp4"
        intro_dur = build_slide_clip(slide_pngs[0], intro_mp3, intro_mp4, width, height, pad_seconds=0.8)
        segments.append(intro_mp4)
        print(f"      Intro clip ready ({intro_dur:.1f}s)")

        # --- Chapters ---
        print("[3/4] Recording live chapters & synthesizing narration...")
        browser = pw.chromium.launch(headless=True)

        for ch in selected_chapters:
            print(f"\n  --- Chapter {ch.index:02d}: {ch.title_announcement} ---")

            # A. Chapter Title Card
            ch_title_mp3 = audio_dir / f"ch{ch.index:02d}_title.mp3"
            synthesize_tts(ch.title_announcement, ch_title_mp3, args.voice, args.rate)
            ch_title_mp4 = clips_dir / f"ch{ch.index:02d}_title.mp4"
            t_dur = build_slide_clip(slide_pngs[ch.slide_index], ch_title_mp3, ch_title_mp4, width, height, pad_seconds=0.7)
            segments.append(ch_title_mp4)
            print(f"      Title card ready ({t_dur:.1f}s)")

            # B. Chapter Narration Audio
            narration = ch.narration_full if args.mode == "full" else ch.narration_executive
            ch_demo_mp3 = audio_dir / f"ch{ch.index:02d}_demo.mp3"
            audio_dur = synthesize_tts(narration, ch_demo_mp3, args.voice, args.rate)
            print(f"      Narration synthesized ({audio_dur:.1f}s)")

            # C. Live Browser Recording
            ch_raw_dir = raw_dir / f"ch{ch.index:02d}"
            ch_raw_dir.mkdir(parents=True, exist_ok=True)
            context = browser.new_context(
                viewport={"width": width, "height": height},
                record_video_dir=str(ch_raw_dir),
                record_video_size={"width": width, "height": height},
                device_scale_factor=1,
            )
            page = context.new_page()

            if not ch.is_mobile:
                ensure_signed_in(page, args.web_url)

            run_chapter_choreography(ch.index, page, args.web_url, args.mobile_url, audio_dur + 0.8)

            video_obj = page.video
            context.close()
            raw_webm = Path(video_obj.path())

            # D. Merge Video + Voiceover
            ch_demo_mp4 = clips_dir / f"ch{ch.index:02d}_demo.mp4"
            d_dur = merge_demo_clip(raw_webm, ch_demo_mp3, ch_demo_mp4, width, height, pad_seconds=0.8)
            segments.append(ch_demo_mp4)
            print(f"      Live demo clip merged ({d_dur:.1f}s)")

        browser.close()

        # --- Outro Slide ---
        print("\n[4/4] Generating Outro & stitching final MP4...")
        outro_mp3 = audio_dir / "99_outro.mp3"
        synthesize_tts(OUTRO_NARRATION[args.mode], outro_mp3, args.voice, args.rate)
        outro_mp4 = clips_dir / "99_outro.mp4"
        outro_dur = build_slide_clip(slide_pngs[11], outro_mp3, outro_mp4, width, height, pad_seconds=1.2)
        segments.append(outro_mp4)
        print(f"      Outro clip ready ({outro_dur:.1f}s)")

    # Concatenate all normalized segments
    concat_file = build_dir / "concat.txt"
    concat_lines = [f"file '{seg.resolve().as_posix()}'" for seg in segments]
    concat_file.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")

    run_cmd([
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", str(concat_file),
        "-c", "copy",
        "-movflags", "+faststart",
        str(output_path),
    ])

    final_dur = get_media_duration(output_path)
    size_mb = output_path.stat().st_size / (1024 * 1024)
    mins = int(final_dur // 60)
    secs = int(final_dur % 60)
    print(f"\nSUCCESS! Walkthrough video rendered:")
    print(f"  Path:     {output_path}")
    print(f"  Duration: {mins:02d}:{secs:02d} ({final_dur:.1f}s)")
    print(f"  Size:     {size_mb:.2f} MB")


if __name__ == "__main__":
    main()
