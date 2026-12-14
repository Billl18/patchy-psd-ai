# Patchy PSD Designer — Engine & Skills Workspace

Repository ini adalah **Mesin (Patchy Headless Engine) + Kumpulan Keahlian Desain (Skills)** siap pakai untuk produksi `.psd` yang kompatibel penuh dengan **Adobe Photoshop dan Photopea**.

> **Fleksibilitas Produksi (User Prompt Always Wins)**:
> Repo ini sengaja berperan murni sebagai **mesin dan skill**. Arahan topik, asal gambar referensi (folder mana pun, lampiran chat, URL, atau generate), aturan penjadwalan 24 jam, ukuran khusus, hingga cara/lokasi pengiriman hasil yang diberikan oleh user di prompt **selalu menjadi prioritas utama** dan mengalahkan aturan default workspace jika ada yang berbeda.

## 1. Aturan Eksekusi Kritis (JANGAN COMPILE C++)
- **DILARANG meng-compile C++ (`cmake` / `ninja`)** di dalam sesi tugas! Compile membutuhkan 20+ menit.
- Selalu jalankan script `.js` Patchy melalui wrapper lintas-platform:
  ```bash
  python3 scripts/run_patchy.py scratch/my_job.js
  ```
  (atau `python scripts/run_patchy.py ...` di Windows).
- Wrapper ini otomatis memasang font di `fonts/`, mengunduh binary Linux prebuilt (`bin/patchy/AppRun`) dari GitHub Releases (`linux-latest`) bila belum ada, mengatur `QT_QPA_PLATFORM=offscreen`, menjalankan Patchy, dan memverifikasi `[done]`.

## 2. Routing Skill Wajib (Baca Dulu Sebelum Coding!)
Setiap permintaan user **wajib** dirutekan ke skill yang sesuai sebelum menulis kode:
- **Text Effect** (efek teks 3D, metallic, neon, chrome, komik, gold, dll.):
  $\rightarrow$ Baca & patuhi `aturan.md` dan **`skill/text_effect.md`**.
