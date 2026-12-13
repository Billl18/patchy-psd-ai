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

> **Toolkit Ringan Native `fx` (`scripts/text_effect_kit.js`) — STANDAR WAJIB EFEK 3D/GLOSSY/METALLIC!**
> Engine Patchy **SUDAH mendukung Photoshop Layer Styles asli (`lfx2`) via `layer.setLayerStyle(...)` dan `layer.fillOpacity = 0..100`**! Oleh karena itu, **DILARANG keras** membuat ratusan duplikat `[AUTO] Black Outside` / `Subtract` / radial-ring 16 arah yang membengkakkan file ke 200+ MB dan bergerigi!
> Panggil `include("../scripts/text_effect_kit.js");` di awal `scratch/job.js`:
> - `TEKit.createSourceSO(soPath, docW, docH, text, { font, size, bold, italic, targetWidthRatio: 0.72 })` *(otomatis auto-fit agar teks hero gagah memenuhi 65–76% lebar kanvas!)*
> - `TEKit.placeMasterSO(doc, soPath, { linkGroup: 1 })` *(otomatis `[DOUBLE-CLICK] EDIT TEXT HERE`, `green`, `opacity: 0` normal di root #1, 1:1 kanvas)*
> - `TEKit.addStyledPass(doc, masterSO, { name, dx, dy, fillOpacity, layerStyle })` *(helper serbaguna untuk membuat setiap lapis `fx` — mis. Shadow, Outer Bevel Tray, Recessed Tray, Surface, Highlight Fx — dengan **1 Smart Object** ber-`BevelEmboss` / `Stroke` / `GradientOverlay` / `InnerGlow` / `DropShadow` asli!)*
> - `TEKit.addStudioBackdrop(doc, { centerBg, edgeBg, glowColor, glowScale: 0.85, glowOpacity: 55 })`
> - `TEKit.addLightRays(doc, { color, sides: 26, inset: 84, blur: 28, opacity: 32 })`
> - `TEKit.addDropShadow(doc, masterSO, { shadows: [...] })` *(1 Smart Object dengan multi `DropShadow` native!)*
> - `TEKit.addShadedExtrusion(doc, masterSO, { steps: 32, dx, dy, frontColor, backColor, strokeSize, strokeColor, perSliceStroke, stickerSize, stickerColor, bevel, gradientOverlay, dropShadow })` *(maksimal **`<= 48` step** — otomatis bergradasi depan→belakang + `Outside Stroke` mulus; jika butuh outline luar/sticker, isi `stickerSize` & `stickerColor` agar otomatis dibangun terpisah di belakang tanpa konflik Photoshop!)*
> - `TEKit.addStickerContour(doc, masterSO, { size, color, innerStrokeSize, dx, dy, steps: 20, dropShadow })` *(membuat outer sticker contour mulus di belakang 3D extrusion **tanpa** menaruh `Stroke`/`OuterGlow` di level Group pembungkus child ber-`Outside Stroke`)*
> - `TEKit.addRadialRim360(doc, masterSO, { radius, color, stops, bevel, fillColor, innerShadow })` *(**1 Smart Object** memakai `Outside Stroke` + `BevelEmboss` bulat mulus 360°, bukan 16× clone bergerigi!)*
> - `TEKit.addTextFace(doc, masterSO, { stops, angle, bevel, innerGlow, innerShadow })` *(1 Smart Object bergradasi + bevel + inner glow)*
> - `TEKit.addInnerBevelShadow(doc, masterSO, ...)` & `TEKit.addInnerBevelHighlight(doc, masterSO, ...)`
> - `TEKit.addSparkle(doc, x, y, ...)` & `TEKit.addPresentationLabels(doc, ...)`
> - `TEKit.keepMasterOnTop(doc, masterSO)` *(WAJIB panggil di baris terakhir sebelum `saveAs`!)*
>
> **Anggaran Ketat Efisiensi File (Tanpa Turun Resolusi 4K):**
> - Total layer `Smart Object` dalam 1 dokumen Text Effect **WAJIB dijaga ringan (`~20–65` instance, DILARANG keras > 80 instance!)** — karena `setLayerStyle` (`Stroke` / `Bevel` / `DropShadow` / `GradientOverlay`) menggantikan puluhan layer stencil & blur! Target ukuran `.psd` matang di 4K penuh: **`~10–40 MB`**.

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
  - Layer master **`[DOUBLE-CLICK] EDIT TEXT HERE`** (`colorLabel: "green"`, `blendMode: "normal"`, `opacity: 0`) **WAJIB berada di urutan PALING ATAS (#1) di root layer stack** — **TIDAK PERNAH** disembunyikan di dalam group bawah atau di bawah overlay/label, agar user langsung melihatnya tanpa mencari atau membongkar folder (sekaligus `opacity: 0` menjamin jika user mengganti isi Smart Object dengan logo/warna gelap, warna controller tidak menimpa bevel di bawahnya)!
  - Jika ada grup `Presentation Labels` atau overlay atmosfer, taruh di bawah layer master ini (atau pastikan `[DOUBLE-CLICK] EDIT TEXT HERE` tetap menjadi baris #1 teratas di panel Layers).
- **Wajib `linkGroup` Agar Bisa Digeser Langsung di Workspace Utama**:
  - Agar user **bisa langsung mengklik & menggeser posisi seluruh Text Effect** (teks + muka huruf + rim + ekstrusi 3D + drop shadow) secara bersamaan langsung dari workspace utama tanpa harus masuk bolak-balik ke dalam `Edit_Text_Here.psd`:
  - Berikan properti `linkGroup = 1` (atau ID link group unik per judul efek) ke **seluruh layer `Linked SO` milik efek tersebut** (`masterSO`, `Hero Text Face`, `Metallic Rim & Tray`, seluruh slice `3D Extrusion`, `3D Drop Shadow`) serta layer `Glow` lokal bila ada. Full-canvas `Background` / `Light Rays` **JANGAN** dimasukkan ke `linkGroup`.
- **Linked Duplicates**: Semua layer efek turunan wajib dibuat dengan `masterSO.duplicate()` (berbagi `source uuid` yang sama), digeser offset-nya memakai `c.moveTo(c.x + dx, c.y + dy)`, lalu ikut diset `c.linkGroup = 1`.

### 3. Label Keterangan Wajib (`Presentation Labels`)
- Tempatkan grup terpisah **`Presentation Labels`** tepat di bawah `[DOUBLE-CLICK] EDIT TEXT HERE` (di **luar** Smart Object `Edit_Text_Here.psd` dan di luar grup efek 3D utama agar tidak ikut terekstrusi ketika teks tengah diedit).
- Wajib menyertakan keterangan yang jelas bahwa file dapat diedit: misal label atas `"Text Effect | PSD file"` dan label bawah **`"Editable Text Effect .psd"`** dengan tipografi rapi kontras tinggi terhadap latar.

---

## Fase 3 — Native Photoshop `fx` Layer Styles (`setLayerStyle`), Tanpa Stencil Bloat!

Patchy scripting & PSD exporter mendukung penuh **Photoshop Layer Styles (`lfx2`)** secara langsung via `layer.setLayerStyle({...})` dan `layer.fillOpacity` (`0..100`):

1. **Multi Drop Shadow & Soft Shadow (`dropShadows`)**:
   - Pakai **1 Smart Object** dengan `dropShadows: [{ color, opacity, angle, distance, spread, size, layerConceals }]` (boleh 2–3 entri bertingkat dari contact shadow tajam ke soft ambient shadow). **DILARANG** membuat 5–10 copy Gaussian Blur `subtract` karena tiap blur menghabiskan ~850 KB!
2. **Shaded 3D Extrusion + Outer Rounded Shell & Sticker Contour (`28–42` steps maks!)**:
   - Tumpuk **`28–42` duplikat Smart Object** tergeser bertahap ke `(dx, dy)` menggunakan `TEKit.addShadedExtrusion(...)` — **TIDAK PERLU** `[AUTO] Stencil Mask` maupun `[AUTO] Cutout (subtract)` sama sekali!
   - Gunakan `strokeSize` (`Outside Stroke`) + gradasi depan→belakang (`frontColor`→`backColor`) atau Group `BevelEmboss` + `GradientOverlay` untuk efek krom/metalik 3D yang mulus membulat (zero gerigi!).
   - **ATURAN KRITIS PHOTOSHOP (ANTI-KOTAK PUTIH / BOUNDING-BOX BUG):** **DILARANG keras** memasang `strokes` (`Outside`) atau `outerGlows` pada **Group** yang membungkus child layer yang juga memakai `strokes` (`position: "outside"`) — di Adobe Photoshop hal itu merender kotak persegi penuh seukuran bounding box layer!
     - Jika **child sudah memakai `Outside Stroke`** (mis. `perSliceStroke: true` untuk sudut extrusion tebal) dan Anda butuh **sticker outline luar** (seperti outline putih di sekeliling extrusion 3D): **jangan taruh `Stroke` / `OuterGlow` di Group!** Gunakan opsi `stickerSize` + `stickerColor` pada `TEKit.addShadedExtrusion(...)` atau panggil `TEKit.addStickerContour(...)` di grup terpisah tepat di bawah group 3D (`DropShadow` aman dipasang di Group).
3. **Rim / Bevel / Border 360° Mulus (`strokes` + `bevels`)**:
   - **KESALAHAN LAMA (SUDAH DILARANG):** menggandakan Smart Object 8–20 arah radial untuk memalsukan outline/bevel — hasilnya bergerigi dan memboroskan puluhan MB.
   - **WAJIB PAKAI NATIVE STROKE & BEVEL:** Cukup **1 Smart Object** per lapis rim (`fillOpacity = 0` untuk ring/stroke saja, atau `100` dengan `colorOverlays`/`gradientOverlays` untuk tray dasar) + `strokes: [{ size, position: "outside", color/gradient }]` + `bevels: [{ style: "inner-bevel", technique: "smooth", depth, size, soften, angle, glossContour: "Ring"|"Linear", highlightOpacity, shadowOpacity }]`.
4. **Muka Huruf Kaya Dimensi (`gradientOverlays` + `bevels` + `innerGlows` + `innerShadows`)**:
   - Pasang langsung di **1 layer `Hero Text Face`** melalui `setLayerStyle(...)` agar warna pekat, tepi mencembung/melengkung realistis, dan mudah diedit via dialog `fx` Layer Style maupun Photoshop!
5. **Struktur Stack Bersih & Efisien (`< 65` Smart Objects Total)**:
   - `[DOUBLE-CLICK] EDIT TEXT HERE` (`colorLabel: "green"`, `opacity: 0`, `blendMode: "normal"` — selalu paling atas #1 di root!)
   - `Presentation Labels` (di luar Smart Object efek agar teks keterangan tidak ikut terekstrusi)
   - `Hero Text Face` & layer accent (`colorLabel: "orange"`, `fx` aktif)
   - `Base Surface / Metallic Bevel Rim` (`fx`: `Stroke Outside` + `BevelEmboss`)
   - `3D Extrusion` (grup `28–42` step bergradasi + `Stroke`)
   - `3D Drop Shadow` (1 layer multi-`DropShadow`)
   - `Background & Studio Glow` (`[COLOR] Background Fill (Double-Click Box)` solid/gradient + `Sunburst` / aksen ringan)
   - Semua nama layer & group wajib **Bahasa Inggris**.
   - **Larangan Mutlak:** DILARANG membuat layer mati `[OPTIONAL COLOR] (blendMode: "color", visible: false)`, DILARANG `[AUTO] Black Outside` / `Subtract` stencil berlipat ganda, DILARANG looping `steps * radialDirections`, dan **DILARANG menaruh `strokes`/`outerGlows` di level Group di atas child yang juga memakai `Outside Stroke` (`position: "outside"`)**!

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
