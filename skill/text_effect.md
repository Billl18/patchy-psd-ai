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
> 1. **1 Master Smart Object di paling atas** dengan seluruh komponen efek memakai duplikat tertaut (`source uuid` sama) agar edit 1 kali langsung memperbarui seluruh efek.
> 2. **Ukuran Smart Object wajib 1:1 dengan kanvas dokumen utama** (`0, 0, docW, docH`) agar posisi teks/desain baru di dalam Smart Object sesuai persis dengan hasil akhir dan tidak pernah pecah/blur karena upscale.
> 3. **Resolusi, orientasi, label tambahan, & judul efek** mengikuti arahan prompt user (atau rasio referensi bila tidak ditentukan).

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

## Fase 0 — Wajib Prompt Ahli & Generate Gambar Referensi (`AUTO MESIN` / Tanpa Gambar)

Jika task berasal dari **`AUTO MESIN`** (belum ada gambar referensi di folder `Text Effect`), **DILARANG langsung menebak atau membuat teks 3D asal-asalan di Patchy!** Ikuti langkah wajib ini terlebih dahulu:
1. **Rancang Prompt Gambar Text Effect Kelas Komersial**:
   Susun prompt generasi gambar yang sangat spesifik, kaya material, namun **tetap terstruktur rapi** agar bisa direkonstruksi presisi (~90%+) di Patchy PSD:
   - **Teks & Tipografi**: Pilih 1–2 kata pendek berenergi komersial bebas merek (mis. `"CYBER"`, `"RETRO"`, `"GOLD"`, `"FROST"`, `"CRUSH"`, `"JUICY"`), jenis font display tebal (heavy slab, futuristic techno, chunky retro script, comic bold), serta gaya lengkung/kemiringan ringan.
   - **Material & Finishing Muka Huruf**: Jelaskan detail material nyata (mis. *brushed glossy gold gradient*, *neon magenta-cyan chrome reflection*, *glossy candy enamel with inner specular sheen*, *3D retro comic halftone*) + arah sorot kilau.
   - **Ekstrusi 3D, Bevel, & Rim**: Tentukan arah & kedalaman ekstrusi 3D (*deep chunky 3D down-right extrusion*), garis pembatas (*bright metallic rim/bevel edge*), serta *soft drop shadow* kontras.
   - **Atmosfer Studio Bersih**: Gunakan latar gradien/radial glow dramatis dengan warna kontras (*dark studio slate / deep indigo / warm sunset backdrop*) **tanpa teks kecil tambahan atau latar foto ramai**, agar bersih untuk di-stencil ke `.psd` (`4K`).
2. **Generate & Simpan Gambar Referensi**:
   - Panggil generator gambar memakai prompt di atas dan simpan hasilnya ke **`scratch/text_effect_ref.png`**.
3. **Wajib Ikuti Gambar Tersebut ~90%+**:
   - Jadikan **`scratch/text_effect_ref.png`** sebagai **acuan utama (~90%+ kemiripan visual)** — serap bentuk huruf, proporsi lebar-tinggi, arah/tebal ekstrusi 3D, gradasi muka, warna rim, tekstur/highlight, hingga suasana latarnya ke dalam script Patchy!

---

## Fase 1 — Analisis Gaya Visual (Sebelum Menulis Script)

