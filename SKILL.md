---
name: year-in-review-float
description: One-click automated generator for viral Douyin/TikTok year-in-review floating memory videos (2026年度记忆漂浮视频). Generates a pure rear-view minimalist cyber-studio hero photo with a centered 21:9 ultrawide monitor via Nano Banana (using a geometry-locked anchor for ~99% accuracy), auto-detects the monitor screen, auto-extracts hair-accurate person cutouts via macOS Vision, and renders a 6.95s beat-synced 1080p MP4 with live animated DaVinci Resolve UI, 14 staggered cycling Cinestill film-graded memory cards, organic partial red "离线媒体" glitches, heavy 6s snow-static strobe, and authentic CRT TV power-off collapse + SFX. Use when the user asks to create a floating memory year-in-review video, 年度记忆漂浮视频, 坐在电脑前漂浮回忆视频, or reuse this video template with new photos.
---

# Year-in-Review Floating Memory Video Skill (`year-in-review-float`)

Turn **1 user photo** (for hair/outfit silhouette only, pure rear view — zero face distortion!) + **10–30 scenic/memory photos** into a polished, beat-synced **6.95s 1080p MP4** (`9:16` Douyin vertical or `16:9` widescreen) with **zero video-generation API required**.

## Visual Signature (Locked Production Spec)

1. **Minimalist Matte-Obsidian 21:9 Ultrawide Studio**: Pure 0° rear view of the user sitting dead-center in front of a massive centered 34" 21:9 ultrawide monitor, flat matte charcoal-black wall (no windows/frames/slats), warm amber glass lamp on the left, twin matte-black speakers, and 3 stepped glowing cyber-cyan LED bars + dark plant on the right.
2. **Live 21:9 DaVinci Resolve Screen Behind User's Hair**: Perspective-mapped animated editing UI (Media Pool on left of head, live cycling Viewer on right of head, edge-to-edge 7-track timeline gliding smoothly behind the user's hair & shoulders).
3. **Beat-Synced 6.95s Motion & Film Aesthetics** (synced to bundled `assets/bgm_crt_end.wav`):
   - `0.00s–1.20s`: Stark B&W cold open → rhythmic white silhouette cutout flashes (`0.40s / 0.64s / 0.85s`) → `1.20s` beat drop into color + `2026`.
   - `0.52s–5.25s`: 14 sharp 90° square/vertical blocks stagger-pop in one-by-one, dynamically cycling across up to 25 photos with **Cinestill 800T analog film LUT + 35mm grain**, focal-plane optical DOF (person & monitor always tack-sharp at `Z = 0`; foreground lens cards softly blurred), and crisp shutter-flip cuts on the real audio shutter clicks (`3.65s / 3.85s / 4.05s / 5.05s`).
   - `5.25s–6.46s`: Organic non-uniform ending — only 6 cards progressively drop into dark-red `⚠ 离线媒体` while the rest softly fade or hold, escalating into a gritty snow-static TV strobe (`5.78s–6.56s`).
   - `6.46s–6.95s`: **CRT TV Power-Off Collapse** (vertical crush → blazing cyan-white horizontal scanline → glowing center dot → pure `#000000` black) paired with authentic CRT power-switch click + descending flyback whine SFX.

---

## Bundled Files

- `README.md` & `requirements.txt`: Quickstart install & cross-platform setup guide.
- `references/prompts.md`: Battle-tested pure text-only symmetric 21:9 ultrawide prompt (~95–98% accuracy on Nano Banana & ChatGPT) + optional reference-anchored swap prompt (~99% accuracy when `references/studio_anchor_*.png` is present).
- `template/index.html` & `template/review.html`: Deterministic 30fps cinema compositor & standalone millisecond review console.
- `scripts/auto_pipeline.py`: Single-command cross-platform end-to-end automated pipeline (auto screen detection → 3-tier cross-platform hair+chair cutout with inline macOS Vision / `rembg` / universal NumPy fallback → auto memory curation → royalty-free procedural CRT audio or `--bgm` auto-extract/mix → FFmpeg 1080p MP4 render).
- `scripts/synth_default_audio.py` & `scripts/mix_crt_audio.py`: 100% original royalty-free soundtrack + authentic CRT TV power-off SFX synthesizer & mixer.

## Cross-Agent Behavior

- **Agents with an image generation tool** (Antigravity Nano Banana, Jimeng/Doubao with image-to-image, ChatGPT): run Step 2 automatically using the bundled `references/studio_anchor_*.png` + user portrait photo.
- **Code-only agents without an image generator** (e.g., Claude Code / Codex / WorkBuddy without an image tool): hand the user the exact prompt from `references/prompts.md` (with `references/studio_anchor_9x16.png`) to generate their rear-view hero image, OR offer to preview immediately using the bundled `studio_anchor_*.png` directly, then run `scripts/auto_pipeline.py` end-to-end.

