# Patchy PSD Designer — Engine & Skills Instructions

This repository serves strictly as the **Engine + Design Skills** for automated/scheduled PSD production compatible with **Adobe Photoshop and Photopea** (without requiring an MCP server).

## Mandatory Rules
1. **User Instructions Override Defaults**: Source images/references, topics, scheduling behavior, custom dimensions, and destination paths/delivery instructions given in the user's prompt always take precedence over workspace defaults.
2. **NEVER compile C++ (`cmake` / `ninja`) during a task.** Always execute Patchy `.js` scripts via:
   ```bash
   python3 scripts/run_patchy.py <script.js>
   ```
   (On Linux this auto-installs `fonts/` and fetches the prebuilt binary from `linux-latest` via `scripts/setup_linux.sh`.)
3. **Skill Routing (Read before coding)**:
   - **Text Effect** (3D/stylized typography) -> Read `aturan.md` and `skill/text_effect.md` (strictly 1:1 Smart Object matching target document size + stencil compositing).
   - **Mockup** (apparel, blanket, banner, packaging, drinkware, curved/occluded surfaces) -> Read `aturan.md` and `skill/template_mockup.md` (single clean `.psd` preserving source photo aspect ratio, zero external `displacement.psd`, top-most row #1 green controller **`[DOUBLE-CLICK] Edit Mockup Here`** at `opacity: 0` with no `linkGroup` driving linked `masterSO.duplicate()` warped layer(s) under `Shading`/`Highlights` + occlusion mask, inner SO containing **strictly 1 single raster layer** of a flat 2D Nano Banana graphic generated at a ratio matching `W_so : H_so` with **`"Mockup Here"`** typography instead of fake brand names or multi-layer Patchy placeholders, pixel relief/wave analysis, dynamic `4x4` / Linked Multi-Zone Warp, full-grid visual test).
   - **Graphic Design / Layouting** (posters, IG feeds/stories, banners, flyers, thumbnails) -> Read `aturan.md` and `skill/graphic_design.md`.
   - Other PSD work -> Read `aturan.md`.
4. **Unattended / Output Hygiene**:
   - **Never** run inline `python3 -c`, `bash -c`, or `eval` one-liners (they trigger safety confirmation prompts in unattended/scheduled runs). Write `.js` files and execute `python3 scripts/run_patchy.py <file.js>`.
   - Deliver **1 final `.psd` + preview `.png`** with mandatory category prefix (**`Text Effect_<Title>.psd`**, **`Mockup_<Title>.psd`**, or **`Desain_<Title>.psd`**, and 2-digit storefront thumbnail prefix **`01_<Name>.png`** & `<Name>.zip`), packed via `python3 scripts/pack_output.py <Folder>` (`File Asli/<Name>.psd` compressed with `ZIP_DEFLATED` + `Thumbnail/01_<Name>.png`), AND build a 1-frame side-by-side comparison PNG (`python3 scripts/make_comparison.py --ref <ref_or_nanobanana> --result <Folder>/01_<Name>.png --out scratch/comparison_<slug>.png`).
   - **Dual Delivery (1-Shot Drive Upload + Chat Fallback Marker)**: Attempt to upload `.zip` into Google Drive **`Psd Maker Gemini Web App / Hasil PSD / <Hari>, DD-MM-YYYY/`** (WIB `UTC+7`) **EXACTLY ONCE** — **NEVER** re-compress, downscale, or retry in a loop if that single Drive upload fails! If the 1-shot Drive upload fails, immediately write a small marker file **`[Send Chat]_<Name>.txt`** inside **`Hasil PSD / <Hari>, DD-MM-YYYY/`** noting `<Name>.psd` failed to upload to Drive and is delivered in chat. Always send **both `.zip` and `scratch/comparison_<slug>.png` directly in chat**!
   - Always archive to **`Sudah Di Eksekusi`**: move finished source image + upload `COMPARE_<Type>_<slug>.png` in queue mode, OR in `AUTO MESIN` mode upload the 1-frame side-by-side `scratch/comparison_<slug>.png` as **`MESIN_<TextEffect|Desain|Mockup>_<slug>.png`** (NO `.txt`).
   - For `Text Effect`, ALWAYS include clean `Presentation Labels` displaying **`"Editable Text Effect .psd"`**.
   - All PSD layer and group names MUST be in **English**.
   - Prefer fonts bundled in `fonts/` (`Montserrat`, `Orbitron`, `Caveat Brush`, `Faster One`, `Fruktur`, `Knewave`, `Leckerli One`, `Oi`, `Permanent Marker`, `Press Start 2P`, `Rubik Glitch`) on Linux containers so metrics match.