Inspeksi gambar referensi dari antrean **`Text Effect`** ATAU **`scratch/text_effect_ref.png`** dengan `read_file` dan petakan 4 komponen ini, sambil menskalakan seluruh dimensi & radius secara proporsional dengan ukuran kanvas target:
1. **Tipografi & Bentuk**: Jenis huruf (bold display/condensed/italic/serif/script — pilih font paling mendekati dari `fonts/` atau sistem), kemiringan, jarak antar huruf, dan apakah butuh lengkungan/distorsi (`layer.warp`). *(Jika dari folder antrean `Text Effect`: ganti kata utama dengan kata baru; jika dari `scratch/text_effect_ref.png` mode `AUTO MESIN`: pakai kata yang sudah direncanakan di prompt konsep agar proporsinya match ~90%+).*
2. **Struktur Kedalaman 3D & Bayangan**:
   - Arah dan jarak ekstrusi (`dx, dy`, jumlah step — sesuaikan dengan resolusi kanvas).
   - Ada/tidaknya *rim/outline* atas-kiri atau bawah-kanan (mis. gold rim, neon edge, bevel border).
   - Karakter *drop shadow* (arah, jarak, radius blur proporsional kanvas, opacity).
3. **Material & Finishing Permukaan**:
   - Palet gradasi muka huruf (metallic, glossy, matte, chrome, neon).
   - Tekstur permukaan (grunge, patina, brushed metal, scratches, noise) dan pantulan kilap (*diagonal gloss / specular highlight / inner bevel*).
4. **Latar & Pencahayaan Atmosfer**:
   - Warna/tekstur latar, vignette tepi, serta arah sinar/pendar cahaya (*light rays / radial glow*) di belakang atau sekitar teks.

---

## Fase 2 — Arsitektur Smart Object 1:1, Toolkit Modular, & Layer Stack

