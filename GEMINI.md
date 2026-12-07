# Patchy PSD Designer Workspace — AI Agent Instructions

Workspace ini menjalankan **Patchy Headless Engine** untuk membuat file `.psd` profesional (Text Effect, Mockup, Desain Grafis) yang **100% kompatibel dengan Adobe Photoshop dan Photopea** tanpa memerlukan MCP server.

## 1. Aturan Eksekusi Kritis (JANGAN COMPILE C++)
- **DILARANG meng-compile C++ (`cmake` / `ninja`)** di dalam sesi tugas! Compile membutuhkan 20+ menit.
- Selalu jalankan script `.js` Patchy melalui wrapper lintas-platform:
  ```bash
  python3 scripts/run_patchy.py scratch/my_job.js
  ```
  (atau `python scripts/run_patchy.py ...` di Windows).
- Wrapper ini otomatis:
  1. Memasang semua font open-source dari folder `fonts/` ke `~/.local/share/fonts/patchy-repo` + `fc-cache` (Linux).
  2. Mengunduh binary Linux prebuilt (`bin/patchy/AppRun`) dari GitHub Releases (`linux-latest`) via `scripts/setup_linux.sh` bila belum ada.
  3. Menjalankan `Patchy --headless --run-script ... --script-output ...` dengan `QT_QPA_PLATFORM=offscreen` dan memeriksa apakah log diakhiri `[done]`.

## 2. Routing Skill Wajib (Baca Dulu Sebelum Coding!)
Setiap permintaan user **wajib** dicek terhadap skill berikut sebelum menulis kode:
- **Text Effect** (membuat efek teks 3D, bevel, emboss, halftone, neon, chrome, komik, gold, metal, dll.):
  -> Wajib baca dan patuhi `aturan.md` dan **`skill/text_effect.md`**!
- **Mockup** (membuat template mockup kaos, kemasan, botol, mug, billboard, gadget, paper bag, poster, dll.):
  -> Wajib baca dan patuhi `aturan.md` dan **`skill/template_mockup.md`**!
- **Desain umum / PSD lainnya**:
  -> Wajib baca dan patuhi **`aturan.md`**.

## 3. Font & Kompatibilitas Photopea
- Engine Patchy di repo ini sudah memiliki fix native `TySh` (`psd_text_write.cpp`) sehingga layer teks dapat langsung diedit di **Photopea** maupun Photoshop.
- Di lingkungan container Linux (seperti Gemini Web App mode Tugas), sistem mungkin hanya memiliki font dasar + font di folder `fonts/` repo ini (`Montserrat`, `Orbitron`, `Caveat Brush`, `Faster One`, `Fruktur`, `Knewave`, `Leckerli One`, `Oi`, `Permanent Marker`, `Press Start 2P`, `Rubik Glitch`). Gunakan font dari `fonts/` (atau keluarga font yang tersedia di sistem `fc-list`) agar ukuran & posisi teks akurat.

## 4. Aturan Output, Unattended Mode, & Verifikasi
- **Anti-Confirmation / Scheduled Tasks Safety**:
  - **DILARANG keras menjalankan `python3 -c "..."`, `bash -c "..."`, `eval`, atau one-liner shell inline** (terutama untuk membuat arsip ZIP atau mengedit file), karena pola tersebut memicu peringatan *"flagged as potentially unsafe"* dan menghentikan eksekusi terjadwal untuk meminta persetujuan manual!
  - Selalu tulis file `.js` terlebih dahulu lalu jalankan `python3 scripts/run_patchy.py scratch/job.js`.
  - Jangan membuat file `.zip` secara manual di folder `output/`. Lampirkan `.psd` dan preview `.png`/`.jpg` langsung kepada user. Jika platform chat mewajibkan arsip `.zip` untuk pengiriman file, **wajib** panggil script bersih `python3 scripts/pack_output.py output/<NamaFolder>` ke lokasi terpisah (lalu hapus `.zip` setelah dikirim jika perlu).
- Simpan output ke `output/<3digit>_<ID Name>_<Judul Project>/` sesuai aturan penomoran urut global di `aturan.md` (`ID Name`: `Template Mockup`, `Template Text Effect`, atau `Design`).
- Semua nama layer dan group wajib dalam **Bahasa Inggris**.
- Selalu render preview `.png` / `.jpg` langsung ke folder output dan inspeksi secara visual sebelum melaporkan selesai. Hapus file bantu sementara / `scratch/` yang tidak diperlukan agar folder output bersih.
