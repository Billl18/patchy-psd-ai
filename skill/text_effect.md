---
name: text-effect
description: >-
  Universal workflow for building high-impact editable 3D/stylized 4K PSD
  Text Effects in Patchy using TEKit native Layer Styles (lfx2), 1:1 Master
  Smart Object, linked transforms, presentation labels, and lightweight PSD output.
---

# Text Effect Skill (4K Native `lfx2` Production Standard)

Gunakan skill ini untuk setiap pembuatan **Text Effect PSD** (3D metallic, chrome, gold, neon, retro, komik, glossy, liquid, grunge, emboss, dll.).

> **Aturan Kunci (Zero Contradiction)**:
> 1. **1 Master Smart Object 1:1 di Baris #1 Teratas**: Ukuran `Edit_Text_Here.psd` **sama persis dengan dokumen utama (`docW × docH`)** berlatar transparan dan berisi teks putih `#FFFFFF`, sehingga penggantian teks tetap proporsional tanpa *upscale* blur.
> 2. **WAJIB `linkGroup = 1` pada Semua Layer Efek**: Controller teratas (`[DOUBLE-CLICK] EDIT TEXT HERE`, `green`, `opacity: 0`) dan seluruh `Linked SO` turunan (`Hero Text Face`, `Rim`, `3D Extrusion`, `Drop Shadow`) wajib memakai `linkGroup: 1` (kecuali `Background` / `Light Rays`) agar user bisa menggeser seluruh teks 3D sekaligus dari workspace utama.
> 3. **Native `lfx2` Ringan via `TEKit` (`scripts/text_effect_kit.js`)**: Gunakan `layer.setLayerStyle(...)` + `fillOpacity`. **DILARANG** memakai teknik lawas `[AUTO] Black Outside` / `Subtract` / radial 16x clone yang membengkakkan file > 200 MB dan bergerigi!
> 4. **Aturan Ukuran & Keindahan Visual**: Target ideal menggunakan `TEKit` adalah **`~20–65` Smart Object** (`24–42` step ekstrusi untuk `~10–40 MB` di 4K penuh) — **batas keras maksimal `80` Smart Object**. Jika teks multi-baris butuh detail tambahan, gabungkan beberapa `DropShadow` / `BevelEmboss` / `GradientOverlay` di dalam 1 `setLayerStyle` daripada menambah layer SO baru.

---

## Fase 0 — Generate Gambar Referensi Ahli (`AUTO MESIN` / Tanpa Antrean)

Jika tidak ada gambar referensi dari antrean atau lampiran user:
1. Rancang prompt gambar komersial spesifik bebas merek (1–2 kata berenergi seperti `"CYBER"`, `"RETRO"`, `"GOLD"`, `"FROST"`, `"CRUSH"`, `"JUICY"`), definisikan font display tebal, material muka huruf (*brushed gold, chrome multi-horizon, candy glossy, neon chrome*), arah ekstrusi 3D, rim kontras, serta latar studio gelap/kontras **bersih tanpa teks kecil tambahan**.
2. Simpan gambar acuan ke **`scratch/text_effect_ref.png`**, lalu inspeksi dengan `read_file` dan jadikan target rekonstruksi **~90%+** kemiripan visual.

---

## Fase 1 — Analisa Gaya & Setup Modular `TEKit`

Inspeksi gambar referensi (`read_file`), petakan **tipografi (`fonts/`)**, **arah & kedalaman 3D (`dx, dy`)**, **palet stops muka huruf (5–9 stops untuk efek glossy/metallic/chrome)**, **rim 360°**, dan **atmosfer latar** (`glow` / `light rays` / `sparkles`).

Panggil `include("../scripts/text_effect_kit.js");` di awal skrip `.js`:
- `TEKit.createSourceSO(soPath, docW, docH, text, { font, size, bold, italic, targetWidthRatio: 0.72 })` *(otomatis center dengan `point text` + `bounds` di `#FFFFFF`)*.
- `TEKit.placeMasterSO(doc, soPath, { linkGroup: 1 })` *(menempatkan `[DOUBLE-CLICK] EDIT TEXT HERE`, `green`, `opacity: 0`, `quad = [0, 0, docW, 0, docW, docH, 0, docH]` — **DILARANG** mengubah `quad` controller!)*.
- `TEKit.addTextFace(...)`, `TEKit.addInnerBevelShadow(...)`, `TEKit.addInnerBevelHighlight(...)`
- `TEKit.addRadialRim360(...)` *(1 SO memakai `Outside Stroke` + `BevelEmboss` bulat mulus 360°, bukan 16 clone!)*
- `TEKit.addShadedExtrusion(doc, masterSO, { steps: 32, ..., stickerSize, stickerColor })` *(rekomendasi `24–42` steps, maks `48`)*
- `TEKit.addStickerContour(...)`, `TEKit.addDropShadow(...)`, `TEKit.addStudioBackdrop(...)`, `TEKit.addLightRays(...)`, `TEKit.addSparkle(...)`
- `TEKit.addPresentationLabels(...)` & `TEKit.keepMasterOnTop(doc, masterSO)` *(WAJIB dipanggil tepat sebelum `saveAs`!)*.

