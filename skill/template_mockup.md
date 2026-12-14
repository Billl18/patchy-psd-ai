---
name: template-mockup
description: >-
  Universal workflow for building 100% pure single-file PSD mockups in Patchy
  with full printable-surface Smart Objects, pixel coverage QA, image-driven
  relief/wave analysis, continuous 4x4 Bezier & Linked Multi-Zone Warp,
  foreground occlusion masks, and 1-layer Nano Banana "Mockup Here" artwork.
---

# Template Mockup Skill (Pure Single-PSD & Universal Surface Analysis)

Gunakan skill ini untuk setiap permintaan **Template Mockup PSD** (kaos, hoodie, selimut, tote bag, banner/bendera, botol, mug, kemasan/box multi-sisi, buku hardcover+punggung, topi/kubah, poster, gadget, dll.).

> **Aturan Kunci (Zero Contradiction)**:
> 1. **1 File `.psd` Murni Tanpa `Displace` Eksternal**: DILARANG memakai Smart Filter `Displace` (`DspF`) atau file `displacement.psd`. Semua lengkungan tertanam di `.psd` lewat `transform({ quad })`, `4×4 Bezier Mesh Warp`, `Linked Multi-Zone Warp`, `Layer Mask`, dan `Shading/Highlights`.
> 2. **Resolusi & Rasio Asli**: Pertahankan rasio aspek eksak foto sumber (`~2048 px` sisi terpanjang untuk `AUTO MESIN`, atau ikuti resolusi sumber/arahan user).
> 3. **Generate Produk Polos Dulu (`AUTO MESIN`)**: Jika tidak ada gambar antrean, generate **1 foto objek produk polos komersial 2K** (`scratch/mockup_ref.png`) terlebih dahulu sebelum analisa piksel.
> 4. **Cakupan Permukaan Penuh (`Full-Surface`) & Oklusi via Mask**: Area Smart Object sebelum di-mask wajib melingkupi **seluruh permukaan cetak objek** (termasuk lengan kaos jika menyatu dengan bahan atau seluruh tepi panel box/buku — **dilarang** memotong kotak kecil di tengah atau torso saja!). Elemen penghalang depan (tangan, celana jeans yang menumpuk ujung kaos, kerah, tali, lakban) **dipotong bersih lewat `Layer Mask`**, bukan dengan memperkecil kotak Smart Object!
> 5. **Aturan Controller (`Default -> Pengecualian`)**:
>    - **Default (Kaos, Topi, Botol, Mug, Buku, Box 1 Desain Menyambung)**: Tepat **1** controller hijau **`[DOUBLE-CLICK] Edit Mockup Here`** (`opacity: 0`, `blendMode: "normal"`, **TANPA `linkGroup`**) di **baris #1 paling atas** root panel Layers, mengendalikan `masterSO.duplicate()` ter-warp di bawah `Shading`/`Highlights`.
>    - **Pengecualian Multi-Panel (Box/Kemasan Beda Desain Per Sisi)**: *Hanya* jika setiap sisi yang tampak jelas butuh label/desain terpisah, buat controller terpisah per sisi dengan pola seragam **`[DOUBLE-CLICK] Edit Mockup Here - Front`**, **`- Side`**, **`- Top`** (semua `green`, `opacity: 0`, tanpa `linkGroup`, berurutan di baris paling atas root).

---

## Fase 1 — Analisa Gambar Nyata (Python + `read_file`)

Buka foto sumber dengan `read_file`, lalu jalankan skrip analisis piksel ke `scratch/` untuk mengukur 3 hal nyata:

1. **Siluet Penuh & Penghalang Latar Depan (Occlusion)**:
   - Petakan keliling penuh objek cetak (*outer silhouette*) dan objek penghalang di depannya (*foreground blockers* seperti tangan, celana jeans menumpuk kaos, kerah, gagang, pita, daun).
   - Pastikan *bounding box* Smart Object awal (`quad` / warp grid) lebih besar atau pas mencakup **100% tepi terjauh permukaan cetak**, agar `Layer Mask` menjadi satu-satunya pemotong presisi di tepi dan oklusi.
