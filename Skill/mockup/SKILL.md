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
   - Bounding box warp & Smart Object **WAJIB mencakup 100% seluruh siluet luar objek yang tampak** — **DILARANG** hanya membungkus "bidang datar atas" atau "dada depan saja":
     * **Pakaian / Tekstil (digantung maupun dilipat — kaos, hoodie, jaket, celana, totebag)**: WAJIB mencakup **100% seluruh kain luar objek yang terlihat — termasuk kupluk/hoodie, bahu, lengan, saku, lipatan samping, dan lipatan bawah** (kecuali background, lubang kerah/kupluk bagian dalam yang gelap, dan penghalang depan seperti tali/gantungan).
     * **Topi / Penutup kepala**: mencakup **100% seluruh mahkota depan & samping** (bukan berhenti di 1 panel jahitan).
     * **Mug / Kaleng / Kemasan / Buku / Plang Toko**: mencakup **100% seluruh dinding/sampul/bidang papan luar objek**.
   - Tujuannya: agar pembeli bisa memasukkan **desain *seamless pattern* / *all-over print*** ke **seluruh objek tanpa potongan garis kotak di tengah kain**, sementara untuk desain logo biasa tinggal memakai **artwork `"Mockup Here"` berlatar transparan** di zona aman tengah Smart Object!
4. **Seleksi Objek Presisi (`doc.selection.objectSelect` MobileSAM -> Mask Halus Adaptif)**:
   - Jika `doc.selection.automaticSelectionAvailable` bernilai `true`, gunakan **`doc.selection.objectSelect(...)`** langsung pada layer foto sumber di Patchy untuk menyeleksi seluruh siluet objek secara presisi sub-piksel, lalu gunakan `{ point/rect, operation: "subtract" }` untuk membersihkan penghalang depan (tali hoodie, kerah dalam, manekin, jari, daun, gagang mug), dan pasang sebagai raster mask pada **`Group`** pembungkus Smart Object (`grp.setLayerMask({ fromSelection: true, feather: 1.0–1.5 })`).
   - Jika `automaticSelectionAvailable === false` (mis. build tanpa ONNX), barulah fallback ke ekstraksi kontur piksel Python (`PIL` + `numpy`) -> `patchy.io.readImage("scratch/mask.png", { grayscale: true })`. Dilarang menebak koordinat poligon kasar dengan mata!
   - **Dilarang `erode` membabi-buta di tepi luar mask sebelum mengecek `mask_check.png`** — penyusutan otomatis inilah yang paling sering menyisakan bibir tipis tidak terseleksi di pinggir objek. Penyesuaian lebar mask wajib **adaptif mengikuti kondisi visual nyata tiap foto**, bukan angka piksel mati.
