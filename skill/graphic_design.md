---
name: graphic-design
description: >-
  Professional graphic design & layout skill for producing eye-catching,
  well-structured editable PSD designs (posters, Instagram feeds/stories,
  banners, flyers, thumbnails, social media visuals) in Patchy.
---

# Graphic Design & Eye-Catching Layout Skill

Gunakan skill ini setiap kali user meminta pembuatan **Desain Grafis / Layouting PSD** — seperti **Poster, Feed Instagram, Story/Reels, Banner Promo/Web, Flyer, Brosur, Thumbnail, Key Visual Event, atau Carousel**.

> **Prinsip Utama**:
> 1. **Desain Bukan Sekadar Menempel Elemen**: Setiap desain wajib punya **Hierarki Visual jelas** (mana yang dilihat di 1 detik pertama, detik kedua, dan detik ketiga), **keseimbangan ruang kosong (*breathing room*)**, dan **titik fokus (*focal point*)** yang kuat.
> 2. **100% Editable & Non-Destruktif di Patchy / Photoshop / Photopea**: Semua teks memakai native editable Text Layer, elemen tertata dalam group Bahasa Inggris yang logis (`Typography & CTA`, `Main Subject`, `Accents & Badges`, `Backdrop & Lighting`), dan bebas typo atau layer berantakan.

---

## Engine Wajib (Tanpa Compile C++ Manual!)

- **Eksekusi langsung via Runner CLI (Lintas Platform Windows & Linux)**:
  ```bash
  python scripts/run_patchy.py <script.js>
  ```
  (atau `python3 scripts/run_patchy.py <script.js>` di Linux). Runner ini otomatis memasang font di `fonts/`, menyiapkan `bin/patchy/AppRun` (Linux) atau `Patchy-src/build/opt-dev/patchy.exe` (Windows), menjalankan `--headless --run-script ... --script-output ...`, dan memverifikasi `[done]`.
- **Dilarang** meng-compile ulang C++ (`cmake`/`ninja`) di tengah sesi tugas AI.

---

## Fase 1 — Analisa Elemen, Konsep, & Hierarki Visual

Sebelum menulis script, bedah gambar referensi (atau brief/tema user) dan lakukan **analisa komponen modular**:

0. **Analisa Kebutuhan Aset Gambar, Referensi Konsep, & Lintas-Skill**:
   - **Generate Gambar Konsep Utama Terlebih Dahulu saat `AUTO MESIN`**: Sebelum mulai menulis skrip `.js` ketika tidak ada referensi dari folder antrean, **generate dulu 1 gambar komposisi poster/banner/feed konsep (`scratch/design_ref.png`)** yang estetik sesuai tren pasar (dan berbeda visual dari `6–10` gambar `MESIN_*.png` di `Sudah Di Eksekusi`). Analisa kembali palet 60-30-10, grid layout, dan hierarki visualnya sebagai acuan **~80%** sebelum membangun ke Patchy!
   - **Pecah Komponen Desain**: Bedakan elemen mana yang bisa dibangun sebagai vector/shape/teks native di PSD (latar gradasi, card, badge, CTA, tipografi bersih, garis grid) dan elemen mana yang berupa **aset visual kompleks** (foto produk/model, ilustrasi 3D, objek utama, efek cahaya/partikel khusus, background pemandangan/tekstur rumit).
   - **Generate Aset Per Elemen Bila Dibutuhkan**: Jika di lingkungan tugas tersedia kemampuan **image generation** dan aset visual tersebut belum disediakan sebagai file terpisah, **generate dulu aset gambarnya satu per satu secara terpisah** (misal dengan latar netral/kontras agar mudah di-cutout/mask atau di-blend bersih di PSD), lalu gabungkan di Patchy! *(Wajib patuhi seluruh batasan konten/subjek/busana yang ditetapkan oleh prompt user.)*
   - **Headline Utama Tanpa Stencil `Text Effect` (100% Canva, Photoshop, & Photopea Ready!)**:
     - **DILARANG** memakai teknik `Black-Knockout Stencil` (`Subtract` / `Lighten` / 20+ `Linked SO` `Edit_Text_Here.psd`) di dalam folder/task **`Desain`** — di Canva, kompositing stencil tersebut tidak terbaca sehingga teks headline akan hilang!
     - Sebagai gantinya, bangun headline agar tetap *pop* dan menarik **hanya dengan Native Text Layer** + teknik yang 100% aman di Canva:
       1. Gunakan font display tebal (`Montserrat` Black, `Orbitron` Black, `Fruktur`, `Knewave`, `Oi`, `Permanent Marker`) dengan warna solid kontras tinggi (dan boleh pakai 2–3 variasi ukuran/warna antar baris kalimat).
       2. Jika ingin kesan **3D / tebal ekstra / shadow**, duplikat `Text Layer` tersebut di bawah teks utama dengan warna kontras gelap/aksen dan geser offset `(dx, dy)` beberapa piksel (stacked text shadow / faux-3D text layer — **JANGAN** pakai blend mode `Subtract`, `Lighten`, atau `Linked SO` stencil!).
   - **WAJIB `Solid Color` untuk Semua Vector Shape (Anti-Hitam di Canva!)**:
     - **DILARANG** memasang `gradient` fill pada `addShape` (tombol CTA pill, kartu, header kartu, ribbon badge, banner, ikon frame). Saat di-upload ke Canva, Vector Shape dengan *Gradient Fill* (`GdFl`) berubah menjadi **hitam pekat `#000000`**!
     - Seluruh `addShape` wajib memakai **`{ type: "solid", color: "#..." }`** (`SolidColor`).
     - Untuk efek glow/gradasi latar atmosfer yang kompleks, gunakan gambar PNG raster (`addSmartObject`) atau layer fill solid bersih — hindari `addFillLayer` gradient atau blend mode eksperimental (`Subtract`, `Color`) di atas shape.
     - Semua layer warna yang perlu diedit user tetap memakai awalan `[COLOR] ... (Double-Click)` dengan `.colorLabel = "orange"`.

