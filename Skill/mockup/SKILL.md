---
name: patchymockup
description: >-
  Optional technical skill for building single-file PSD mockups in Patchy
  with pixel-measured contours, multi-zone seam locking, 4x4 Bezier Warp,
  smooth Group raster masks, normalized lighting, and edge-zoom QA.
---

# Skill Teknis Mockup PSD (Pure Single-PSD & Pixel-Measured QA)

> **Catatan Opsional**: Skill ini berisi praktik teknik terbaik untuk membuat Template Mockup `.psd` di Patchy. Penamaan file output, isi placeholder desain di dalam Smart Object, atau alur pengiriman mengikuti prompt pengguna.

## Prinsip Teknik Utama
1. **1 File `.psd` Murni Tanpa `Displace` Eksternal**: Hindari Smart Filter `Displace` (`DspF`) atau file map `displacement.psd` eksternal. Tanamkan deformasi langsung melalui `transform({ quad })`, `4×4 Bezier Mesh Warp`, `Linked Multi-Zone Warp`, `Layer Mask`, dan `Shading/Highlights`.
2. **Pertahankan Rasio Aspek Foto Sumber**: Jaga rasio dimensi foto asli secara eksak (skala resolusi mengikuti foto sumber atau arahan prompt user).
3. **Ukur Piksel Nyata, DILARANG Menebak Koordinat**: Jangan menebak titik `quad`/`4×4`/mask dengan kira-kira mata. Ekstrak koordinat batas objek dan kurva langsung dari piksel foto di `scratch/` memakai Python (`PIL` + `numpy`).
4. **Cakupan Penuh (*Over-Span*) + Mask Halus pada `Group`**:
   - Biarkan Smart Object ter-warp sedikit melampaui tepi area cetak (*over-span*) agar tidak pernah kurang di pinggir.
   - Bungkus Smart Object (atau grup zona) di dalam **`Group`**, lalu pasang **raster mask 8-bit anti-aliased** hasil segmentasi piksel foto (`var m = patchy.io.readImage("scratch/mask.png", { grayscale: true }); m.feather = 1.5; grp.setLayerMask(m);`) — hindari poligon JS manual bersegi kasar.
5. **Aturan Controller (`Default -> Pengecualian`)**:
   - **Default**: Tempatkan 1 controller hijau **`[DOUBLE-CLICK] Edit Design`** (`opacity: 0`, `blendMode: "normal"`, **TANPA `linkGroup`**) di **baris #1 paling atas** root panel Layers (`doc.moveLayers([masterSO], { parentId: null })` terakhir sebelum `saveAs`), yang mengendalikan `masterSO.duplicate()` ter-warp di bawah `Shading`/`Highlights`. *(Nama layer mengikuti prompt user bila diminta khusus.)*
   - **Pengecualian Multi-Panel (Box/Kemasan Beda Desain Per Sisi)**: Bila setiap sisi tampak butuh desain terpisah, gunakan penamaan seragam di paling atas root (`- Front`, `- Side`, `- Top`, semuanya `green`, `opacity: 0`, tanpa `linkGroup`).

---

## Fase 1 — Pengukuran Piksel & Proporsi Nyata
Analisa foto sumber via Python ke `scratch/` sebelum menulis `job.js`:
1. **Siluet & Penghalang Depan**: Petakan kontur piksel terluar permukaan cetak serta penghalang depan (jari, kerah, daun, tali, gagang mug) menjadi mask grayscale mulus (`scratch/mask.png`).
2. **Kelengkungan & Perspektif Kamera**:
   - **Silinder / Kerucut**: Ukur tinggi lengkung elips tutup atas vs alas bawah **secara terpisah** dari piksel foto (biasanya berbeda radius perspektifnya) serta *taper* kerucut.
   - **Medan Relief**: Hitung gradien luminansi untuk memetakan bukit/lembah lipatan kain atau kertas.
