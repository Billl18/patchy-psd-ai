---
name: template-mockup
description: >-
  Universal workflow for building 100% pure single-file 2K PSD mockups in
  Patchy with full-surface editable Smart Objects, image-driven relief/wave
  analysis, dynamic 4x4 Bezier & Linked Multi-Zone Warp, foreground occlusion
  masks, and zero external displacement files.
---

# Template Mockup Skill (Pure Single-PSD & Universal Surface Analysis)

Gunakan skill ini setiap kali user meminta pembuatan **Template Mockup PSD** dari gambar/foto objek apa pun (kaos, hoodie, selimut/blanket, tote bag, banner/bendera, botol, mug, kemasan box/pouch, poster, gadget, kendaraan, dll.).

> **Prinsip Utama (WAJIB Dipatuhi!)**:
> 1. **Mutlak 1 File `.psd` Final (+ Preview) Tanpa `Displace` Eksternal**:
>    - **DILARANG** memakai Smart Filter `Displace` berbasis file map eksternal (`DspF`) maupun meninggalkan file `displacement.psd` di folder output. Semua deformasi wajib tertanam **100% di dalam 1 file `.psd`** (`4×4 Bezier Mesh Warp`, `Linked Multi-Zone Warp`, `Layer Mask`, dan `Shading/Multiply`), sehingga aman di-double-click & diedit ulang berkali-kali di Photoshop maupun Photopea tanpa pop-up file hilang!
> 2. **Resolusi & Rasio Mengikuti Foto Asli / Arahan Prompt User**:
>    - Gunakan resolusi asli foto sumber (atau skala yang ditentukan oleh instruksi user, tetap menjaga kualitas foto tanpa kompresi merusak dan **selalu pertahankan rasio aspek asli foto sumber secara eksak**).
> 3. **Area Editable Menyeluruh (Full-Surface Smart Object)**:
>    - Untuk permukaan kain, pakaian, selimut, tas, banner, atau pembungkus, zona Smart Object wajib mencakup **seluruh permukaan objek yang dapat dicetak/didesaini** (dipotong bersih dengan Layer Mask siluet objek) — **bukan** kotak kecil kaku di tengah!
>    - Dengan cara ini: logo kecil yang ditaruh user di zona datar tetap aman/rata, sedangkan desain/pattern yang diperbesar menyentuh area gelombang/lipatan otomatis melengkung mengikuti kontur permukaan!
> 4. **Analisa Nyata dari Gambar, BUKAN Hardcode**:
>    - Dilarang menebak angka lengkungan berdasarkan nama barang. Selalu ukur struktur garis, medan pencahayaan (*shading relief*), arah gelombang, dan penghalang depan langsung dari piksel gambar sumber.

---

## Engine Wajib (Tanpa Compile C++ Manual!)

- **Eksekusi langsung via Runner CLI (Lintas Platform Windows & Linux)**:
  ```bash
  python scripts/run_patchy.py <script.js>
  ```
  (atau `python3 scripts/run_patchy.py <script.js>` di Linux). Runner ini otomatis memasang font di `fonts/`, menyiapkan `bin/patchy/AppRun` (Linux) atau `Patchy-src/build/opt-dev/patchy.exe` (Windows), menjalankan `--headless --run-script ... --script-output ...`, dan memverifikasi `[done]`.
- Jika di desktop lokal memakai MCP `patchy`, pastikan menunjuk ke build yang sama (mendukung `layer.warp`, `layer.getWarp`, & `layer.duplicate()` dengan `source uuid` bersama).
- **Dilarang** meng-compile ulang C++ (`cmake`/`ninja`) di tengah sesi tugas AI, dan **dilarang** memakai `transform({ quad })` datar untuk permukaan yang melengkung atau bergelombang.

---

## Fase 1 — Analisa Gambar Universal & Pemetaan Medan Permukaan (Python + Visual)

Buka gambar sumber, inspeksi secara visual dengan `read_file`, lalu jalankan **skrip analisa piksel** (mis. Python + Pillow/NumPy ke `scratch/`) untuk membaca **4 sinyal nyata gambar**:

### 1. Deteksi Siluet Penuh & Penghalang Latar Depan (Occlusion)
- Ukur batas keliling **seluruh area objek** (`sampling` kontras warna/luminansi di banyak titik sepanjang keliling objek, bukan cuma 4 sudut).
- Deteksi elemen **penghalang di depan permukaan desain** (mis. burung terbang di depan banner, tangan memegang kaos/mug, tali, kerah, daun, cangkir).
- Verifikasi akurasi siluet + oklusi sebelum membuat mesh: gambar **wireframe 1 px kontras tinggi** di atas foto sumber ke `scratch/` dan cek visualnya agar bebas celah 5–15 px atau halo gelap.

