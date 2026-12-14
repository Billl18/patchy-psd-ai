---
name: graphic-design
description: >-
  Professional graphic design & layout skill for producing 100% Canva-,
  Photoshop-, and Photopea-compatible editable 4K PSD designs (posters,
  social feeds, stories, banners, flyers, thumbnails) in Patchy.
---

# Graphic Design & Canva-Compatible Layout Skill

Gunakan skill ini untuk setiap pembuatan **Desain Grafis / Layouting PSD** (Poster, Feed IG, Story/Reels, Banner Web/Promo, Flyer, Thumbnail, Key Visual, Carousel).

> **Aturan Kunci (Zero Contradiction — 100% Canva, Photoshop, & Photopea Ready)**:
> 1. **Pemisahan Media Gradien vs Vector Shape (WAJIB!)**:
>    - **Vector Shapes (`addShape`) & Fill Layers (`addFillLayer`)** $\rightarrow$ **WAJIB `SolidColor` (`{ type: "solid", color: "#..." }`) SAJA!** Dilarang memasang `gradient` (`GdFl`) pada `addShape` maupun `addFillLayer`, karena Canva merender gradient shape/fill menjadi **hitam pekat `#000000`**!
>    - **Gradien Multi-Stop, Readability Scrim, Soft Radial Glow, & Ground Contact Shadow** $\rightarrow$ **WAJIB dibuat sebagai aset gambar raster PNG** (mis. disintesis mulus lewat Python/Pillow atau generator gambar di `scratch/`), lalu ditempel ke PSD menggunakan `addSmartObject` / `importFilesAsLayers`! Dengan cara ini, efek atmosfer tetap kaya dan **100% aman di Canva**.
> 2. **Headline Tanpa Stencil `Text Effect`**:
>    - **DILARANG** memakai kompositing `Subtract`/`Lighten`/ratusan `Linked SO` stencil di kategori `Desain` (hilang di Canva). Gunakan **Native Editable Text Layer** saja (boleh duplikasi layer teks dengan warna kontras + offset `(dx, dy)` di belakangnya untuk efek tebal/faux-3D!).
> 3. **Bebas Hak Cipta & Etika Subjek**:
>    - DILARANG mencantumkan nama merek/logo berhak cipta (`"Your Brand Name"`, `"@yourhandle"`). Jika menampilkan figur wanita, gunakan busana sopan berhijab rapi.

---

## Fase 0 — Generate Gambar Konsep Visual (`AUTO MESIN` / Modular Aset)

1. **`AUTO MESIN` (Tanpa Antrean)**: Sebelum menulis skrip Patchy `.js`, **generate terlebih dahulu 1 gambar komposisi desain utuh** (`scratch/design_ref.png`) yang segar secara visual dan berbeda dari `6–10` file `MESIN_*.png` terakhir di `Sudah Di Eksekusi`. Analisa palet `60-30-10`, grid, dan hierarki visualnya sebagai acuan **~80%** (jika dari antrean folder `Desain`, ikuti ~80% konsep & ubah ~20% aset/layout).
2. **Generate Aset Per Elemen**: Pisahkan mana yang dibangun native di PSD (latar `SolidColor`, card, pill badge, CTA, garis grid, tipografi editable) dan mana yang berupa foto/ilustrasi produk atau karakter 3D kompleks. Generate aset visual kompleks terpisah di latar netral/kontras agar mudah di-cutout dengan **Layer Mask** bersih, dan **bungkus slot visual utama produk sebagai Smart Object** (`Product Photo (Replace Here)`) agar mudah diganti pembeli!

---

## Fase 1 — Resolusi, Hierarki `60-30-10`, & Tipografi

1. **Resolusi Kanvas Tajam**:
   - Dalam **`AUTO MESIN`**, sisi terpanjang wajib **minimal `3840 px`** (4K sesuai rasio yang dipilih: mis. `3072×3840` untuk 4:5 Portrait, `3840×3840` untuk 1:1 Square, `2160×3840` untuk 9:16 Story, `3840×2160` untuk 16:9 Banner).
   - Jika user menetapkan ukuran khusus di prompt (mis. `1080×1350` IG Portrait atau `2480×3508` A4 Cetak), ukuran user selalu menang.