> **Toolkit Opsional Hemat Token (`scripts/text_effect_kit.js`) — SANGAT DISARANKAN UNTUK EFEK 3D/GLOSSY/METALLIC!**
> Daripada menulis 150–250 baris boilerplate dari nol (rawan rim cuma 1 sisi atau 3D flat akibat batasan panjang skrip), kamu **boleh memakai & mencampur** helper modular di `scripts/text_effect_kit.js` cukup dengan memanggil `include("../scripts/text_effect_kit.js");` di bagian atas `scratch/job.js`:
> - `TEKit.createSourceSO(soPath, docW, docH, text, { font, size, bold, italic, targetWidthRatio: 0.72 })` *(otomatis auto-fit agar teks hero gagah memenuhi 65–76% lebar kanvas! Mendukung multi-baris `\n` bila referensi 2 baris)*
> - `TEKit.placeMasterSO(doc, soPath, { linkGroup: 1 })` *(otomatis `[DOUBLE-CLICK] EDIT TEXT HERE`, `green`, 1:1)*
> - `TEKit.addStudioBackdrop(doc, { centerBg, edgeBg, glowColor, glowScale: 0.85, glowOpacity: 55 })`
> - `TEKit.addLightRays(doc, { color, sides: 26, inset: 84, blur: 28, opacity: 32 })` *(sinar *sunburst* radial di belakang teks agar langsung menonjol!)*
> - `TEKit.addDropShadow(doc, masterSO, { dx, dy, blur: 48, opacity: 84 })`
> - `TEKit.addShadedExtrusion(doc, masterSO, { steps: 34, dx, dy, stops, topColor, bottomColor, outerRimRadius, outerRimColor })` *(default kedalaman 4K proporsional ~3.6% tinggi kanvas + opsi **border luar di sekeliling blok 3D**!)*
> - `TEKit.addRadialRim360(doc, masterSO, { radius: 13, directions: 12, stops, topColor, midColor, bottomColor, innerCrease: true })` *(otomatis 360° keliling penuh + inner crease cutout! Bisa ditumpuk 2x: Outer Dark/Colored Rim + Bright Metallic Bevel Rim!)*
> - `TEKit.addTextFace(doc, masterSO, { stops, topColor, midColor, bottomColor, angle, gloss: true, glossOpacity: 32 })` *(mendukung **`stops` 5–9 titik** untuk kontras chrome horizon / metallic tajam! Mengembalikan `{ faceGroup, glossGroup }` untuk menyisipkan tekstur noise/grunge)*
> - `TEKit.addInnerBevelShadow(doc, masterSO, { dx: -6, dy: -8, blur: 12, opacity: 48 })` *(**WAJIB untuk efek 3D/glossy/enamel/logam** — memberi kedalaman cekung/cembung *di dalam* huruf agar muka tidak pernah terlihat flat!)*
> - `TEKit.addInnerBevelHighlight(doc, masterSO, { dx: 5, dy: 7, blur: 2, color: "#FFFFFF", opacity: 52 })` *(garis kilap bevel tajam di sisi dalam atas-kiri tiap huruf!)*
> - `TEKit.addSparkle(doc, x, y, { radius, color, opacity })` *(bintang kilap 4-ujung tajam di sudut bevel/huruf)*
> - `TEKit.addPresentationLabels(doc, { topText: "Text Effect | PSD file", bottomText: "Editable Text Effect .psd" })`
> - `TEKit.keepMasterOnTop(doc, masterSO)` *(WAJIB panggil di baris terakhir sebelum `saveAs` agar `[DOUBLE-CLICK] EDIT TEXT HERE` tetap #1 paling atas!)*
>
> **Fleksibilitas 100% Terjaga**: Jika suatu desain butuh efek unik di luar blok di atas (mis. efek kaca bening, es retak, neon outer tube, api organik, warp melengkung), **kamu tetap bebas penuh menambah layer Patchy custom di atas/dalam grup hasil `TEKit` ATAU menulis skrip kustom penuh dari nol!**

### 1. File Sumber Smart Object (`Edit_Text_Here.psd`)
- **Ukuran Kanvas 1:1 (KRITIS!)**: Buat ukuran `Edit_Text_Here.psd` **sama persis dengan dokumen utama (`docW × docH`)** dengan latar **transparan** (`fill: "transparent"`, hapus layer opaque default). Jangan pernah memakai resolusi Smart Object yang lebih kecil dari dokumen utama!
- **Isi Teks Putih Murni (`#FFFFFF`)**: Gunakan warna `#FFFFFF` agar semua komposisi *stencil*, *subtract*, dan pewarnaan di dokumen utama bekerja konsisten saat user mengganti teks/logo.
- **Point Text + Centering Eksak**: Pakai *point text* (tanpa *paragraph box* berlebih yang bisa melebar keluar kanvas) dan pusatkan tepat di tengah kanvas berdasarkan `txtLayer.bounds`:
  ```js
  var tb = txtLayer.bounds;
  txtLayer.moveTo((docW - tb.width) / 2, (docH - tb.height) / 2);
  ```

### 2. Penempatan & Penguncian Ukuran Kanvas (Anti-Mismatch!)
- Tempatkan master Smart Object di `(x: 0, y: 0, width: docW, height: docH)`.
- **DILARANG** memanggil `transform({ quad })` pada Smart Object transparan hanya untuk mengepaskan teks di tengah — di Patchy, `transform({ quad })` memetakan *tight pixel bounds* teks sehingga kanvas Smart Object meluas keluar dokumen dan membuat input desain baru sulit dipaskan. Gunakan kemiringan huruf / transform pada isi di dalam `Edit_Text_Here.psd` sambil menjaga `quad` Smart Object tetap `[0, 0, docW, 0, docW, docH, 0, docH]`.
- **Taruh di Paling Atas Panel Layers (Anti-Tenggelam!)**:
  - Layer master **`[DOUBLE-CLICK] EDIT TEXT HERE`** (`colorLabel: "green"`, `blendMode: "multiply"`, `opacity: 100`) **WAJIB berada di urutan PALING ATAS (#1) di root layer stack** — **TIDAK PERNAH** disembunyikan di dalam group bawah atau di bawah overlay/label, agar user langsung melihatnya tanpa mencari atau membongkar folder!
  - Jika ada grup `Presentation Labels` atau overlay atmosfer, taruh di bawah layer master ini (atau pastikan `[DOUBLE-CLICK] EDIT TEXT HERE` tetap menjadi baris #1 teratas di panel Layers).
- **Wajib `linkGroup` Agar Bisa Digeser Langsung di Workspace Utama**:
  - Agar user **bisa langsung mengklik & menggeser posisi seluruh Text Effect** (teks + muka huruf + rim + ekstrusi 3D + drop shadow + glow) secara bersamaan langsung dari workspace utama tanpa harus masuk bolak-balik ke dalam `Edit_Text_Here.psd`:
  - Berikan properti `linkGroup = 1` (atau ID link group unik per judul efek) ke **seluruh layer `Linked SO` milik efek tersebut** (`masterSO`, `Face Stencil Linked SO`, `Cutout`, `Rim`, seluruh slice `3D Extrusion`, `Drop Shadow`) serta layer `Glow`/sorotan lokal di belakang teks.
  - **Penting**: Layer `Black Outside` (`#000000` pada grup `Stencil`), `Background`, dan lapisan tekstur/fill penuh seukuran kanvas **JANGAN** dimasukkan ke `linkGroup` (biarkan penuh menutupi seluruh kanvas `0..docW × 0..docH`), sehingga sejauh apa pun user menggeser teks efek di workspace utama, tidak ada tepi yang bolong atau bocor ke latar!
- **Linked Duplicates**: Semua layer efek turunan wajib dibuat dengan `masterSO.duplicate()` (berbagi `source uuid` yang sama), digeser offset-nya memakai `c.moveTo(c.x + dx, c.y + dy)`, lalu ikut diset `c.linkGroup = 1`.

### 3. Label Keterangan Wajib (`Presentation Labels`)
- Tempatkan grup terpisah **`Presentation Labels`** tepat di bawah `[DOUBLE-CLICK] EDIT TEXT HERE` (di **luar** Smart Object `Edit_Text_Here.psd` dan di luar grup efek 3D utama agar tidak ikut terekstrusi ketika teks tengah diedit).
- Wajib menyertakan keterangan yang jelas bahwa file dapat diedit: misal label atas `"Text Effect | PSD file"` dan label bawah **`"Editable Text Effect .psd"`** dengan tipografi rapi kontras tinggi terhadap latar.

---

## Fase 3 — Teknik Stencil & Kompositing Non-Destruktif

Karena Patchy scripting mengeksekusi kompositing via blend mode, Smart Filter, dan Group (bukan *Layer Styles* `lfx2` langsung), gunakan pola berikut agar rapi, bebas bocor ke latar, dan tetap 100% kompatibel di Photoshop & Photopea:

1. **Drop Shadow & Shaded 3D Extrusion (JANGAN Flat 1 Warna!)**:
   - **Drop Shadow**: Duplikat `masterSO`, geser `(dx, dy)` ke bawah/belakang ekstrusi, `blendMode: "subtract"`, tambah `addSmartFilter("patchy.filters.gaussian_blur", { radius })` (di 4K gunakan radius `35–60 px`, opacity `70–85%` agar menyatu lembut di bawah teks, bukan bayangan tipis keras).
   - **3D Extrusion Bergradasi / Shaded (Bukan Blok Rata!)**:
     - Buat Group `3D Extrusion` (`blendMode: "lighten"`, `colorLabel: "orange"`) berisi `[AUTO] Stencil Mask` (tumpukan duplikat `masterSO` bertahap `step 1..N` dari ujung terjauh ke muka) + **lapisan warna bergradasi gelap-terang** di baris paling atas grup: gunakan `gradient` (mis. dari warna terang di sisi kena cahaya atas-kiri ke warna gelap/wine/shadow di sisi bawah-kanan, sudut `110°–145°`) atau tambah layer shading `multiply` di atas `[COLOR]` agar dinding 3D punya kedalaman nyata!
2. **Rim / Bevel 360° Keliling Penuh (Anti-Cuma-1-Sisi!)**:
   - **KESALAHAN UMUM**: Hanya menggeser 1 buah `Linked SO` ke `(+dx, +dy)` sehingga garis rim/outline emas atau putih **hanya muncul di 1 pojok** dan hilang di sisi lain huruf!
   - **Teknik Rim Keliling 360° di Patchy**: Di dalam `[AUTO] Stencil Mask` milik grup `Rim Outline` (`blendMode: "lighten"`, taruh di bawah `Hero Text Face` atau di atas `3D Extrusion`), tempatkan **8–12 duplikat `masterSO`** yang digeser melingkar penuh (`radius R` sekitar `10–18 px` di 4K pada sudut `0°, 45°, 90°, ..., 315°` dengan `blendMode: "lighten"` di atas `Black Outside`). Untuk efek bevel logam (gold/chrome) yang lebih hidup, buat 2 lapis rim: **Outer Rim** berwarna metalik gelap/hangat dengan radius lebih lebar (`R + 4 px`) + **Highlight Rim** lebih terang digeser tipis ke arah datang cahaya (`-3, -3 px`).
3. **Muka Huruf Kaya Saturasi & Kilap Tajam (Anti-Pucat / Washed-Out!)**:
   - Jaga gradien dasar `[COLOR] Text Face` tetap **jenuh & kontras** (hindari menutup seluruh bagian atas dengan putih pekat `normal` yang membuat warna berubah pucat seperti salmon/krem).
   - Untuk kilap *glossy/specular* tajam di setengah atas huruf, gunakan layer *highlight* di dalam Face dengan `blendMode: "screen"` atau `"soft-light"` pada **`opacity: 18%–35%`** saja (atau potong dengan lengkungan tajam di dalam `Hero Text Face`) sehingga warna dasar oranye/emas/merahnya tetap keluar pekat seperti gambar referensi!
4. **Latar & Pendar Cahaya Studio Lebar**:
   - Sesuaikan lebar **Radial Glow** di latar dengan referensi (umumnya **`60%–85%` lebar kanvas**, berpusat di belakang teks dengan gradasi hangat/kontras yang memudar mulus ke warna tepi gelap — bukan lingkaran ungu kecil di tengah).
5. **Rim / Bevel / Face Bertekstur Bebas Bocor (`Black-Knockout Stencil` dengan Layer Warna di Atas!)**:
   - Untuk mencegah warna latar/ekstrusi menembus muka huruf, taruh satu `Face Silhouette Cutout (Linked SO)` (`blendMode: "subtract"`, `opacity: 100`, namai `[AUTO] Face Cutout (Do Not Edit)`) tepat di bawah grup muka huruf untuk mengosongkan area siluet menjadi `#000000`.
   - Bungkus grup muka huruf **`Hero Text Face`** (atau **`3D Extrusion`**, **`Rim Outline`**) dengan `blendMode: "lighten"` (atau `"screen"` untuk efek cahaya/neon), dan **UTAMAKAN SUSUNAN COLOR-FIRST** agar user tidak perlu menggulir melewati belasan layer Stencil:
     - **Pola Standar Solid / Gradient Bersih (WAJIB untuk muka solid, ekstrusi 3D, dan rim)**:
       1. *(Bawah)* Sub-grup **`[AUTO] Stencil Mask (Do Not Edit)`** dengan `blendMode: "normal"` berisi `Black Outside` (`#000000`) + `Linked SO` (`#FFFFFF`).
       2. **PALING ATAS DI DALAM GRUP (Baris #1!)**: Layer warna **`[COLOR] Text Face Color (Double-Click Box)`** / **`[COLOR] 3D Extrusion Color (Double-Click Box)`** dengan `blendMode: "multiply"` dan **`colorLabel = "orange"`**!
          *(Matematika `lighten(BlackOutside * Color) = Black = transparan`, `lighten(WhiteText * Color) = Color` — jadi hasilnya 100% bebas bocor sekaligus membuat layer `[COLOR]` langsung terpampang di baris paling atas grup!)*
     - **Pola Efek Metalik/Bertekstur Kompleks** *(hanya jika butuh `Texture (overlay)` / `Gloss (screen)` berlapis di dalam Face)*:
       1. *(Bawah)* Warna `[COLOR]` (`colorLabel: "orange"`)
       2. Tekstur / Glossy Sheen (`overlay` / `soft-light` / `screen`)
       3. *(Atas)* Sub-grup `[AUTO] Stencil Mask (Do Not Edit)` (`blendMode: "multiply"`)
3. **Urutan Stack Eksplisit & Anti-Nested Maze (Maksimal 1 Level Grup)**:
   - **DILARANG** membungkus `Hero Text Face` dan `3D Extrusion` ke dalam folder induk bertingkat terlalu dalam (mis. `Poster -> Hero Title Text Effect -> Hero Text Face -> ...`). Di dalam dokumen utama (`Text Effect` maupun `Design`), jaga susunan Text Effect tetap **dangkal & rapi**:
     1. `[DOUBLE-CLICK] EDIT TEXT HERE` (`colorLabel: "green"` — wajib #1 paling atas di root!)
     2. `Hero Text Face` (`lighten`, `colorLabel: "orange"` — berisi `[COLOR] Text Face Color` paling atas + `[AUTO] Stencil Mask`)
     3. `[AUTO] Face Cutout (Do Not Edit)` (`subtract`)
     4. `3D Extrusion` (`lighten`, `colorLabel: "orange"` — berisi `[COLOR] 3D Extrusion Color` paling atas + `[AUTO] Stencil Mask`)
     5. `[AUTO] 3D Cutouts & Shadow (Do Not Edit)` (`pass-through`, berisi slice `Extrusion Cutout 1..N` dan `Drop Shadow` agar tidak memenuhi root!)
   - Selalu susun urutan layer di dalam group maupun root dengan `doc.moveLayers([layer], { parentId })` **satu per satu dari bawah ke atas** (jangan mengandalkan posisi `activeLayer` atau satu pemanggilan array sekaligus).
4. **Aturan Wajib Anti-Bingung Ganti Warna (1-Klik Langsung Berubah!)**:
   - **Wajib `SolidColor` untuk Warna Solid**: Jika muka huruf, 3D extrusion, rim, badge, atau latar berwarna solid / seragam (misal putih, biru solid, merah solid, emas rata), **WAJIB pakai `addFillLayer(..., { type: "solid", color: ... })`** — JANGAN pakai `gradient` 2 stop berwarna sama/putih-putih, karena `SolidColor` langsung membuka 1 jendela *Color Picker* sekali klik! Pakai `gradient` hanya jika desain memang benar-benar butuh gradasi multi-warna.
   - **DILARANG KERAS MEMBUAT `[OPTIONAL COLOR] ... (blendMode: "color", visible: false)`!** Layer opsional mati dengan blend mode `Color` **tidak mempan di atas warna putih/hitam** dan sering menipu user sehingga dikira ganti warna rusak. Semua warna utama wajib dikontrol langsung lewat layer **`[COLOR] ... (Double-Click Box)`** yang **`visible: true`**!
   - **WAJIB Pasang `colorLabel` Eksplisit**: Set `.colorLabel = "green"` pada `[DOUBLE-CLICK] EDIT TEXT HERE`, dan `.colorLabel = "orange"` pada **setiap** layer `[COLOR] ...` serta grup induk warnanya (`Hero Text Face`, `3D Extrusion`).
   - Semua nama layer & group wajib **Bahasa Inggris**.

---

## Fase 4 — Verifikasi & Penyimpanan Output

1. **Render 2 Preview Wajib** (preview Smart Object ke scratch, preview hasil akhir langsung ke folder projek/lokasi tujuan user) dan inspeksi keduanya dengan `read_file`:
   - Preview isi `Edit_Text_Here.psd`: pastikan resolusi **1:1 sama persis (`docW × docH`)** dan teks putih terpusat rapi di tengah kanvas tanpa *bounding box* berlebih.
   - Preview hasil akhir dokumen utama: pastikan hasil tajam sesuai ukuran kanvas target, `masterSO.getSmartObject().quad` tepat `[0, 0, docW, 0, docW, docH, 0, docH]`, serta tidak ada tekstur atau *sheen* yang bocor ke latar.
   - **Audit Kemiripan & Standout Polish (Wajib Cek 6 Poin & Perbaiki 1x Sebelum Bungkus `.zip`!)**: Bandingkan preview akhir Patchy **berdampingan** dengan gambar acuan (`scratch/text_effect_ref.png` atau foto antrean `Text Effect`) pada 6 titik kritis agar karyanya benar-benar **menonjol (standout)** di etalase, bukan datar/tanggung:
     1. **Dominasi & Proporsi Teks (~68–76% Kanvas + Multi-Baris/Warp Sesuai Referensi)**: Bila referensi 2 baris bertumpuk atau gemuk bulat/melengkung penuh energi, wajib ikuti (jangan disusutkan jadi 1 baris kecil yang menyisakan banyak ruang hampa).
     2. **Muka Huruf Kaya Dimensi (`5–9 stops` + `Inner Bevel Depth/Highlight`)**: Untuk logam/chrome/kaca/glossy/enamel, **DILARANG** muka huruf datar 2–3 warna polos! Gunakan `stops` berhorizon kontras tajam + `addInnerBevelShadow` & `addInnerBevelHighlight` sehingga setiap huruf punya volume 3D di permukaannya.
     3. **Rim / Bevel 360° Berlapis**: Pastikan garis pinggir melingkari 360° keliling huruf (dan bila gaya membutuhkan, lapis *dark outer border* + *bright metallic rim* + *extrusion outer rim* agar siluetnya pecah menonjol dari latar).
     4. **Kedalaman 3D Extrusion Masif & Bergradasi**: Di kanvas 4K, pastikan tebal ekstrusi proporsional (`steps: 30–40`, jarak 3D terasa tegas seperti referensi, bukan garis tipis) dengan gradasi gelap–terang yang kontras.
     5. **Atmosfer Studio Berani (`Light Rays` / Framing Bokeh / `Specular Sparkles`)**: Jangan pelit dengan pendar latar—pasang `addLightRays`, *radial glow* lebar (`70–90%`), *bokeh* lembut di bingkai tepi bila cocok gaya, dan bintang kilau (`addSparkle`) tepat di sudut bevel paling terang.
     6. **Tipografi, Drop Shadow Kuat, & Label Kebaca**: Pastikan bayangan jatuh memisahkan teks kuat dari latar dan `Presentation Labels` terbaca jelas.
     *Jika salah satu dari 6 poin di atas masih terasa flat, sepi, atau kurang "wah" dibanding referensi, **WAJIB perbaiki script `.js` & render ulang** sebelum dikemas `.zip`!*
2. **Aturan Penyimpanan (Fleksibel Mengikuti Prompt User + `aturan.md`)**:
   - Jika user menetapkan lokasi/nama/metode pengiriman khusus di prompt, **ikuti perintah user terlebih dahulu**.
   - Jika tidak disebutkan lokasi khusus, simpan ke `output/<Angka3digit>_Template Text Effect_<Judul Project>/` dengan nomor urut global 3 digit (tanpa subfolder tambahan di dalamnya; jika user atau chat meminta dikemas `.zip`, bungkus folder menggunakan `python3 scripts/pack_output.py <folder_output>`).
   - Pastikan **hanya ada 1 file `.psd` hasil akhir** beserta gambar preview-nya (bersihkan `Edit_Text_Here.psd` sementara di scratch setelah ter-embed).