### 2. Analisa Medan Relief, Arah Gelombang, & Klasifikasi Geometri
Dari foto sumber di dalam area objek, hitung **peta terang-gelap permukaan (luminance gradient & smoothed high-pass relief)** beserta arah sumbu lokal objek ($\vec{u}, \vec{v}$):
- **Peta Zona Datar vs Zona Gelombang**:
  - Wilayah yang gradien pencahayaannya mulus/rata $\rightarrow$ zona datar/aman (desain di sini tidak boleh dibuat peyang).
  - Wilayah yang memiliki puncak terang & lembah gelap berulang/diagonal $\rightarrow$ catat **koordinat $(u, v)$ puncak/lembah**, **arah kemiringan sudut lipatan**, dan **jumlah belokan** gelombang sepanjang sumbu $u$ maupun $v$.
- **Arah Lengkungan & Polaritas Kamera**:
  - Kamera melihat dari atas $\rightarrow$ garis horizontal melengkung ke bawah di tengah ($\cup$). Kamera mendongak dari bawah $\rightarrow$ melengkung ke atas ($\cap$).
  - Pada permukaan cembung/silinder, tepi kiri & kanan menyempit (**foreshortening**), dan garis yang melintasi **lembah lipatan gelap** memendek/tertarik mengikuti arah cekungan tersebut.

### 3. Ukuran Kanvas Editable Smart Object (Anti-Hardcode `1:1`)
Hitung ukuran kanvas Smart Object `(W_so, H_so)` langsung dari **bentangan penuh aktual** zona desain objek:
- **Permukaan Datar / Perspektif**: Lebar & tinggi terrektifikasi sesuai sisi objek.
- **Silinder / Kerucut**: Lebar tampak depan $W_{\text{front}}$ mewakili setengah keliling $\approx 1.57 \, W_{\text{front}}$ dan tinggi mengikuti sumbu lokal $H_{\text{axis}}$.
- **Kain / Permukaan Bergelombang Penuh**: Jumlahkan panjang kurva bentangan horizontal ($W_{\text{arc}}$) dan vertikal ($H_{\text{arc}}$) seluruh area objek (mis. lebar bahu–ketiak–pinggang kaos atau lebar penuh kain banner).
- Tetapkan rasio `W_so : H_so = W_arc : H_arc`, lalu skalakan ke resolusi tajam **`1800–2400 px`** pada sisi terpanjang (`1:1` hanya jika objek aktual memang bujur sangkar). Rasio `W_so : H_so` inilah yang sekaligus menjadi acuan rasio aspek saat me-generate gambar desain isi Smart Object di Nano Banana.

### 4. Pemilihan Strategi Deformasi Pure-PSD (Otomatis dari Hasil Analisa)
Pilih strategi paling tepat berdasarkan bukti topologi dari langkah #2:

- **Tipe 1 — Kaku / Planar Rata** *(kartu, bingkai, poster, papan datar)*:
  - Gunakan `layer.transform({ quad })` yang persis mengikuti rusuk perspektif.
- **Tipe 2 — Multi-Bidang Kaku / Sudut Patahan Tajam** *(box 2–3 sisi, buku terbuka bersudut, kemasan lipat keras)*:
  - Pecah tepat di **garis rusuk/lipatan tajam** menggunakan `masterSO.duplicate()` (**berbagi `source uuid` yang sama**), masing-masing memakai `transform({ quad })` datar sesuai bidangnya!
- **Tipe 3 — Lengkung Mulus / 1–2 Gelombang Makro** *(gelas, botol, kaleng, kemasan pouch cembung, kaos/kain dengan 1 lengkungan cembung atau 1 lipatan besar)*:
  - Gunakan **1 Smart Object full permukaan** + **`4×4 Bezier Mesh Warp` Dinamis (16 titik kontrol)**:
    1. Ukur 6+ titik tepi + sisi kiri/kanan (`TL, TM, TR`, `BL, BM, BR`, `L_1/3, L_2/3, R_1/3, R_2/3`) dengan **bleed keluar** di keempat sisi agar kurva tidak masuk ke dalam mask di $t = 0.2..0.8$.
    2. Geser handle tengah tepi sebesar $\frac{4}{3}\,\vec{s}$ (karena titik tengah Bezier kubik adalah $0.75\times$ handle).
    3. **WAJIB Bebaskan 4 Titik Kontrol Interior (`P_{1,1}, P_{2,1}, P_{1,2}, P_{2,2}`)**:
       - Untuk **silinder/kerucut**: pakai `edgeInset = 0.06–0.10` agar *foreshortening* 3D terlihat alami.
       - Untuk **kain / permukaan bergelombang asimetris**: **JANGAN** kunci `edgeInset = 1/3` bila peta relief menunjukkan lipatan atau cembung lokal! Geser 4 titik interior tersebut mengikuti posisi puncak terang (mendorong keluar/cembung) dan lembah gelap (menarik masuk/menyempit) yang terukur dari foto, sambil menjaga zona datar tetap proporsional netral.
    4. Terapkan `so.warp({ points: normalizedPoints, uOrder: 4, vOrder: 4, normalized: true })`.