1. **Format & Resolusi Tajam**:
   - **Feed IG Portrait (paling modern & dominan)**: `1080 × 1350` (atau `2160 × 2700` HD)
   - **Feed IG Square**: `1080 × 1080` (atau `2048 × 2048`)
   - **Story / Reels / TikTok Cover**: `1080 × 1920`
   - **Poster Event / Cetak Digital**: `2480 × 3508` (A4 300 DPI) atau `2048 × 2896`
   - **Banner Web / YouTube / Header**: `1920 × 1080`, `1920 × 640`, atau `1280 × 720`
   - *(Jika user menyebut ukuran/rasio khusus di prompt, ukuran user selalu menang.)*

2. **Hierarki Informasi 3-Tingkat (Aturan Kontras Ukuran & Bobot)**:
   - **Level 1 — Focal Visual & Main Headline**: elemen terbesar (ukuran font headline minimal **$2.5\times$ hingga $4\times$ lebih besar** dari body text), ditaruh di titik fokus utama (*Rule of Thirds*, *Centered Hero*, atau *Diagonal Dynamic*).
   - **Level 2 — Subheadline / Tagline / Value Proposition**: penguat pesan singkat (`<= 8` kata), kontras sedang.
   - **Level 3 — Supporting Info & CTA (`Call to Action`)**: tanggal, harga/diskon, lokasi, handle sosmed, atau tombol CTA berbentuk *pill badge* kontras tinggi.

3. **Sistem Grid, Safe Margin, & *Breathing Room***:
   - Sisakan **Safe Margin minimal `6%–8%`** di keempat sisi kanvas — **dilarang** mepet tepi atau terpotong UI sosmed.
   - Terapkan alignment konsisten (rata kiri editorial yang rapi, atau simetris terpusat yang kokoh — jangan mencampur rata kiri-tengah-kanan sembarangan tanpa struktur!).
   - Jaga **ruang negatif (`25%–40%` area tenang)**: jangan memenuhi setiap inci kosong dengan ornamen agar mata tidak lelah.

4. **Palet Warna `60-30-10` & Keterbacaan Instan**:
   - **60% Dominant Mood**: latar belakang berkarakter (gradasi multi-stop, vignette lembut, tekstur halus).
   - **30% Supporting Structure**: panel card, bentuk geometris pembingkai, grid halus, warna sekunder subjek.
   - **10% Eye-Catching Accent**: warna kontras tinggi untuk kata kunci penting di headline, *highlight* harga/diskon, garis aksen, dan tombol CTA.
   - **Scrim / Backplate Kontras**: Jika teks ditaruh di atas foto/tekstur ramai, **wajib** pasang lapisan *gradient scrim* halus atau *backdrop blur/shadow* lembut di bawah teks sehingga teks terbaca 100% dalam sekejap.

