---
name: patchymockup
description: >-
  Optional technical skill for building single-file PSD mockups in Patchy
  with full-object seamless-ready Smart Objects, MobileSAM Object Selection
  masks, 4x4 Bezier Warp, normalized lighting, and edge-zoom QA.
---

# Skill Teknis Mockup PSD (Full-Object Ready & Object Selection QA)

> **Catatan Opsional**: Skill ini berisi praktik teknik terbaik untuk membuat Template Mockup `.psd` di Patchy. Penamaan file output, isi placeholder desain di dalam Smart Object, atau alur pengiriman mengikuti prompt pengguna.

## Prinsip Teknik Utama
1. **1 File `.psd` Murni Tanpa `Displace` Eksternal**: Hindari Smart Filter `Displace` (`DspF`) atau file map `displacement.psd` eksternal. Tanamkan deformasi langsung melalui `transform({ quad })`, `4×4 Bezier Mesh Warp`, `Linked Multi-Zone Warp`, `Layer Mask`, dan `Shading/Highlights`.
2. **Pertahankan Rasio Aspek Foto Sumber & Minimal `>= 4 MP` (Magnific)**: Jaga rasio dimensi foto asli secara eksak, **namun pastikan total piksel kanvas PSD minimal `>= 4 MP` (`width * height >= 4,000,000 px`, dimensi `1,000–5,000 px`)**. Jika foto sumber dari Google Flow/referensi hanya 2K (mis. `2000×1125 = 2.25 MP`), skalakan kanvas & foto latar dengan Lanczos ke **`3000–3840 px` pada sisi terpanjang** (mis. `3000×1688 = 5.06 MP` atau `3840×2160 = 8.29 MP`) agar tetap tajam dan lolos syarat `>= 4 MP` Magnific.
3. **Full-Object Smart Object (Siap Seamless Pattern + Aman untuk Logo Tengah)**:
   - Bounding box warp & Smart Object **WAJIB mencakup 100% permukaan objek yang dapat dicetak** (mis. kaos/hoodie mencakup **seluruh badan depan** hingga tepi samping, bawah, dan lengan bila menyatu — BUKAN kotak kecil di tengah dada; topi mencakup **seluruh mahkota depan & samping**, bukan 1 panel tengah saja; mug/kaleng mencakup seluruh dinding luar).
   - Tujuannya: agar pembeli bisa memasukkan **desain *seamless pattern* / *all-over print*** secara penuh, sementara untuk desain logo biasa tinggal memakai **artwork `"Mockup Here"` berlatar transparan** di zona aman tengah Smart Object!
4. **Seleksi Objek Presisi (`doc.selection.objectSelect` MobileSAM -> Mask Halus)**:
   - Jika `doc.selection.automaticSelectionAvailable` bernilai `true`, gunakan **`doc.selection.objectSelect(...)`** langsung pada layer foto sumber di Patchy untuk menyeleksi seluruh siluet objek secara presisi sub-piksel, lalu gunakan `{ point/rect, operation: "subtract" }` untuk membersihkan penghalang depan (tali hoodie, kerah dalam, manekin, jari, daun, gagang mug), dan pasang sebagai raster mask pada **`Group`** pembungkus Smart Object (`grp.setLayerMask({ fromSelection: true, feather: 1.5 })`).
   - Jika `automaticSelectionAvailable === false` (mis. build tanpa ONNX), barulah fallback ke ekstraksi kontur piksel Python (`PIL` + `numpy`) -> `patchy.io.readImage("scratch/mask.png", { grayscale: true })`. Dilarang menebak koordinat poligon kasar dengan mata!
5. **Aturan Controller & Standar Magnific (`blue` label — Wajib Urutan Paling Atas)**:
   - **Default**: Tempatkan 1 controller berlabel **`blue`** **`Place your design here (Double click to edit)`** (`opacity: 0`, `blendMode: "normal"`, **TANPA `linkGroup`**) di **urutan paling atas root panel Layers** (ingat: di Patchy `doc.layers[0]` adalah layer paling bawah! Wajib panggil `doc.moveLayers([masterSO], { parentId: null, index: doc.layers.length });` **di baris terakhir tepat sebelum `saveAs`**, lalu pastikan `doc.layers[doc.layers.length - 1].name === "Place your design here (Double click to edit)"`!), yang mengendalikan `masterSO.duplicate()` ter-warp di bawah layer `FX`. Nama layer di dalam Smart Object: **`Place your design here`**. *(Nama layer boleh disesuaikan bila prompt user meminta nama khusus.)*
   - **Pengecualian Multi-Panel (Box/Kemasan Beda Desain Per Sisi)**: Bila setiap sisi tampak butuh desain terpisah, gunakan penamaan seragam di paling atas root (`- Front`, `- Side`, `- Top`, semuanya `blue`, `opacity: 0`, tanpa `linkGroup`).

