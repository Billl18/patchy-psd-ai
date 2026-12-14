# Patchy PSD AI Workspace

Workspace siap-pakai untuk AI Coding Agent (termasuk **Gemini Web App mode "Tugas"** di cloud Linux container tanpa MCP) untuk membuat template `.psd` (**Text Effect**, **Mockup**, **Desain Grafis**) yang kompatibel penuh dengan **Adobe Photoshop dan Photopea**.

## Fitur & Skill yang Sudah Terpasang
- **Engine Patchy (`Patchy-src/` + prebuilt `linux-latest`)**:
  - **Photopea & Photoshop Native Editable Text (`TySh`)**
  - **Native Photoshop Layer Styles (`lfx2`)** via `layer.setLayerStyle` + `fillOpacity`
  - **Smart Object (`doc.addSmartObject`) + Linked Duplicates (`duplicate()`)**
  - **4×4 Bezier Mesh Warp & Preset Warp (`layer.warp`, `layer.getWarp`)**
  - **34 Font Open-Source (OFL)** di `fonts/` (`Montserrat`, `Orbitron`, `Caveat Brush`, `Faster One`, `Fruktur`, `Knewave`, `Leckerli One`, `Oi`, `Permanent Marker`, `Press Start 2P`, `Rubik Glitch`)
- **Scripts Helper (`scripts/`)**:
  - `run_patchy.py` — Wrapper headless lintas-platform (auto install font & AppRun).
  - `text_effect_kit.js` — Toolkit `TEKit` ringan berbasis `lfx2` untuk Text Effect 4K.
  - `verify_mockup_coverage.py` — QA overlay piksel untuk mengecek siluet/oklusi Mockup sebelum render akhir.
  - `make_comparison.py` & `pack_output.py` — Gambar perbandingan 1 frame + pengemas `.zip` standar (`File Asli/` + `Thumbnail/`).
- **3 Skill Produksi Khusus (`skill/`)**:
  - `skill/text_effect.md` — Text Effect 4K (`TEKit` `lfx2`, 1:1 Smart Object, efisiensi ~20–65 SO).
  - `skill/template_mockup.md` — Mockup 1 `.psd` murni (tanpa `displacement.psd`, `"Mockup Here"`, analisa relief & coverage QA).
  - `skill/graphic_design.md` — Desainer Grafis 4K (100% Canva-compatible, SolidColor shapes + raster PNG gradients/scrims).

---

## Cara Setup di GitHub
1. Push repository ke GitHub (`main`).
2. Setiap perubahan pada `Patchy-src/**` atau `.github/workflows/build-linux.yml` memicu GitHub Actions otomatis (~15–25 menit) untuk merilis binary portable ke tag **`linux-latest`**. Perubahan pada dokumentasi (`GEMINI.md`, `skill/*.md`) atau skrip `scripts/*.py` langsung aktif tanpa compile ulang.
   > Pastikan repository bersifat **Public** (atau sediakan token/env `PATCHY_RELEASE_URL`) agar sandbox Gemini dapat mengunduh `linux-latest`.

## Cara Pakai AI (Gemini Web App Mode "Tugas")
Clone repository ini di mode **Tugas**, lalu berikan perintah (pakai `Prompt-Patchy-PSD-AI.txt` untuk mode otonom Google Drive / `AUTO MESIN`, atau perintah langsung di chat):
- AI otomatis membaca `GEMINI.md` $\rightarrow$ `aturan.md` $\rightarrow$ skill terkait di `skill/`, lalu mengeksekusi `python3 scripts/run_patchy.py scratch/<job>.js`.
- Hasil dikemas ke `.zip` (`File Asli/<Nama>.psd` + `Thumbnail/01_<Nama>.png`) beserta perbandingan visual 1 frame (`make_comparison.py`), diunggah **maksimal 1x** ke folder tanggal Drive (dengan fallback marker **`[Send Chat]_<Nama>.txt`** jika gagal upload), dan langsung dikirim di chat.
