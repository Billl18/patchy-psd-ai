# Patchy PSD Engine — Universal Workspace Guide

Repository ini adalah **Mesin Pembuat `.psd` Headless (`Patchy CLI`) + Kumpulan Skill Teknis Opsional (`Skill/`)** yang kompatibel penuh dengan **Adobe Photoshop dan Photopea**.

> **Prinsip Fleksibilitas (`User Prompt Always Wins`)**:
> Repo ini bersifat **universal dan netral** (bisa dipakai di Gemini Web App, VPS, server CI, atau PC lokal oleh siapa saja).
> Folder **`Skill/`** berisi panduan teknik opsional terbaik untuk mesin ini. Pengguna atau prompt tugas **bebas memakai, menggabungkan, memodifikasi, atau mengabaikan isi `Skill/`** jika memiliki alur atau skill sendiri.

---

## 1. Menjalankan Mesin (Jangan Compile C++ di Sesi Tugas!)
- **DILARANG meng-compile C++ (`cmake` / `ninja`)** di tengah sesi tugas AI.
- Tulis skrip `.js` terlebih dahulu lalu jalankan via wrapper lintas-platform:
  ```bash
  python3 scripts/run_patchy.py scratch/my_job.js
  ```
  *(Pada Linux, wrapper otomatis menginstall font `fonts/` dan mengunduh binary prebuilt `linux-latest` jika belum ada; pada Windows gunakan `python scripts/run_patchy.py ...`.)*
- Untuk skrip terjadwal/otomatis, hindari inline `python3 -c`, `bash -c`, `eval`, atau chaining shell (`&&` / `;`); panggil skrip statis di `scripts/`.

---

## 2. Daftar Skill Opsional (`Skill/`)
Setiap sub-folder di `Skill/` bersifat modular dan bisa dipanggil sesuai kebutuhan tugas:
- **`Skill/mockup/SKILL.md`** — Teknik mockup 1 `.psd` murni (tanpa `displacement.psd`), analisa medan permukaan, `4×4` Bezier & Multi-Zone Warp, masking oklusi, dan QA coverage (`verify_mockup_coverage.py`).
- **`Skill/text_effect/SKILL.md`** — Teknik efek teks 3D/stylized memakai native Layer Style (`lfx2` via `scripts/text_effect_kit.js`) + Smart Object 1:1.
- **`Skill/desain/SKILL.md`** — Teknik desain grafis & layouting PSD yang kompatibel dengan Canva, Photoshop, & Photopea (`SolidColor` shapes + raster PNG gradients/scrims).

---

## 3. Script Utilitas Mesin (`scripts/`)
- `scripts/run_patchy.py <script.js>` — Eksekutor headless Patchy CLI (`Windows` & `Linux`).
- `scripts/text_effect_kit.js` — Toolkit modular `TEKit` berbasis `lfx2`.
- `scripts/verify_mockup_coverage.py --bg <src> --render <grid> --out <qa.png>` — Overlay inspeksi coverage siluet & oklusi mockup.
- `scripts/make_comparison.py --ref <ref> --result <res> --out <cmp.png>` — Pembuat gambar perbandingan 1 frame (opsional).
- `scripts/pack_output.py <folder_output>` — Pengemas `.zip` standar `File Asli/` + `Thumbnail/` (opsional).

---

## 4. Font & Kompatibilitas
- Engine mendukung Native Editable Text (`TySh` fix untuk Photoshop & Photopea), Smart Object (`doc.addSmartObject` + `duplicate()`), Preset Warp & `4×4` Bezier Mesh Warp (`layer.warp`, `layer.getWarp`), Layer Styles (`lfx2`), Layer Mask, Vector Shape, & Fill Layer.
- Bundel 34 font OFL di `fonts/` (`Montserrat`, `Orbitron`, `Caveat Brush`, `Faster One`, `Fruktur`, `Knewave`, `Leckerli One`, `Oi`, `Permanent Marker`, `Press Start 2P`, `Rubik Glitch`) otomatis tersedia di container Linux; cek `fc-list` bila butuh font sistem lain.