---

## Fase 1 — Seleksi Objek & Pengukuran Proporsi Nyata
1. **Ekstrak Mask Full-Objek + Oklusi & Cek Pra-Warp (`mask_check.png`)**:
   - Buka foto sumber di dokumen sementara / layer background Patchy, jalankan `doc.selection.objectSelect({ rect: { x, y, width, height } })` untuk menangkap seluruh objek utama (`kaos/hoodie/topi/mug/box`), potong penghalang depan (`subtract`), lalu bersihkan noise/bintik tepi mask di Python (*despeckle* pulau kecil & tutup lubang mikro agar tepi tidak bergerigi/*Bad Cut*) menjadi `scratch/obj_mask.png`, dan pasang pada `Group` dengan **`feather: 1.0–1.5`** (jangan `0`).
   - *(Jika `automaticSelectionAvailable === false`, jalankan ekstraksi piksel Python ke `scratch/obj_mask.png`.)*
   - **WAJIB cek seleksi mentah sebelum warp** dengan membandingkannya langsung terhadap foto asli:
     ```bash
     python3 scripts/verify_mockup_coverage.py --mask-check --bg <foto_sumber> --mask scratch/obj_mask.png --out scratch/mask_check.png
     ```
     Periksa `scratch/mask_check.png` lewat `read_file` (**Asli** di kiri vs **Hasil Seleksi di atas hijau chroma** di kanan): jika masih ada meja/bayangan ikut terseleksi (*kelebihan*) atau tepi objek kepotong (*kurang*), perbaiki (`subtract`/`add` atau `quad` presisi untuk kotak datar) dan ulangi `--mask-check` hingga bersih sebelum masuk Fase 2!
2. **Kelengkungan & Perspektif Kamera**:
   - **Silinder / Kerucut**: Ukur tinggi lengkung elips tutup atas vs alas bawah **secara terpisah** dari piksel foto serta *taper* kerucut.
3. **Dimensi Kanvas Editable `(W_so, H_so)`**: Hitung bentangan sejati agar lingkaran uji `1:1` tidak lonjong (silinder $W_{\text{arc}} \approx 1.57 \, W_{\text{front}}$, topi/kubah $W_{\text{arc}} \approx 1.45\text{–}1.60 \, W_{\text{front}}$, bidang miring pakai panjang sisi aktual), lalu skalakan tajam ke `1800–2400 px` pada sisi terpanjang.

---

## Fase 2 — Topologi Deformasi & Aturan *Shared Seam*
- **Bidang Planar Miring**: `layer.transform({ quad })` tepat di 4 sudut perspektif (`TL, TR, BR, BL`).
- **1 Lengkung Tunggal Halus** *(Kaleng, Botol, Gelas, Mug, Topi Baseball/Kubah, Kaos/Hoodie)*:
  - Gunakan **1 `4×4 Bezier Warp` utuh** (`over-span` melewati bbox mask penuh).
  - Pada **topi/kubah**, bentangkan `4×4` melewati **seluruh mahkota depan + samping** (bukan berhenti di jahitan tengah!), dan **hindari** memecah topi menjadi 2 panel kiri-kanan.
- **Bidang Patah atau $\ge 2$ Puncak Lengkung** ***(Buku Terbuka 2 Halaman, Box Multi-Sisi, Kain/Pouch $\ge 2$ Gelombang)***:
  - **WAJIB `Linked Multi-Zone Warp`** (`Halaman Kiri 4×4` + `Halaman Kanan 4×4`).
  - **Shared Seam Coordinates**: Sisi pertemuan antarzona wajib memakai **1 variabel array titik rusuk yang sama persis** di JS (`const seamEdge = [...]`), tidak boleh mengetik ulang angka terpisah.

---

## Fase 3 — Pencahayaan, Normalisasi Warna Ekstrim, & Placeholder Adaptif
Susunan dari atas ke bawah (label **`blue`** untuk semua layer editable/FX sesuai standar Magnific):
1. `Place your design here (Double click to edit)` (`blue`, `opacity: 0`, `normal`, **NO `linkGroup`**, selalu baris #1 root!)
2. `FX light & Material Texture` (`blue`, `Screen`/`Soft Light` — ekstrak kilap spekular terang & tekstur serat bahan `High-Pass`)
3. `FX shadow & Fold Shadows` (`blue`, `Multiply` — **WAJIB dinormalisasi di Python**: pada objek **gelap/navy/hitam**, angkat warna dasar objek ke putih netral `#FFFFFF` di `Multiply` agar warna bahan asli TIDAK berubah lebih gelap atau belang kotak seperti panel tengah topi; pada objek **putih/glossy**, bersihkan base putih ke `#FFFFFF` di `Multiply` agar desain tetap cerah)
4. `Mockup Design Group` (`blue`, berisi `masterSO.duplicate()` ter-warp penuh + **`setLayerMask` halus ter-link** dari `obj_mask.png` / selection)
5. `Background Photo` *(jika ada layer ubah warna objek, namai `Color [item]` dengan label `blue`)*

### Gaya Desain Placeholder `"Mockup Here"`
- **Latar Transparan vs Penuh (Wajib Rapi & Penuh Estetika Magnific)**:
  - **Apparel & Keramik/Kanvas Polos** (**kaos, hoodie, topi, totebag, mug polos**): isi Smart Object **WAJIB memakai PNG transparan** dengan grafis ditempatkan di **zona aman tengah** (dada / depan mahkota / tengah mug) — JANGAN menaruh kotak background solid yang menutupi warna bahan asli.
  - **Kemasan & Sampul Cetak Penuh** (**kemasan snack/ciki, pouch, sachet, kaleng, botol berlabel penuh, box kardus, buku/majalah**): buat **desain grafis full-bleed penuh 100% kanvas Smart Object** (berlatar warna/pola kaya khas produk komersial dengan teks utama `"Mockup Here"`), JANGAN hanya menaruh 1 stiker kecil mengambang di tengah bidang kosong.
- **Tipografi Adaptif Sesuai Karakter Produk (DILARANG monoton Montserrat)**:
  - **Kaos / Hoodie / Apparel kasual**: pakai gaya **handwriting, doodle sketch, streetwear brush, atau retro/vintage lettering** yang ekspresif.
  - **Topi / Aksesoris outdoor**: pakai gaya **stitched emblem, vintage crest, atau rough stamp typography**.
  - **Totebag / Mug kopi / Keramik**: pakai gaya **hand-lettered botanical / organic script**.
  - **Majalah / Buku / Kemasan modern**: pakai gaya **editorial serif / modern bold geometric**.

---

## Fase 4 — Grid Diagnostik & Zoom Coverage QA (`verify_mockup_coverage.py`)
1. Generate grid kalibrasi standar (`1:1 CIRCLE` + panah `^ TOP ^` / `LEFT` / `RIGHT`):
   ```bash
   python3 scripts/verify_mockup_coverage.py --make-grid scratch/test_grid.png --grid-size <W_so>x<H_so>
   ```
2. Pasang grid ke Smart Object, render `scratch/grid_preview.png`, lalu jalankan QA:
   ```bash
   python3 scripts/verify_mockup_coverage.py --bg <foto_sumber> --render scratch/grid_preview.png --out scratch/qa_coverage.png
   ```
3. **Wajib periksa KEDUANYA** dengan `read_file`: **`scratch/qa_coverage.png`** DAN **`scratch/qa_coverage_zoom.png`** (`TOP`, `BOTTOM`, `LEFT`, `RIGHT`, `CENTER / SEAM`):
   - Pastikan area cyan menutup **100% permukaan printable objek** (mis. seluruh badan kaos/hoodie & seluruh mahkota topi, bukan kotak mini di dada!), lingkaran `1:1 CIRCLE` tampak **bundar proporsional** (bukan oval gepeng!), dan `^ TOP ^` sesuai orientasi atas permukaan.
   - Pastikan di setiap panel zoom tepi & tengah **tidak ada celah putih/metalik** di batas garis magenta dan **tidak ada *bleed*** ke tali/kerah/gagang/latar.
4. Simpan `scratch/qa_coverage.png` untuk sisi kiri perbandingan (`make_comparison.py --ref scratch/qa_coverage.png --ref-label "AREA SELEKSI (COVERAGE QA)" ...`).
5. Setelah lolos QA, ganti isi Smart Object dengan artwork/placeholder sesuai arahan prompt user, panggil `doc.moveLayers([masterSO], { parentId: null, index: doc.layers.length });` tepat sebelum `saveAs` dan pastikan `doc.layers[doc.layers.length - 1]` adalah controller utama (bukan di bawah `Background Photo`), bersihkan `scratch/`, dan render preview final `.png`.