5. **Aturan Controller & Standar Magnific (`blue` label — Single maupun Multi-Object / Multi-Surface)**:
   - **Single Object (hanya 1 objek/bidang mockup utama)**: Tempatkan 1 controller berlabel **`blue`** **`Place your design here (Double click to edit)`** (`opacity: 0`, `blendMode: "normal"`, **TANPA `linkGroup`**) di **urutan paling atas root panel Layers** (ingat: di Patchy `doc.layers[0]` adalah layer paling bawah! Wajib panggil `doc.moveLayers([masterSO], { parentId: null, index: doc.layers.length });` **di baris terakhir tepat sebelum `saveAs`**, lalu pastikan `doc.layers[doc.layers.length - 1].name === "Place your design here (Double click to edit)"`!), yang mengendalikan `masterSO.duplicate()` ter-warp di bawah layer `FX`. Nama layer di dalam Smart Object: **`Place your design here`**. *(Nama layer boleh disesuaikan bila prompt user meminta nama khusus.)*
   - **Multi-Object / Multi-Surface (WAJIB bila ada `>= 2` bidang branding yang sama-sama menonjol)**:
     * Contoh: **foto toko/kafe** (**Plang Gantung + Papan Nama Fascia / Kanopi / Jendela**), **set kemasan/merch** (**Box + Botol**, **Pouch + Cup**, **Totebag + Kaos**), atau **kemasan multi-sisi** (**Front / Side / Top**).
     * **Jangan** hanya memilih 1 bidang lalu membiarkan plang/papan mockup lain di sebelahnya kosong! Buatkan **Smart Object & controller terpisah untuk masing-masing bidang yang layak** di dalam **1 file `.psd` yang sama**, berlabel `blue`, `opacity: 0`, `normal`, **tanpa `linkGroup`**, semuanya di urutan paling atas root `Layers` (`doc.moveLayers(controllers, { parentId: null, index: doc.layers.length })` sebelum `saveAs`).
     * Gunakan penamaan Bahasa Inggris seragam & jelas, mis.: `Place your design here - Hanging Sign (Double click to edit)`, `Place your design here - Fascia Sign (Double click to edit)`, `Place your design here - Awning (Double click to edit)`, `Place your design here - Front (Double click to edit)`, `Place your design here - Side (Double click to edit)`. Di dalam tiap Smart Object tetap bernama **`Place your design here`**.
   - **WAJIB Linked Smart Object Clone (`duplicate()` — Jangan `addSmartObject()` 2×!)**: untuk setiap permukaan mockup, buat Smart Object **TEPAT 1 KALI** (`const ctrl = doc.addSmartObject(...)`), lalu buat layer yang di-warp/ditempel ke objek dengan **`const placed = ctrl.duplicate();`** agar keduanya berbagi **`Idnt` UUID yang sama persis** di Photoshop/Photopea! **DILARANG** memanggil `doc.addSmartObject()` dua kali untuk 1 bidang (mengakibatkan edit & Save controller tidak mengubah objek utamanya!). Pastikan juga nama setiap grup/layer berupa **string** (jangan pernah sampai muncul nama `[object Object]`). `scripts/pack_output.py` akan **otomatis GAGAL (`exit 1`)** bila ada controller yatim atau grup `[object Object]`.

---

## Fase 1 — Seleksi Objek & Pengukuran Proporsi Nyata
1. **Ekstrak Mask Full-Objek + Oklusi & Cek Pra-Warp (`mask_check.png`)**:
   - Buka foto sumber di dokumen sementara / layer background Patchy, jalankan `doc.selection.objectSelect({ rect: { x, y, width, height } })` dengan **`rect` longgar yang mengelilingi 100% siluet objek penuh (dari puncak teratas mis. ujung kupluk/kerah sampai lipatan/alas paling bawah, bukan kotak sempit di bidang datar!)**, potong penghalang depan (`subtract`: tali, gantungan, jari, bagian dalam lubang kerah/kupluk), lalu bersihkan noise/bintik terisolasi di Python (*despeckle* pulau kecil & tutup lubang mikro **tanpa meng-`erode` tepi luar objek secara membabi-buta**) menjadi `scratch/obj_mask.png` (untuk multi-surface, buat per permukaan `scratch/obj_mask_<slug>.png`), dan pasang pada `Group` dengan **`feather: 1.0–1.5`** (jangan `0`).
   - *(Jika `automaticSelectionAvailable === false`, jalankan ekstraksi piksel Python ke `scratch/obj_mask.png`.)*
   - **WAJIB cek seleksi mentah sebelum warp & rekam ke riwayat iterasi (`--step mask_v1`)** dengan membandingkannya langsung terhadap foto asli:
     ```bash
     python3 scripts/verify_mockup_coverage.py --mask-check --bg <foto_sumber> --mask scratch/obj_mask.png --out scratch/mask_check.png --step mask_v1
     ```
     Periksa `scratch/mask_check.png` lewat `read_file` (**Asli** di kiri vs **Hasil Seleksi di atas hijau chroma** di kanan): pastikan **SELURUH objek utama (termasuk kupluk, lengan, dan lipatan bawah/samping)** ikut terisolasi bersih tanpa terpotong rata, **tidak ada sisa tepi tipis objek yang ikut terbuang hijau**, dan tidak ada meja/bayangan ikut terseleksi! Jika muncul `[WARN] shape fills ...%` pada benda melengkung (mug/cangkir/topi/botol/pakaian), artinya mask masih berupa kotak kasar — wajib perbaiki (`mask_v2`, dst.) dan ulangi `--mask-check --step mask_v2` sebelum masuk Fase 2.
   - **WAJIB Ukur Geometri Kontur Otomatis (Bebas Nama Benda!)**: setelah `scratch/obj_mask.png` lolos `--mask-check`, jalankan:
     ```bash
     python3 scripts/verify_mockup_coverage.py --measure-mask --mask scratch/obj_mask.png --so-long-side 2000
     ```
     Gunakan JSON hasil ukur tersebut untuk **setiap permukaan (`surfaces[]`)**:
     * **`recommended_so_size [W_so, H_so]`**: wajib pakai rasio kanvas editable persis dari panjang bentangan sisi aktual ini (bukan ukuran persegi/tebakan!), agar ketika pembeli mengisi kanvas Smart Object penuh, posisinya **1:1 pas dengan permukaan objek dan tidak keburu tembus/terpotong**.
     * **`quad_tl_tr_br_bl` + `recommended_mode` (`planar_quad` vs `bezier_4x4`) + `sides.{top,bottom,left,right}.bow_px` / `max_dev_pct`**: menjadi acuan utama Fase 2 (jangan menebak metode warp hanya dari nama benda!).
     * Untuk permukaan yang melengkung/organik (`bezier_4x4`), bentangan sudut terluar `4×4` Bezier tetap wajib mencakup seluruh `bbox` `obj_mask.png` — dilarang mempersempit kotak warp ke sebagian bidang saja!

