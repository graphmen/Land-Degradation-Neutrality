#!/usr/bin/env python3
"""
Zimbabwe EMA Land Degradation Neutrality (LDN) National Platform
Atomic Beat-Synced 1080p Training Video Studio

Guarantees 100% synchronization between human-like HD voice narration and
on-screen cursor movement, spotlight outlines, click ripples, and live UI actions:
  - Every Beat is 1 short spoken cue (5-12s) paired with ONE exact DOM-verified
    UI action (click_btn, click_link, sweep_sidebar, select_cascade, phone_tap, etc.).
  - True 1920x1080 Full HD capture via Chromium CDP Page.startScreencast (JPEG q=96)
    encoded directly to H.264 High Profile (crf 15, 30 fps) + 48 kHz stereo AAC.
  - Natural Multilingual HD voice (en-US-AndrewMultilingualNeural).
  - Realistic Android Smartphone Studio Frame for Chapter 5.

Usage:
  # Quick sync verification (Chapter 1 Web + Chapter 5 Android Phone):
  python -u scripts/generate_walkthrough_video.py --chapters 1,5 --output exports/EMA_LDN_Synced_Preview_1080p.mp4

  # Full 10-chapter synced 1080p training master (reuses completed beats with --resume):
  python -u scripts/generate_walkthrough_video.py --resume --output exports/EMA_LDN_Synced_Master_1080p.mp4
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import concurrent.futures
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import List, Optional, Tuple

import edge_tts
from playwright.sync_api import CDPSession, Page, sync_playwright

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

SLIDES_HTML = SCRIPT_DIR / "video_title_slides.html"
PHONE_STAGE_HTML = SCRIPT_DIR / "mobile_phone_stage.html"
BUILD_ROOT = ROOT_DIR / "exports" / "training_beats_1080p_build"
DEFAULT_OUTPUT = ROOT_DIR / "exports" / "EMA_LDN_Synced_Master_1080p.mp4"

WIDTH = 1920
HEIGHT = 1080
# Web logical viewport at 1280x720 with device_scale_factor=1.5 -> exact 1920x1080 physical pixels
# Makes every web button, tab, sidebar label, and table 1.5x LARGER and effortlessly readable!
WEB_VIEWPORT_W = 1280
WEB_VIEWPORT_H = 720
WEB_SCALE = 1.5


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
    pad_seconds: float = 0.65,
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
# High-Quality 1080p CDP Screencast Recorder
# ---------------------------------------------------------------------------

class CDPScreenRecorder:
    def __init__(self, page: Page, frames_dir: Path) -> None:
        self.page = page
        self.frames_dir = frames_dir
        self.frames_dir.mkdir(parents=True, exist_ok=True)
        self.cdp: Optional[CDPSession] = None
        self.frames: List[Tuple[Path, float]] = []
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
        start_ts = time.perf_counter()
        init_path = self.frames_dir / "f_000000.jpg"
        try:
            self.page.screenshot(path=str(init_path), type="jpeg", quality=96)
            self.frames.append((init_path, start_ts))
        except Exception:
            pass
        self.cdp.send("Page.startScreencast", {
            "format": "jpeg",
            "quality": 96,
            "maxWidth": WIDTH,
            "maxHeight": HEIGHT,
            "everyNthFrame": 1,
        })

    def stop_and_encode(self, audio_path: Path, out_mp4: Path, pad_seconds: float = 0.35) -> float:
        end_ts = time.perf_counter()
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

        lines: List[str] = []
        total_video_dur = 0.0
        for idx, (fpath, ts) in enumerate(self.frames):
            if idx + 1 < len(self.frames):
                dur = max(0.016, self.frames[idx + 1][1] - ts)
            else:
                dur = max(0.2, target_dur - total_video_dur + 0.3)
            total_video_dur += dur
            lines.append(f"file '{fpath.resolve().as_posix()}'")
            lines.append(f"duration {dur:.4f}")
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

        shutil.rmtree(self.frames_dir, ignore_errors=True)
        return target_dur


# ---------------------------------------------------------------------------
# Visible Training Cursor, Click Ripples, Spotlight Box & Step Caption Bar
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
      width: 34px; height: 34px;
      pointer-events: none;
      z-index: 2147483647;
      transform: translate3d(960px, 540px, 0);
      transition: transform 0.55s cubic-bezier(0.22, 1, 0.36, 1);
      filter: drop-shadow(0 4px 8px rgba(0,0,0,0.45));
    }
    .ema-ripple-outer {
      position: fixed;
      width: 22px; height: 22px;
      margin-left: -11px; margin-top: -11px;
      border-radius: 50%;
      border: 4px solid #c9a227;
      background: rgba(201, 162, 39, 0.34);
      pointer-events: none;
      z-index: 2147483646;
      animation: emaRippleExpand 0.85s cubic-bezier(0.16, 1, 0.3, 1) forwards;
    }
    .ema-ripple-inner {
      position: fixed;
      width: 16px; height: 16px;
      margin-left: -8px; margin-top: -8px;
      border-radius: 50%;
      border: 3.5px solid #0b5d2d;
      pointer-events: none;
      z-index: 2147483646;
      animation: emaRippleExpand 0.65s cubic-bezier(0.16, 1, 0.3, 1) 0.1s forwards;
    }
    @keyframes emaRippleExpand {
      0%   { transform: scale(0.55); opacity: 1; }
      100% { transform: scale(4.6); opacity: 0; }
    }
    .ema-spotlight-ring {
      position: fixed;
      pointer-events: none;
      z-index: 2147483645;
      border: 4px solid #C81E1E;
      border-radius: 999px;
      background: rgba(201, 162, 39, 0.14);
      box-shadow: 0 0 0 4px rgba(255, 255, 255, 0.92), 0 0 0 9px rgba(200, 30, 30, 0.24);
      transition: opacity 0.28s ease;
    }
    .ema-spotlight-ring.rect-mode {
      border-radius: 12px;
    }
    #ema-step-bar {
      position: fixed;
      left: 24px;
      bottom: 20px;
      z-index: 2147483644;
      pointer-events: none;
      display: flex;
      align-items: center;
      gap: 12px;
      background: rgba(4, 48, 22, 0.95);
      color: #ffffff;
      border: 1.5px solid #c9a227;
      border-radius: 6px;
      padding: 10px 18px;
      font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Arial, sans-serif;
      box-shadow: 0 10px 28px rgba(0, 0, 0, 0.35);
      max-width: 820px;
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
    <svg width="34" height="34" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg">
      <path d="M4 2.5L23.5 13.8L14.5 15.8L10.6 24.5L4 2.5Z"
            fill="#FFFFFF" stroke="#043016" stroke-width="2.2" stroke-linejoin="round"/>
      <circle cx="4.8" cy="3.8" r="2.2" fill="#c9a227"/>
    </svg>
  `;
  document.body.appendChild(cursor);

  const bar = document.createElement('div');
  bar.id = 'ema-step-bar';
  bar.innerHTML = `<span class="step-id" id="ema-step-id">STEP</span><span class="step-text" id="ema-step-text">Training Walkthrough</span>`;
  // Attach step bar to documentElement (outside body) so body zoom NEVER hides or shifts it!
  document.documentElement.appendChild(bar);

  window.__emaSnapCursor = (x, y) => {
    const c = document.getElementById('ema-cursor');
    if (!c) return;
    const prev = c.style.transition;
    c.style.transition = 'none';
    c.style.transform = `translate3d(${Math.round(x)}px, ${Math.round(y)}px, 0)`;
    void c.offsetWidth;
    c.style.transition = prev || 'transform 0.62s cubic-bezier(0.22, 1, 0.36, 1)';
  };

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
      setTimeout(() => r.remove(), 950);
    }
  };

  window.__emaSpotlightRect = (rect, durationMs = 1700) => {
    const ring = document.createElement('div');
    const isWide = rect.width > 260 || rect.height > 90;
    ring.className = isWide ? 'ema-spotlight-ring rect-mode' : 'ema-spotlight-ring';
    const padX = isWide ? 8 : 14;
    const padY = isWide ? 6 : 10;
    ring.style.left = `${Math.max(0, rect.x - padX)}px`;
    ring.style.top = `${Math.max(0, rect.y - padY)}px`;
    ring.style.width = `${rect.width + padX * 2}px`;
    ring.style.height = `${rect.height + padY * 2}px`;
    document.body.appendChild(ring);
    setTimeout(() => { ring.style.opacity = '0'; }, Math.max(300, durationMs - 320));
    setTimeout(() => ring.remove(), durationMs + 140);
  };

  window.__emaZoomTo = (cx, cy, scale = 1.30) => {
    const el = document.body;
    if (!el) return;
    // Account for scroll offset & clamp origin so zoomed frame stays pixel-locked and never clips empty edges
    const vw = window.innerWidth || 1280;
    const vh = window.innerHeight || 720;
    const clampedX = Math.max(vw * 0.14, Math.min(vw * 0.86, cx));
    const clampedY = Math.max(vh * 0.14, Math.min(vh * 0.84, cy));
    const ox = Math.round(clampedX + window.scrollX);
    const oy = Math.round(clampedY + window.scrollY);
    el.style.willChange = 'transform';
    el.style.transition = 'transform 0.72s cubic-bezier(0.22, 1, 0.36, 1)';
    el.style.transformOrigin = `${ox}px ${oy}px`;
    el.style.transform = `scale(${scale})`;
  };

  window.__emaZoomReset = () => {
    const el = document.body;
    if (!el) return;
    el.style.transition = 'transform 0.65s cubic-bezier(0.22, 1, 0.36, 1)';
    el.style.transform = 'scale(1)';
  };

  window.__emaSmoothScroll = (dy, durationMs = 1400) => {
    return new Promise((resolve) => {
      const startY = window.scrollY;
      const startTime = performance.now();
      const ease = (t) => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
      function frame(now) {
        const p = Math.min(1, (now - startTime) / durationMs);
        window.scrollTo(0, startY + dy * ease(p));
        if (p < 1) requestAnimationFrame(frame);
        else resolve(true);
      }
      requestAnimationFrame(frame);
    });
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

    def wait_ready(self, wait_extra: float = 1.2) -> None:
        try:
            self.page.wait_for_load_state("networkidle", timeout=10000)
        except Exception:
            pass
        # Wait for any "Loading ... Framework..." spinner to finish rendering
        try:
            self.page.wait_for_function(
                "() => !document.body.innerText.includes('Loading Drylands') && !document.body.innerText.includes('Loading Soil') && !document.body.innerText.includes('Loading LDN')",
                timeout=15000,
            )
        except Exception:
            pass
        try:
            self.page.wait_for_selector("h1, h2, .leaflet-container, #mobile-iframe", timeout=8000)
        except Exception:
            pass
        time.sleep(wait_extra)

    def move_to(self, x: float, y: float, wait_sec: float = 0.62) -> None:
        try:
            self.page.evaluate("([x, y]) => window.__emaMoveCursor && window.__emaMoveCursor(x, y)", [x, y])
        except Exception:
            pass
        time.sleep(wait_sec)

    def ripple_at(self, x: float, y: float) -> None:
        try:
            self.page.evaluate("([x, y]) => window.__emaClickRipple && window.__emaClickRipple(x, y)", [x, y])
        except Exception:
            pass

    def spotlight_rect(self, rect: dict, duration_ms: int = 1600) -> None:
        try:
            self.page.evaluate(
                "([r, ms]) => window.__emaSpotlightRect && window.__emaSpotlightRect(r, ms)",
                [rect, duration_ms],
            )
        except Exception:
            pass

    def snap_cursor_center(self, is_phone: bool = False) -> None:
        try:
            cx, cy = (960, 540) if is_phone else (640, 360)
            self.page.evaluate("([x, y]) => window.__emaSnapCursor && window.__emaSnapCursor(x, y)", [cx, cy])
        except Exception:
            pass

    def click_locator(self, locator, tag: str, wait_after: float = 1.15) -> bool:
        try:
            if not locator.is_visible(timeout=3000):
                print(f"      [MISS] Not visible: {tag}", flush=True)
                return False
            try:
                locator.scroll_into_view_if_needed(timeout=2000)
                time.sleep(0.18)
            except Exception:
                pass
            box = locator.bounding_box()
            if not box:
                print(f"      [MISS] No bbox: {tag}", flush=True)
                return False
            cx = box["x"] + box["width"] / 2.0
            cy = box["y"] + box["height"] / 2.0
            # 1. Glide cursor smoothly to button
            self.move_to(cx, cy, wait_sec=0.62)
            # 2. Circle button + smooth camera zoom-in
            self.spotlight_rect(box, duration_ms=2200)
            try:
                self.page.evaluate("([x, y]) => window.__emaZoomTo && window.__emaZoomTo(x, y, 1.30)", [cx, cy])
            except Exception:
                pass
            time.sleep(0.75)
            # 3. Fire ripple + real click while zoomed in so trainee sees exact action clearly
            self.ripple_at(cx, cy)
            locator.click(timeout=4000)
            time.sleep(wait_after)
            # 4. Smoothly zoom back out to full view
            try:
                self.page.evaluate("() => window.__emaZoomReset && window.__emaZoomReset()")
            except Exception:
                pass
            time.sleep(0.55)
            print(f"      [OK] Clicked: {tag}", flush=True)
            return True
        except Exception as exc:
            print(f"      [MISS] Click error on {tag}: {exc}", flush=True)
            return False

    def spotlight_locator(self, locator, tag: str, hold_sec: float = 1.6) -> bool:
        try:
            if not locator.is_visible(timeout=3000):
                print(f"      [MISS] Spotlight not visible: {tag}", flush=True)
                return False
            try:
                locator.scroll_into_view_if_needed(timeout=2000)
                time.sleep(0.15)
            except Exception:
                pass
            box = locator.bounding_box()
            if not box:
                return False
            cx = box["x"] + box["width"] / 2.0
            cy = box["y"] + box["height"] / 2.0
            self.move_to(cx, cy, wait_sec=0.6)
            self.spotlight_rect(box, duration_ms=int(hold_sec * 1000))
            self.ripple_at(cx, cy)
            time.sleep(hold_sec)
            print(f"      [OK] Spotlight: {tag}", flush=True)
            return True
        except Exception:
            return False

    def click_btn(self, text: str) -> bool:
        loc = self.page.get_by_role("button", name=text, exact=False).first
        if loc.count() > 0:
            try:
                if loc.is_visible(timeout=1800):
                    return self.click_locator(loc, f"button:{text}")
            except Exception:
                pass
        loc2 = self.page.get_by_text(text, exact=False).first
        return self.click_locator(loc2, f"text:{text}")

    def click_link(self, text: str) -> bool:
        loc = self.page.get_by_role("link", name=text, exact=False).first
        if loc.count() > 0:
            try:
                if loc.is_visible(timeout=1800):
                    return self.click_locator(loc, f"link:{text}")
            except Exception:
                pass
        return self.click_btn(text)

    def phone_tap(self, text: str) -> bool:
        try:
            floc = self.page.frame_locator("#mobile-iframe")
            # Try button first, then text
            target = floc.get_by_role("button", name=text, exact=False).first
            try:
                if not target.is_visible(timeout=1200):
                    target = floc.get_by_text(text, exact=False).first
            except Exception:
                target = floc.get_by_text(text, exact=False).first

            if not target.is_visible(timeout=2500):
                print(f"      [MISS] Phone target not visible: {text}", flush=True)
                return False
            try:
                target.scroll_into_view_if_needed(timeout=2000)
                time.sleep(0.15)
            except Exception:
                pass
            box = target.bounding_box()
            if not box:
                return False
            cx = box["x"] + box["width"] / 2.0
            cy = box["y"] + box["height"] / 2.0
            self.move_to(cx, cy, wait_sec=0.62)
            self.spotlight_rect(box, duration_ms=2100)
            try:
                self.page.evaluate("([x, y]) => window.__emaZoomTo && window.__emaZoomTo(x, y, 1.28)", [cx, cy])
            except Exception:
                pass
            time.sleep(0.70)
            self.ripple_at(cx, cy)
            # Trigger click inside iframe DOM directly so parent body CSS zoom never intercepts hit-testing
            target.evaluate("el => el.click()")
            time.sleep(1.1)
            try:
                self.page.evaluate("() => window.__emaZoomReset && window.__emaZoomReset()")
            except Exception:
                pass
            time.sleep(0.55)
            print(f"      [OK] Phone tapped: {text}", flush=True)
            return True
        except Exception as exc:
            print(f"      [MISS] Phone tap error ({text}): {exc}", flush=True)
            return False

    def phone_scroll(self, dy: int, steps: int = 12) -> None:
        try:
            frame = self.page.frame(url="*localhost:5173*") or (
                self.page.frames[1] if len(self.page.frames) > 1 else None
            )
            if not frame:
                return
            self.move_to(380, 540, wait_sec=0.4)
            frame.evaluate(
                """(deltaY) => new Promise((resolve) => {
                    const startY = window.scrollY;
                    const t0 = performance.now();
                    const dur = 1350;
                    const ease = (t) => t < 0.5 ? 4*t*t*t : 1 - Math.pow(-2*t+2, 3)/2;
                    function step(now) {
                        const p = Math.min(1, (now - t0) / dur);
                        window.scrollTo(0, startY + deltaY * ease(p));
                        if (p < 1) requestAnimationFrame(step);
                        else resolve(true);
                    }
                    requestAnimationFrame(step);
                })""",
                dy,
            )
            time.sleep(0.25)
        except Exception:
            pass

    def smooth_scroll(self, dy: int, steps: int = 14) -> None:
        try:
            self.page.evaluate(
                "([deltaY, dur]) => window.__emaSmoothScroll && window.__emaSmoothScroll(deltaY, dur)",
                [dy, 1450],
            )
            time.sleep(0.25)
        except Exception:
            pass

    def set_phone_callout(self, extra: dict) -> None:
        if not extra or "badge" not in extra:
            return
        try:
            self.page.evaluate(
                "([b, t, d, bl, n]) => window.setPhoneStep && window.setPhoneStep(b, t, d, bl, n)",
                [
                    extra.get("badge", ""),
                    extra.get("title", ""),
                    extra.get("desc", ""),
                    extra.get("bullets", []),
                    extra.get("net", "OFFLINE READY"),
                ],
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


# ---------------------------------------------------------------------------
# Atomic Beat Execution (1 Beat = 1 Action + 1 Short Synced Narration)
# ---------------------------------------------------------------------------

def prepare_before_record(beat: Beat, tr: TrainingDirector, web_url: str, mobile_url: str) -> None:
    """
    For 'goto' and 'phone_stage' beats, pre-navigate & settle DOM BEFORE starting
    the beat recording so the narration starts immediately on a fully rendered page
    (zero blank loading screens while the trainer is speaking!).
    """
    if beat.op == "goto":
        url = f"{web_url}{beat.target}"
        try:
            tr.page.goto(url, wait_until="domcontentloaded", timeout=25000)
        except Exception:
            pass
        tr.wait_ready(wait_extra=1.8 if beat.target in ("/layers", "/ldn", "/soil", "/interventions", "/drylands") else 1.0)
        tr.ensure_overlay(beat.beat_id, beat.caption)
        tr.snap_cursor_center(is_phone=False)
    elif beat.op == "phone_stage":
        stage_url = f"{PHONE_STAGE_HTML.as_uri()}?url={mobile_url}"
        try:
            tr.page.goto(stage_url, wait_until="domcontentloaded", timeout=20000)
        except Exception:
            pass
        time.sleep(2.2)
        tr.ensure_overlay(beat.beat_id, beat.caption)
        tr.snap_cursor_center(is_phone=True)
        tr.set_phone_callout(beat.extra)
    else:
        tr.ensure_overlay(beat.beat_id, beat.caption)
        if beat.extra:
            tr.set_phone_callout(beat.extra)


def perform_beat_action(beat: Beat, tr: TrainingDirector, audio_dur: float) -> None:
    t0 = time.perf_counter()
    tr.ensure_overlay(beat.beat_id, beat.caption)

    op = beat.op
    target = beat.target

    if op == "goto":
        # Highlight the page's main heading (h1 or h2) cleanly right as the beat opens
        h1 = tr.page.locator("h1, h2").first
        if not tr.spotlight_locator(h1, f"h1:{target}", hold_sec=1.5):
            tr.move_to(640, 200, wait_sec=0.8)

    elif op == "sweep_sidebar":
        groups = {
            "reporting": ["Country Profile", "Submit Data", "Evidence Registry", "Verification Queue", "Spatial Layers", "SDG 15.3.1 Analytics", "PRAIS 4 Reporting"],
            "datasets": ["LDN Field Map", "Soil Core Lab", "Restoration Projects", "Drylands (ILUP)", "Field Gallery", "Data Explorer"],
            "system": ["Mobile Field App", "System Administration", "Access & Settings", "Contact Admin & Help"],
        }
        items = groups.get(target, [])
        per_item = max(0.55, (audio_dur - 1.2) / max(len(items), 1))
        for item in items:
            loc = tr.page.locator("aside, nav").get_by_text(item, exact=False).first
            try:
                if loc.is_visible(timeout=800):
                    box = loc.bounding_box()
                    if box:
                        cx = box["x"] + box["width"] / 2.0
                        cy = box["y"] + box["height"] / 2.0
                        tr.move_to(cx, cy, wait_sec=min(0.45, per_item * 0.45))
                        tr.spotlight_rect(box, duration_ms=int(per_item * 850))
                        time.sleep(max(0.15, per_item * 0.55))
            except Exception:
                pass

    elif op == "click_btn":
        tr.click_btn(target)

    elif op == "click_link":
        tr.click_link(target)
        tr.wait_ready(wait_extra=0.8)
        tr.ensure_overlay(beat.beat_id, beat.caption)

    elif op == "click_btn_then_scroll":
        tr.click_btn(target)
        time.sleep(0.5)
        tr.smooth_scroll(int(beat.extra.get("dy", 400)), steps=14)

    elif op == "spotlight_text":
        loc = tr.page.get_by_text(target, exact=False).first
        tr.spotlight_locator(loc, f"spotlight:{target}", hold_sec=1.8)

    elif op == "scroll":
        dy = int(target or "380")
        tr.smooth_scroll(dy, steps=15)

    elif op == "select_cascade":
        selects = tr.page.locator("select")
        try:
            cnt = selects.count()
            # Find the Province select (contains Masvingo option)
            prov_idx = -1
            for i in range(cnt):
                opts = selects.nth(i).locator("option").all_text_contents()
                if any("Masvingo" in o for o in opts):
                    prov_idx = i
                    break
            if prov_idx >= 0:
                prov = selects.nth(prov_idx)
                pbox = prov.bounding_box()
                if pbox:
                    cx = pbox["x"] + pbox["width"] / 2.0
                    cy = pbox["y"] + pbox["height"] / 2.0
                    tr.page.evaluate("([x, y]) => window.__emaZoomTo && window.__emaZoomTo(x, y, 1.32)", [cx + 120, cy])
                    time.sleep(0.6)
                tr.spotlight_locator(prov, "select:Province", hold_sec=1.0)
                prov.select_option(label=target)
                time.sleep(0.8)
                if prov_idx + 1 < cnt:
                    dist = selects.nth(prov_idx + 1)
                    tr.spotlight_locator(dist, "select:District", hold_sec=1.2)
                    dopts = dist.locator("option").all_text_contents()
                    if len(dopts) > 1:
                        dist.select_option(index=1)
                        print(f"      [OK] Cascaded {target} -> {dopts[1]}", flush=True)
                time.sleep(0.7)
                tr.page.evaluate("() => window.__emaZoomReset && window.__emaZoomReset()")
                time.sleep(0.5)
        except Exception as exc:
            print(f"      [MISS] Cascade select error: {exc}", flush=True)

    elif op == "map_zoom":
        sel = ".leaflet-control-zoom-in" if target == "in" else ".leaflet-control-zoom-out"
        loc = tr.page.locator(sel).first
        tr.click_locator(loc, f"map_zoom:{target}", wait_after=1.2)
        tr.click_locator(loc, f"map_zoom:{target}_2", wait_after=1.0)

    elif op == "phone_stage":
        tr.set_phone_callout(beat.extra)
        tr.move_to(380, 290, wait_sec=0.8)
        tr.ripple_at(380, 290)
        time.sleep(1.2)
        tr.move_to(380, 440, wait_sec=0.8)

    elif op == "phone_tap":
        tr.set_phone_callout(beat.extra)
        tr.phone_tap(target)

    elif op == "phone_scroll":
        tr.phone_scroll(int(target or "360"), steps=14)

    # Wait out the remainder of this short beat cleanly so narration completes in sync
    remaining = (audio_dur + 0.35) - (time.perf_counter() - t0)
    if remaining > 0.15:
        time.sleep(remaining)


# ---------------------------------------------------------------------------
# Main Studio Pipeline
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
    parser = argparse.ArgumentParser(description="Atomic Beat-Synced 1080p EMA LDN Training Studio.")
    parser.add_argument("--voice", default="en-US-AndrewMultilingualNeural", help="Multilingual HD voice")
    parser.add_argument("--rate", default="+0%", help="Speech rate")
    parser.add_argument("--web-url", default="http://localhost:3001", help="Web platform URL")
    parser.add_argument("--mobile-url", default="http://localhost:5173", help="Mobile app URL")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="Output MP4 path")
    parser.add_argument("--chapters", default="", help="Optional comma-separated chapter subset e.g. 1,5")
    parser.add_argument("--resume", action="store_true", help="Reuse already-rendered beat clips")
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

    selected: List[ChapterBeats] = CHAPTER_BEATS
    if args.chapters.strip():
        wanted = {int(x.strip()) for x in args.chapters.split(",") if x.strip()}
        selected = [c for c in CHAPTER_BEATS if c.index in wanted]

    total_beats = sum(len(c.beats) for c in selected)
    print("=== EMA Zimbabwe LDN — Atomic Beat-Synced 1080p Training Studio ===", flush=True)
    print(f"Resolution: {WIDTH}x{HEIGHT} Full HD (CDP q=96 -> H.264 High crf 15)", flush=True)
    print(f"Voice:      {args.voice} (rate {args.rate})", flush=True)
    print(f"Chapters:   {[c.index for c in selected]} ({total_beats} atomic cue-locked beats)", flush=True)
    print(f"Output:     {output_path}\n", flush=True)

    segments: List[Path] = []

    with sync_playwright() as pw:
        print("[1/4] Rendering 1080p chapter title slides...", flush=True)
        slide_pngs = capture_title_slides(pw, slides_dir, total_slides=12)

        print("[2/4] Generating Intro slide & voiceover...", flush=True)
        intro_mp3 = audio_dir / "00_intro.mp3"
        intro_mp4 = clips_dir / "00_intro.mp4"
        if not (args.resume and intro_mp4.exists()):
            synthesize_tts(INTRO_SPEECH, intro_mp3, args.voice, args.rate)
            d = build_slide_clip(slide_pngs[0], intro_mp3, intro_mp4, pad_seconds=0.7)
            print(f"      Intro ready ({d:.1f}s)", flush=True)
        segments.append(intro_mp4)

        print("[3/4] Recording cue-locked 1080p beats...", flush=True)
        browser = pw.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": WEB_VIEWPORT_W, "height": WEB_VIEWPORT_H},
            device_scale_factor=WEB_SCALE,
        )
        page = context.new_page()
        ensure_signed_in(page, args.web_url)
        tr_web = TrainingDirector(page)

        phone_context = browser.new_context(
            viewport={"width": WIDTH, "height": HEIGHT},
            device_scale_factor=1,
        )
        phone_page = phone_context.new_page()
        tr_phone = TrainingDirector(phone_page)

        for ch in selected:
            print(f"\n  === Chapter {ch.index:02d}: {ch.title_announcement} ===", flush=True)
            ch_title_mp3 = audio_dir / f"ch{ch.index:02d}_title.mp3"
            ch_title_mp4 = clips_dir / f"ch{ch.index:02d}_title.mp4"
            if not (args.resume and ch_title_mp4.exists()):
                synthesize_tts(ch.title_announcement, ch_title_mp3, args.voice, args.rate)
                td = build_slide_clip(slide_pngs[ch.slide_index], ch_title_mp3, ch_title_mp4, pad_seconds=0.6)
                print(f"    Title card ({td:.1f}s)", flush=True)
            segments.append(ch_title_mp4)

            for beat in ch.beats:
                safe_id = beat.beat_id.replace(".", "_")
                beat_mp3 = audio_dir / f"beat_{safe_id}.mp3"
                beat_mp4 = clips_dir / f"beat_{safe_id}.mp4"
                is_phone = beat.op.startswith("phone_")
                cur_page = phone_page if is_phone else page
                tr = tr_phone if is_phone else tr_web

                if args.resume and beat_mp4.exists():
                    # Keep browser state aligned if later beats in same chapter still need recording
                    if beat.op in ("goto", "phone_stage"):
                        prepare_before_record(beat, tr, args.web_url, args.mobile_url)
                    print(f"    [Skip/Resume] Beat {beat.beat_id}: {beat.caption}", flush=True)
                    segments.append(beat_mp4)
                    continue

                a_dur = synthesize_tts(beat.speech, beat_mp3, args.voice, args.rate)
                print(f"    Beat {beat.beat_id} ({a_dur:.1f}s): {beat.caption}", flush=True)

                prepare_before_record(beat, tr, args.web_url, args.mobile_url)
                rec = CDPScreenRecorder(cur_page, frames_root / f"beat_{safe_id}")
                rec.start()
                perform_beat_action(beat, tr, a_dur)
                c_dur = rec.stop_and_encode(beat_mp3, beat_mp4, pad_seconds=0.35)
                segments.append(beat_mp4)
                print(f"      -> Encoded ({c_dur:.1f}s)", flush=True)

        context.close()
        phone_context.close()
        browser.close()

        print("\n[4/4] Generating Outro & stitching final synced 1080p master...", flush=True)
        outro_mp3 = audio_dir / "99_outro.mp3"
        outro_mp4 = clips_dir / "99_outro.mp4"
        if not (args.resume and outro_mp4.exists()):
            synthesize_tts(OUTRO_SPEECH, outro_mp3, args.voice, args.rate)
            od = build_slide_clip(slide_pngs[11], outro_mp3, outro_mp4, pad_seconds=1.1)
            print(f"      Outro ready ({od:.1f}s)", flush=True)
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
    print(f"\nSUCCESS! Synced 1080p Training Master rendered:", flush=True)
    print(f"  Path:     {output_path}", flush=True)
    print(f"  Duration: {mins:02d}:{secs:02d} ({final_dur:.1f}s)", flush=True)
    print(f"  Size:     {size_mb:.2f} MB", flush=True)


if __name__ == "__main__":
    main()
