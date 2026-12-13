# Aturan & Panduan Workspace Patchy PSD Designer (Engine & Skills)

> Dokumen ini menyelaraskan cara kerja mesin **Patchy CLI** lintas platform (`python scripts/run_patchy.py`) beserta kumpulan skill produksi desain.
> **Prinsip Fleksibilitas 24 Jam Produksi**: Repo ini berfungsi sebagai **Mesin + Keahlian (Skills)** untuk AI. Semua aturan jalur/lokasi default di bawah bersifat **standar cadangan** — **perintah spesifik user di prompt** (sumber referensi, topik, jadwal, ukuran khusus, atau lokasi tujuan penyimpanan/pengiriman) **selalu menjadi prioritas tertinggi dan menggantikan aturan default bila berbeda**.

## Struktur Folder
- `bin/` — Tempat binary Linux prebuilt (`bin/patchy/AppRun`, otomatis diunduh oleh `scripts/setup_linux.sh` dari GitHub Releases tag `linux-latest` — tidak di-commit ke git).
- `fonts/` — Bundel font open-source (OFL) siap pakai (`Montserrat`, `Orbitron`, `Caveat Brush`, `Faster One`, `Fruktur`, `Knewave`, `Leckerli One`, `Oi`, `Permanent Marker`, `Press Start 2P`, `Rubik Glitch`). Otomatis dipasang ke fontconfig Linux saat menjalankan `scripts/run_patchy.py` / `scripts/setup_linux.sh`.
- `scripts/` — Runner lintas platform (`scripts/run_patchy.py`, `scripts/setup_linux.sh`, `scripts/pack_output.py`) untuk mengeksekusi script `.js` Patchy secara headless tanpa perlu compile ulang C++.
- `Patchy-src/` — *Source code* Patchy (termasuk fix native text Photopea, Smart Object, Mesh Warp, & Filter). **Jangan compile ulang di dalam sesi kerja AI**; build Linux otomatis diurus oleh GitHub Actions (`.github/workflows/build-linux.yml`). Binary ini sudah mendukung:
  - Smart Object (`doc.addSmartObject`) + transformasi perspektif (`layer.transform({ quad })` / `matrix`) + `layer.duplicate()` dengan `source uuid` bersama
  - **Smart Object & Layer Mesh Warp** (`layer.warp`, `layer.getWarp`) — gaya preset dan grid Bezier 4×4 custom penuh 16 titik
  - Blend modes lengkap (`normal`, `multiply`, `screen`, `overlay`, `soft-light`, `subtract`, `lighten`, dll.), Layer Mask, Group, Vector Shape, Smart Filter non-destruktif, dan Native Text Layer (Photopea & Photoshop ready)
- `skill/` — Kumpulan skill/keahlian kerja khusus:
  - `skill/text_effect.md` — Template Text Effect (Smart Object 1:1, Native Layer Styles `fx` / `setLayerStyle`, Efisiensi Layer)
  - `skill/template_mockup.md` — Template Mockup (**1 `.psd` murni** tanpa `displacement.psd`, area editable menyeluruh berisi **1 layer tunggal** desain 2D Nano Banana bertuliskan `"Mockup Here"` menyesuaikan rasio `W_so : H_so`, analisa relief & gelombang universal)
  - `skill/graphic_design.md` — Desainer Grafis, Layouting, Poster, Feed IG, Banner, Flyer, & Visual Eye-Catching
- `assets/` — Folder cadangan opsional untuk menyimpan gambar/bahan jika dibutuhkan (**tidak wajib**; AI harus fleksibel mengambil bahan/referensi dari mana pun yang diperintahkan user: URL, folder lain, lampiran chat, atau hasil generate).
- `output/` — **Lokasi penyimpanan default** apabila user tidak menyebutkan lokasi/jalur tujuan lain saat memberi perintah. Setiap projek dibuatkan folder berurutan dengan format **`Angka3digit_ID Name_Judul Project`**:
  - **Daftar `ID Name`**:
    1. `Template Mockup`
    2. `Template Text Effect`
    3. `Design`
  - **Penomoran urut global**: Angka 3 digit selalu mengurut berkesinambungan di seluruh `output/` (`001`, `002`, `003`, ...), tidak di-reset per `ID Name`.
  - Gambar preview (`.png`/`.jpg`) dan **1 file `.psd` hasil akhir** disimpan langsung di folder projek tersebut tanpa membuat subfolder lagi dan tanpa file sementara yang tercecer.
  - **Penamaan File `.psd` Wajib Berawalan Kategori**: **`Text Effect_<Judul>.psd`**, **`Mockup_<Judul>.psd`**, atau **`Desain_<Judul>.psd`** (serta thumbnail & `.zip` mengikuti awalan yang sama).

## Alur Kerja Standar Agen
1. Baca perintah user dengan cermat — ikuti seluruh arahan khusus user (sumber referensi, tema, jadwal, ukuran khusus, atau tujuan pengiriman).
2. Pilih dan baca file skill yang sesuai di folder `skill/` sebelum menulis script:
   - Text effect $\rightarrow$ `skill/text_effect.md`
   - Mockup $\rightarrow$ `skill/template_mockup.md`
   - Poster / Feed IG / Banner / Flyer / Desain grafis umum $\rightarrow$ `skill/graphic_design.md`
3. Eksekusi **Patchy CLI headless** lewat `python scripts/run_patchy.py <script.js>` (atau `python3 scripts/run_patchy.py <script.js>` di Linux). **Semua nama layer & group wajib Bahasa Inggris**.
4. Render hasil uji visual (`.png`/`.jpg`) dan periksa kualitasnya secara kritis dengan `read_file` / `get_preview`, lalu buat gambar perbandingan berdampingan (`python3 scripts/make_comparison.py --ref <ref_img> --result <thumbnail_img> --out scratch/comparison_<slug>.png`).
5. Bersihkan file sementara di `scratch/` dan coba unggah **1 `.zip` (`File Asli/` + `Thumbnail/`)** **maksimal 1x saja** ke Google Drive **`Hasil PSD / <Hari>, DD-MM-YYYY/`** — jika 1x percobaan itu gagal, **jangan mengompres ulang atau menurunkan kualitas/resolusi**, cukup buat file penanda **`[Send Chat]_<Nama>.txt`** di folder tanggal `Hasil PSD` tersebut. Tetap kirim `.zip` + tampilkan gambar perbandingan di chat (dan arsipkan perbandingan PNG ke `Sudah Di Eksekusi`).
