# Patchy PSD Designer — Engine & Skills Workspace

Repository ini adalah **Mesin (Patchy Headless Engine) + Kumpulan Keahlian Desain (Skills)** untuk produksi `.psd` yang kompatibel penuh dengan **Adobe Photoshop dan Photopea**.

> **Fleksibilitas Produksi (`User Prompt Always Wins`)**:
> Repo ini berfungsi sebagai **mesin dan skill**. Arahan topik, asal gambar referensi (folder mana pun, lampiran chat, URL, atau *generate*), jadwal kerja, resolusi/ukuran khusus, hingga cara/lokasi pengiriman hasil yang ditulis user di prompt **selalu menjadi prioritas tertinggi** dan mengalahkan aturan default workspace jika berbeda.

---

## 1. Aturan Eksekusi & Keamanan Sesi Otonom
- **DILARANG meng-compile C++ (`cmake` / `ninja`)** di dalam sesi tugas! Compile membutuhkan 20+ menit.
- Selalu tulis skrip `.js` terlebih dahulu, lalu eksekusi lewat runner lintas-platform:
  ```bash
  python3 scripts/run_patchy.py scratch/my_job.js
  ```
  *(atau `python scripts/run_patchy.py ...` di Windows — otomatis memasang font di `fonts/`, mengunduh binary `linux-latest` bila belum ada, dan memverifikasi `[done]`.)*
- **Anti-Confirmation / Scheduled Tasks Safety**:
  - **DILARANG keras** menjalankan `python3 -c "..."`, `bash -c "..."`, `eval`, `cp`/`mv`, multi-line shell, atau chaining (`&&` / `;`). Gunakan skrip helper statis di `scripts/`.

---

## 2. Routing Skill Wajib (Single Source of Truth)
Baca `aturan.md` dan **tepat 1 skill** yang sesuai sebelum menulis kode `.js`. **Semua detail teknis desain, geometri, & kompatibilitas berada di file skill masing-masing:**
- **Text Effect** (efek teks 3D, metallic, neon, chrome, komik, gold, liquid, dll.):
  $\rightarrow$ Baca & patuhi `aturan.md` + **`skill/text_effect.md`**.
- **Mockup** (kaos, hoodie, selimut, banner, kemasan/box, buku hardcover, topi/kubah, botol, mug, poster, dll.):
  $\rightarrow$ Baca & patuhi `aturan.md` + **`skill/template_mockup.md`**.
- **Desain Grafis & Layouting** (poster, feed IG, story, banner web/promo, flyer, thumbnail, carousel):
  $\rightarrow$ Baca & patuhi `aturan.md` + **`skill/graphic_design.md`**.
- **Tugas PSD lainnya**:
  $\rightarrow$ Baca & patuhi `aturan.md`.

---

## 3. Font & Kompatibilitas
- Engine Patchy sudah memiliki perbaikan native `TySh` (`psd_text_write.cpp`), native Layer Styles (`lfx2`), `4×4` Bezier Warp, & `PlLd`/`SoLd` Smart Objects agar bersih di **Adobe Photoshop dan Photopea**.
- Bundel 34 font OFL di `fonts/` (`Montserrat`, `Orbitron`, `Caveat Brush`, `Faster One`, `Fruktur`, `Knewave`, `Leckerli One`, `Oi`, `Permanent Marker`, `Press Start 2P`, `Rubik Glitch`) otomatis terpasang saat memakai `run_patchy.py`. Cek `fc-list` di Linux jika butuh font sistem lain.
- Semua nama layer dan group `.psd` wajib dalam **Bahasa Inggris**.

---

## 4. Penamaan Output, Packaging `.zip`, & Perbandingan Visual
1. Bersihkan file uji sementara di `scratch/` dan pastikan output akhir bebas file `displacement.psd` eksternal.
2. **Penamaan Wajib Awalan Kategori + Thumbnail `01_` Etalase**:
   - **Text Effect**: `Text Effect_<Judul>.psd`, thumbnail **`01_Text Effect_<Judul>.png`**, arsip `Text Effect_<Judul>.zip`.
   - **Mockup**: `Mockup_<Judul>.psd`, thumbnail **`01_Mockup_<Judul>.png`**, arsip `Mockup_<Judul>.zip`.
   - **Desain**: `Desain_<Judul>.psd`, thumbnail **`01_Desain_<Judul>.png`**, arsip `Desain_<Judul>.zip`.
