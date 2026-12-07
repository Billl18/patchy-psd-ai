# Aturan & Panduan Workspace Patchy PSD Designer

> Dokumen ini menyelaraskan struktur penyimpanan dan alur kerja workspace repository Patchy menggunakan **Patchy CLI** lintas platform (Windows & Linux) melalui `python scripts/run_patchy.py` (atau `patchy.exe` / `bin/patchy/AppRun`).

## Struktur Folder
- `bin/` — Tempat binary Linux prebuilt (`bin/patchy/AppRun`, otomatis diunduh oleh `scripts/setup_linux.sh` dari GitHub Releases tag `linux-latest` — **tidak** di-commit ke git).
- `fonts/` — Bundel font open-source (OFL) siap pakai (`Montserrat`, `Orbitron`, `Caveat Brush`, `Faster One`, `Fruktur`, `Knewave`, `Leckerli One`, `Oi`, `Permanent Marker`, `Press Start 2P`, `Rubik Glitch`). Otomatis dipasang ke fontconfig Linux saat menjalankan `scripts/run_patchy.py` / `scripts/setup_linux.sh`.
- `scripts/` — Runner lintas platform (`scripts/run_patchy.py`, `scripts/setup_linux.sh`) untuk mengeksekusi script `.js` Patchy secara headless tanpa perlu compile ulang C++.
- `Patchy-src/` — *Source code* Patchy (termasuk fix native text Photopea, Smart Object, Mesh Warp, & Filter Displace). **Jangan compile ulang di dalam sesi kerja AI**; build Linux otomatis diurus oleh GitHub Actions (`.github/workflows/build-linux.yml`). Binary ini sudah mendukung:
  - Smart Object (`doc.addSmartObject`) + transformasi perspektif (`layer.transform({ quad })` / `matrix`)
  - **Smart Object & Layer Mesh Warp** (`layer.warp`, `layer.getWarp`) — gaya preset (`arc`, `arch`, `bulge`, `flag`, `wave`, `cylinder`, dll.) dan grid Bezier 4x4 custom
  - **Filter & Smart Filter `Displace`** (`patchy.filters.displace` + descriptor PSD `Dspl`) untuk distorsi permukaan non-destruktif
  - Blend modes lengkap (`normal`, `multiply`, `screen`, `overlay`, `soft-light`, dll.), Layer Mask, Group, Vector Shape, dan Text Layer
- `skill/` — Kumpulan skill/prosedur kerja khusus (`skill/template_mockup.md`, `skill/text_effect.md`). Jika tugas cocok dengan salah satu skill di folder ini, AI wajib membaca file skill terkait sebelum mengeksekusi pekerjaan.
- `assets/` — Folder opsional untuk menyimpan foto mentah, bahan desain, tekstur, atau logo. (**Tidak wajib** ditaruh di sini terlebih dahulu; Anda tetap bisa langsung mengirim path file dari folder lain atau mengirim gambar langsung di chat.)
- `output/` — **Lokasi penyimpanan default tunggal untuk seluruh projek** (kecuali jika user secara eksplisit meminta lokasi penyimpanan lain saat memberi perintah). Setiap projek dibuatkan folder baru berurutan dengan format **`Angka3digit_ID Name_Judul Project`** (tanpa `.zip`):
  - **Daftar `ID Name`**:
    1. `Template Mockup`
    2. `Template Text Effect`
    3. `Design`
  - **Penomoran urut global**: Angka 3 digit selalu mengurut berkesinambungan di seluruh `output/` (`001`, `002`, `003`, ...), **tidak** di-reset per `ID Name` (misal jika sudah ada `001_Template Text Effect_...`, projek berikutnya memakai `002_Template Mockup_...` atau `002_Design_...`).
  - Gambar preview (`.png`/`.jpg`) dan file `.psd` hasil akhir disimpan langsung di folder projek tersebut tanpa membuat subfolder lagi di dalamnya (file bantu sementara dihapus setelah proses selesai).

## Alur Kerja Standar Agen
1. Ambil sumber gambar/bahan dari path yang diberikan, gambar langsung di chat, atau `assets/` (jika ada).
2. Jika pekerjaan termasuk kategori khusus yang memiliki skill di folder `skill/`, baca dan ikuti prosedur pada file `skill/<nama_skill>.md`.
3. Gunakan **Patchy CLI headless** lewat `python scripts/run_patchy.py <script.js>` (atau `python3 scripts/run_patchy.py <script.js>` di Linux), yang otomatis memakai binary prebuilt `bin/patchy/AppRun` (Linux) atau `Patchy-src/build/opt-dev/patchy.exe` (Windows) serta memverifikasi `[done]`. **Semua nama layer & group wajib Bahasa Inggris**.
4. Render hasil uji visual (`.png`/`.jpg`) langsung ke folder yang sama dengan output `.psd`-nya (tanpa membuat subfolder lagi di dalamnya) dan periksa kualitasnya dengan `read_file` / `get_preview`.
5. Simpan file `.psd` final (dan preview-nya) ke `output/<Angka3digit>_<ID Name>_<Judul Project>/` (tanpa subfolder tambahan di dalamnya, tanpa `.zip`) dengan nomor urut global — **kecuali user menyebutkan lokasi penyimpanan lain saat memberi perintah**.