---

## Fase 2 — Topologi Deformasi (Berbasis Hasil Ukur Geometri, Bukan Nama Benda)
Pilih metode warp **langsung dari angka `recommended_mode` & `bow_px` hasil `--measure-mask`**, bukan dari tebakan nama objek:
- **`planar_quad` (4 sisi lurus — `max_side_curve_pct < 2.0%`, boleh memiliki *rounded corner* lokal di ujung sudut)**:
  - Gunakan `layer.transform({ quad })` dengan 4 titik sudut **`quad_tl_tr_br_bl` tepat 1:1** pada garis tepi lurus asli.
  - **DILARANG `over-span` melebar keluar batas bidang!** Biarkan sudut membulat kecil dipotong rapi oleh `Layer Mask`, sehingga ketika user mengisi desain memenuhi kanvas editable, desainnya pas 1:1 dan tidak tembus/terpotong sebelum penuh.
- **`bezier_4x4` (ada minimal 1 sisi melengkung nyata — `max_side_curve_pct >= 2.0%`)**:
  - Gunakan **1 `4×4 Bezier Warp` utuh** yang sudut-sudut terluarnya mencakup penuh `bbox` permukaan (`obj_mask.png`).
  - **WAJIB bengkokkan titik kontrol tepi & tengah (`rows 1–2` dan/atau `cols 1–2`) sesuai besar dan arah `bow_px` pada `sides.{top,bottom,left,right}`**! **DILARANG** hanya memindahkan 4 titik sudut luar sementara 12 titik kontrol tengah tetap kolinear/lurus (yang membuat permukaan melengkung tampak kaku/lurus!).
- **Pertemuan $\ge 2$ Bidang Bersudut Berbeda / Patahan Tajam**:
  - **WAJIB `Linked Multi-Zone Warp`** (`Zona Kiri 4×4` + `Zona Kanan 4×4`).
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
  - **Majalah / Buku / Kemasan modern / Toko & Signage**: pakai gaya **editorial serif / modern bold geometric / classic café emblem**.
- **Kesatuan Tema untuk Multi-Surface (Toko / Kafe / Set Kemasan)**: bila ada `>= 2` Smart Object editable (mis. **Plang Gantung + Papan Nama Fascia / Kanopi**), isi **setiap** Smart Object dengan variasi `"Mockup Here"` yang **satu identitas visual / palet warna** (mis. emblem bulat pada plang gantung, logotype memanjang + ornamen senada pada papan nama/kanopi) agar preview akhir tampak lengkap dan profesional.

---

## Fase 4 — Grid Diagnostik & Zoom Coverage QA (`verify_mockup_coverage.py`)
1. Generate grid kalibrasi standar (`1:1 CIRCLE` + panah `^ TOP ^` / `LEFT` / `RIGHT`):
   ```bash
   python3 scripts/verify_mockup_coverage.py --make-grid scratch/test_grid.png --grid-size <W_so>x<H_so>
   ```