- **Mockup** (kaos, hoodie, selimut, banner, kemasan/kardus multi-sisi, buku hardcover+punggung, topi/kubah 3D, botol, mug, poster):
  $\rightarrow$ Baca & patuhi `aturan.md` dan **`skill/template_mockup.md`** *(wajib **1 file `.psd` final** tanpa `displacement.psd`, controller **`[DOUBLE-CLICK] Edit Mockup Here`** (`green`, `opacity: 0`, tanpa `linkGroup`) di **baris #1 paling atas** + duplikat ter-warp (`masterSO.duplicate()`) di bawah `Shading`/`Highlights`/serat bahan + oklusi masker, berisi **tepat 1 layer gambar desain 2D Nano Banana bertuliskan `"Mockup Here"` sesuai rasio `W_so : H_so`**; kardus/box multi-sisi **wajib mockup semua sisi yang tampak jelas** [pisah per panel atau wrap 1 desain], buku **wajib full-bleed ke engsel/punggung + tekstur linen**, dan topi/kubah **wajib `4×4` lengkung 2-sumbu + belok jahitan tengah**)*.
- **Desain Grafis & Layouting** (poster, feed Instagram, story, banner web/promo, flyer, thumbnail, carousel, layout eye-catching):
  $\rightarrow$ Baca & patuhi `aturan.md` dan **`skill/graphic_design.md`** *(100% Canva-compatible: pakai Native Text Layer untuk headline tanpa `Text Effect` stencil `Subtract`/`Lighten`/`Linked SO`, dan wajib `SolidColor` pada semua Vector Shape — dilarang Gradient Shape agar tidak jadi hitam saat di-upload ke Canva)*.
- **Tugas desain PSD lainnya**:
  $\rightarrow$ Baca & patuhi `aturan.md`.

## 3. Font & Kompatibilitas Photopea
- Engine Patchy di repo ini sudah memiliki fix native `TySh` (`psd_text_write.cpp`) sehingga layer teks langsung bersih dan bisa diedit di **Photopea** maupun Photoshop.
- Di container Linux, bundel 34 font OFL di `fonts/` (`Montserrat`, `Orbitron`, `Caveat Brush`, `Faster One`, `Fruktur`, `Knewave`, `Leckerli One`, `Oi`, `Permanent Marker`, `Press Start 2P`, `Rubik Glitch`) otomatis diinstall ke fontconfig agar metrik teks stabil. Cek juga `fc-list` bila butuh keluarga font sistem lainnya.

## 4. Aturan Output, Unattended Mode, & Verifikasi
- **Anti-Confirmation / Scheduled Tasks Safety**:
  - **DILARANG keras menjalankan `python3 -c "..."`, `bash -c "..."`, `eval`, atau one-liner shell inline** (terutama untuk membuat ZIP atau mengedit file), karena pola tersebut memicu dialog *"flagged as potentially unsafe"* dan menghentikan tugas terjadwal otomatis!
  - Selalu tulis file `.js` terlebih dahulu lalu jalankan `python3 scripts/run_patchy.py scratch/job.js` (JANGAN jalankan perintah multi-baris, `cp`/`mv`, atau chaining `&&`/`;`!).
  - Pastikan output akhir selalu bersih (**1 file `.psd` matang + gambar preview**, tanpa file map eksternal `displacement.psd` maupun file bantu `scratch/`).
- **Penamaan File Wajib Awalan Kategori & Thumbnail `01_` Etalase**:
  - **Text Effect**: `Text Effect_<Judul>.psd` (mis. `Text Effect_Neon_Cyber_2026.psd`), thumbnail **`01_Text Effect_<Judul>.png`**, dan arsip `Text Effect_<Judul>.zip`.
  - **Mockup**: `Mockup_<Judul>.psd`, thumbnail **`01_Mockup_<Judul>.png`**, dan arsip `Mockup_<Judul>.zip`.
  - **Desain**: `Desain_<Judul>.psd`, thumbnail **`01_Desain_<Judul>.png`**, dan arsip `Desain_<Judul>.zip`.
- Kemas ke **1 file `.zip`** menggunakan `python3 scripts/pack_output.py <folder_output>` — di dalam `.zip` langsung berisi folder **`File Asli/`** (`.psd` terkompres `ZIP_DEFLATED`) dan **`Thumbnail/`** (`01_<Nama>.png`) tanpa folder pembungkus ekstra!
- **WAJIB Buat Gambar Perbandingan 1 Frame (`make_comparison.py`)**:
  ```bash
  python3 scripts/make_comparison.py --ref <ref_nanobanana_atau_antrean> --result <folder_output>/01_<Nama>.png --out scratch/comparison_<slug>.png
  ```
- Semua nama layer dan group wajib dalam **Bahasa Inggris**.
- **UX Ganti Warna & Efisiensi Layer Wajib**: Pakai native `layer.setLayerStyle(...)` (`lfx2`) + `fillOpacity` untuk Stroke/Bevel/Glow/DropShadow pada Text Effect (hindari `[AUTO] Black Outside` / ratusan duplikat stencil/radial yang membengkakkan file > 80 SO), gunakan `addFillLayer` **`[COLOR] ... (Double-Click Box)`** (`colorLabel: "orange"`) untuk warna background/aksen solid/gradient, dan **DILARANG** membuat layer mati `[OPTIONAL COLOR] (blendMode: "color", visible: false)`.
- Selalu render preview `.png` / `.jpg` dan inspeksi secara visual sebelum melaporkan selesai. Kemas via `python3 scripts/pack_output.py <folder_output>` (`File Asli/<Nama>.psd` + `Thumbnail/01_<Nama>.png`), lalu terapkan aturan **1x Upload Drive Anti-Maksa**:
  - **WAJIB HANYA 1 KALI kesempatan** mencoba unggah `<Nama>.zip` ke folder tanggal **`Hasil PSD / <Hari>, DD-MM-YYYY/`** di Google Drive!
  - **JIKA GAGAL / TIMEOUT / DITOLAK pada percobaan pertama**: **DILARANG mengulang-ulang upload, mengompres ulang, menurunkan resolusi/kualitas, atau mengutak-atik PSD!** Cukup buat **1 file penanda `.txt`** di dalam folder tanggal **`Hasil PSD / <Hari>, DD-MM-YYYY/`** bernama **`[Send Chat]_<Nama>.txt`** (mis. `[Send Chat]_Mockup_Coffee_Pouch.txt`, berisi keterangan singkat bahwa `<Nama>.psd` / `<Nama>.zip` gagal terunggah ke Drive dan dikirim ke chat).
  - Dalam kondisi berhasil maupun gagal upload Drive, **tetap kirim `<Nama>.zip` + tampilkan langsung gambar perbandingan `scratch/comparison_<slug>.png` di chat!** Di chat **tidak perlu ringkasan panjang** — cukup tulis **`"Sudah beres."`** (atau tambah info singkat bila gagal ke Drive / info filter `Name: [COLOR]` & `[DOUBLE-CLICK]`).

## 5. Aturan Google Drive Otonom + Balanced `AUTO MESIN` (Hemat Token)
Jika task memakai alur antrean Google Drive **`Psd Maker Gemini Web App`**:
1. Cari folder **`Psd Maker Gemini Web App`** (buat jika belum ada; **jangan duplikat**), lalu pastikan tersedia subfolder:
   - `Text Effect`
   - `Mockup`
   - `Desain`
   - `Hasil PSD` *(folder tanggal WIB `<Hari>, DD-MM-YYYY` berisi file `.zip`)*
   - `Sudah Di Eksekusi` *(tetap dipakai untuk arsip antrean & penanda `MESIN_` perbandingan visual!)*
2. Periksa antrean FIFO (`createdTime ASC`) di `Text Effect`, `Mockup`, dan `Desain`:
   - Jika ADA gambar -> kerjakan sesuai skill masing-masing, buat `scratch/comparison_<slug>.png`, coba unggah `.zip` **maksimal 1x saja** ke **`Hasil PSD / <Hari>, DD-MM-YYYY/`** (jika 1x itu gagal, **jangan kompres/turunkan resolusi lagi** — cukup taruh file **`[Send Chat]_<Nama>.txt`** di folder tanggal tersebut!), tetap kirim `.zip` & gambar perbandingan di chat, lalu **pindahkan** gambar sumbernya ke **`Sudah Di Eksekusi`** sekaligus unggah `scratch/comparison_<slug>.png` dinamai **`COMPARE_<TextEffect|Desain|Mockup>_<slug>.png`**.
3. **JIKA KETIGA FOLDER ANTREAN KOSONG -> MODE `AUTO MESIN` (Tidak Berhenti Kosong!):**
   - Query **HANYA `15–25` file berawalan `MESIN_` terbaru** di **`Sudah Di Eksekusi`** (`name contains 'MESIN_'`, `orderBy modifiedTime desc`, batas `25` file), lalu **buka & inspeksi visual `6–10` gambar `MESIN_*.png` terbaru** agar karya baru tidak mirip secara visual dengan hasil sebelumnya!
   - Gunakan algoritma **Least-Used + Anti-Streak** menyeimbangkan porsi `MESIN_TextEffect_`, `MESIN_Desain_`, dan `MESIN_Mockup_` agar tidak pernah menumpuk di satu jenis saja:
     - **`Text Effect`**: WAJIB rancang prompt gambar *text effect* ahli -> *generate* gambar acuan **`scratch/text_effect_ref.png`** terlebih dahulu -> rekonstruksi ke `.psd` 4K dengan target **~90%+ kemiripan visual** terhadap gambar tersebut + **WAJIB** beri grup `Presentation Labels` bertuliskan **`"Editable Text Effect .psd"`** & `"Text Effect | PSD file"`.
     - **`Desain`**: WAJIB rancang prompt komposisi desain tren pasar -> *generate* gambar acuan visual **`scratch/design_ref.png`** terlebih dahulu (atau *remix* visual fleksibel dari `MESIN_*.png`) -> analisa ulang tata letak, palet, & komponennya lalu bangun `.psd` **~80% setia** di kanvas 4K **100% Canva-compatible** (`SolidColor` + Native Text, wanita berhijab sopan).
     - **`Mockup`**: *(Khusus `AUTO MESIN`)* generate **1 foto objek produk polos 2K** terlebih dahulu (`scratch/mockup_ref.png` — kaos, kemasan packaging, mug, totebag, botol, dll. dengan permukaan polos bersih). **Selanjutnya (wajib baik untuk antrean `Mockup` maupun `AUTO MESIN`)**: setelah mengukur dimensi Smart Object `(W_so, H_so)` & lolos uji grid, generate **1 desain grafis 2D datar via Nano Banana** (`scratch/mockup_artwork.png`, rasio aspek menyesuaikan `W_so : H_so`, wajib bertuliskan **`"Mockup Here"`** tanpa mengarang nama brand fiktif!) dan pasang ke dalam Smart Object sebagai **1 layer tunggal saja** (`Mockup Here (Replace This Layer)` — dilarang membuat desain multi-layer bawaan Patchy di dalam Smart Object!). Taruh master controller **`[DOUBLE-CLICK] Edit Mockup Here`** (`green`, `opacity: 0`, tanpa `linkGroup`) di **baris #1 paling atas** dan taruh duplikat ter-warp (`masterSO.duplicate()`) di bawah `Shading`/`Highlights` + masker oklusi (`skill/template_mockup.md`, tanpa `displacement.psd`).
   - Buat gambar perbandingan **`scratch/comparison_<slug>.png`** (Referensi Nano Banana vs Hasil PSD), coba unggah `.zip` **maksimal 1x saja** ke **`Hasil PSD / <Hari>, DD-MM-YYYY/`** (jika 1x itu gagal, **jangan kompres/turunkan resolusi lagi** — cukup taruh file **`[Send Chat]_<Nama>.txt`** di folder tanggal tersebut!), **kirim `.zip` + tampilkan `scratch/comparison_<slug>.png` di chat**, dan unggah **`scratch/comparison_<slug>.png`** ke **`Sudah Di Eksekusi`** dinamai **`MESIN_<TextEffect|Desain|Mockup>_<slug>.png`** (**di `Sudah Di Eksekusi` tetap tanpa `.txt`**)!