- **Tipe 4 — Gelombang Berulang ($\ge 2$ bukit-lembah) / Campuran Zona Rata + Zona Terlipat Tajam** *(banner berkibar beberapa gelombang, selimut berlipat, tirai, kaos yang dadanya datar tetapi bagian bawah/samping berkerut jelas)*:
  - Gunakan **Linked Multi-Zone Warp (`Split Mesh`)**:
    1. Buat **1 sumber Smart Object full objek** (`masterSO`), lalu gunakan `masterSO.duplicate()` menjadi **`2–4` zona bersebelahan** yang dipotong tepat mengikuti garis belok/puncak/lembah utama pada peta relief foto! *(Karena memakai `source uuid` yang sama, user tetap cukup double-click **1** Smart Object untuk memperbarui seluruh zona serentak!)*
    2. Setiap zona memakai `4×4` Bezier Warp lokalnya sendiri: zona yang datar pada peta foto dijaga lurus/lembut, sedangkan zona yang bergelombang dibengkokkan aktif mengikuti arah lembah & bukit lipatan di wilayah itu.
    3. **Anti-Garis-Potong (`C0 Continuity + Overlap Feather`)**: Pastikan koordinat titik kontrol di tepi pertemuan antara Zona A dan Zona B **identik**, tambahkan *overlap* kecil (`~8–15 px`) di area sambungan, dan haluskan transisi mask pertemuan dengan *feather* lembut agar menyatu tanpa celah/garis patah!

### 5. Oklusi, Layer Stack, & Pencahayaan Kain/Material
- **WAJIB Master Controller `[DOUBLE-CLICK] Edit Mockup Here` di Baris #1 Paling Atas (`opacity: 0`)**:
  - Taruh **`masterSO`** tepat di **baris #1 paling atas root layer stack** (`doc.moveLayers([masterSO], { parentId: null })` paling akhir sebelum `saveAs`), dengan nama persis **`[DOUBLE-CLICK] Edit Mockup Here`**, `.colorLabel = "green"`, `.blendMode = "normal"`, `.opacity = 0` (`visible: true`), dan **JANGAN pasang `linkGroup`** (agar menggeser controller tidak menggeser posisi mockup ter-warp di bawah!).
  - Karena `opacity: 0`, layer paling atas ini **sama sekali tidak memengaruhi shading, highlight, warna, maupun mask di bawahnya**, namun membuat user langsung menemukan 1 tombol double-click di baris paling atas!
- **Layer Desain Ter-Warp di Bawah Shading/Highlight (`masterSO.duplicate()`)**:
  - Semua layer desain yang benar-benar tampil & di-warp (`quad` / `4×4` Bezier / Multi-Zone Split Mesh) wajib dibuat memakai **`masterSO.duplicate()`** (berbagi `source uuid` yang sama!) dan ditempatkan **di bawah** lapisan `Shading (Multiply)` & `Highlights (Screen/Soft Light)` (mis. di dalam group `Mockup Design (Warped)`), lalu dipotong siluet + penghalang depan dengan **Layer Mask presisi** (anti-aliased, bersih dari halo).
  - Dengan susunan ini: user cukup double-click **`[DOUBLE-CLICK] Edit Mockup Here`** di paling atas -> ganti 1 layer desain di dalamnya -> `Ctrl+S`, maka seluruh zona ter-warp di bawah otomatis ikut berubah sementara pencahayaan & lipatan tetap menempel di atas desain!