---

## Standard 3-Step Workflow

### Step 1: Collect Inputs (Proactively Offer Custom BGM!)
Ask for (or locate from user's message):
- **1 portrait/reference photo** of the user (any angle; used strictly for hair texture/length, build, and casual top in a pure 0° rear view).
- **10–30 memory photos** (scenic/landscape/no-people shots look best; `.jpg / .png / .webp`, or `.mp4 / .mov` clips from which stills are auto-extracted).
- **Layout**: `9x16` (default for Douyin/Reels) or `16x9` (widescreen), plus optional custom years (`--year-from 2026 --year-to 2027`).
- **BGM / Audio Preference (ALWAYS mention this option clearly!)**:
  - Tell the user in one concise line: *"默认自带 100% 原创代码合成的氛围卡点乐 + CRT 电视关机音效；如果你有更喜欢的 BGM（`.mp3 / .m4a / .wav`），或者**直接把任意一条带喜欢音乐的抖音/小红书视频 `.mp4/.mov` 发给我**，我会自动帮你剥离音乐并在结尾精准混入 CRT 关机音效！"*
  - Note: `--bgm` in `auto_pipeline.py` natively accepts BOTH audio files (`.mp3/.m4a/.wav`) AND video files (`.mp4/.mov`), automatically stripping video (`-vn`) and mixing the CRT power-off SFX at `6.46s`.

### Step 2: Generate the Rear-View Studio Hero Image
Read `references/prompts.md` for the exact prompts:
- **If `references/studio_anchor_9x16.png` (or `16x9`) exists locally**: Use **Method 1 (Reference-Anchored Subject Swap, ~99% geometric consistency)** by passing both the anchor image and the user's portrait photo to Nano Banana / image-to-image generator.
- **If running from a text-only Skill package (such as Xiaohongshu Red Skill, where `.png` anchors are omitted)**: Use **Method 2 (Verified Symmetric 21:9 Text-Only Prompt, ~95–98% accuracy on Nano Banana & ChatGPT)** passing ONLY the user's portrait photo (for hair/outfit silhouette in pure 0° back view).
- Visually inspect the generated hero image via `read_file` before rendering (confirm: pure 0° rear view with zero face, massive centered 21:9 ultrawide monitor with clean dark slate-blue mountain wallpaper, matte-black wall, warm left amber lamp, 3 right cyber-cyan LED bars).

> If the user's Agent has no built-in image generator (e.g., code-only Claude Code / WorkBuddy), hand the user the exact prompt from `references/prompts.md` to generate the hero photo in ChatGPT / Doubao / Jimeng, and proceed directly to Step 3 once they send the image back.

### Step 3: Run One-Command Automated Pipeline & Verify
Run `scripts/auto_pipeline.py` (NOTE: macOS Vision `swift` requires running outside sandbox if sandboxed XPC blocks `CVPixelBufferPool`; keep preparation/rendering clean):

```bash
python3 "<SKILL_DIR>/scripts/auto_pipeline.py" \
  --hero "/abs/path/to/generated_hero.jpg" \
  --memories "/abs/path/to/memories_dir" \
  --output "/abs/path/to/output_dir" \
  --layout 9x16
```

Optional flags:
- `--layout 9x16|16x9` (default `9x16`)
- `--max-memories 25` (max photos to cycle across the 14 slots)
- `--shuffle` (shuffle selection when a folder has >25 photos)
- `--year-from 2026 --year-to 2027 --kicker-from "THANK YOU"`
- `--bgm "/path/to/custom_bgm.mp3"` (auto-cuts & mixes CRT power-off SFX at `6.46s`)
- `--mode media_offline|dissolve` (default `media_offline`)
- `--skip-mask` (only if pre-supplied `--mask` PNG is passed)

### Step 4: QA Before Handoff
1. Inspect `<output_dir>/work/debug_monitor_quad.png` with `read_file` to verify the cyan auto-detected quad hugs the inner 21:9 monitor bezel cleanly (if an unusual hero image didn't use a blue wallpaper, pass `--monitor-quad x0,y0,x1,y1` to override).
2. Inspect the rendered `<output_dir>/year_in_review_<layout>.mp4` with `read_file` (`VideoOptions` frames + audio on `0–7000ms`) to verify hair occlusion over the ultrawide timeline, analog film grading, live cycling, and CRT power-off collapse + SFX.
3. Deliver clickable links to the final MP4 and `<output_dir>/review.html` (millisecond review console). If the default synthetic soundtrack was used, briefly remind the user they can drop any `.mp3/.m4a/.wav` or `.mp4/.mov` video at any time to swap the BGM in ~15s while keeping the CRT power-off ending (or mute & apply a trending platform sound when publishing to Douyin/Xiaohongshu).
