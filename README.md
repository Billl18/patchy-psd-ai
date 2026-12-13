# Patchy PSD AI Workspace

Workspace siap-pakai untuk AI Coding Agent (termasuk **Gemini Web App mode "Tugas"** di cloud Linux container tanpa MCP) untuk membuat template `.psd` (Text Effect, Mockup, Desain Grafis) yang kompatibel dengan Adobe Photoshop dan Photopea.

## Fitur & Skill yang Sudah Terpasang
- **Engine Patchy**:
  - **Photopea Native Editable Text Fix** (`src/psd/psd_text_write.cpp`)
  - **Smart Object** (`doc.addSmartObject`) + **Linked Duplicates** (`duplicate()` berbagi `source uuid`)
  - **4×4 Bezier Mesh Warp & Preset Warp** (`layer.warp`, `layer.getWarp`)
  - **34 Font Open-Source (OFL)** di `fonts/` (`Montserrat`, `Orbitron`, `Caveat Brush`, `Faster One`, `Fruktur`, `Knewave`, `Leckerli One`, `Oi`, `Permanent Marker`, `Press Start 2P`, `Rubik Glitch`)
- **3 Skill Produksi Khusus (`skill/`)**:
  - `skill/text_effect.md` — Text Effect (Smart Object 1:1, Linked Duplicates, Stencil)
  - `skill/template_mockup.md` — Mockup (**1 `.psd` murni** tanpa `displacement.psd`, Smart Object berisi **1 layer tunggal** desain 2D Nano Banana `"Mockup Here"` sesuai rasio area cetak & analisa gelombang/oklusi universal)
  - `skill/graphic_design.md` — Desainer Grafis (Poster, Feed IG, Banner, Flyer, Layout Eye-Catching)

---

## Cara Upload & Setup Pertama Kali di GitHub
1. Upload seluruh isi folder `Patchy-GitHub/` ini ke repository GitHub baru Anda (`git init`, `git add .`, `git commit -m "Initial upload"`, `git branch -M main`, `git remote add origin ...`, `git push -u origin main`).
2. Begitu di-push ke branch `main`, GitHub Actions (`.github/workflows/build-linux.yml`) akan **otomatis berjalan** (~15–25 menit di server GitHub), meng-compile binary Linux portable (`patchy-linux-x86_64.tar.gz`), mengetesnya secara headless, lalu merilisnya ke tag **`linux-latest`**.
   > Pastikan status tab **Actions** sudah hijau (centang) sebelum menguji di Gemini Web App mode **"Tugas"**!
   > *(Jika repository diset **Private**, Gemini sandbox tanpa login `gh` tidak bisa mengunduh GitHub Release secara anonim — disarankan **Public**, atau set env `PATCHY_RELEASE_URL` / autentikasi `gh auth`.)*

## Cara Pakai AI (Gemini Web App Mode "Tugas")
Cukup clone repository ini di mode **Tugas**, lalu berikan perintah seperti:
- *"Buatkan text effect neon chrome bertuliskan CYBER 2026"* -> AI otomatis membaca `GEMINI.md` -> `aturan.md` -> `skill/text_effect.md`.
- *"Buatkan template mockup kaos dari gambar ini"* -> AI otomatis membaca `GEMINI.md` -> `aturan.md` -> `skill/template_mockup.md`.
- Mendukung antrean FIFO Google Drive (`Text Effect`, `Mockup`, `Desain` + `Hasil PSD / <Hari>, DD-MM-YYYY` + arsip perbandingan visual `Sudah Di Eksekusi`) serta **`AUTO MESIN`** seimbang berbasis `15–25` entri `MESIN_` (`6–10` PNG visual) saat antrean kosong, dengan **1x kesempatan upload `.zip`** ke folder tanggal GDrive (jika gagal, langsung taruh marker **`[Send Chat]_<Nama>.txt`** di folder tanggal tanpa kompres ulang) **dan** kirim `.zip` beserta gambar perbandingan Referensi vs Hasil langsung di chat!

AI akan langsung mengeksekusi:
```bash
python3 scripts/run_patchy.py scratch/script_anda.js
```
Tanpa perlu compile C++ lagi — unduh binary `linux-latest` + install font `fonts/` hanya butuh beberapa detik!
