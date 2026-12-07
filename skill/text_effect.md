---
name: text-effect
description: >-
  Universal workflow for building editable 3D/stylized 4K PSD Text Effects in
  Patchy using a top-most 1:1 4K Smart Object, linked duplicates, stencil
  compositing, production header/footer labels, and flexible delivery rules.
---

# Text Effect Skill (4K Production Standard)

Gunakan skill ini setiap kali user meminta pembuatan **Text Effect PSD** dari gambar referensi atau deskripsi gaya apa pun (3D metallic, neon, chrome, gold, grunge, retro, emboss, liquid, comic, dll.).

> **Prinsip Utama**:
> 1. **Resolusi WAJIB 4K Menyeluruh**: Kanvas dokumen utama **wajib 4K** (`>= 3840 px` pada sisi terpanjang, mis. `3840 × 2160` landscape, `2160 × 3840` portrait, atau `3840 × 3840` square), **DAN** Smart Object `Edit_Text_Here.psd` **WAJIB 4K 1:1 sama persis (`docW × docH`)**. **DILARANG keras** membuat Smart Object 2K/1080p lalu membesarkannya ke kanvas 4K karena akan membuat tepi teks dan efek pecah/blur!
> 2. **1 Master Smart Object di paling atas** dengan seluruh komponen efek memakai duplikat tertaut (`source uuid` sama) agar edit 1 kali langsung memperbarui seluruh efek.
> 3. **Format Label Produksi Standar** *(kecuali user secara eksplisit meminta tanpa label)*:
>    - Bagian **atas** kanvas: **`Text Effect | PSD file`**
>    - Bagian **tengah** kanvas: **Text Effect utama** (fokus terbesar & terkuat)
>    - Bagian **bawah** kanvas: **`Editable Text Effect`**

---

## Engine Wajib (Tanpa Compile C++ Manual!)

- **Eksekusi langsung via Runner CLI (Lintas Platform Windows & Linux)**:
  ```bash
  python scripts/run_patchy.py <script.js>
  ```
  (atau `python3 scripts/run_patchy.py <script.js>` di Linux). Runner ini otomatis memasang font di `fonts/`, menyiapkan `bin/patchy/AppRun` (Linux) atau `Patchy-src/build/opt-dev/patchy.exe` (Windows), menjalankan `--headless --run-script ... --script-output ...`, dan memverifikasi `[done]`.
- Jika di desktop lokal memakai MCP `patchy`, pastikan menunjuk ke build yang sama (mendukung Photopea text fix, Smart Object, & `layer.warp`).
- **Dilarang** meng-compile ulang C++ (`cmake`/`ninja`) di tengah sesi tugas AI; gunakan selalu binary prebuilt.

---

## Fase 1 — Analisis Gaya Visual (Sebelum Menulis Script)

Inspeksi gambar referensi dengan `read_file` (atau bedah deskripsi/tema user) dan petakan 4 komponen ini, sambil menskalakan seluruh dimensi & radius ke **4K (`>= 3840 px`)**:
1. **Tipografi & Bentuk**: Jenis huruf (bold display/condensed/italic/serif/script), kemiringan, jarak antar huruf, dan apakah butuh lengkungan/distorsi (`layer.warp`). Pada kanvas 4K, ukuran huruf utama umumnya berada di kisaran `360–680 px` (tergantung panjang kata) agar proporsional dominan di tengah.
2. **Struktur Kedalaman 3D & Bayangan**:
   - Arah dan jarak ekstrusi (`dx, dy`, jumlah step — sesuaikan skala 4K, misal total kedalaman `25–90 px`).
   - Ada/tidaknya *rim/outline* atas-kiri atau bawah-kanan (mis. gold rim, neon edge, bevel border).
   - Karakter *drop shadow* (arah, jarak, radius blur skala 4K, opacity).
3. **Material & Finishing Permukaan**:
   - Palet gradasi muka huruf (metallic, glossy, matte, chrome, neon).
   - Tekstur permukaan (grunge, patina, brushed metal, scratches, noise) dan pantulan kilap (*diagonal gloss / specular highlight / inner bevel*).
