# Patchy PSD AI Workspace

Workspace siap-pakai untuk AI Coding Agent (termasuk **Gemini Web App mode "Tugas"** di cloud Linux container tanpa MCP) untuk membuat template `.psd` (Text Effect, Mockup, Desain Grafis) yang kompatibel dengan Adobe Photoshop dan Photopea.

## Fitur Engine yang Sudah Terpasang di `Patchy-src`
- **Photopea Native Editable Text Fix** (`src/psd/psd_text_write.cpp`): layer teks (`TySh`) langsung bersih dan bisa diedit di Photopea maupun Photoshop.
- **Smart Object** (`doc.addSmartObject`) + Perspektif (`transform({ quad })`)
- **4x4 Bezier Mesh Warp & Preset Warp** (`layer.warp`, `layer.getWarp`)
- **Filter & Smart Filter Displace** (`patchy.filters.displace` + descriptor `Dspl`)
- **34 Font Open-Source (OFL)** di folder `fonts/` (`Montserrat`, `Orbitron`, `Caveat Brush`, `Faster One`, `Fruktur`, `Knewave`, `Leckerli One`, `Oi`, `Permanent Marker`, `Press Start 2P`, `Rubik Glitch`)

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

AI akan langsung mengeksekusi:
```bash
python3 scripts/run_patchy.py scratch/script_anda.js
```
Tanpa perlu compile C++ lagi — unduh binary `linux-latest` + install font `fonts/` hanya butuh beberapa detik!
