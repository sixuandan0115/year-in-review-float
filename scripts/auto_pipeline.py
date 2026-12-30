#!/usr/bin/env python3
"""
One-click automated pipeline for the `year-in-review-float` skill.
Given 1 rear-view 21:9 ultrawide studio hero image + a folder of memory photos/videos:
  1. Auto-detects the 21:9 ultrawide monitor's exact inner 4 corners (or uses --monitor-quad)
  2. Auto-extracts hair-accurate + chair-body person cutout via macOS Vision
  3. Auto-prepares up to 25 EXIF-corrected memory photos (extracting frames from .mp4/.mov too)
  4. Mixes CRT TV power-off SFX if a custom --bgm is supplied (else uses bundled bgm_crt_end.wav)
  5. Renders the final 6.95s 1080p 30fps MP4 + millisecond review console (`review.html`)
"""

import argparse
import json
import os
import random
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from playwright.sync_api import sync_playwright

SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_DIR / "scripts"
TEMPLATE_DIR = SKILL_DIR / "template"
ASSETS_DIR = SKILL_DIR / "assets"

sys.path.insert(0, str(SCRIPTS_DIR))
from mix_crt_audio import build_crt_bgm  # noqa: E402

VISION_SWIFT_SOURCE = r"""
import Foundation
import Vision
import CoreImage
import AppKit

guard CommandLine.arguments.count >= 3 else { exit(1) }
let inputPath = CommandLine.arguments[1]
let outputPath = CommandLine.arguments[2]
let mode = CommandLine.arguments.count >= 4 ? CommandLine.arguments[3] : "person"
guard let ciInput = CIImage(contentsOf: URL(fileURLWithPath: inputPath)) else { exit(1) }
let context = CIContext(options: nil)
let handler = VNImageRequestHandler(ciImage: ciInput, options: [:])

func saveMask(_ maskBuffer: CVPixelBuffer, targetExtent: CGRect, to path: String) throws {
    var maskCI = CIImage(cvPixelBuffer: maskBuffer)
    maskCI = maskCI.transformed(by: CGAffineTransform(
        scaleX: targetExtent.width / maskCI.extent.width,
        y: targetExtent.height / maskCI.extent.height
    ))
    guard let cgImage = context.createCGImage(maskCI, from: targetExtent),
          let pngData = NSBitmapImageRep(cgImage: cgImage).representation(using: .png, properties: [:]) else {
        throw NSError(domain: "Mask", code: 2)
    }
    try pngData.write(to: URL(fileURLWithPath: path))
}

do {
    if mode == "foreground" {
        if #available(macOS 14.0, *) {
            let req = VNGenerateForegroundInstanceMaskRequest()
            try handler.perform([req])
            guard let result = req.results?.first else { exit(1) }
            let buf = try result.generateScaledMaskForImage(forInstances: result.allInstances, from: handler)
            try saveMask(buf, targetExtent: ciInput.extent, to: outputPath)
        } else { exit(1) }
    } else {
        let req = VNGeneratePersonSegmentationRequest()
        req.qualityLevel = .accurate
        req.outputPixelFormat = kCVPixelFormatType_OneComponent8
        try handler.perform([req])
        guard let result = req.results?.first else { exit(1) }
        try saveMask(result.pixelBuffer, targetExtent: ciInput.extent, to: outputPath)
    }
} catch {
    fputs("Error: \(error)\n", stderr)
    exit(1)
}
""".strip() + "\n"