4. **Latar & Pencahayaan Atmosfer**:
   - Warna/tekstur latar, vignette tepi, serta arah sinar/pendar cahaya (*light rays / radial glow*) di belakang atau sekitar teks.

---

## Fase 2 — Arsitektur Smart Object 1:1 (4K) & Label Produksi

### 1. File Sumber Smart Object (`Edit_Text_Here.psd`)
- **Ukuran Kanvas 4K 1:1 (KRITIS!)**: Buat ukuran `Edit_Text_Here.psd` **sama persis dengan dokumen utama (`docW × docH`, mis. `3840 × 2160`)** dengan latar **transparan** (`fill: "transparent"`, hapus layer opaque default). Jangan pernah memakai resolusi Smart Object yang lebih kecil dari dokumen utama!
- **Isi Teks Putih Murni (`#FFFFFF`)**: Gunakan warna `#FFFFFF` agar semua komposisi *stencil*, *subtract*, dan pewarnaan di dokumen utama bekerja konsisten saat user mengganti teks/logo.
- **Point Text + Centering Eksak**: Pakai *point text* (tanpa *paragraph box* berlebih yang bisa melebar keluar kanvas) dan pusatkan tepat di tengah kanvas 4K berdasarkan `txtLayer.bounds` (sisakan ruang aman atas & bawah untuk label produksi):
  ```js
  var tb = txtLayer.bounds;
  txtLayer.moveTo((docW - tb.width) / 2, (docH - tb.height) / 2);
  ```

### 2. Penempatan & Penguncian Ukuran Kanvas (Anti-Mismatch!)
- Tempatkan master Smart Object di `(x: 0, y: 0, width: docW, height: docH)`.
- **DILARANG** memanggil `transform({ quad })` pada Smart Object transparan hanya untuk mengepaskan teks di tengah — di Patchy, `transform({ quad })` memetakan *tight pixel bounds* teks sehingga kanvas Smart Object meluas keluar dokumen dan membuat input desain baru sulit dipaskan. Gunakan kemiringan huruf / transform pada isi di dalam `Edit_Text_Here.psd` sambil menjaga `quad` Smart Object tetap `[0, 0, docW, 0, docW, docH, 0, docH]`.
- **Taruh di Paling Atas (di bawah label atau sejajar paling atas yang mudah diakses)**: Letakkan `EDIT TEXT HERE (Smart Object)` di posisi paling atas layer efek (`colorLabel: "green"`, `blendMode: "multiply"`, `opacity: 100`) supaya teks `#FFFFFF` tidak menutupi efek di bawahnya dan user langsung menemukannya di panel Layers.
- **Linked Duplicates**: Semua layer efek turunan wajib dibuat dengan `masterSO.duplicate()` (berbagi `source uuid` yang sama), lalu digeser offset-nya memakai `c.moveTo(c.x + dx, c.y + dy)`.

### 3. Label Produksi Wajib (`Presentation Labels`)
Kecuali user secara eksplisit meminta layout tanpa keterangan, **selalu** tambahkan grup terpisah bernama **`Presentation Labels`** di **luar** Smart Object `Edit_Text_Here.psd` (sehingga tetap terbaca rapi dan tidak ikut berubah atau terekstrusi saat teks utama diganti):
- **Teks Atas (`Header Label`)**: tepat berbunyi **`Text Effect | PSD file`**
  - Posisi: horizontal center di bagian atas kanvas (margin aman atas sekitar `90–140 px` pada kanvas 4K).
  - Gaya: font clean modern (`Montserrat` Medium/SemiBold), ukuran proporsional (`~34–48 px` pada 4K), warna kontras lembut yang serasi dengan latar, letter-spacing rapi.
- **Teks Bawah (`Footer Label`)**: tepat berbunyi **`Editable Text Effect`**
  - Posisi: horizontal center di bagian bawah kanvas (margin aman bawah sekitar `90–140 px` pada kanvas 4K).
  - Gaya: font clean serasi (`Montserrat` Regular/Medium), ukuran proporsional (`~32–44 px` pada 4K), kontras jelas dan tidak bertabrakan dengan drop shadow/efek utama di tengah.

---

## Fase 3 — Teknik Stencil & Kompositing Non-Destruktif

