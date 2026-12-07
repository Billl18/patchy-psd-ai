# Patchy PSD Designer Workspace — AI Agent Instructions

This repository runs **Patchy** headless CLI to generate Adobe Photoshop & Photopea compatible `.psd` files without requiring an MCP server.

## Mandatory Rules
1. **NEVER compile C++ (`cmake` / `ninja`) during a task.** Always execute Patchy `.js` scripts via:
   ```bash
   python3 scripts/run_patchy.py <script.js>
   ```
   (Linux automatically installs `fonts/` and downloads the prebuilt binary from the `linux-latest` GitHub Release into `bin/patchy/` via `scripts/setup_linux.sh`.)
2. **Skill Routing (Read before coding)**:
   - Text effect / 3D typography / styles -> Read `aturan.md` and `skill/text_effect.md`.
   - Mockup templates / curved surfaces / displacement -> Read `aturan.md` and `skill/template_mockup.md`.
   - Other PSD designs -> Read `aturan.md`.
3. **Output & Layer Naming**:
   - Store outputs in `output/<3digit>_<ID Name>_<Title>/` (`Template Mockup`, `Template Text Effect`, `Design`), sequentially numbered globally across `output/`.
   - All PSD layer and group names MUST be in **English**.
   - Always export and visually inspect a `.png`/`.jpg` preview before finishing.
   - Prefer fonts bundled in `fonts/` (`Montserrat`, `Orbitron`, `Caveat Brush`, `Faster One`, `Fruktur`, `Knewave`, `Leckerli One`, `Oi`, `Permanent Marker`, `Press Start 2P`, `Rubik Glitch`) on Linux containers so metrics match.
   - **Never** run inline `python3 -c`, `bash -c`, or `eval` one-liners (they trigger safety confirmation prompts in unattended/scheduled runs). Write `.js` files and run `python3 scripts/run_patchy.py <file.js>`. Deliver `.psd` and preview files directly without zipping; if chat attachment requires a zip, run `python3 scripts/pack_output.py output/<Folder>` instead of inline python.