def find_chrome() -> str | None:
    candidates = [
        # macOS
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        # Linux
        "/usr/bin/google-chrome",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
        # Windows
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    return None  # Falls back automatically to Playwright's bundled Chromium


def detect_ultrawide_monitor(hero_path: Path, layout: str, debug_out: Path) -> tuple[int, int, int, int]:
    """
    Auto-detect inner bezel bounding box (x0, y0, x1, y1) of the centered 21:9 ultrawide monitor.
    Works across any hero resolution by scanning the clean blue-slate screen wallpaper
    strictly inside the centered monitor zone (excluding far-right cyan LED bars!).
    """
    im = Image.open(hero_path).convert("RGB")
    arr = np.array(im, dtype=np.float32)
    h, w, _ = arr.shape

    # Safe horizontal & vertical search bounds excluding far-left amber lamp & far-right cyan LED bars
    x_lo = int(w * (0.17 if layout == "9x16" else 0.24))
    x_hi = int(w * (0.81 if layout == "9x16" else 0.76))
    y_lo = int(h * (0.40 if layout == "9x16" else 0.30))
    y_hi = int(h * (0.66 if layout == "9x16" else 0.72))

    sub_b = arr[y_lo:y_hi, x_lo:x_hi, 2]
    sub_r = arr[y_lo:y_hi, x_lo:x_hi, 0]
    # Slate-blue/cool screen glow has noticeably higher blue than obsidian matte wall (b < 20)
    # and is not warm amber (b >= r * 0.92)
    screen_mask = (sub_b > 34) & (sub_b >= sub_r * 0.90)

    # Row density profile -> find the LARGEST contiguous vertical block of screen rows
    # (completely immune to 1px metallic bezel reflections!)
    row_counts = screen_mask.sum(axis=1)
    active = row_counts > (x_hi - x_lo) * 0.22
    best_span = (0, 0)
    cur_start = None
    for idx, ok in enumerate(active):
        if ok and cur_start is None:
            cur_start = idx
        elif not ok and cur_start is not None:
            if (idx - cur_start) > (best_span[1] - best_span[0]):
                best_span = (cur_start, idx)
            cur_start = None
    if cur_start is not None and (len(active) - cur_start) > (best_span[1] - best_span[0]):
        best_span = (cur_start, len(active))

    span_h = best_span[1] - best_span[0]
    if span_h < int(h * 0.05):
        # Fallback: canonical centered 21:9 ultrawide geometry
        if layout == "9x16":
            x0, y0, x1, y1 = int(w * 0.234), int(h * 0.482), int(w * 0.759), int(h * 0.587)
        else:
            x0, y0, x1, y1 = int(w * 0.299), int(h * 0.377), int(w * 0.701), int(h * 0.658)
    else:
        y_mid_rel = (best_span[0] + best_span[1]) // 2
        y_sky = y_lo + y_mid_rel
        # Horizontal extent across the interior of the detected screen block (excluding 2px top/bottom edges)
        b0 = min(best_span[1] - 1, best_span[0] + 3)
        b1 = max(b0 + 1, best_span[1] - 2)
        col_hits = screen_mask[b0:b1, :].sum(axis=0)
        xs = np.where(col_hits > max(2, (b1 - b0) * 0.25))[0]
        x0 = int(x_lo + xs.min())
        x1 = int(x_lo + xs.max())

        # Walk up & down on an unobstructed left-quarter vertical slice (x0 + 10% of monitor width)
        probe_x = min(w - 1, x0 + max(18, int((x1 - x0) * 0.10)))
        y0 = y_sky
        while y0 > y_lo and arr[y0 - 1, probe_x, 2] > 20:
            y0 -= 1
        y1 = y_sky
        while y1 < y_hi and arr[y1 + 1, probe_x, 2] > 18:
            y1 += 1

        # Sanity guard
        if (y1 - y0) < int(h * 0.08):
            if layout == "9x16":
                x0, y0, x1, y1 = int(w * 0.234), int(h * 0.482), int(w * 0.759), int(h * 0.587)
            else:
                x0, y0, x1, y1 = int(w * 0.299), int(h * 0.377), int(w * 0.701), int(h * 0.658)

    # Save debug overlay for visual QA
    chk = im.copy()
    ImageDraw.Draw(chk).rectangle([x0, y0, x1, y1], outline=(0, 255, 255), width=3)
    debug_out.parent.mkdir(parents=True, exist_ok=True)
    chk.crop((max(0, x0 - 30), max(0, y0 - 30), min(w, x1 + 30), min(h, y1 + 30))).save(debug_out)
    print(f"Auto-detected monitor quad ({w}x{h}): ({x0},{y0}) -> ({x1},{y1}) [{x1-x0}x{y1-y0}]")
    return x0, y0, x1, y1


def _fallback_chroma_silhouette(arr: np.ndarray, quad: tuple[int, int, int, int]) -> np.ndarray:
    """
    Zero-dependency cross-platform fallback (Windows / Linux / cloud without Swift or rembg):
    Uses the known blue-slate monitor wallpaper behind the centered person's head/hair
    plus a smooth geometric chair/torso silhouette below the monitor bottom bezel.
    """
    h, w, _ = arr.shape
    x0, y0, x1, y1 = quad
    xc = (x0 + x1) // 2
    mw = x1 - x0
    mh = y1 - y0
    mask = np.zeros((h, w), dtype=np.float32)

    # Inside monitor: pixels near center horizontal band that are NOT blue-slate wallpaper belong to head/hair
    head_l = max(x0, xc - int(mw * 0.24))
    head_r = min(x1, xc + int(mw * 0.24))
    head_t = max(y0, y0 + int(mh * 0.08))
    sub = arr[head_t:y1 + 10, head_l:head_r]
    # Blue mountain wallpaper has b > 30 and b > r * 0.95; hair/head/sweater differs clearly
    not_bg = (sub[:, :, 2] < 28) | (sub[:, :, 0] > sub[:, :, 2] + 8)
    mask[head_t:y1 + 10, head_l:head_r] = not_bg.astype(np.float32)

    # Below monitor bottom: smooth torso + ergonomic chair silhouette centered on xc
    yy, xx = np.ogrid[:h, :w]
    torso_rx = mw * 0.34
    torso_ry = mh * 1.45
    torso_cy = y1 + mh * 0.85
    ell = ((xx - xc) / max(1.0, torso_rx)) ** 2 + ((yy - torso_cy) / max(1.0, torso_ry)) ** 2
    mask[y1 + 4:, :] = np.maximum(mask[y1 + 4:, :], (ell[y1 + 4:, :] <= 1.0).astype(np.float32))
    return mask


def build_combined_person_cutout(
    hero_path: Path,
    quad: tuple[int, int, int, int],
    work_dir: Path,
    prebuilt_mask: Path | None = None,
) -> Path:
    """
    Cross-platform 3-tier person cutout extractor:
      Tier 1 (macOS): Apple Vision person + foreground fusion (hair-strand accurate!)
      Tier 2 (Any OS with `rembg`): Neural background removal
      Tier 3 (Universal zero-dependency fallback): Pure NumPy chroma/silhouette over 21:9 monitor
    """
    x0, y0, x1, y1 = quad
    im = Image.open(hero_path).convert("RGB")
    arr = np.array(im, dtype=np.float32)
    h, w, _ = arr.shape
    out_rgba = work_dir / "person_layer.png"
    out_mask = work_dir / "person_mask.png"

    if prebuilt_mask and prebuilt_mask.exists():
        m_img = Image.open(prebuilt_mask).convert("L").resize((w, h), Image.Resampling.LANCZOS)
        m_img.save(out_mask)
        rgba = im.convert("RGBA")
        rgba.putalpha(m_img)
        rgba.save(out_rgba)
        return out_rgba

    swift_script = SCRIPTS_DIR / "extract_mask.swift"
    if not swift_script.exists():
        swift_script = work_dir / "_extract_mask.swift"
        swift_script.write_text(VISION_SWIFT_SOURCE, encoding="utf-8")
    mask_p = work_dir / "mask_person.png"
    mask_fg = work_dir / "mask_fg.png"
    vision_ok = False

    # Tier 1: macOS Apple Vision (works even in pure-text Skill packages without external .swift files!)
    if sys.platform == "darwin" and shutil.which("swift"):
        os.makedirs("/tmp/swift-cache", exist_ok=True)
        vision_ok = True
        for mode, dst in [("person", mask_p), ("foreground", mask_fg)]:
            cmd = ["swift", "-module-cache-path", "/tmp/swift-cache", str(swift_script), str(hero_path), str(dst), mode]
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode != 0:
                vision_ok = False
                break

    if vision_ok:
        pm = np.array(Image.open(mask_p).convert("L").resize((w, h), Image.Resampling.LANCZOS), dtype=np.float32) / 255.0
        fg = np.array(Image.open(mask_fg).convert("L").resize((w, h), Image.Resampling.LANCZOS), dtype=np.float32) / 255.0
        pm_solid = np.clip((pm - 0.06) / 0.30, 0.0, 1.0)
        combined = pm_solid.copy()

        xc = w // 2
        band_top = max(0, y1 - int((y1 - y0) * 0.30))
        for y in range(band_top, min(h, y1 + 22)):
            for dx in range(1, int((x1 - x0) * 0.35)):
                lx, rx = xc - dx, xc + dx
                if 0 <= lx < w and 0 <= rx < w and arr[y, lx, 2] < 28:
                    combined[y, lx] = max(combined[y, lx], combined[y, rx])

        pad_x = int((x1 - x0) * 0.44)
        y_join = min(h, y1 + 14)
        combined[y_join:, max(0, xc - pad_x):min(w, xc + pad_x)] = np.maximum(
            combined[y_join:, max(0, xc - pad_x):min(w, xc + pad_x)],
            fg[y_join:, max(0, xc - pad_x):min(w, xc + pad_x)],
        )
        print("Masking tier: macOS Apple Vision (hair + chair fused)")
    else:
        # Tier 2: Optional rembg on Linux / Windows
        combined = None
        try:
            from rembg import remove  # type: ignore
            rem_rgba = remove(im).convert("RGBA")
            combined = np.array(rem_rgba.split()[-1], dtype=np.float32) / 255.0
            print("Masking tier: rembg neural cutout")
        except Exception:
            # Tier 3: Zero-dependency pure NumPy chroma + silhouette fallback
            combined = _fallback_chroma_silhouette(arr, quad)
            print("Masking tier: universal NumPy silhouette fallback")

    clean_mask = Image.fromarray((np.clip(combined, 0, 1) * 255).astype(np.uint8), mode="L").filter(
        ImageFilter.GaussianBlur(radius=0.55)
    )
    clean_mask.save(out_mask)
    rgba = im.convert("RGBA")
    rgba.putalpha(clean_mask)
    rgba.save(out_rgba)
    print(f"Built person cutout: {out_rgba}")
    return out_rgba


def prepare_memories(src_dir: Path, dst_dir: Path, max_count: int, shuffle: bool, seed: int) -> list[dict]:
    dst_dir.mkdir(parents=True, exist_ok=True)
    for old in dst_dir.glob("*"):
        if old.is_file():
            old.unlink()

    img_exts = {".jpg", ".jpeg", ".png", ".webp"}
    vid_exts = {".mp4", ".mov", ".m4v"}
    items = sorted(p for p in src_dir.iterdir() if p.is_file() and not p.name.startswith(".") and p.suffix.lower() in (img_exts | vid_exts))

    if shuffle:
        rng = random.Random(seed)
        rng.shuffle(items)

    manifest = []
    for p in items:
        if len(manifest) >= max_count:
            break
        idx = len(manifest) + 1
        out_name = f"mem_{idx:02d}.jpg"
        out_p = dst_dir / out_name
        try:
            if p.suffix.lower() in vid_exts:
                tmp_jpg = dst_dir / f"_tmp_{idx:02d}.jpg"
                subprocess.run(
                    ["ffmpeg", "-y", "-ss", "00:00:02", "-i", str(p), "-frames:v", "1", "-q:v", "2", str(tmp_jpg)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    check=True,
                )
                im = Image.open(tmp_jpg).convert("RGB")
                tmp_jpg.unlink(missing_ok=True)
            else:
                im = Image.open(p)
                im = ImageOps.exif_transpose(im).convert("RGB")

            im.thumbnail((900, 900), Image.Resampling.LANCZOS)
            im.save(out_p, quality=90, optimize=True)
            w, h = im.size
            manifest.append({
                "id": idx,
                "src": out_p.as_uri(),
                "orig_name": p.stem,
                "width": w,
                "height": h,
                "aspect": round(w / h, 4),
                "orientation": "portrait" if h >= w else "landscape",
            })
        except Exception as e:
            print(f"Skipping unreadable memory {p.name}: {e}")

    if not manifest:
        raise RuntimeError(f"No valid images or videos found in {src_dir}")
    print(f"Prepared {len(manifest)} memories into {dst_dir}")
    return manifest


def write_review_console(out_dir: Path, video_filename: str) -> None:
    review_src = TEMPLATE_DIR / "review.html"
    if not review_src.exists():
        return
    html = review_src.read_text(encoding="utf-8")
    html = html.replace("__VIDEO_SRC__", video_filename)
    (out_dir / "review.html").write_text(html, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="One-click Year-in-Review Floating Memory Video Generator")
    parser.add_argument("--hero", required=True, help="Path to generated rear-view 21:9 studio hero image")
    parser.add_argument("--memories", required=True, help="Folder of memory photos (and/or .mp4/.mov clips)")
    parser.add_argument("--output", required=True, help="Output directory for final MP4, work files & review.html")
    parser.add_argument("--layout", choices=["9x16", "16x9"], default="9x16", help="Video aspect ratio (default: 9x16)")
    parser.add_argument("--mode", choices=["media_offline", "dissolve"], default="media_offline")
    parser.add_argument("--year-from", default="2026")
    parser.add_argument("--year-to", default="2027")
    parser.add_argument("--kicker-from", default="THANK YOU")
    parser.add_argument("--kicker-to", default="HELLO")
    parser.add_argument("--offline-label", default="离线媒体")
    parser.add_argument("--max-memories", type=int, default=25)
    parser.add_argument("--shuffle", action="store_true", help="Deterministically shuffle input memories")
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--bgm", default=None, help="Optional custom BGM audio OR video (.mp3/.wav/.m4a/.mp4/.mov); auto-extracts audio & mixes CRT SFX")
    parser.add_argument("--mask", default=None, help="Optional pre-extracted grayscale person mask PNG")
    parser.add_argument("--monitor-quad", default=None, help="Optional manual override 'x0,y0,x1,y1' in hero natural pixels")
    parser.add_argument("--preview", action="store_true", help="Render 6 keyframe PNGs only (fast QA)")
    args = parser.parse_args()

    hero_src = Path(args.hero).resolve()
    memories_src = Path(args.memories).resolve()
    out_dir = Path(args.output).resolve()
    work_dir = out_dir / "work"
    work_dir.mkdir(parents=True, exist_ok=True)

    # 1. Normalize hero image into work_dir
    hero_png = work_dir / "hero.png"
    hero_im = ImageOps.exif_transpose(Image.open(hero_src)).convert("RGB")
    nat_w, nat_h = hero_im.size
    hero_im.save(hero_png)

    # 2. Auto-detect (or apply manual) 21:9 ultrawide monitor screen coordinates
    if args.monitor_quad:
        x0, y0, x1, y1 = [int(v.strip()) for v in args.monitor_quad.split(",")]
        chk = hero_im.copy()
        ImageDraw.Draw(chk).rectangle([x0, y0, x1, y1], outline=(0, 255, 255), width=3)
        chk.crop((max(0, x0 - 30), max(0, y0 - 30), min(nat_w, x1 + 30), min(nat_h, y1 + 30))).save(
            work_dir / "debug_monitor_quad.png"
        )
    else:
        x0, y0, x1, y1 = detect_ultrawide_monitor(hero_png, args.layout, work_dir / "debug_monitor_quad.png")

    # 3. Extract & fuse hair-accurate + chair-body person cutout
    person_rgba = build_combined_person_cutout(
        hero_png, (x0, y0, x1, y1), work_dir, Path(args.mask).resolve() if args.mask else None
    )

    # 4. Prepare memories
    memories = prepare_memories(memories_src, work_dir / "memories", args.max_memories, args.shuffle, args.seed)

    # 5. Prepare audio: --bgm > bundled audio (if present) > 100% original procedural CRT audio
    duration = 6.95
    if args.bgm:
        custom_bgm = Path(args.bgm).resolve()
        tmp_wav = work_dir / "custom_bgm_raw.wav"
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(custom_bgm), "-vn", "-acodec", "pcm_s16le", "-ar", "48000", "-ac", "2", str(tmp_wav)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )
        audio_path = work_dir / "bgm_crt_end.wav"
        build_crt_bgm(tmp_wav, audio_path, duration=duration, crt_start=6.46)
    elif (ASSETS_DIR / "bgm_crt_end.m4a").exists():
        audio_path = ASSETS_DIR / "bgm_crt_end.m4a"
    elif (ASSETS_DIR / "bgm_crt_end.wav").exists():
        audio_path = ASSETS_DIR / "bgm_crt_end.wav"
    else:
        from synth_default_audio import generate_royalty_free_crt_audio
        audio_path = work_dir / "bgm_royalty_free_crt.wav"
        generate_royalty_free_crt_audio(audio_path, duration=duration)

    # 6. Build runtime config (using absolute file:// URIs so template works from ANY directory!)
    is916 = args.layout == "9x16"
    width, height = (1080, 1920) if is916 else (1920, 1080)
    fps = 30
    # Compute smart title Y sitting cleanly above the detected monitor top bezel!
    cover_scale = max(width / nat_w, height / nat_h)
    off_y = (height - nat_h * cover_scale) / 2.0
    mon_top_canvas = y0 * cover_scale + off_y
    title_y = int(max(130 if not is916 else 360, mon_top_canvas - (225 if not is916 else 375)))

    cfg = {
        "layout": args.layout,
        "width": width,
        "height": height,
        "fps": fps,
        "duration": duration,
        "hero_image_uri": hero_png.as_uri(),
        "person_layer_uri": person_rgba.as_uri(),
        "transition_mode": args.mode,
        "text": {
            "kicker_from": args.kicker_from,
            "year_from": args.year_from,
            "kicker_to": args.kicker_to,
            "year_to": args.year_to,
            "offline_label": args.offline_label,
        },
        "title_pos": {
            "x": width // 2,
            "y": title_y,
            "year_size": 130 if is916 else 116,
            "kicker_size": 26 if is916 else 24,
        },
        "dolly_origin": "50% 52%",
        "hero_natural_size": [nat_w, nat_h],
        "monitor_quad_natural": [[x0, y0], [x1, y0], [x1, y1], [x0, y1]],
        "timings": {
            "cutout_start": 0.38,
            "cards_start": 0.52,
            "bw_end": 1.20,
            "thank_you_in": 1.60,
            "shutter_beats": [3.65, 3.85, 4.05, 5.05],
            "glitch_start": 5.25,
            "clear_time": 6.95,
            "crt_start": 6.46,
            "crt_line": 6.56,
            "crt_dot": 6.64,
            "crt_end": 6.74,
        },
    }
    (work_dir / "config_run.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")

    # 7. Deterministic Playwright frame capture -> FFmpeg H.264/AAC MP4
    out_name = f"year_in_review_{args.layout}.mp4"
    out_video = out_dir / out_name
    file_url = (TEMPLATE_DIR / "index.html").as_uri() + f"?mode={args.mode}"
    chrome_path = find_chrome()

    t0 = time.time()
    with sync_playwright() as p:
        launch_kwargs = {
            "headless": True,
            "args": [
                "--allow-file-access-from-files",
                "--disable-gpu-sandbox",
                "--enable-webgl",
                "--ignore-gpu-blocklist",
                "--no-sandbox",
            ],
        }
        if chrome_path:
            launch_kwargs["executable_path"] = chrome_path

        browser = p.chromium.launch(**launch_kwargs)
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
        page.add_init_script(f"window.__BOOT_DATA = {json.dumps({'cfg': cfg, 'memories': memories}, ensure_ascii=False)};")
        page.goto(file_url, wait_until="load")
        page.wait_for_function("window.__READY === true", timeout=30000)

        if args.preview:
            pdir = work_dir / "preview"
            pdir.mkdir(exist_ok=True)
            for idx, ts in enumerate([0.44, 2.20, 4.10, 5.85, 6.53, 6.60]):
                page.evaluate(f"window.seekTo({ts})")
                out_png = pdir / f"key_{idx+1}_{ts:.2f}s.png"
                page.screenshot(path=str(out_png), type="png")
                print(f"Preview frame: {out_png}")
            browser.close()
            return

        total_frames = int(round(duration * fps))
        ffmpeg_cmd = [
            "ffmpeg", "-y",
            "-f", "image2pipe",
            "-vcodec", "mjpeg",
            "-r", str(fps),
            "-i", "-",
            "-i", str(audio_path),
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "17",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            "-movflags", "+faststart",
            str(out_video),
        ]
        proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        for f in range(total_frames):
            ts = f / fps
            page.evaluate(f"window.seekTo({ts:.6f})")
            proc.stdin.write(page.screenshot(type="jpeg", quality=94))
            if (f + 1) % 30 == 0 or f == total_frames - 1:
                print(f"Rendered {f + 1}/{total_frames} frames ({ts:.2f}s) in {time.time() - t0:.1f}s", flush=True)

        proc.stdin.close()
        stderr_out = proc.stderr.read().decode("utf-8", errors="ignore")
        ret = proc.wait()
        browser.close()
        if ret != 0:
            print("FFmpeg failed:\n", stderr_out, file=sys.stderr)
            sys.exit(ret)

    write_review_console(out_dir, out_name)
    print(f"DONE! Video: {out_video} ({time.time() - t0:.1f}s total)")


if __name__ == "__main__":
    main()