2. **Medan Relief & Geometri Permukaan**:
   - Hitung gradien terang-gelap di dalam area cetak:
     - Zona terang-gelap mulus $\rightarrow$ area datar/aman (desain tidak dibuat peyang).
     - Puncak terang & lembah gelap $\rightarrow$ catat koordinat lipatan/jahitan, arah belok, serta arah lengkung kamera ($\cup$ jika kamera dari atas, $\cap$ jika dari bawah).
3. **Ukuran Kanvas Editable `(W_so, H_so)` (Anti-Hardcode `1:1`)**:
   - Ukur bentangan aktual permukaan: datar mengikuti rusuk perspektif; silinder $W_{\text{arc}} \approx 1.57 \, W_{\text{front}}$; kain mengikuti kurva bentangan penuh ($W_{\text{arc}} : H_{\text{arc}}$).
   - Skala proporsional ke **`1800–2400 px`** pada sisi terpanjang (`1:1` hanya jika bidang cetak memang bujur sangkar).

---

## Fase 2 — Strategi Deformasi Pure-PSD (Sesuai Topologi Gambar)

Pilih strategi berdasarkan hasil analisa geometri (jangan menebak angka berdasarkan nama produk):

- **Tipe 1 — Bidang Planar / Perspektif** *(poster, kartu, frame, papan datar)*:
  - Gunakan `layer.transform({ quad })` persis pada 4 sudut perspektif.
- **Tipe 2 — Box / Kemasan Multi-Bidang Tajam** *(kardus mailer, kotak kemasan)*:
  - **Wajib mockup SEMUA sisi yang tampak jelas** (depan, samping, tutup atas) sampai tepat ke lipatan rusuk — jangan menyisakan bidang polos! Pilih Default (`masterSO.duplicate()` wrap menyambung) atau Pengecualian Multi-Panel (`- Front`, `- Side`, `- Top`) + masker tepi lakban/lipatan.
- **Tipe 2B — Buku Hardcover / Softcover & Objek Berengsel**:
  - **Wajib full-bleed** dari tepi luar sampul hingga ke garis cekuk engsel jilid (*French groove* — dilarang stiker persegi mengambang tanggung di tengah!). Bila punggung (*spine*) tampak jelas, pisahkan bidang sampul (`quad`) + punggung (`4×4` lengkung lembut). Wajib ekstrak serat linen/kertas (`High-Pass` $\rightarrow$ `Soft Light`) + bayangan ceruk engsel.