5. **Tipografi & Font Pairing (Gunakan Font yang Terpasang!)**:
   - Pastikan font tersedia di `fonts/` atau sistem (`fc-list` di Linux):
     - Display / Headline tegas: `Montserrat` (Black / ExtraBold), `Orbitron` (Black / Bold — futuristik/tech), `Knewave` / `Permanent Marker` / `Caveat Brush` (ekspresif/kasual/street), `Fruktur` / `Oi` (retro bold), `Press Start 2P` (pixel/gaming), `Rubik Glitch` (cyber/edgy).
     - Subheadline / Body bersih & modern: `Montserrat` (Medium / SemiBold / Regular).
   - Jaga kombinasi **maksimal 2 keluarga font** per desain agar tetap kohesif dan profesional.

---

## Fase 2 — Teknik Kompositing Eye-Catching di Patchy PSD

Bangun kedalaman visual agar desain terlihat seperti karya studio profesional (bukan flat vector tempelan):

1. **Layer Stack Terstruktur (Bahasa Inggris, dari Bawah ke Atas)**:
   - `Backdrop & Atmosphere`: solid/gradient dasar, subtle radial glow di belakang subjek utama, pola grid/dots halus (`opacity: 6%–15%`), tekstur noise/paper/halftone sangat tipis agar tidak terasa seperti plastik datar.
   - `Depth Shapes & Framing`: bentuk geometris modern (pill, arc, rounded card, diagonal slash, wireframe ring) sebagai jangkar komposisi belakang/tengah.
   - `Main Subject / Visual` (atau `Product Visual (Smart Object)`): foto/ilustrasi utama dengan **ground contact shadow** (elips gelap lembut di bawah produk/subjek supaya tidak melayang!), *rim light* tipis di belakang tepi subjek bila perlu.
   - `Readability Scrim`: gradasi lembut untuk mengamankan area teks sebelum layer tulisan.
   - `Typography & CTA`: Headline (boleh pakai emphasis 2 warna / highlight kata kunci), Subheadline, Detail Card/Row, dan **CTA Pill Button** (kotak/kapsul membulat dengan teks kontras tinggi).
   - `Foreground Polish & Badges`: tag kategori (`NEW`, `LIMITED`, `2026`), stiker aksen, micro-icons/garis pemisah presisi, subtle light flare opsional (`screen`, opacity rendah).

2. **Kualitas Eksekusi Teknis**:
   - Susun urutan layer dengan `doc.moveLayers([layer], { parentId })` satu per satu dari bawah ke atas secara eksplisit.
   - Semua nama layer & group wajib **Bahasa Inggris**.
   - Jika desain memiliki slot gambar utama yang mungkin ingin diganti user (mis. foto produk di poster/feed promo), bungkus slot gambarnya sebagai **Smart Object** atau beri nama jelas seperti `Product Photo (Replace Here)`!

---

## Fase 3 — Verifikasi Visual Mandiri (Critique 2 Detik) & Penyimpanan

1. **Render & Self-Critique dengan `read_file`**:
   - Render preview `.png`/`.jpg` langsung ke folder output dan periksa seolah Anda desainer senior:
     - [ ] **Tes 2 Detik**: Saat dilihat sekilas, apakah mata langsung tahu fokus utamanya (Headline & Visual) tanpa kebingungan?
     - [ ] **Keterbacaan & Kontras**: Apakah semua teks (termasuk detail kecil & CTA) terbaca sangat jelas terhadap latar di belakangnya?
     - [ ] **Alignment & Margin**: Apakah jarak kiri–kanan–atas–bawah seimbang, lurus di grid yang konsisten, dan tidak mepet tepi kanvas?
     - [ ] **Kebersihan Overlap**: Tidak ada elemen dekoratif/tekstur yang menabrak teks penting atau membuat subjek tampak melayang tanpa bayangan.
   - Jika ada yang terasa sempit, kurang kontras, atau kurang "pop", perbaiki komposisi & warnanya lalu render ulang sebelum selesai!

2. **Aturan Penyimpanan (Fleksibel Mengikuti Prompt User + `aturan.md`)**:
   - Jika user menetapkan lokasi penyimpanan, ukuran, atau format pengiriman khusus di prompt, **ikuti perintah user terlebih dahulu**.
   - Default (`aturan.md`): simpan **1 file `.psd` final + preview-nya** ke `output/<Angka3digit>_Design_<Judul Project>/` dengan nomor urut global 3 digit (tanpa subfolder tambahan di dalamnya, tanpa file sementara).
