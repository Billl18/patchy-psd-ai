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
   - **Text Effect** (3D/stylized typography) -> Read `aturan.md` and `skill/text_effect.md` (strictly 4K overall + 1:1 4K Smart Object + `"Text Effect | PSD file"` top & `"Editable Text Effect"` bottom labels unless overridden).
   - **Mockup** (apparel, blanket, banner, packaging, drinkware, curved/occluded surfaces) -> Read `aturan.md` and `skill/template_mockup.md` (single clean 2K `.psd` preserving source photo aspect ratio, zero external `displacement.psd`, full-surface editable Smart Object, pixel relief/wave analysis, dynamic `4x4` / Linked Multi-Zone Warp, foreground occlusion mask, full-grid visual test).
   - **Graphic Design / Layouting** (posters, IG feeds/stories, banners, flyers, thumbnails) -> Read `aturan.md` and `skill/graphic_design.md`.
   - Other PSD work -> Read `aturan.md`.
4. **Unattended / Output Hygiene**:
   - **Never** run inline `python3 -c`, `bash -c`, or `eval` one-liners (they trigger safety confirmation prompts in unattended/scheduled runs). Write `.js` files and execute `python3 scripts/run_patchy.py <file.js>`.
   - Deliver **1 final `.psd` + preview** (clean up `scratch/` files; if chat requires `.zip`, run `python3 scripts/pack_output.py <Folder>`).
   - All PSD layer and group names MUST be in **English**.
   - Prefer fonts bundled in `fonts/` (`Montserrat`, `Orbitron`, `Caveat Brush`, `Faster One`, `Fruktur`, `Knewave`, `Leckerli One`, `Oi`, `Permanent Marker`, `Press Start 2P`, `Rubik Glitch`) on Linux containers so metrics match.