3. **Dimensi Kanvas Editable `(W_so, H_so)`**: Hitung bentangan sejati agar grafik 1:1 tidak gepeng (silinder $W_{\text{arc}} \approx 1.57 \, W_{\text{front}}$, bidang miring pakai panjang sisi aktual, kain sesuai panjang kurva $W_{\text{arc}} : H_{\text{arc}}$), lalu skalakan tajam ke `1800–2400 px` pada sisi terpanjang.

---

## Fase 2 — Topologi Deformasi & Aturan *Shared Seam*
- **Bidang Planar Miring**: `layer.transform({ quad })` tepat di 4 sudut perspektif (`TL, TR, BR, BL` diverifikasi agar tidak terputar).
- **1 Lengkung Tunggal Halus** *(Kaleng, Botol, Gelas, Mug, Topi Baseball/Kubah)*: Gunakan **1 `4×4 Bezier Warp` utuh** (`edgeInset = 0.06–0.10` + kurva atas/bawah sesuai elips foto). **Hindari memecah topi/kaleng menjadi 2 panel kiri-kanan** agar desain tidak patah di tengah.
- **Bidang Patah atau $\ge 2$ Puncak Lengkung** ***(Buku Terbuka 2 Halaman, Box Multi-Sisi, Kain/Pouch $\ge 2$ Gelombang)***:
  - **WAJIB `Linked Multi-Zone Warp`** (mis. `Halaman Kiri 4×4` + `Halaman Kanan 4×4`). Jangan memaksa 1 `4×4` melewati pola gelombang M/W dua halaman buku karena kurva kubik tunggal pasti menyisakan celah datar di puncak halaman.
  - **Shared Seam Coordinates**: Sisi pertemuan antarzona wajib memakai **1 variabel array titik rusuk yang sama persis** di JS (`const seamEdge = [...]`), tidak boleh mengetik ulang angka terpisah, plus *overlap* ber-feather bila bukan tepi rusuk tajam.

---

## Fase 3 — Pencahayaan & Normalisasi Warna Ekstrim
Susunan dari atas ke bawah:
1. `[DOUBLE-CLICK] Edit Design` (`green`, `opacity: 0`, `normal`, **NO `linkGroup`**, selalu baris #1 root!)
2. `Highlights & Material Texture` (`Screen`/`Soft Light` — ekstrak kilap spekular terang & tekstur serat bahan `High-Pass`)
3. `Shading & Fold Shadows` (`Multiply` — **WAJIB dinormalisasi di Python**: pada objek **sangat gelap** seperti kaos/botol hitam, angkat base rata-rata area objek ke putih netral `#FFFFFF` agar hanya lipatan gelap yang memengaruhi `Multiply` dan desain tidak tenggelam hitam; pada objek **putih/glossy** seperti kertas buku/pouch, bersihkan base putih ke `#FFFFFF` di `Multiply` agar warna desain tetap cerah)
4. `Mockup Design Group` (berisi `masterSO.duplicate()` ter-warp + **`setLayerMask` halus** pada `Group`)
5. `Background Photo`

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
   - Pastikan lingkaran `1:1 CIRCLE` tampak bundar proporsional (bukan oval gepeng) dan `^ TOP ^` sesuai orientasi atas permukaan.
   - Pastikan di setiap panel zoom tepi & tengah **tidak ada celah putih/metalik** di batas garis magenta, **tidak ada *bleed*** ke latar/halaman belakang/jari, dan sambungan tengah rapat sempurna. Jika masih meleset, koreksi kurva/mask lalu ulangi QA.
4. Simpan `scratch/qa_coverage.png` untuk sisi kiri perbandingan (`make_comparison.py --ref scratch/qa_coverage.png --ref-label "AREA SELEKSI (COVERAGE QA)" ...`).
5. Setelah lolos QA, ganti isi Smart Object dengan artwork/placeholder sesuai arahan prompt user, pastikan controller tetap di baris #1 paling atas, bersihkan `scratch/`, dan render preview final `.png`.