3. Kemas ke **1 file `.zip`** via perintah statis:
   ```bash
   python3 scripts/pack_output.py <folder_output> --name "<Prefix_Judul>"
   ```
   *(Menghasilkan tepat `File Asli/<Nama>.psd` terkompres `ZIP_DEFLATED` + `Thumbnail/01_<Nama>.png` langsung di root ZIP.)*
4. Buat **1 gambar perbandingan berdampingan** (`Referensi / Nano Banana` vs `Hasil PSD`):
   ```bash
   python3 scripts/make_comparison.py --ref <ref_img> --result <folder_output>/01_<Nama>.png --out scratch/comparison_<slug>.png
   ```

---

## 5. Alur Google Drive Otonom + Balanced `AUTO MESIN`
Jika task memakai alur Google Drive **`Psd Maker Gemini Web App`**:
1. Cari folder **`Psd Maker Gemini Web App`** (buat hanya jika belum ada; **jangan duplikat**) dan pastikan tersedia 5 subfolder:
   `Text Effect`, `Mockup`, `Desain`, `Hasil PSD`, `Sudah Di Eksekusi`.
2. Cek antrean **FIFO (`createdTime ASC`)** di `Text Effect`, `Mockup`, dan `Desain` (abaikan `Sudah Di Eksekusi`):
   - **Jika ADA gambar** $\rightarrow$ ambil **1 gambar terlama**, kerjakan sesuai skill kategorinya.
   - **Jika KETIGA folder antrean kosong** $\rightarrow$ jalankan **Mode `AUTO MESIN`**:
     1. Query **HANYA `15–25` file berawalan `MESIN_` terbaru** di `Sudah Di Eksekusi` (`name contains 'MESIN_'`, `orderBy modifiedTime desc`, batas `25`), lalu **buka & inspeksi visual `6–10` gambar `MESIN_*.png` terbaru** agar karya baru kontras dan tidak mengulang konsep sebelumnya.
     2. Gunakan **Least-Used + Anti-Streak** untuk menyeimbangkan porsi `TextEffect`, `Desain`, dan `Mockup`.
     3. **Wajib generate dulu gambar referensi visual di `scratch/`** (`scratch/text_effect_ref.png`, `scratch/design_ref.png`, atau foto produk polos 2K `scratch/mockup_ref.png`) — atau *remix* visual fleksibel dari `MESIN_*.png` — lalu ikuti instruksi rekonstruksi di skill masing-masing.
3. **Aturan 1x Upload Drive Anti-Maksa + Fallback Chat**:
   - Siapkan folder tanggal WIB (`UTC+7`) format **`<Hari>, DD-MM-YYYY`** di dalam **`Hasil PSD/`**.
   - Coba unggah `<Nama>.zip` ke folder tanggal tersebut **TEPAT 1 KALI SAJA**.
   - **Jika percobaan ke-1 gagal / timeout / ditolak**: **DILARANG keras** mengulang upload, mengompres ulang, menurunkan resolusi, atau mengubah isi PSD! Langsung buat 1 file marker `.txt` di **`Hasil PSD / <Hari>, DD-MM-YYYY/`** bernama **`[Send Chat]_<Nama>.txt`** (berisi keterangan singkat bahwa `<Nama>.psd` / `.zip` gagal ke Drive dan dikirim ke chat).
   - Baik berhasil maupun gagal ke Drive, **tetap kirim `<Nama>.zip` dan tampilkan langsung `scratch/comparison_<slug>.png` di chat!** Balas singkat: **`"Sudah beres."`** (atau tambah catatan singkat bila gagal ke Drive).
4. **Arsip `Sudah Di Eksekusi` (1 PNG Saja, Tanpa `.txt`)**:
   - Mode antrean: **pindahkan** file sumber ke `Sudah Di Eksekusi` **dan** unggah `scratch/comparison_<slug>.png` sebagai **`COMPARE_<TextEffect|Desain|Mockup>_<slug>.png`**.
   - Mode `AUTO MESIN`: unggah `scratch/comparison_<slug>.png` langsung ke `Sudah Di Eksekusi` sebagai **`MESIN_<TextEffect|Desain|Mockup>_<slug>.png`** (**tanpa** membuat file `.txt` log).
