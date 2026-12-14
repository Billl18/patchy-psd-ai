---
name: patchy-text-effect
description: >-
  Optional technical skill for creating lightweight, high-impact 4K editable
  3D/stylized PSD Text Effects in Patchy using TEKit native Photoshop Layer
  Styles (lfx2) and a 1:1 Master Smart Object.
---

# Skill Teknis Text Effect 4K (`TEKit` Native `lfx2`)

> **Catatan Opsional**: Skill ini berisi arsitektur teknis terbaik untuk membuat Text Effect `.psd` ringan dan tajam di Patchy. Pilihan kata, label presentasi tambahan, resolusi kustom, dan pengiriman mengikuti prompt pengguna.

## Prinsip Teknik Utama
1. **1 Master Smart Object 1:1 di Baris #1 Teratas**: Buat `Edit_Text_Here.psd` berukuran **sama persis (`docW × docH`)** berlatar transparan dengan teks `#FFFFFF` (point text terpusat via `bounds`), sehingga penggantian teks tetap proporsional tanpa blur.
2. **Controller `opacity: 0` + `linkGroup: 1`**: Tempatkan `[DOUBLE-CLICK] EDIT TEXT HERE` (`green`, `opacity: 0`, `quad = [0, 0, docW, 0, docW, docH, 0, docH]`) di baris #1 root, dan beri `linkGroup: 1` pada controller serta seluruh `Linked SO` efek (`Hero Text Face`, `Rim`, `3D Extrusion`, `Drop Shadow`) — **kecuali** `Background` & `Light Rays` — agar user bisa menggeser seluruh efek 3D sekaligus di Photoshop/Photopea.
3. **Native `lfx2` via `TEKit` (`scripts/text_effect_kit.js`)**: Gunakan `layer.setLayerStyle(...)` + `fillOpacity` untuk menghasilkan Stroke, Bevel, Glow, Gradient, & Multi-DropShadow mulus 360° tanpa membengkakkan file dengan ratusan klon `[AUTO] Black Outside` / `Subtract` / radial 16 arah.
4. **Efisiensi Layer**: Target ideal **`~20–65` Smart Object** (`24–42` step ekstrusi untuk `~10–40 MB` di 4K; batas atas `<= 80` Smart Object). Gabungkan beberapa bayangan/bevel di dalam `setLayerStyle` daripada menambah layer SO baru.

---

## Penggunaan Toolkit (`include("../scripts/text_effect_kit.js");`)
- `TEKit.createSourceSO(soPath, docW, docH, text, { font, size, bold, italic, targetWidthRatio: 0.72 })`
- `TEKit.placeMasterSO(doc, soPath, { linkGroup: 1 })`
- `TEKit.addTextFace(...)`, `TEKit.addInnerBevelShadow(...)`, `TEKit.addInnerBevelHighlight(...)`
- `TEKit.addRadialRim360(...)` *(1 SO memakai `Outside Stroke` + `BevelEmboss` mulus)*
- `TEKit.addShadedExtrusion(doc, masterSO, { steps: 32, ..., stickerSize, stickerColor })`
- `TEKit.addStickerContour(...)`, `TEKit.addDropShadow(...)`, `TEKit.addStudioBackdrop(...)`, `TEKit.addLightRays(...)`, `TEKit.addSparkle(...)`
- `TEKit.addPresentationLabels(...)` *(opsional bila prompt user menginginkan label presentasi)*
- `TEKit.keepMasterOnTop(doc, masterSO)` *(panggil terakhir sebelum `saveAs`!)*

---

## Aturan Kritis Layer Stack & Kompatibilitas Photoshop
1. **Anti-Kotak Putih Photoshop (`Group Stroke Bug`)**:
   - **Jangan** memasang `strokes` (`position: "outside"`) atau `outerGlows` pada **Group** yang membungkus child layer yang sudah memiliki `strokes` (`outside`) — Photoshop merender kotak persegi penuh seukuran bounding box. Gunakan `stickerSize` + `stickerColor` pada `TEKit.addShadedExtrusion(...)` atau `TEKit.addStickerContour(...)` di grup terpisah di bawah ekstrusi.
2. **UX Warna**: Gunakan `addFillLayer` **`[COLOR] ... (Double-Click Box)`** (`.colorLabel = "orange"`), dan hindari layer mati tidak terpakai (`visible: false` dengan `blendMode: "color"`).

---

## Audit Polish Visual (6 Titik Kualitas)
Periksa preview hasil terhadap gambar acuan/brief via `read_file`:
1. **Dominasi & Proporsi (`~68–76%` kanvas)** sesuai karakter tipografi referensi (multi-baris/italic/warp).
2. **Muka Huruf Kaya Dimensi** (`5–9 stops` kontras untuk metalik/chrome/gold/glossy + `addInnerBevelShadow` & `addInnerBevelHighlight`).
3. **Rim / Bevel 360° Berlapis** memisahkan siluet huruf dari latar.
4. **Kedalaman 3D Extrusion Bergradasi** proporsional resolusi kanvas (`28–42` steps).
5. **Atmosfer Studio Hidup** (`addLightRays`, radial glow, bokeh opsional, `addSparkle` di titik highlight).
6. **Drop Shadow & Kebersihan Kanvas** — pastikan tidak ada sheen/tekstur bocor ke latar, lalu bersihkan file `scratch/`.
