---
name: patchy-text-effect
description: >-
  Optional technical skill for creating lightweight, high-impact 4K editable
  3D/stylized PSD Text Effects in Patchy using TEKit native Photoshop Layer
  Styles (lfx2), 2-tier stepped extrusion, face texture passes, and a 1:1 SO.
---

# Skill Teknis Text Effect 4K (`TEKit` Native `lfx2`)

> **Catatan Opsional**: Skill ini berisi arsitektur teknis terbaik untuk membuat Text Effect `.psd` ringan dan tajam di Patchy. Pilihan kata, label presentasi tambahan, resolusi kustom, dan pengiriman mengikuti prompt pengguna.

## Prinsip Teknik Utama
1. **1 Master Smart Object 1:1 di Baris #1 Teratas**: Buat `Edit_Text_Here.psd` berukuran **sama persis (`docW × docH`)** berlatar transparan dengan teks `#FFFFFF` (point text terpusat via `bounds`), sehingga penggantian teks tetap proporsional tanpa blur.
2. **Controller `opacity: 0` + `linkGroup: 1` (Standar Magnific `blue`)**: Tempatkan **`Place your design here (Double click to edit)`** (`blue`, `opacity: 0`, `quad = [0, 0, docW, 0, docW, docH, 0, docH]`) di baris #1 root, dan beri `linkGroup: 1` pada controller serta seluruh `Linked SO` efek (`Hero Text Face`, `Face Texture`, `Rim`, `3D Extrusion`, `Drop Shadow`) — **kecuali** `Background` & `Light Rays`. Layer di dalam `Edit_Text_Here.psd` diberi nama `Place your design here`.
3. **Native `lfx2` via `TEKit` (`scripts/text_effect_kit.js`)**: Gunakan `layer.setLayerStyle(...)` + `fillOpacity` untuk menghasilkan Stroke, Bevel, Glow, Gradient, & Multi-DropShadow mulus 360° tanpa ratusan klon `[AUTO] Black Outside` / `Subtract`.
4. **Efisiensi Layer**: Target ideal **`~20–65` Smart Object** (total `<= 48` clone ekstrusi termasuk mode 2-tier agar ukuran 4K tetap ringan `~12–42 MB`; batas atas `<= 80` SO).

---

## Fase 1 — Pengukuran Referensi (Wajib Sebelum Menulis `job.js`)
Periksa gambar referensi secara teliti sebelum menentukan parameter `TEKit`:
1. **Arah & Sudut Ekstrusi Nyata `(dx, dy)`**:
   - Amati sisi **atas** vs **bawah** vs **kiri/kanan** huruf pada referensi. Jika sisi atas tidak memiliki ketebalan 3D dan kedalaman mengarah tegak ke bawah, setel **`dx ≈ 0`** (`90°`), **jangan** asal memakai miring kanan-bawah default!
2. **Rasio Proporsi terhadap Tinggi Huruf (`capHeight`)**:
   - Ukur rasio `depth / capHeight`, `outerStroke / capHeight`, dan `bevelSize / capHeight` dari referensi, lalu kalikan dengan tinggi huruf aktual di kanvas 4K agar ketebalan 3D & outline tidak kedangkalan.
3. **Deteksi Struktur `1-Tier` vs `2-Tier Expanded 3D` (Efek Bertingkat)**:
   - Jika referensi memperlihatkan **teks 3D di atas + alas outline lebar yang ikut terekstrusi 3D jauh lebih dalam ke bawah** (seperti badge kayu/komik/kartun tebal), gunakan **`TEKit.addTieredExtrusion(...)`**:
     - `tier1` memberi kedalaman 3D pada badan huruf asli (`strokeSize: 0`),
     - `tier2` melebarkan siluet dulu (`strokeSize` lebar + `perSliceStroke: true` + `perSliceStrokeGradient: true`) lalu mengekstrusinya lebih dalam di belakang `tier1`.
   - Jangan mengganti `tier2` hanya dengan outline datar tipis!
4. **Deteksi Tekstur Material Muka Huruf**:
   - Jika muka huruf referensi memiliki karakter material nyata (serat kayu, batu, atau logam sikat), tambahkan **`TEKit.addFaceTexturePass(doc, masterSO, { preset: "wood" | "brushed" | "stone", ... })`** di atas `Hero Text Face` agar tetap kaya detail dan 100% *live-editable*.

---

## Penggunaan Toolkit (`include("../scripts/text_effect_kit.js");`)
- `TEKit.createSourceSO(soPath, docW, docH, text, { font, size, bold, italic, targetWidthRatio: 0.72 })`
- `TEKit.placeMasterSO(doc, soPath, { linkGroup: 1 })`
- `TEKit.addTextFace(...)`, `TEKit.addFaceTexturePass(...)`, `TEKit.addInnerBevelShadow(...)`, `TEKit.addInnerBevelHighlight(...)`
- `TEKit.addRadialRim360(...)` *(1 SO memakai `Outside Stroke` + `BevelEmboss` mulus)*
- `TEKit.addShadedExtrusion(...)` *(1-tier 3D)* atau `TEKit.addTieredExtrusion(...)` *(2-tier 3D bertingkat dengan base outline diperlebar)*
- `TEKit.addStickerContour(...)`, `TEKit.addDropShadow(...)`, `TEKit.addStudioBackdrop(...)`, `TEKit.addLightRays(...)`, `TEKit.addSparkle(...)`
- `TEKit.addPresentationLabels(...)` *(opsional bila prompt user menginginkan label presentasi)*
- `TEKit.keepMasterOnTop(doc, masterSO)` *(wajib dipanggil terakhir sebelum `saveAs`!)*

---

## Aturan Kritis Layer Stack & Kompatibilitas Photoshop
1. **Anti-Kotak Putih Photoshop (`Group Stroke Bug`)**:
   - **Jangan** memasang `strokes` (`position: "outside"`) atau `outerGlows` pada **Group** yang membungkus child layer yang sudah memiliki `strokes` (`outside`) — Photoshop merender kotak persegi penuh seukuran bounding box. Gunakan `stickerSize` + `stickerColor` pada `addShadedExtrusion`/`addTieredExtrusion` atau `addStickerContour` di grup terpisah di bawah ekstrusi.
2. **UX Warna & Label Magnific**: Gunakan `addFillLayer` **`Color Background`** / **`Color [item]`** (`.colorLabel = "blue"`), dan hindari layer mati tidak terpakai (`visible: false` dengan `blendMode: "color"`).

---

## Audit Polish Visual (6 Titik Kualitas)
Periksa preview hasil terhadap gambar referensi via `read_file`:
1. **Dominasi & Proporsi (`~68–76%` kanvas)** sesuai karakter tipografi referensi (multi-baris/italic/warp).
2. **Muka Huruf Kaya Dimensi & Tekstur** (`5–9 stops` kontras + `addFaceTexturePass` bila bertekstur + `addInnerBevelShadow` & `addInnerBevelHighlight`).
3. **Rim / Bevel 360° Berlapis** memisahkan siluet huruf dengan tegas.
4. **Arah & Kedalaman 3D Akurat (1-Tier atau 2-Tier Stepped)** sesuai sudut kamera dan ketebalan alas lebar referensi.
5. **Atmosfer Studio Hidup** (`addLightRays`, radial glow, bokeh/ornamen referensi, `addSparkle` bila sesuai gaya).
6. **Drop Shadow & Kebersihan Kanvas** — pastikan tidak ada tekstur/sheen bocor ke latar, lalu bersihkan file `scratch/`.
