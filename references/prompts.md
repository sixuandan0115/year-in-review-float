# Studio Hero Generation Prompts (High-Accuracy Reference)

## 1. Primary Method — Nano Banana Reference-Anchored Swap (~99% Consistency)

Pass **two reference images** to `image-generator` (Nano Banana):
1. Layout Anchor: `references/studio_anchor_9x16.png` (for 9:16 vertical) or `references/studio_anchor_16x9.png` (for 16:9 widescreen)
2. User Subject Photo: `/path/to/user_photo.jpg`

Prompt template:

```text
Edit/regenerate this 9:16 vertical (or 16:9 widescreen) photograph using Reference 1 (studio_anchor) as the EXACT geometric studio anchor and Reference 2 (user photo) ONLY for the person's rear-view appearance.

PRESERVE 100% FROM REFERENCE 1:
- Exact camera distance, 0-degree dead-center symmetry, matte obsidian charcoal-black back wall (zero windows, zero wall art, zero wood slats).
- Exact massive centered 34-inch 21:9 ultrawide monitor size, position, thin matte bezel, and clean dark slate-blue misty mountain desktop wallpaper (critical for automated screen tracking — keep the screen wallpaper clean with NO cluttered UI or text).
- Exact dark matte desk, twin matte-black speakers flanking the monitor, warm glowing amber cylindrical glass table lamp on the far left, 3 stepped glowing vertical cyber-cyan LED light bars + dark leafy plant on the right, dark mug, keyboard, mouse, and all-black ergonomic mesh swivel chair.

REPLACE ONLY THE SEATED SUBJECT FROM REFERENCE 2:
- Swap the seated person to a pure 0-degree REAR VIEW matching the person in Reference 2: exact hair length, color, hairstyle (e.g., loose wavy hair or claw-clip updo as seen in Reference 2), slender/natural build, and casual top/sweater/hoodie from Reference 2.
- STRICTLY 0-DEGREE PURE BACK VIEW: ZERO face, ZERO cheek, ZERO side profile visible!
- Light the person's hair and clothing naturally from the warm left amber lamp and cool right cyan LED rim light.
- Real 35mm analog film texture (dry matte crushed blacks, subtle organic film grain, ZERO glossy AI plastic sheen, ZERO floating photos, ZERO text).
```

---

## 2. Fallback Method — Pure Text-Only Prompt (ChatGPT / Nano Banana without Anchor, ~95% Consistency)

Use if the user wants to generate the base photo directly in ChatGPT or without uploading the anchor image:

```text
Generate a raw, candid 9:16 vertical (or 16:9 widescreen) 35mm analog film photograph of an ultra-minimalist dark obsidian cyber-creator home studio, shot strictly DEAD-CENTER SYMMETRICAL from a stepped-back 0-degree REAR VIEW (directly behind the centered chair, zero face visible).

STRICT PHYSICAL PROPORTIONS & GEOMETRY:
1. Background Wall: Completely bare, pure smooth matte charcoal-black painted plaster wall filling the upper 50% of the frame (ZERO framed pictures, ZERO windows, ZERO wood slats, ZERO shelves).
2. Massive Centered 34-Inch 21:9 Ultrawide Monitor: Mounted DEAD-CENTER horizontally across the middle of the frame (occupying ~55% of frame width in 9:16 or ~42% in 16:9, ~2.8x wider than the person's head, perfectly level rectangular thin-bezel matte-black ultrawide screen) displaying a clean, calm dark slate-blue misty mountain desktop wallpaper (no icons or text clutter).
3. Centered Pure 0-Degree Rear-View Subject: A slim person (matching ONLY the hair texture/length and casual top from the attached reference photo) sits dead-center directly in front of the monitor in an all-black ergonomic mesh swivel chair. STRICTLY 0-degree pure back of head — ZERO face, ZERO cheek visible! Their head sits naturally in front of the exact center of the ultrawide monitor.
4. Minimalist Cyber Desk & Lighting:
   - Matte-black desk flanked symmetrically by two compact matte-black studio monitor speakers just left and right of the ultrawide monitor.
   - Far left of desk: one small warm glowing amber cylindrical glass table lamp casting soft warm light.
   - Far right behind desk: three sleek, stepped-height vertical thin glowing cyber-cyan LED light bars beside a subtle dark leafy plant silhouette in shadow.
5. Anti-AI Film Texture: Real Sony FX3 / 35mm analog film photography, dry crushed matte blacks, subtle organic film grain, ZERO glossy AI plastic sheen, ZERO floating photos, ZERO text.
```
