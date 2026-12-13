#!/usr/bin/env python3
"""
Zimbabwe EMA Land Degradation Neutrality (LDN) National Platform
Studio-Grade 1080p Training Video Generator

Key Features:
  - True 1920x1080 Full HD capture via Chromium CDP Page.startScreencast (JPEG q=96)
    encoded directly to H.264 High Profile (crf 15) — crystal-clear UI text & maps.
  - Natural human-sounding Multilingual HD voice (en-US-AndrewMultilingualNeural).
  - Visible animated training cursor + golden/emerald click ripple highlights +
    target button spotlight outline + bottom-left step caption bar.
  - Realistic Android Smartphone Studio Frame for Chapter 5 (scripts/mobile_phone_stage.html)
    with live tap ripples directly on the phone screen and dynamic right-hand callouts.
  - Granular sub-step synchronization (~40+ sub-steps across 10 chapters) so every
    button click matches the exact second it is explained.

Usage:
  # Full ~28-30 minute 1080p training master (all 10 chapters):
  python scripts/generate_walkthrough_video.py --output exports/EMA_LDN_Training_Master_1080p.mp4

  # Quick 1-chapter / 2-chapter quality check (e.g. Web + Mobile Phone):
  python scripts/generate_walkthrough_video.py --chapters 1,5 --output exports/EMA_LDN_Preview_1080p.mp4
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import concurrent.futures
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import List, Optional, Tuple

import edge_tts
from playwright.sync_api import CDPSession, Frame, Page, sync_playwright

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from training_narration import (  # noqa: E402
    CURRICULUM,
    INTRO_TEXT,
    OUTRO_TEXT,
    ChapterCurriculum,
    SubStep,
)

SLIDES_HTML = SCRIPT_DIR / "video_title_slides.html"
PHONE_STAGE_HTML = SCRIPT_DIR / "mobile_phone_stage.html"
BUILD_ROOT = ROOT_DIR / "exports" / "training_1080p_build"
DEFAULT_OUTPUT = ROOT_DIR / "exports" / "EMA_LDN_Training_Master_1080p.mp4"

WIDTH = 1920
HEIGHT = 1080


# ---------------------------------------------------------------------------
# FFmpeg / FFprobe / Edge-TTS Utilities
# ---------------------------------------------------------------------------

def run_cmd(cmd: List[str], check: bool = True) -> subprocess.CompletedProcess:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if check and proc.returncode != 0:
        raise RuntimeError(
            f"Command failed ({proc.returncode}): {' '.join(cmd)}\nSTDERR:\n{proc.stderr[-1800:]}"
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


async def _tts_async(text: str, out_mp3: Path, voice: str, rate: str) -> None:
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    await asyncio.wait_for(communicate.save(str(out_mp3)), timeout=65.0)


def synthesize_tts(text: str, out_mp3: Path, voice: str, rate: str = "+0%") -> float:
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    if out_mp3.exists() and out_mp3.stat().st_size > 2000:
        return get_media_duration(out_mp3)

    def _worker(v: str) -> None:
        asyncio.run(_tts_async(text, out_mp3, v, rate))

    candidates = [voice, voice, voice, "en-AU-WilliamMultilingualNeural"]
    last_exc: Optional[Exception] = None
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        for attempt, v in enumerate(candidates, 1):
            try:
                if out_mp3.exists() and out_mp3.stat().st_size < 2000:
                    out_mp3.unlink(missing_ok=True)
                pool.submit(_worker, v).result(timeout=70.0)
                if out_mp3.exists() and out_mp3.stat().st_size > 2000:
                    return get_media_duration(out_mp3)
            except Exception as exc:
                last_exc = exc
                print(f"    [TTS] Attempt {attempt} ({v}) failed: {exc}; retrying...", flush=True)
                time.sleep(2.0)
    raise RuntimeError(f"TTS synthesis failed after retries for {out_mp3.name}: {last_exc}")


def build_slide_clip(
    png_path: Path,
    audio_path: Path,
    out_mp4: Path,
    pad_seconds: float = 0.75,
) -> float:
    audio_dur = get_media_duration(audio_path)
    total_dur = audio_dur + pad_seconds
    run_cmd([
        "ffmpeg", "-y",
        "-loop", "1", "-framerate", "30", "-i", str(png_path),
        "-i", str(audio_path),
        "-filter_complex",
        f"[0:v]scale={WIDTH}:{HEIGHT}:flags=lanczos,format=yuv420p[v];"
        f"[1:a]apad=pad_dur={pad_seconds:.2f},aresample=48000[a]",
        "-map", "[v]", "-map", "[a]",
        "-t", f"{total_dur:.3f}",
        "-c:v", "libx264", "-profile:v", "high", "-level", "4.1",
        "-preset", "faster", "-crf", "15",
        "-r", "30", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        str(out_mp4),
    ])
    return total_dur


# ---------------------------------------------------------------------------
# High-Quality 1080p CDP Screencast Recorder (Zero WebM Blur!)
# ---------------------------------------------------------------------------

class CDPScreenRecorder:
    """
    Captures crisp 1920x1080 JPEG (q=96) frames straight from Chromium's compositor
    via CDP Page.startScreencast, preserving exact wall-clock timestamps and
    encoding directly to high-profile H.264 MP4 synced with sub-step narration.
    """

    def __init__(self, page: Page, frames_dir: Path) -> None:
        self.page = page
        self.frames_dir = frames_dir
        self.frames_dir.mkdir(parents=True, exist_ok=True)
        self.cdp: Optional[CDPSession] = None
        self.frames: List[Tuple[Path, float]] = []
        self.start_ts: float = 0.0
        self.active: bool = False
        self._counter: int = 0

    def _on_frame(self, params: dict) -> None:
        if not self.active:
            return
        now = time.perf_counter()
        session_id = params.get("sessionId")
        data_b64 = params.get("data", "")
        try:
            if self.cdp and session_id is not None:
                self.cdp.send("Page.screencastFrameAck", {"sessionId": session_id})
        except Exception:
            pass
        if not data_b64:
            return
        self._counter += 1
        frame_path = self.frames_dir / f"f_{self._counter:06d}.jpg"
        frame_path.write_bytes(base64.b64decode(data_b64))
        self.frames.append((frame_path, now))

    def start(self) -> None:
        self.frames.clear()
        self._counter = 0
        self.cdp = self.page.context.new_cdp_session(self.page)
        self.cdp.on("Page.screencastFrame", self._on_frame)
        self.active = True
        self.start_ts = time.perf_counter()
        # Capture an immediate initial frame so t=0 is never empty
        init_path = self.frames_dir / "f_000000.jpg"
        try:
            self.page.screenshot(path=str(init_path), type="jpeg", quality=96)
            self.frames.append((init_path, self.start_ts))
        except Exception:
            pass
        self.cdp.send("Page.startScreencast", {
            "format": "jpeg",
            "quality": 96,
            "maxWidth": WIDTH,
            "maxHeight": HEIGHT,
            "everyNthFrame": 1,
        })

    def stop_and_encode(self, audio_path: Path, out_mp4: Path, pad_seconds: float = 0.6) -> float:
        end_ts = time.perf_counter()
        # Grab a crisp final frame before stopping
        try:
            self._counter += 1
            last_path = self.frames_dir / f"f_{self._counter:06d}.jpg"
            self.page.screenshot(path=str(last_path), type="jpeg", quality=96)
            self.frames.append((last_path, end_ts))
        except Exception:
            pass

        self.active = False
        try:
            if self.cdp:
                self.cdp.send("Page.stopScreencast")
                self.cdp.detach()
        except Exception:
            pass
        self.cdp = None

        if not self.frames:
            raise RuntimeError("CDPScreenRecorder captured 0 frames.")

        audio_dur = get_media_duration(audio_path)
        target_dur = audio_dur + pad_seconds

        # Build wall-clock-accurate concat manifest
        lines: List[str] = []
        total_video_dur = 0.0
        for idx, (fpath, ts) in enumerate(self.frames):
            if idx + 1 < len(self.frames):
                dur = max(0.016, self.frames[idx + 1][1] - ts)
            else:
                # Hold final crisp frame through end of narration + pad
                dur = max(0.2, target_dur - total_video_dur + 0.3)
            total_video_dur += dur
            lines.append(f"file '{fpath.resolve().as_posix()}'")
            lines.append(f"duration {dur:.4f}")
        # FFmpeg concat demuxer requires repeating last file path
        lines.append(f"file '{self.frames[-1][0].resolve().as_posix()}'")

        manifest = self.frames_dir / "frames.txt"
        manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")

        run_cmd([
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0", "-i", str(manifest),
            "-i", str(audio_path),
            "-filter_complex",
            f"[0:v]scale={WIDTH}:{HEIGHT}:flags=lanczos,fps=30,format=yuv420p[v];"
            f"[1:a]apad=pad_dur={pad_seconds:.2f},aresample=48000[a]",
            "-map", "[v]", "-map", "[a]",
            "-t", f"{target_dur:.3f}",
            "-c:v", "libx264", "-profile:v", "high", "-level", "4.1",
            "-preset", "faster", "-crf", "15",
            "-r", "30", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            str(out_mp4),
        ])

        # Clean up raw JPEGs immediately to keep disk footprint tiny
        shutil.rmtree(self.frames_dir, ignore_errors=True)
        return target_dur


# ---------------------------------------------------------------------------
# Visible Training Cursor, Click Ripple & Step Caption Overlay
# ---------------------------------------------------------------------------

OVERLAY_JS = r"""
(() => {
  if (window.__emaTrainingOverlay) return;
  window.__emaTrainingOverlay = true;

  const style = document.createElement('style');
  style.id = 'ema-training-style';
  style.textContent = `
    #ema-cursor {
      position: fixed;
      top: 0; left: 0;
      width: 30px; height: 30px;
      pointer-events: none;
      z-index: 2147483647;
      transform: translate3d(960px, 540px, 0);
      transition: transform 0.44s cubic-bezier(0.22, 1, 0.36, 1);
      filter: drop-shadow(0 3px 6px rgba(0,0,0,0.42));
    }
    .ema-ripple-outer {
      position: fixed;
      width: 18px; height: 18px;
      margin-left: -9px; margin-top: -9px;
      border-radius: 50%;
      border: 4px solid #c9a227;
      background: rgba(201, 162, 39, 0.28);
      pointer-events: none;
      z-index: 2147483646;
      animation: emaRippleExpand 0.72s cubic-bezier(0.16, 1, 0.3, 1) forwards;
    }
    .ema-ripple-inner {
      position: fixed;
      width: 14px; height: 14px;
      margin-left: -7px; margin-top: -7px;
      border-radius: 50%;
      border: 3px solid #0b5d2d;
      pointer-events: none;
      z-index: 2147483646;
      animation: emaRippleExpand 0.56s cubic-bezier(0.16, 1, 0.3, 1) 0.08s forwards;
    }
    @keyframes emaRippleExpand {
      0%   { transform: scale(0.6); opacity: 1; }
      100% { transform: scale(4.2); opacity: 0; }
    }
    .ema-spotlight-ring {
      position: fixed;
      pointer-events: none;
      z-index: 2147483645;
      border: 3px solid #c9a227;
      border-radius: 8px;
      box-shadow: 0 0 0 6px rgba(201, 162, 39, 0.25), 0 0 18px rgba(4, 48, 22, 0.25);
      transition: opacity 0.25s ease;
    }
    #ema-step-bar {
      position: fixed;
      left: 24px;
      bottom: 22px;
      z-index: 2147483644;
      pointer-events: none;
      display: flex;
      align-items: center;
      gap: 12px;
      background: rgba(4, 48, 22, 0.94);
      color: #ffffff;
      border: 1.5px solid #c9a227;
      border-radius: 6px;
      padding: 10px 18px;
      font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Arial, sans-serif;
      box-shadow: 0 10px 28px rgba(0, 0, 0, 0.32);
      max-width: 780px;
    }
    #ema-step-bar .step-id {
      background: #c9a227;
      color: #043016;
      font-weight: 800;
      font-size: 13px;
      letter-spacing: 0.06em;
      padding: 3px 9px;
      border-radius: 4px;
      flex-shrink: 0;
    }
    #ema-step-bar .step-text {
      font-size: 15px;
      font-weight: 600;
      letter-spacing: 0.01em;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
  `;
  document.head.appendChild(style);

  const cursor = document.createElement('div');
  cursor.id = 'ema-cursor';
  cursor.innerHTML = `
    <svg width="30" height="30" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg">
      <path d="M4 2.5L23.5 13.8L14.5 15.8L10.6 24.5L4 2.5Z"
            fill="#FFFFFF" stroke="#043016" stroke-width="2.2" stroke-linejoin="round"/>
      <circle cx="4.5" cy="3.5" r="2" fill="#c9a227"/>
    </svg>
  `;
  document.body.appendChild(cursor);

  const bar = document.createElement('div');
  bar.id = 'ema-step-bar';
  bar.innerHTML = `<span class="step-id" id="ema-step-id">STEP</span><span class="step-text" id="ema-step-text">Training Walkthrough</span>`;
  document.body.appendChild(bar);

  window.__emaMoveCursor = (x, y) => {
    const c = document.getElementById('ema-cursor');
    if (c) c.style.transform = `translate3d(${Math.round(x)}px, ${Math.round(y)}px, 0)`;
  };

  window.__emaClickRipple = (x, y) => {
    for (const cls of ['ema-ripple-outer', 'ema-ripple-inner']) {
      const r = document.createElement('div');
      r.className = cls;
      r.style.left = `${Math.round(x)}px`;
      r.style.top = `${Math.round(y)}px`;
      document.body.appendChild(r);
      setTimeout(() => r.remove(), 800);
    }
  };

  window.__emaSpotlightRect = (rect, durationMs = 1100) => {
    const ring = document.createElement('div');
    ring.className = 'ema-spotlight-ring';
    ring.style.left = `${Math.max(0, rect.x - 5)}px`;
    ring.style.top = `${Math.max(0, rect.y - 5)}px`;
    ring.style.width = `${rect.width + 10}px`;
    ring.style.height = `${rect.height + 10}px`;
    document.body.appendChild(ring);
    setTimeout(() => { ring.style.opacity = '0'; }, Math.max(200, durationMs - 250));
    setTimeout(() => ring.remove(), durationMs + 100);
  };

  window.__emaSetStep = (stepId, label) => {
    const idEl = document.getElementById('ema-step-id');
    const txtEl = document.getElementById('ema-step-text');
    if (idEl) idEl.textContent = `STEP ${stepId}`;
    if (txtEl) txtEl.textContent = label;
  };
})();
"""


class TrainingDirector:
    """Drives visible cursor motion, click highlight rings, spotlight boxes, and step captions."""

    def __init__(self, page: Page) -> None:
        self.page = page

    def ensure_overlay(self, step_id: str, label: str) -> None:
        try:
            self.page.evaluate(OVERLAY_JS)
            self.page.evaluate(
                "([id, lbl]) => window.__emaSetStep && window.__emaSetStep(id, lbl)",
                [step_id, label],
            )
        except Exception:
            pass

    def goto(self, url: str, step_id: str, label: str, wait_sec: float = 2.0) -> None:
        try:
            self.page.goto(url, wait_until="domcontentloaded", timeout=25000)
        except Exception:
            pass
        try:
            self.page.wait_for_load_state("networkidle", timeout=6000)
        except Exception:
            pass
        self.ensure_overlay(step_id, label)
        time.sleep(wait_sec)

    def move_to(self, x: float, y: float, wait_sec: float = 0.5) -> None:
        try:
            self.page.evaluate("([x, y]) => window.__emaMoveCursor && window.__emaMoveCursor(x, y)", [x, y])
        except Exception:
            pass
        time.sleep(wait_sec)

    def highlight_and_click_locator(self, locator, wait_after: float = 1.2, offset_xy: Tuple[float, float] = (0, 0)) -> bool:
        try:
            if not locator.is_visible(timeout=2500):
                return False
            try:
                locator.scroll_into_view_if_needed(timeout=2000)
            except Exception:
                pass
            box = locator.bounding_box()
            if not box:
                return False
            cx = box["x"] + box["width"] / 2.0 + offset_xy[0]
            cy = box["y"] + box["height"] / 2.0 + offset_xy[1]
            self.move_to(cx, cy, wait_sec=0.48)
            rect = {
                "x": box["x"] + offset_xy[0],
                "y": box["y"] + offset_xy[1],
                "width": box["width"],
                "height": box["height"],
            }
            self.page.evaluate("([r]) => window.__emaSpotlightRect && window.__emaSpotlightRect(r, 1200)", [rect])
            time.sleep(0.22)
            self.page.evaluate("([x, y]) => window.__emaClickRipple && window.__emaClickRipple(x, y)", [cx, cy])
            locator.click(timeout=3500)
            time.sleep(wait_after)
            return True
        except Exception:
            return False

    def click_text(self, text: str, wait_after: float = 1.2) -> bool:
        return self.highlight_and_click_locator(self.page.get_by_text(text, exact=False).first, wait_after)

    def click_button(self, name: str, wait_after: float = 1.2) -> bool:
        loc = self.page.get_by_role("button", name=name, exact=False).first
        if self.highlight_and_click_locator(loc, wait_after):
            return True
        return self.click_text(name, wait_after)

    def click_link(self, name: str, wait_after: float = 1.4) -> bool:
        loc = self.page.get_by_role("link", name=name, exact=False).first
        if self.highlight_and_click_locator(loc, wait_after):
            return True
        return self.click_text(name, wait_after)

    def spotlight_locator(self, locator, hold_sec: float = 1.4, offset_xy: Tuple[float, float] = (0, 0)) -> bool:
        try:
            if not locator.is_visible(timeout=2000):
                return False
            box = locator.bounding_box()
            if not box:
                return False
            cx = box["x"] + box["width"] / 2.0 + offset_xy[0]
            cy = box["y"] + box["height"] / 2.0 + offset_xy[1]
            self.move_to(cx, cy, wait_sec=0.45)
            rect = {
                "x": box["x"] + offset_xy[0],
                "y": box["y"] + offset_xy[1],
                "width": box["width"],
                "height": box["height"],
            }
            self.page.evaluate(
                "([r, ms]) => window.__emaSpotlightRect && window.__emaSpotlightRect(r, ms)",
                [rect, int(hold_sec * 1000)],
            )
            time.sleep(hold_sec)
            return True
        except Exception:
            return False

    def click_in_phone(self, text: str, wait_after: float = 1.4) -> bool:
        """Visibly moves the cursor onto the Android phone iframe screen and taps a button/text."""
        try:
            iframe_el = self.page.locator("#mobile-iframe")
            ibox = iframe_el.bounding_box()
            if not ibox:
                return False
            floc = self.page.frame_locator("#mobile-iframe")
            target = floc.get_by_text(text, exact=False).first
            if not target.is_visible(timeout=2500):
                return False
            try:
                target.scroll_into_view_if_needed(timeout=2000)
            except Exception:
                pass
            tbox = target.bounding_box()
            if not tbox:
                return False
            # bounding_box() inside frame_locator already returns page coordinates in Playwright
            cx = tbox["x"] + tbox["width"] / 2.0
            cy = tbox["y"] + tbox["height"] / 2.0
            self.move_to(cx, cy, wait_sec=0.48)
            self.page.evaluate("([r]) => window.__emaSpotlightRect && window.__emaSpotlightRect(r, 1100)", [tbox])
            time.sleep(0.22)
            self.page.evaluate("([x, y]) => window.__emaClickRipple && window.__emaClickRipple(x, y)", [cx, cy])
            target.click(timeout=3500)
            time.sleep(wait_after)
            return True
        except Exception:
            return False

    def scroll_phone(self, dy: int, steps: int = 10) -> None:
        try:
            frame = self.page.frame(url="*localhost:5173*") or (
                self.page.frames[1] if len(self.page.frames) > 1 else None
            )
            if not frame:
                return
            step = dy / max(steps, 1)
            for _ in range(steps):
                frame.evaluate(f"window.scrollBy(0, {step:.1f})")
                time.sleep(0.11)
        except Exception:
            pass

    def smooth_scroll(self, dy: int, steps: int = 14, delay: float = 0.11) -> None:
        step = dy / max(steps, 1)
        for _ in range(steps):
            try:
                self.page.evaluate(f"window.scrollBy(0, {step:.1f})")
            except Exception:
                pass
            time.sleep(delay)

    def set_phone_callout(self, badge: str, title: str, desc: str, bullets: List[str], net: str = "OFFLINE READY") -> None:
        try:
            self.page.evaluate(
                "([b, t, d, bl, n]) => window.setPhoneStep && window.setPhoneStep(b, t, d, bl, n)",
                [badge, title, desc, bullets, net],
            )
        except Exception:
            pass


def ensure_signed_in(page: Page, web_url: str) -> None:
    try:
        page.goto(f"{web_url}/national-overview", wait_until="domcontentloaded", timeout=20000)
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
        time.sleep(0.4)
    except Exception:
        pass


def pace_until(t0: float, target_dur: float, tr: TrainingDirector, idle_scroll: bool = False) -> None:
    remaining = target_dur - (time.perf_counter() - t0)
    if remaining <= 0.4:
        return
    if idle_scroll and remaining > 4.0:
        time.sleep(remaining * 0.4)
        tr.smooth_scroll(220, steps=10, delay=0.1)
        left = target_dur - (time.perf_counter() - t0)
        if left > 0.3:
            time.sleep(left)
    else:
        time.sleep(remaining)


# ---------------------------------------------------------------------------
# Synchronized Sub-Step Interactive Choreography (Every Button & Feature!)
# ---------------------------------------------------------------------------

def execute_substep(
    substep: SubStep,
    tr: TrainingDirector,
    web_url: str,
    mobile_url: str,
    target_dur: float,
) -> None:
    sid = substep.step_id
    lbl = substep.label
    t0 = time.perf_counter()
    tr.ensure_overlay(sid, lbl)

    # ---------------- CHAPTER 1 ----------------
    if sid == "1.1":
        tr.goto(f"{web_url}/national-overview", sid, lbl, wait_sec=2.0)
        # Sweep cursor gently down the 3 sidebar sections to highlight navigation
        for y in (190, 260, 340, 440, 560, 720, 860):
            tr.move_to(135, y, wait_sec=0.8)
        tr.move_to(620, 260, wait_sec=0.6)

    elif sid == "1.2":
        tr.ensure_overlay(sid, lbl)
        for x in (440, 780, 1140, 1520):
            tr.move_to(x, 270, wait_sec=1.3)
            tr.page.evaluate("([x,y]) => window.__emaClickRipple && window.__emaClickRipple(x,y)", [x, 270])
            time.sleep(0.8)

    elif sid == "1.3":
        tr.ensure_overlay(sid, lbl)
        tr.smooth_scroll(480, steps=16, delay=0.12)
        tr.move_to(720, 460, wait_sec=1.2)
        tr.smooth_scroll(460, steps=16, delay=0.12)
        tr.move_to(1180, 520, wait_sec=1.2)

    elif sid == "1.4":
        tr.ensure_overlay(sid, lbl)
        tr.smooth_scroll(-960, steps=14, delay=0.09)
        tr.move_to(1760, 42, wait_sec=1.2)
        tr.click_link("Submit Data", wait_after=1.5)

    # ---------------- CHAPTER 2 ----------------
    elif sid == "2.1":
        tr.goto(f"{web_url}/submit-data", sid, lbl, wait_sec=2.0)
        tr.spotlight_locator(tr.page.get_by_text("Submit Field Data", exact=False).first, hold_sec=1.4)
        tr.spotlight_locator(tr.page.get_by_text("Register Dataset", exact=False).first, hold_sec=1.4)
        tr.spotlight_locator(tr.page.get_by_text("Dataset Catalogue", exact=False).first, hold_sec=1.4)

    elif sid == "2.2":
        tr.ensure_overlay(sid, lbl)
        # Demonstrate cascading Province -> District dropdown
        selects = tr.page.locator("select")
        try:
            count = selects.count()
            if count >= 2:
                # Module dropdown
                tr.highlight_and_click_locator(selects.nth(0), wait_after=0.8)
                # Province dropdown -> pick Masvingo
                prov = selects.nth(1)
                tr.spotlight_locator(prov, hold_sec=1.2)
                prov.select_option(label="Masvingo")
                time.sleep(0.9)
                if count >= 3:
                    dist = selects.nth(2)
                    tr.spotlight_locator(dist, hold_sec=1.5)
                    opts = dist.locator("option").all_text_contents()
                    if len(opts) > 1:
                        dist.select_option(index=1)
        except Exception:
            pass
        tr.smooth_scroll(260, steps=10, delay=0.1)

    elif sid == "2.3":
        tr.ensure_overlay(sid, lbl)
        tr.smooth_scroll(320, steps=12, delay=0.12)
        inputs = tr.page.locator("input[type='text'], input[type='number'], textarea")
        try:
            for i in range(min(3, inputs.count())):
                tr.spotlight_locator(inputs.nth(i), hold_sec=1.0)
        except Exception:
            pass
        tr.spotlight_locator(tr.page.get_by_role("button", name="Submit", exact=False).first, hold_sec=1.6)

    elif sid == "2.4":
        tr.ensure_overlay(sid, lbl)
        tr.smooth_scroll(-600, steps=10, delay=0.08)
        tr.click_text("Register Dataset", wait_after=1.8)
        tr.smooth_scroll(380, steps=14, delay=0.12)
        tr.smooth_scroll(360, steps=14, delay=0.12)

    elif sid == "2.5":
        tr.ensure_overlay(sid, lbl)
        tr.smooth_scroll(-760, steps=10, delay=0.08)
        tr.click_text("Dataset Catalogue", wait_after=1.8)
        tr.smooth_scroll(380, steps=14, delay=0.12)

    # ---------------- CHAPTER 3 ----------------
    elif sid == "3.1":
        tr.goto(f"{web_url}/layers", sid, lbl, wait_sec=3.5)
        tr.move_to(980, 520, wait_sec=1.4)

    elif sid == "3.2":
        tr.ensure_overlay(sid, lbl)
        for layer_name in ("Soil", "Interventions", "Drylands", "Illegal Mining"):
            tr.click_text(layer_name, wait_after=1.6)
        tr.move_to(1020, 540, wait_sec=1.2)

    elif sid == "3.3":
        tr.ensure_overlay(sid, lbl)
        tr.click_text("Mobile", wait_after=1.8)
        tr.move_to(960, 480, wait_sec=1.5)
        tr.move_to(1120, 560, wait_sec=1.5)

    elif sid == "3.4":
        tr.ensure_overlay(sid, lbl)
        # Highlight map zoom + basemap controls
        tr.spotlight_locator(tr.page.locator(".leaflet-control-zoom-in").first, hold_sec=1.2)
        tr.highlight_and_click_locator(tr.page.locator(".leaflet-control-zoom-in").first, wait_after=1.5)
        tr.spotlight_locator(tr.page.locator(".leaflet-control-layers").first, hold_sec=1.4)
        tr.highlight_and_click_locator(tr.page.locator(".leaflet-control-zoom-out").first, wait_after=1.4)

    # ---------------- CHAPTER 4 ----------------
    elif sid == "4.1":
        tr.goto(f"{web_url}/ldn", sid, lbl, wait_sec=3.0)
        tr.move_to(980, 520, wait_sec=1.5)
        tr.click_text("Project Dashboard", wait_after=2.5)
        tr.smooth_scroll(420, steps=14, delay=0.12)
        tr.smooth_scroll(-420, steps=10, delay=0.08)
        tr.click_text("Spatial Map View", wait_after=1.6)

    elif sid == "4.2":
        tr.goto(f"{web_url}/soil", sid, lbl, wait_sec=3.5)
        tr.move_to(960, 500, wait_sec=1.6)
        tr.click_text("Project Dashboard", wait_after=2.4)
        tr.smooth_scroll(380, steps=12, delay=0.12)

    elif sid == "4.3":
        tr.goto(f"{web_url}/interventions", sid, lbl, wait_sec=3.2)
        tr.click_text("Zoom to Layer", wait_after=2.0)
        tr.move_to(1020, 520, wait_sec=1.4)
        tr.click_text("Project Dashboard", wait_after=2.2)

    elif sid == "4.4":
        tr.goto(f"{web_url}/drylands", sid, lbl, wait_sec=3.2)
        tr.click_text("Zoom to Layer", wait_after=1.8)
        tr.click_text("Project Dashboard", wait_after=2.2)

    elif sid == "4.5":
        tr.goto(f"{web_url}/gallery", sid, lbl, wait_sec=2.6)
        tr.spotlight_locator(tr.page.locator("input").first, hold_sec=1.2)
        tr.smooth_scroll(460, steps=14, delay=0.12)
        tr.smooth_scroll(420, steps=14, delay=0.12)

    elif sid == "4.6":
        tr.goto(f"{web_url}/database", sid, lbl, wait_sec=2.8)
        tr.click_text("Soil Core Samples", wait_after=2.0)
        tr.click_text("Land Degradation", wait_after=1.8)
        # Scroll table body to demonstrate stationary sticky headers & controls
        tr.smooth_scroll(450, steps=16, delay=0.12)
        tr.move_to(960, 260, wait_sec=1.2)
        tr.smooth_scroll(380, steps=14, delay=0.12)

    # ---------------- CHAPTER 5 (MOBILE PHONE STUDIO FRAME!) ----------------
    elif sid == "5.1":
        stage_url = f"{PHONE_STAGE_HTML.as_uri()}?url={mobile_url}"
        tr.goto(stage_url, sid, lbl, wait_sec=2.8)
        tr.set_phone_callout(
            "STEP 5.1 • FIELD HOME SCREEN",
            "Offline-First Daylight Field Interface",
            "Running natively on Android tablets and smartphones in zero-connectivity rural wards.",
            [
                "High-contrast white & forest-green UI readable in direct sunlight",
                "Live Offline Queue indicator at the top of the screen",
                "Zero internet required while capturing GPS & photos in the field",
            ],
            "OFFLINE READY",
        )
        tr.move_to(380, 260, wait_sec=1.2)
        tr.move_to(380, 420, wait_sec=1.2)

    elif sid == "5.2":
        tr.ensure_overlay(sid, lbl)
        tr.set_phone_callout(
            "STEP 5.2 • UNCCD MODULES (SO1–SO5)",
            "Five Integrated Field Capture Modules",
            "Every UNCCD Strategic Objective has its own structured, tap-friendly capture form.",
            [
                "SO1: Land Degradation Condition & Land Cover",
                "SO2: Soil Organic Carbon & Horizon Core Sampling",
                "SO3–SO5: Pressures, Reclamation Interventions & Drylands",
            ],
            "OFFLINE READY",
        )
        tr.scroll_phone(320, steps=12)
        time.sleep(1.4)
        tr.scroll_phone(-320, steps=12)

    elif sid == "5.3":
        tr.ensure_overlay(sid, lbl)
        tr.set_phone_callout(
            "STEP 5.3 • SO1 LDN ASSESSMENT FORM",
            "Structured Dropdowns & Ward Capture",
            "Officers select Province, District, Ward, Land Cover, and Degradation Drivers with zero free-text errors.",
            [
                "Tap SO1 Land Degradation Condition on the Android home screen",
                "Standardized UNCCD land cover & degradation class selectors",
                "Built-in photo attachment for field verification",
            ],
            "OFFLINE READY",
        )
        if not tr.click_in_phone("Land Cover & Degradation", wait_after=2.0):
            tr.click_in_phone("SO1", wait_after=2.0)
        tr.scroll_phone(340, steps=12)

    elif sid == "5.4":
        tr.ensure_overlay(sid, lbl)
        tr.set_phone_callout(
            "STEP 5.4 • POINT GPS & POLYGON WALK",
            "Live Geodesic Area (ha) & Perimeter (m)",
            "Switch seamlessly between single-point GPS lock and walking the boundary of a restoration site.",
            [
                "Point GPS mode locks live coordinates with meter accuracy",
                "Polygon Walk mode traces site perimeters on foot in real time",
                "Automatically computes closed geodesic area in hectares",
            ],
            "GPS LOCKED",
        )
        tr.scroll_phone(360, steps=12)
        tr.click_in_phone("Polygon", wait_after=2.2)
        tr.scroll_phone(220, steps=10)

    elif sid == "5.5":
        tr.ensure_overlay(sid, lbl)
        tr.set_phone_callout(
            "STEP 5.5 • SO2 SOIL CORE SAMPLING",
            "Lab Bag Tag & EMA Laboratory Tracking",
            "Maintains airtight chain-of-custody between physical soil bags and EMA lab carbon analysis.",
            [
                "Captures Sample Bag Tag & EMA Laboratory Reference ID",
                "Logs horizon depth, soil texture, and moisture condition",
                "Links every physical sample to exact GPS coordinates",
            ],
            "OFFLINE READY",
        )
        # Go back to mobile home screen & open SO2 Soil
        if not tr.click_in_phone("Back", wait_after=1.4):
            stage_url = f"{PHONE_STAGE_HTML.as_uri()}?url={mobile_url}"
            tr.goto(stage_url, sid, lbl, wait_sec=2.0)
        if not tr.click_in_phone("SO2", wait_after=2.0):
            tr.click_in_phone("Soil", wait_after=2.0)
        tr.scroll_phone(340, steps=12)

    elif sid == "5.6":
        tr.ensure_overlay(sid, lbl)
        tr.set_phone_callout(
            "STEP 5.6 • OFFLINE QUEUE & ONE-TAP SYNC",
            "Batch Sync to EMA National Platform",
            "Saved observations remain encrypted on-device until network returns, then sync directly to the web portal.",
            [
                "Tap Save Observation to store safely in local offline queue",
                "Reconnect to 4G or Wi-Fi at district station",
                "Tap Sync All Pending -> appears immediately in Evidence Registry",
            ],
            "4G SYNC READY",
        )
        stage_url = f"{PHONE_STAGE_HTML.as_uri()}?url={mobile_url}"
        tr.goto(stage_url, sid, lbl, wait_sec=2.0)
        tr.click_in_phone("Sync", wait_after=2.0)

    # ---------------- CHAPTER 6 ----------------
    elif sid == "6.1":
        tr.goto(f"{web_url}/evidence/registry", sid, lbl, wait_sec=2.8)
        tr.move_to(540, 260, wait_sec=1.2)
        tr.move_to(960, 260, wait_sec=1.2)

    elif sid == "6.2":
        tr.ensure_overlay(sid, lbl)
        tr.smooth_scroll(440, steps=14, delay=0.12)
        tr.move_to(820, 480, wait_sec=1.4)
        tr.smooth_scroll(-440, steps=10, delay=0.09)

    elif sid == "6.3":
        tr.goto(f"{web_url}/verification", sid, lbl, wait_sec=2.8)
        tr.smooth_scroll(380, steps=14, delay=0.12)
        tr.spotlight_locator(tr.page.get_by_text("Approve", exact=False).first, hold_sec=1.5)
        tr.spotlight_locator(tr.page.get_by_text("Reject", exact=False).first, hold_sec=1.2)

    # ---------------- CHAPTER 7 ----------------
    elif sid == "7.1":
        tr.goto(f"{web_url}/analytics", sid, lbl, wait_sec=3.0)
        tr.smooth_scroll(460, steps=14, delay=0.12)
        tr.smooth_scroll(460, steps=14, delay=0.12)

    elif sid == "7.2":
        tr.goto(f"{web_url}/reporting-desk", sid, lbl, wait_sec=3.0)
        tr.move_to(620, 320, wait_sec=1.2)
        tr.smooth_scroll(360, steps=12, delay=0.12)

    elif sid == "7.3":
        tr.ensure_overlay(sid, lbl)
        tr.smooth_scroll(460, steps=14, delay=0.12)
        tr.spotlight_locator(tr.page.get_by_text("Export", exact=False).first, hold_sec=1.6)

    # ---------------- CHAPTER 8 ----------------
    elif sid == "8.1":
        tr.goto(f"{web_url}/settings", sid, lbl, wait_sec=2.6)
        tr.spotlight_locator(tr.page.get_by_text("Account", exact=False).first, hold_sec=1.4)

    elif sid == "8.2":
        tr.ensure_overlay(sid, lbl)
        tr.click_text("Profile", wait_after=2.0)
        tr.click_text("Security", wait_after=2.0)
        tr.click_text("Notifications", wait_after=2.0)

    elif sid == "8.3":
        tr.goto(f"{web_url}/admin", sid, lbl, wait_sec=2.8)
        tr.smooth_scroll(340, steps=12, delay=0.12)

    elif sid == "8.4":
        tr.ensure_overlay(sid, lbl)
        tr.smooth_scroll(580, steps=16, delay=0.12)
        tr.move_to(840, 560, wait_sec=1.5)

    # ---------------- CHAPTER 9 ----------------
    elif sid == "9.1":
        tr.goto(f"{web_url}/support", sid, lbl, wait_sec=2.6)
        tr.smooth_scroll(340, steps=12, delay=0.12)
        tr.spotlight_locator(tr.page.get_by_role("button", name="Submit", exact=False).first, hold_sec=1.5)

    elif sid == "9.2":
        tr.ensure_overlay(sid, lbl)
        tr.smooth_scroll(-360, steps=10, delay=0.08)
        tr.click_text("Admin Inbox", wait_after=2.2)
        tr.smooth_scroll(360, steps=12, delay=0.12)

    # ---------------- CHAPTER 10 ----------------
    elif sid == "10.1":
        tr.goto(f"{web_url}/mobile-app", sid, lbl, wait_sec=2.6)
        tr.spotlight_locator(tr.page.get_by_text("Download", exact=False).first, hold_sec=1.8)

    elif sid == "10.2":
        tr.ensure_overlay(sid, lbl)
        tr.smooth_scroll(480, steps=14, delay=0.12)
        tr.smooth_scroll(480, steps=14, delay=0.12)

    # Hold/pace cleanly so video duration matches exact spoken narration
    pace_until(t0, target_dur, tr, idle_scroll=False)


# ---------------------------------------------------------------------------
# Main Pipeline
# ---------------------------------------------------------------------------

def capture_title_slides(pw, slides_dir: Path, total_slides: int = 12) -> List[Path]:
    slides_dir.mkdir(parents=True, exist_ok=True)
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT})
    paths: List[Path] = []
    file_url = SLIDES_HTML.as_uri()
    for i in range(total_slides):
        out_png = slides_dir / f"slide_{i:02d}.png"
        if not out_png.exists():
            page.goto(f"{file_url}?slide={i}&capture=1", wait_until="load")
            time.sleep(0.25)
            page.screenshot(path=str(out_png), full_page=False)
        paths.append(out_png)
    browser.close()
    return paths


def main() -> None:
    parser = argparse.ArgumentParser(description="Studio-grade 1080p EMA LDN Training Video Generator.")
    parser.add_argument("--voice", default="en-US-AndrewMultilingualNeural",
                        help="Natural HD neural voice (default: en-US-AndrewMultilingualNeural)")
    parser.add_argument("--rate", default="+0%", help="Speech rate (default: +0% natural cadence)")
    parser.add_argument("--web-url", default="http://localhost:3001", help="Web app URL")
    parser.add_argument("--mobile-url", default="http://localhost:5173", help="Mobile Vite app URL")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="Final 1080p MP4 output path")
    parser.add_argument("--chapters", default="", help="Optional comma-separated chapter subset e.g. 1,5")
    parser.add_argument("--resume", action="store_true", help="Reuse already-rendered sub-step MP4 clips")
    args = parser.parse_args()

    output_path = Path(args.output).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    build_dir = BUILD_ROOT
    if not args.resume and build_dir.exists():
        shutil.rmtree(build_dir, ignore_errors=True)
    slides_dir = build_dir / "slides"
    audio_dir = build_dir / "audio"
    clips_dir = build_dir / "clips"
    frames_root = build_dir / "frames"
    for d in (slides_dir, audio_dir, clips_dir, frames_root):
        d.mkdir(parents=True, exist_ok=True)

    selected: List[ChapterCurriculum] = CURRICULUM
    if args.chapters.strip():
        wanted = {int(x.strip()) for x in args.chapters.split(",") if x.strip()}
        selected = [c for c in CURRICULUM if c.index in wanted]

    total_substeps = sum(len(c.substeps) for c in selected)
    print("=== EMA Zimbabwe LDN — Studio 1080p Training Video Generator ===")
    print(f"Resolution: {WIDTH}x{HEIGHT} Full HD (CDP q=96 -> H.264 High crf 15)")
    print(f"Voice:      {args.voice} (rate {args.rate})")
    print(f"Chapters:   {[c.index for c in selected]} ({total_substeps} synchronized sub-steps)")
    print(f"Output:     {output_path}\n")

    segments: List[Path] = []

    with sync_playwright() as pw:
        print("[1/4] Rendering 1080p EMA chapter title slides...")
        slide_pngs = capture_title_slides(pw, slides_dir, total_slides=12)

        # --- Intro ---
        print("[2/4] Generating Intro slide & voiceover...")
        intro_mp3 = audio_dir / "00_intro.mp3"
        intro_mp4 = clips_dir / "00_intro.mp4"
        if not (args.resume and intro_mp4.exists()):
            synthesize_tts(INTRO_TEXT, intro_mp3, args.voice, args.rate)
            d = build_slide_clip(slide_pngs[0], intro_mp3, intro_mp4, pad_seconds=0.8)
            print(f"      Intro ready ({d:.1f}s)")
        segments.append(intro_mp4)

        # --- Live Chapters ---
        print("[3/4] Recording synchronized 1080p chapters with cursor highlights...")
        browser = pw.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": WIDTH, "height": HEIGHT},
            device_scale_factor=1,
        )
        page = context.new_page()
        ensure_signed_in(page, args.web_url)
        tr = TrainingDirector(page)

        for ch in selected:
            print(f"\n  === Chapter {ch.index:02d}: {ch.title_announcement} ===")
            ch_title_mp3 = audio_dir / f"ch{ch.index:02d}_title.mp3"
            ch_title_mp4 = clips_dir / f"ch{ch.index:02d}_title.mp4"
            if not (args.resume and ch_title_mp4.exists()):
                synthesize_tts(ch.title_announcement, ch_title_mp3, args.voice, args.rate)
                td = build_slide_clip(slide_pngs[ch.slide_index], ch_title_mp3, ch_title_mp4, pad_seconds=0.65)
                print(f"    Title card ({td:.1f}s)")
            segments.append(ch_title_mp4)

            for sub in ch.substeps:
                safe_id = sub.step_id.replace(".", "_")
                sub_mp3 = audio_dir / f"step_{safe_id}.mp3"
                sub_mp4 = clips_dir / f"step_{safe_id}.mp4"
                if args.resume and sub_mp4.exists():
                    print(f"    [Skip/Resume] Step {sub.step_id}: {sub.label}")
                    segments.append(sub_mp4)
                    continue

                a_dur = synthesize_tts(sub.narration, sub_mp3, args.voice, args.rate)
                print(f"    Recording Step {sub.step_id} ({a_dur:.1f}s): {sub.label}")

                rec = CDPScreenRecorder(page, frames_root / f"step_{safe_id}")
                rec.start()
                execute_substep(sub, tr, args.web_url, args.mobile_url, a_dur + 0.5)
                c_dur = rec.stop_and_encode(sub_mp3, sub_mp4, pad_seconds=0.55)
                segments.append(sub_mp4)
                print(f"      -> Encoded 1080p clip ({c_dur:.1f}s)")

        context.close()
        browser.close()

        # --- Outro ---
        print("\n[4/4] Generating Outro & stitching final 1080p master...")
        outro_mp3 = audio_dir / "99_outro.mp3"
        outro_mp4 = clips_dir / "99_outro.mp4"
        if not (args.resume and outro_mp4.exists()):
            synthesize_tts(OUTRO_TEXT, outro_mp3, args.voice, args.rate)
            od = build_slide_clip(slide_pngs[11], outro_mp3, outro_mp4, pad_seconds=1.2)
            print(f"      Outro ready ({od:.1f}s)")
        segments.append(outro_mp4)

    concat_file = build_dir / "concat.txt"
    concat_file.write_text(
        "\n".join(f"file '{seg.resolve().as_posix()}'" for seg in segments) + "\n",
        encoding="utf-8",
    )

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
    print(f"\nSUCCESS! 1080p Training Master rendered:")
    print(f"  Path:     {output_path}")
    print(f"  Duration: {mins:02d}:{secs:02d} ({final_dur:.1f}s)")
    print(f"  Size:     {size_mb:.2f} MB")


if __name__ == "__main__":
    main()
