# Patchy PSD Engine — Universal Agent Guide

This repository is a **pure, universal headless PSD creation engine (`Patchy CLI`)** with optional modular technical guides in **`Skill/`**, compatible with **Adobe Photoshop and Photopea**.

> **User Prompt Always Wins**:
> This repository contains no hardcoded personal folders, cloud drive rules, or proprietary delivery workflows. Everything inside **`Skill/`** is **optional**: follow user prompt instructions or external skills whenever provided.

## 1. Execution Rules
1. **NEVER compile C++ (`cmake` / `ninja`) during an agent session.**
2. Write `.js` scripts first and execute via the cross-platform wrapper:
   ```bash
   python3 scripts/run_patchy.py scratch/my_job.js
   ```
   *(Automatically configures bundled `fonts/` and fetches prebuilt `linux-latest` binary on Linux.)*
3. Avoid inline `python3 -c`, `bash -c`, `eval`, or `&&`/`;` command chaining; use the static utilities in `scripts/`.

## 2. Optional Technical Skills (`Skill/`)
- `Skill/mockup/SKILL.md` — Pure single-PSD curved/perspective mockup architecture, pixel relief analysis, `4×4` Bezier warp, & coverage QA (`scripts/verify_mockup_coverage.py`).
- `Skill/text_effect/SKILL.md` — Native `lfx2` Layer Style 3D text effects (`scripts/text_effect_kit.js`) + 1:1 Master Smart Object.
- `Skill/desain/SKILL.md` — Canva-, Photoshop-, and Photopea-compatible graphic layouting (`SolidColor` vector shapes + raster PNG gradients/scrims).

## 3. Helper Scripts (`scripts/`) & Engine Capabilities
- `scripts/run_patchy.py`, `scripts/text_effect_kit.js`, `scripts/verify_mockup_coverage.py`, `scripts/make_comparison.py`, `scripts/pack_output.py`.
- Supports `TySh` editable text (Photoshop & Photopea), `PlLd`/`SoLd` Smart Objects + `duplicate()`, `4×4` Bezier Warp (`layer.warp`), native `lfx2` styles (`setLayerStyle`), masks, groups, and 34 bundled OFL fonts in `fonts/`.
