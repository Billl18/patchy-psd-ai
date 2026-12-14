# Panduan Teknis Workspace Patchy Engine

> Dokumen ini menjelaskan struktur folder, utilitas skrip, dan kemampuan API mesin **Patchy CLI**. Semua aturan workflow, penamaan file, atau integrasi penyimpanan ditentukan sepenuhnya oleh prompt pengguna.

## 1. Struktur Folder
- `bin/` — Tempat binary Linux prebuilt (`bin/patchy/AppRun`, otomatis diunduh oleh `scripts/setup_linux.sh` dari GitHub Releases `linux-latest`).
- `fonts/` — Bundel 34 font OFL (`Montserrat`, `Orbitron`, `Caveat Brush`, `Faster One`, `Fruktur`, `Knewave`, `Leckerli One`, `Oi`, `Permanent Marker`, `Press Start 2P`, `Rubik Glitch`). Otomatis dipasang ke fontconfig Linux lewat `scripts/run_patchy.py`.
- `scripts/` — Runner & helper statis:
  - `run_patchy.py` — Runner headless lintas-platform (`Windows` & `Linux`).
  - `text_effect_kit.js` — Toolkit `TEKit` berbasis native `lfx2` Layer Styles.
  - `verify_mockup_coverage.py` — Inspeksi visual coverage siluet & oklusi Mockup.
  - `make_comparison.py` — Penggabung gambar perbandingan 1 frame (opsional).
  - `pack_output.py` — Pengemas `.zip` standar `File Asli/` + `Thumbnail/` (opsional).
- `Patchy-src/` — *Source code* C++ Patchy (build otomatis via `.github/workflows/build-linux.yml` setiap push ke `Patchy-src/**`).
- `Skill/` — Kumpulan skill teknis **opsional** (`mockup/SKILL.md`, `text_effect/SKILL.md`, `desain/SKILL.md`).
- `assets/`, `scratch/`, `output/` — Folder kerja lokal bawaan.

## 2. Kapabilitas Engine & Kompatibilitas
- **Target Utama**: **Adobe Photoshop** & **Photopea**.
- Mendukung `TySh` editable text, `PlLd`/`SoLd` Smart Object + `duplicate()`, `linkGroup`, `layer.transform({ quad })`, `layer.warp` (`4×4` Bezier 16 titik), `layer.setLayerStyle` (`lfx2`), `fillOpacity`, blend modes lengkap, Layer Mask, Vector Shape, & Fill Layer.
- *Catatan Affinity Designer V3*: Saat mengimpor Smart Object PSD, Affinity merender ulang menggunakan transformasi affine (`Trnf`) dan mengabaikan mesh `4×4` `warpCustom` — pertahankan `4×4` Bezier Warp bila target utama Photoshop/Photopea membutuhkan lengkungan presisi.
- Disarankan menamai layer/group secara deskriptif (Bahasa Inggris direkomendasikan untuk kompatibilitas lintas software) dan selalu merender preview `.png` untuk verifikasi visual sebelum menyerahkan `.psd` final.
