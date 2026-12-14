# Patchy PSD Engine

Mesin pembuat file **`.psd` headless** lintas platform (**Linux, Windows, Docker/VPS, & AI Agent**) yang kompatibel penuh dengan **Adobe Photoshop dan Photopea**.

## Fitur Engine
- **Photopea & Photoshop Native Editable Text (`TySh`)**
- **Native Photoshop Layer Styles (`lfx2`)** via `layer.setLayerStyle` + `fillOpacity`
- **Smart Objects (`doc.addSmartObject`) + Linked Duplicates (`duplicate()`)**
- **4×4 Bezier Mesh Warp & Preset Warp (`layer.warp`, `layer.getWarp`)**
- **34 Font Open-Source (OFL)** di `fonts/` + auto-setup fontconfig di Linux
- **Skill Modular Opsional (`Skill/`)**: `Skill/mockup/SKILL.md`, `Skill/text_effect/SKILL.md`, `Skill/desain/SKILL.md`

## Cara Pakai Cepat
```bash
git clone https://github.com/Billl18/patchy-psd-ai.git
cd patchy-psd-ai
python3 scripts/run_patchy.py scratch/script_anda.js
```
Pada Linux, `scripts/run_patchy.py` otomatis memasang font di `fonts/` dan mengunduh binary portable `linux-latest` tanpa perlu compile C++.

> **Catatan Arsitektur**: Repository ini murni mesin + dokumentasi + skill opsional. Alur penyimpanan (lokal, cloud, Google Drive), penamaan file, maupun konvensi bisnis dikendalikan sepenuhnya oleh prompt atau skrip pemanggil Anda sendiri.