- **Shading & Tekstur Material Asli**:
  - Ekstrak informasi cahaya-bayangan permukaan foto sumber: untuk permukaan terang/putih gunakan lapisan `multiply` (`~85%–95%`) + *subtle highlight* (`screen`/`soft-light`) tepat **di atas** group `Mockup Design (Warped)` (dan di bawah controller #1 `[DOUBLE-CLICK] Edit Mockup Here`); untuk permukaan gelap/mengilap jaga pantulan *specular highlight* agar setiap lekukan bayangan lipatan tetap terlihat menempel di atas desain.

---

## Fase 2 — Loop Verifikasi Visual Wajib dengan Grid Rapat Penuh

**DILARANG keras** langsung merilis placeholder tanpa menguji aliran gelombang dengan grid!
1. **Uji Grid Penuh (`0%..100%`)**:
   - Buat gambar tes sementara di `scratch/` berisi **grid garis lurus horizontal & vertikal rapat + border tipis penuh** (`0%..100%` kanvas Smart Object).
   - Pasang ke Smart Object, render PNG uji ke `scratch/`, lalu inspeksi secara visual dengan `read_file` dan bandingkan langsung dengan foto asli:
     - [ ] **Kanvas & Rasio**: Dokumen akhir mempertahankan **rasio aspek eksak** foto asli pada resolusi target; area Smart Object mencakup **seluruh permukaan objek**, bukan kotak kecil kaku.
     - [ ] **Kesesuaian Zona Datar vs Gelombang**: Di bagian foto yang rata/tenang garis grid tidak penyok; di bagian foto yang melengkung atau berlipat garis grid benar-benar berbelok searah bayangan lipatan! *(Jika garis grid masih tampak lurus kaku ditempel sementara kain di bawahnya melekuk → koreksi titik interior `4×4` / zona `Split Mesh` dan uji ulang!)*
     - [ ] **Sambungan & Zero Gap**: Tidak ada celah putih di tepi siluet maupun garis patah di sambungan antar-zona Linked SO; elemen penghalang (burung/tangan) tampil bersih di depan.
2. **Pasang Desain Placeholder Final dari Nano Banana (WAJIB 1 Layer Tunggal + Teks `"Mockup Here"`)**:
   - **DILARANG keras menyusun desain placeholder di dalam Smart Object memakai banyak layer bentuk/teks buatan Patchy sendiri!** Hal itu menyulitkan pembeli/user karena harus menghapus banyak layer sebelum memasukkan desain mereka.
   - **Wajib Generate Desain via Nano Banana**: Setelah rasio `(W_so, H_so)` ditetapkan dan uji grid lolos 100%, *generate* **1 gambar desain grafis 2D datar** (*flat print-ready artwork / graphic / label / pattern*, **BUKAN** foto 3D produknya!) menggunakan Nano Banana (`scratch/mockup_artwork.png`):
     - **Rasio Menyesuaikan**: Pilih rasio aspek generasi yang paling mendekati **`W_so : H_so`** (mis. `3:4`, `4:5`, `1:1`, `4:3`, `16:9`, dsb.), lalu *cover-crop*/skalakan dengan Python/Pillow ke ukuran tepat **`W_so × H_so`** tanpa merusak proporsi maupun menyisakan ruang kosong.
     - **Teks Wajib `"Mockup Here"`**: Prompt Nano Banana **WAJIB memerintahkan teks utama yang jelas terbaca bertuliskan `"Mockup Here"`** sebagai judul/tipografi utamanya — **DILARANG** mengarang nama merek/brand fiktif! Biarkan gaya visual, ilustrasi, atau tipografi pendampingnya menyesuaikan jenis produk (kaos, kemasan, poster, mug, banner, dll.) sehingga langsung tampak jelas bahwa itu adalah template mockup.
   - **Isi Smart Object Maksimal 1 Layer Tunggal**: Buat `scratch/so_design.psd` berukuran tepat `W_so × H_so`, masukkan gambar `scratch/mockup_artwork.png` lewat `soDoc.importFilesAsLayers(...)`, hapus layer bawaan lain hingga **tersisa tepat 1 layer tunggal** (beri nama e.g. **`Mockup Here (Replace This Layer)`**), simpan, sematkan **`masterSO`** (`[DOUBLE-CLICK] Edit Mockup Here`, `green`, `opacity: 0`, tanpa `linkGroup`), buat duplikat tertaut (`masterSO.duplicate()`) untuk tiap zona ter-warp di bawah `Shading`/`Highlights` + Layer Mask, lalu panggil `doc.moveLayers([masterSO], { parentId: null })` terakhir agar `[DOUBLE-CLICK] Edit Mockup Here` pasti berada di **baris #1 paling atas**. Render ulang preview akhir ke folder output dan inspeksi sekali lagi.

---

## Fase 3 — Penyimpanan Output (1 File `.psd` Bersih)

- **Fleksibilitas Prompt User**: Jika user menentukan lokasi/nama penyimpanan atau tujuan pengiriman khusus di prompt, **ikuti instruksi user terlebih dahulu**.
- **Default (`aturan.md`)**: Jika tidak ada lokasi khusus, simpan ke `output/<Angka3digit>_Template Mockup_<Judul Project>/` dengan nomor urut global 3 digit (tanpa subfolder tambahan di dalamnya).
- **Kebersihan Output**: Hapus seluruh file uji grid, wireframe, skrip analisis, dan Smart Object sementara di `scratch/` sehingga di lokasi hasil akhir **hanya ada 1 file `.psd` final yang matang + gambar preview-nya** (tanpa file `displacement.psd` eksternal). Jika user atau chat meminta pengiriman dalam format `.zip`, bungkus folder tersebut menggunakan `python3 scripts/pack_output.py <folder_output>`.