2. Pasang grid ke Smart Object, **sembunyikan sementara layer `FX light` / `FX shadow`** (hanya tampilkan `Background Photo` + `Mockup Design Group` grid agar kilap terang pada kaos krem/tube putih tidak memicu lubang palsu!), render `scratch/grid_preview.png`, lalu jalankan QA sambil merekam nomor iterasi (`--step qa_v1`, lalu `--step qa_v2`, dst. tiap kali diperbaiki):
   ```bash
   python3 scripts/verify_mockup_coverage.py --bg <foto_sumber> --render scratch/grid_preview.png --out scratch/qa_coverage.png --step qa_v1
   ```
3. **Wajib periksa KEDUANYA** dengan `read_file`: **`scratch/qa_coverage.png`** DAN **`scratch/qa_coverage_zoom.png`** (`TOP`, `BOTTOM`, `LEFT`, `RIGHT`, `CENTER / SEAM`). *(Untuk **Multi-Surface** yang letak bidangnya berjauhan atau kecil, mis. plang gantung + papan nama toko, selain `scratch/qa_coverage.png` gabungan **wajib** render & cek `qa_<slug>_zoom.png` per masing-masing bidang agar setiap tepi tetap ter-zoom rapat!)*:
   - Pastikan area cyan menutup **100% seluruh bagian luar objek** (mis. seluruh badan kaos/hoodie **termasuk kupluk, lengan, dan lipatan bawah/samping**, bukan kotak datar di atas lipatan!), lingkaran `1:1 CIRCLE` tampak **bundar proporsional** (bukan oval gepeng!), dan `^ TOP ^` sesuai orientasi atas permukaan.
   - **Syarat Gagal Otomatis:** jika di `scratch/qa_coverage.png` masih tampak bagian kain/bodi objek berwarna asli yang belum tertutup cyan, atau tampak **garis potong kotak lurus (horizontal/vertikal) / `[WARN] nearly rectangular`** pada benda melengkung (mug, cangkir, topi, botol, pakaian) -> **GAGAL QA!** Wajib perbaiki `obj_mask.png` dan/atau `4×4` Bezier Warp lalu jalankan ulang dengan `--step qa_v2` (hingga bersih!) sebelum lanjut ke artwork final.
   - **Koreksi Tepi Adaptif (Tanpa Angka Piksel Mati):** periksa tiap sisi pada `qa_coverage_zoom.png` (`TOP`, `BOTTOM`, `LEFT`, `RIGHT`).
     * Jika garis magenta sudah menempel pas di batas terluar benda -> **biarkan** (jangan dilebarkan agar tidak bocor ke latar).
     * Jika di sisi/lengkungan mana pun masih terlihat **sisa bibir tipis warna asli objek di luar garis magenta** (baik kontras maupun tidak) -> **amati lebar celah aktual langsung pada panel zoom**, lalu perbaiki **secukupnya hanya pada area yang kurang** (rapatkan sudut `quad` / kurva `4×4` ke bibir luar benda, sesuaikan threshold kontur tepi, atau perluas mask secara lokal/adaptif) dan **ulangi `verify_mockup_coverage.py --step qa_v2`** hingga **nol celah tepi & nol *bleed*** ke tali/kerah/gagang/latar!
4. Simpan `scratch/qa_coverage.png` (yang menampilkan seluruh bidang editable aktif) untuk sisi kiri perbandingan (`make_comparison.py --ref scratch/qa_coverage.png --ref-label "AREA SELEKSI (COVERAGE QA)" ...`).
5. Setelah lolos QA, **aktifkan kembali semua layer `FX light` / `FX shadow`**, ganti isi tiap Smart Object dengan artwork/placeholder sesuai arahan prompt user, panggil `doc.moveLayers(controllers, { parentId: null, index: doc.layers.length });` tepat sebelum `saveAs` dan pastikan seluruh controller utama berada paling atas (di atas `Background Photo` & semua layer `FX`), render preview final `.png`, lalu **bangun strip audit proses `scratch/qa_progression.png`**:
   ```bash
   python3 scripts/verify_mockup_coverage.py --build-progression --bg <foto_sumber> --final <preview_final> --out scratch/qa_progression.png
   ```
   Periksa `scratch/qa_progression.png` lewat `read_file` agar seluruh alur perbaikan (`ASLI -> mask_v1 -> qa_v1 -> qa_v2 -> ... -> HASIL FINAL`) terlihat transparan sebelum membersihkan `scratch/`.
