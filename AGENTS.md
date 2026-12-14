# Patchy PSD Designer — Engine & Skills Instructions

This repository serves as the **Headless PSD Engine + Design Skills** for automated/scheduled PSD production compatible with **Adobe Photoshop and Photopea**.

> **User Prompt Always Wins**:
> Reference sources, topics, schedules, custom dimensions/resolutions, and delivery instructions specified in the user's prompt always override workspace defaults.

## 1. Execution & Unattended Safety
1. **NEVER compile C++ (`cmake` / `ninja`) during a task.** Run all Patchy `.js` scripts via:
   ```bash
   python3 scripts/run_patchy.py scratch/my_job.js
   ```
   *(Automatically installs `fonts/` and fetches prebuilt `linux-latest` binary on Linux.)*
2. **Never** run inline `python3 -c`, `bash -c`, `eval`, `cp`/`mv`, multi-line commands, or `&&`/`;` chaining. Write `.js` files first and use static helper scripts in `scripts/`.

## 2. Skill Routing (Single Source of Truth)
Read `aturan.md` and the single matching skill before coding. All design, geometry, and software-compatibility details live exclusively inside each skill file:
- **Text Effect** -> Read `aturan.md` + `skill/text_effect.md`.
- **Mockup** -> Read `aturan.md` + `skill/template_mockup.md`.
- **Graphic Design / Layouting** -> Read `aturan.md` + `skill/graphic_design.md`.
- **Other PSD Tasks** -> Read `aturan.md`.

## 3. Global Hygiene & Delivery
1. All PSD layer and group names MUST be in **English**; prefer bundled fonts in `fonts/` on Linux containers so metrics match.
2. Use mandatory category prefixes & storefront thumbnail naming:
   - `Text Effect_<Title>.psd` + `01_Text Effect_<Title>.png` + `Text Effect_<Title>.zip`
   - `Mockup_<Title>.psd` + `01_Mockup_<Title>.png` + `Mockup_<Title>.zip`
   - `Desain_<Title>.psd` + `01_Desain_<Title>.png` + `Desain_<Title>.zip`
3. Pack using `python3 scripts/pack_output.py <Folder> --name "<Prefix_Title>"` (`File Asli/<EXACTLY 1 .psd>` compressed with `ZIP_DEFLATED` + `Thumbnail/01_<Name>.png`), and generate a 1-frame side-by-side comparison PNG via `python3 scripts/make_comparison.py --ref <ref_img> --result <Folder>/01_<Name>.png --out scratch/comparison_<slug>.png`. Clean temporary `scratch/` files before finishing and never emit external `displacement.psd`.
4. **Autonomous Drive Workflow (`Psd Maker Gemini Web App`)**:
   - Subfolders: `Text Effect`, `Mockup`, `Desain`, `Hasil PSD`, `Sudah Di Eksekusi`.
   - FIFO queue (`createdTime ASC`) across `Text Effect`, `Mockup`, `Desain`; when all three are empty, run balanced **`AUTO MESIN`** (query ONLY newest `15–25` `MESIN_` files in `Sudah Di Eksekusi`, visually inspect `6–10` newest `MESIN_*.png`, apply Least-Used + Anti-Streak, generate `scratch/*_ref.png` first).
   - **1-Shot Drive Upload + Chat Fallback**: Attempt uploading `.zip` to `Hasil PSD / <Hari>, DD-MM-YYYY/` (WIB `UTC+7`) **EXACTLY ONCE**. If that single attempt fails, **NEVER** retry-loop, re-compress, or downscale — write **`[Send Chat]_<Name>.txt`** inside that date folder instead. Always send **both `.zip` and `scratch/comparison_<slug>.png` directly in chat** with a brief `"Sudah beres."` reply.
   - Archive to `Sudah Di Eksekusi` (no `.txt`): move source image + upload `COMPARE_<Type>_<slug>.png` in queue mode, or upload `MESIN_<Type>_<slug>.png` in `AUTO MESIN`.