Karena Patchy scripting mengeksekusi kompositing via blend mode, Smart Filter, dan Group (bukan *Layer Styles* `lfx2` langsung), gunakan pola berikut agar rapi, bebas bocor ke latar, dan tetap 100% kompatibel di Photoshop & Photopea:

1. **Drop Shadow & 3D Extrusion**:
   - **Drop Shadow**: Duplikat `masterSO`, geser `(dx, dy)`, `blendMode: "subtract"`, tambah `addSmartFilter("patchy.filters.gaussian_blur", { radius })`.
   - **3D Extrusion**: Buat Group `blendMode: "pass-through"`, isi tumpukan duplikat `masterSO` bertahap dari jauh ke dekat dengan `blendMode: "subtract"` (untuk ekstrusi gelap) atau lewat grup stencil (untuk ekstrusi berwarna/metalik).
2. **Rim / Bevel / Face Bertekstur Bebas Bocor (`Black-Knockout Stencil`)**:
   - Untuk mencegah warna latar/ekstrusi menembus muka huruf, taruh satu `Face Silhouette Cutout (Linked SO)` (`blendMode: "subtract"`, `opacity: 100`) tepat di bawah grup muka huruf untuk mengosongkan area siluet menjadi `#000000`.
   - Bungkus grup muka huruf (atau rim) dengan `blendMode: "lighten"` (atau `"screen"` untuk efek cahaya/neon), susun dari bawah ke atas:
     1. Warna / Gradasi (`addFillLayer`)
     2. Tekstur / Patina (`overlay` / `soft-light`)
     3. Glossy Sheen / Inner Bevel (`screen`)
     4. **Di paling atas grup**, pasang sub-grup **`Stencil` (`blendMode: "multiply"`)** berisi:
        - `Black Outside` (`addFillLayer`, `#000000` solid) di bawah
        - `Linked SO` (`#FFFFFF`) di atasnya
     - Hasilnya: di luar teks menjadi `#000000` (hilang sempurna pada `lighten`/`screen`, nol bocor ke background), di dalam teks menjadi `#FFFFFF` (menampilkan gradasi, tekstur, dan kilap 100% utuh).
3. **Urutan Stack Eksplisit**:
   - Selalu susun urutan layer di dalam group maupun root dengan `doc.moveLayers([layer], { parentId })` **satu per satu dari bawah ke atas** (jangan mengandalkan posisi `activeLayer` atau satu pemanggilan array sekaligus).
4. **Penamaan**: Semua nama layer & group wajib **Bahasa Inggris**.

---

## Fase 4 — Verifikasi & Penyimpanan Output

1. **Render 2 Preview Wajib** (preview Smart Object ke scratch, preview hasil akhir langsung ke folder projek/lokasi tujuan user) dan inspeksi keduanya dengan `read_file`:
   - Preview isi `Edit_Text_Here.psd`: pastikan resolusi **4K 1:1** (`docW × docH`) dan teks putih terpusat rapi di tengah kanvas tanpa *bounding box* berlebih.
   - Preview hasil akhir dokumen utama: pastikan **4K tajam** (tidak pecah), `masterSO.getSmartObject().quad` tepat `[0, 0, docW, 0, docW, docH, 0, docH]`, label atas **`Text Effect | PSD file`** dan label bawah **`Editable Text Effect`** terbaca jelas & rapi, serta tidak ada tekstur atau *sheen* yang bocor ke latar.
2. **Aturan Penyimpanan (Fleksibel Mengikuti Prompt User + `aturan.md`)**:
   - Jika user menetapkan lokasi/nama/metode pengiriman khusus di prompt, **ikuti perintah user terlebih dahulu**.
   - Jika tidak disebutkan lokasi khusus, simpan ke `output/<Angka3digit>_Template Text Effect_<Judul Project>/` dengan nomor urut global 3 digit (tanpa subfolder tambahan di dalamnya, tanpa `.zip` kecuali chat attachment membutuhkannya lewat `scripts/pack_output.py`).
   - Pastikan **hanya ada 1 file `.psd` hasil akhir** beserta gambar preview-nya (bersihkan `Edit_Text_Here.psd` sementara di scratch setelah ter-embed).