2. **Hierarki Informasi 3-Tingkat**:
   - **Level 1 — Focal Visual & Main Headline**: ukuran headline minimal **`2.5×` hingga `4×`** lebih besar dari body text.
   - **Level 2 — Subheadline / Value Prop**: singkat (`<= 8` kata), kontras sedang.
   - **Level 3 — Supporting Info & CTA**: tanggal, harga/diskon, handle (`@yourhandle`), & tombol CTA berbentuk *pill badge* solid kontras tinggi.
3. **Grid, Safe Margin, & *Breathing Room***:
   - Sisakan **Safe Margin `6%–8%`** di keempat sisi dan jaga **ruang negatif tenang `25%–40%`**.
   - Alignment konsisten (rata kiri editorial atau simetris terpusat).
4. **Palet `60-30-10` & Scrim Keterbacaan**:
   - **60% Dominant Mood**: backdrop solid/tekstur + gradien atmosfer **raster PNG**.
   - **30% Supporting Structure**: panel card & pembingkai geometris **`SolidColor`**.
   - **10% Accent**: highlight harga/headline & tombol CTA **`SolidColor`**.
   - Jika teks berada di atas foto/tekstur ramai, pasang **Readability Scrim raster PNG** halus di bawah layer teks agar kontras terbaca instan.
5. **Tipografi (Maks 2 Keluarga Font)**:
   - Gunakan font bundel `fonts/` (`Montserrat`, `Orbitron`, `Knewave`, `Permanent Marker`, `Caveat Brush`, `Fruktur`, `Oi`, `Press Start 2P`, `Rubik Glitch`) atau font sistem `fc-list`.

---

## Fase 2 — Susunan Layer Stack (Bahasa Inggris, Bawah ke Atas)

Gunakan `doc.moveLayers([layer], { parentId })` secara eksplisit dari bawah ke atas, semua nama wajib **Bahasa Inggris**, dan semua slot warna solid editable memakai **`[COLOR] ... (Double-Click Box)`** (`.colorLabel = "orange"` — dilarang membuat `[OPTIONAL COLOR]` tersembunyi):

1. `Backdrop & Atmosphere` (`SolidColor` fill base + raster PNG gradient/radial glow/noise/pattern halus).
2. `Depth Shapes & Framing` (bentuk geometris pembingkai `SolidColor` — pill, card, arc, ring).
3. `Product Visual (Smart Object)` / `Main Subject` (aset utama + **raster PNG ground contact shadow** lembut di bawah objek agar tidak tampak melayang!).
4. `Readability Scrim` (raster PNG gradient scrim lembut di bawah teks bila diperlukan).
5. `Typography & CTA` (Native Editable Text Layers + CTA pill `SolidColor`).
6. `Foreground Polish & Badges` (`NEW`, `LIMITED`, divider presisi, subtle light flare `screen` raster PNG).

---

## Fase 3 — Audit 2 Detik & Output

Render `01_Desain_<Judul>.png` dan inspeksi dengan `read_file`:
- [ ] **Tes 2 Detik**: Fokus utama (Headline + Visual + CTA) langsung terbaca dalam 2 detik pertama?
- [ ] **Keterbacaan & Kontras**: Semua tulisan kecil, harga, dan CTA tajam terhadap latar?
- [ ] **Alignment & Safe Margin**: Jarak 4 sisi seimbang, teks tidak menabrak ornamen, subjek punya *ground shadow* yang meyakinkan?
- [ ] **Canva-Safe Check**: Dipastikan `0` Vector/Fill Gradient dan `0` Stencil `Text Effect`?

Simpan `Desain_<Judul>.psd` + `01_Desain_<Judul>.png`, jalankan `make_comparison.py` & `pack_output.py`, lalu bersihkan `scratch/`.