- **Tipe 3 — Silinder, Kerucut, Topi, Kubah (`1` Continuous Mesh!)**:
  - **Silinder / Kerucut** *(botol, kaleng, mug)*: lengkung horizontal seragam + *foreshortening* tepi (`edgeInset = 0.06–0.10`), plus lengkung vertikal jika kamera miring atas/bawah.
  - **Topi Baseball / Helm / Kubah / Bantal**: **WAJIB 1 `4×4 Bezier Warp` utuh menyeluruh** (lengkungan X + tarikan menyempit ke kancing puncak/*taper* + lengkung pitch ke belakang). **DILARANG memecah topi menjadi `2-Zone Split Mesh` kiri-kanan** agar garis desain tidak patah/meleset di tengah! Efek tekukan jahitan tengah (*center seam*) & serat *twill* kain dibangun di lapisan `Shading (Multiply)` + `High-Pass (Soft Light)` di *atas* layer desain.
  - **Kain / Lipatan Asimetris**: Geser titik interior `4×4` (`P_{1,1}, P_{2,1}, P_{1,2}, P_{2,2}`) mengikuti puncak/lembah nyata foto (jangan kunci `edgeInset = 1/3` bila lipatan melintang).
- **Tipe 4 — Gelombang Berulang ($\ge 2$ bukit-lembah)** *(bendera, tirai, selimut berlipat dalam)*:
  - Gunakan `Linked Multi-Zone Warp`: duplikasi `masterSO.duplicate()` menjadi `2–4` zona bersebelahan tepat di garis punggung lipatan, samakan titik kontrol tepi pertemuan (`C0 Continuity`) + *overlap* `8–15 px` ber-feather lembut.

---

## Fase 3 — Layer Stack, Pencahayaan, & Tekstur Material

Susun layer PSD dalam **Bahasa Inggris** dari atas ke bawah:
1. **`[DOUBLE-CLICK] Edit Mockup Here`** (atau `- Front` / `- Side` / `- Top` untuk box multi-desain): taruh di **baris #1 paling atas root** (`doc.moveLayers([masterSO], { parentId: null })` paling akhir sebelum `saveAs`), `.colorLabel = "green"`, `.blendMode = "normal"`, `.opacity = 0` (`visible: true`), **TANPA `linkGroup`**.
2. **`Highlights & Material Texture`** (`Screen`/`Soft Light`, plus `High-Pass` serat kain/linen/twill/kraft agar desain menyatu ke serat bahan).
3. **`Shading & Fold Shadows`** (`Multiply`, menonjolkan lipatan kain, ceruk jahitan tengah topi, & engsel jilid buku).
4. **`Mockup Design (Warped)`**: berisi layer `masterSO.duplicate()` ter-warp (`4×4` / `quad`) + **Layer Mask** presisi memotong tepi siluet & oklusi penghalang depan.
5. **`Background Photo`**: foto objek sumber utuh bebas distorsi.

---

## Fase 4 — Loop Verifikasi Grid + Coverage QA, Lalu Artwork `"Mockup Here"`

**DILARANG keras** langsung merilis sebelum lolos 2 tahap ini:

### 1. Uji Grid Rapat + `verify_mockup_coverage.py`
1. Buat `scratch/grid_test.png` (ukuran `W_so × H_so`) berisi grid garis rapat kontras tinggi (`0%..100%`) + warna isi semi-terang agar perbedaan terhadap foto asli terlihat tegas.
2. Pasang ke Smart Object, render preview uji penuh `scratch/grid_preview.png`, lalu jalankan QA coverage otomatis:
   ```bash
   python3 scripts/verify_mockup_coverage.py --bg <foto_sumber> --render scratch/grid_preview.png --out scratch/qa_coverage.png
   ```
3. Buka **`scratch/qa_coverage.png`** dengan `read_file` dan verifikasi **seluruh 4 hal ini**:
   - [ ] **Cakupan Penuh (Anti-"Seleksi Nanggung")**: Area cyan & garis tepi magenta menutupi **100% permukaan cetak objek** (misal: ujung bawah & lengan kaos tidak terpotong garis vertikal kaku; seluruh panel tampak kardus tertutup rapi hingga rusuk/tepi; sampul buku full-bleed sampai engsel).
   - [ ] **Oklusi Bersih**: Elemen penghalang di depan (celana jeans menumpuk kaos, tangan, kerah, pita) bersih dari warna cyan — tidak ketumpuk desain.
   - [ ] **Aliran Lengkung Alami**: Garis grid di area datar tetap lurus proporsional, sedangkan di lengkungan/lipatan mengikuti kontur bayangan tanpa garis patah.
   - [ ] **Jika belum 100% tepat**: perbaiki koordinat `quad`/`4×4` warp atau `Layer Mask`, render ulang, dan uji `verify_mockup_coverage.py` lagi sebelum lanjut.

### 2. Isi Artwork Final Nano Banana (1 Layer Tunggal + `"Mockup Here"`)
1. Setelah uji grid & coverage lolos, *generate* **1 desain grafis 2D datar** (*flat print-ready graphic/pattern/label*, **BUKAN** foto produk 3D) ke `scratch/mockup_artwork.png`:
   - Gunakan rasio aspek generasi paling mendekati **`W_so : H_so`**, lalu skala/*cover-crop* bersih via Pillow ke ukuran tepat **`W_so × H_so`**.
   - Prompt **WAJIB** mencantumkan tipografi utama **`"Mockup Here"`** yang jelas terbaca (sesuaikan gaya ilustrasi/labelnya dengan jenis produk; **DILARANG** mengarang merek/brand fiktif).
2. Buat `scratch/so_design.psd` (`W_so × H_so`), masukkan `scratch/mockup_artwork.png` via `soDoc.importFilesAsLayers(...)`, dan hapus layer lain hingga **tersisa TEPAT 1 layer tunggal** (`Mockup Here (Replace This Layer)` — **DILARANG** membuat desain multi-layer bawaan Patchy di dalam Smart Object!).
3. Ganti sumber Smart Object ke `scratch/so_design.psd`, pastikan `[DOUBLE-CLICK] Edit Mockup Here` berada di **baris #1 paling atas**, simpan `.psd` (`Mockup_<Judul>.psd`), render `01_Mockup_<Judul>.png`, dan periksa hasil akhir dengan `read_file`. Bersihkan `scratch/` setelah `make_comparison.py` selesai.