---

## Fase 2 — Aturan Kritis Layer Stack & Bug Photoshop

1. **Anti-Kotak Putih Photoshop (`Group Stroke Bug`)**:
   - **DILARANG keras** memasang `strokes` (`position: "outside"`) atau `outerGlows` pada **Group** yang membungkus child layer yang sudah memakai `strokes: [{ position: "outside" }]` — di Adobe Photoshop hal ini merender kotak persegi putih/warna seukuran bounding box!
   - Jika child slice sudah memakai `perSliceStroke: true` (`Outside Stroke`) dan butuh sticker contour luar, gunakan parameter **`stickerSize` + `stickerColor`** di `TEKit.addShadedExtrusion(...)` atau panggil **`TEKit.addStickerContour(...)`** di grup terpisah di bawah ekstrusi (`DropShadow` aman dipasang pada Group).
2. **UX Warna & Kebersihan Layer**:
   - Gunakan `addFillLayer` / layer warna bernama **`[COLOR] ... (Double-Click Box)`** dengan `.colorLabel = "orange"`.
   - **DILARANG** membuat layer mati `[OPTIONAL COLOR] (blendMode: "color", visible: false)`.
   - Semua nama layer dan group wajib dalam **Bahasa Inggris**.
3. **Label Presentasi (`Default -> Pengecualian`)**:
   - **Default & `AUTO MESIN`**: sertakan group `Presentation Labels` di bawah `[DOUBLE-CLICK] EDIT TEXT HERE` (di luar Smart Object efek agar tidak ikut terekstrusi) bertuliskan `"Text Effect | PSD file"` di atas dan **`"Editable Text Effect .psd"`** di bawah dengan kontras bersih.
   - **Pengecualian**: Jika prompt user secara khusus meminta kanvas bersih tanpa label atau meminta teks label kustom, **ikuti perintah user**.
4. **Resolusi**: Gunakan standar **4K** (`3840×2160`, `2160×3840`, atau `3840×3840`) untuk `AUTO MESIN`, atau ikuti resolusi khusus di prompt user.

---

## Fase 3 — Standout Polish Audit (6 Poin Wajib Sebelum Export `.zip`)

Render preview `Edit_Text_Here.psd` (cek 1:1 center) dan preview hasil utama, lalu buka berdampingan dengan gambar referensi memakai `read_file` dan periksa **6 titik standout**:
1. **Dominasi & Bentuk (~68–76% Lebar Kanvas)**: Bila referensi 2 baris bertumpuk, miring, atau melengkung (`warp`), ikuti energinya — jangan dikecilkan menyisakan kanvas kosong.
2. **Muka Huruf Kaya Dimensi (`5–9 stops` + Inner Bevel)**: Untuk chrome/gold/kaca/glossy/enamel, hindari gradien polos 2 stop — beri pantulan horizon kontras + `addInnerBevelShadow` & `addInnerBevelHighlight`.
3. **Rim / Bevel 360° Berlapis**: Pastikan kontur rim penuh memisahkan teks tajam dari latar.
4. **Ekstrusi 3D Tegas & Bergradasi**: Tebal 3D proporsional kanvas 4K (`28–42` steps) dengan gradasi depan-ke-belakang yang pekat.
5. **Atmosfer Studio Hidup**: Gunakan `addLightRays`, radial glow (`70–90%`), bokeh ringan bila cocok, dan `addSparkle` di sudut kilau utama.
6. **Drop Shadow & Keterbacaan**: Bayangan jatuh memisahkan teks kuat dari backdrop dan label presentasi terbaca jelas.

Jika masih tampak datar atau kurang menonjol dibanding referensi, **perbaiki skrip `.js` dan render ulang** sebelum menjalankan `make_comparison.py` & `pack_output.py`. Bersihkan `scratch/Edit_Text_Here.psd` setelah tersimpan di `.psd` final (`Text Effect_<Judul>.psd` + `01_Text Effect_<Judul>.png`).
