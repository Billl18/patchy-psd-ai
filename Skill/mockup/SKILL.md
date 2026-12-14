---
name: patchymockup
description: >-
  Optional technical skill for building single-file PSD mockups in Patchy
  with full-surface Smart Objects, pixel relief/wave analysis, continuous
  4x4 Bezier & Linked Multi-Zone Warp, foreground occlusion masks, and
  verify_mockup_coverage.py QA.
---

# Skill Teknis Mockup PSD (Pure Single-PSD & Surface Analysis)

> **Catatan Opsional**: Skill ini berisi praktik teknik terbaik untuk membuat Template Mockup `.psd` di Patchy. Penamaan file output, isi placeholder desain di dalam Smart Object, atau alur pengiriman mengikuti prompt pengguna.

## Prinsip Teknik Utama
1. **1 File `.psd` Murni Tanpa `Displace` Eksternal**: Hindari Smart Filter `Displace` (`DspF`) atau file map `displacement.psd` eksternal. Tanamkan deformasi langsung melalui `transform({ quad })`, `4×4 Bezier Mesh Warp`, `Linked Multi-Zone Warp`, `Layer Mask`, dan `Shading/Highlights`.
2. **Pertahankan Rasio Aspek Foto Sumber**: Jaga rasio dimensi foto asli secara eksak (skala resolusi mengikuti foto sumber atau arahan prompt user).
3. **Cakupan Permukaan Penuh (*Pre-Mask Over-Span*) + Oklusi via Mask**:
   - Bounding box awal Smart Object sebelum di-mask harus mencakup **100% area cetak objek** (termasuk lengan kaos bila menyatu dengan bidang print, atau seluruh tepi panel box/buku — hindari memotong kotak kecil di tengah).
   - Elemen penghalang di depan objek (tangan, kerah, celana/properti yang menumpuk, tali, lakban) **dipotong bersih memakai `Layer Mask`** pada layer ter-warp, bukan dengan memperkecil kotak Smart Object.
4. **Aturan Controller (`Default -> Pengecualian`)**:
   - **Default**: Tempatkan 1 controller hijau **`[DOUBLE-CLICK] Edit Design`** (`opacity: 0`, `blendMode: "normal"`, **TANPA `linkGroup`**) di **baris #1 paling atas** root panel Layers (`doc.moveLayers([masterSO], { parentId: null })` terakhir sebelum `saveAs`), yang mengendalikan `masterSO.duplicate()` ter-warp di bawah `Shading`/`Highlights`. *(Nama layer bisa disesuaikan bila prompt user meminta nama tertentu.)*
   - **Pengecualian Multi-Panel (Box/Kemasan Beda Desain Per Sisi)**: Bila setiap sisi tampak butuh desain terpisah, gunakan penamaan seragam di paling atas root (`- Front`, `- Side`, `- Top`, semuanya `green`, `opacity: 0`, tanpa `linkGroup`).

---

## Fase 1 — Analisa Gambar Nyata
Inspeksi foto sumber via `read_file` dan analisa piksel ke `scratch/`:
1. **Siluet Penuh & Penghalang Depan**: Petakan kontur penuh permukaan cetak + masker oklusi.
2. **Medan Relief & Geometri**: Hitung gradien luminansi untuk memetakan zona datar vs lipatan/cekungan, sudut lengkung kamera ($\cup$ dari atas, $\cap$ dari bawah), serta foreshortening tepi.
3. **Dimensi Kanvas Editable `(W_so, H_so)`**: Hitung bentangan aktual (silinder $W_{\text{arc}} \approx 1.57 \, W_{\text{front}}$, kain sesuai panjang kurva $W_{\text{arc}} : H_{\text{arc}}$), lalu skalakan tajam ke `1800–2400 px` pada sisi terpanjang.

---

## Fase 2 — Strategi Deformasi Sesuai Topologi
- **Bidang Planar**: `layer.transform({ quad })` tepat di 4 sudut perspektif.
- **Box Multi-Bidang Tajam**: Mockup semua sisi tampak jelas sampai tepi lipatan rusuk (1 `masterSO.duplicate()` wrap menyambung, atau controller per sisi bila desain terpisah).
- **Buku Hardcover / Softcover**: Full-bleed sampai tepi sampul & cekungan engsel jilid (*French groove*), pisahkan sampul (`quad`) + punggung/spine (`4×4` lengkung lembut) bila spine tampak, lalu ekstrak tekstur linen/kertas (`High-Pass` $\rightarrow$ `Soft Light`) + bayangan engsel.
- **Silinder, Kerucut, Topi, Kubah (`1` Continuous `4×4` Warp)**:
  - **Silinder / Kerucut**: Lengkung horizontal + *foreshortening* (`edgeInset = 0.06–0.10`), plus lengkung vertikal sesuai sudut kamera.
  - **Topi Baseball / Helm / Kubah**: Gunakan **1 `4×4 Bezier Warp` utuh** (lengkungan X + menyempit ke atas/*taper* + lengkung pitch ke belakang). **Hindari memecah topi menjadi 2 panel kiri-kanan (`2-Zone Split Mesh`)** agar artwork tidak patah di tengah; efek tekukan jahitan tengah (*center seam*) & serat *twill* ditempatkan di lapisan `Shading (Multiply)` + `High-Pass (Soft Light)` di *atas* desain.
  - **Kain Berlipat Asimetris**: Geser titik interior `4×4` mengikuti puncak/lembah cahaya nyata.
- **Gelombang Berulang ($\ge 2$ bukit-lembah)**: `Linked Multi-Zone Warp` (`2–4` zona `masterSO.duplicate()` dengan titik sambungan tepi identik `C0` + *overlap* ber-feather `8–15 px`).

---

## Fase 3 — Layer Stack & Pencahayaan
Susunan dari atas ke bawah (nama Bahasa Inggris direkomendasikan):
1. `[DOUBLE-CLICK] Edit Design` (`green`, `opacity: 0`, `normal`, **NO `linkGroup`**, selalu baris #1 root!)
2. `Highlights & Material Texture` (`Screen`/`Soft Light` + `High-Pass` serat bahan)
3. `Shading & Fold Shadows` (`Multiply` untuk lipatan, jahitan, engsel)
4. `Mockup Design (Warped)` (`masterSO.duplicate()` ter-warp + **Layer Mask** siluet & oklusi)
5. `Background Photo`

---

## Fase 4 — Uji Grid + Coverage QA (`verify_mockup_coverage.py`)
1. Buat grid uji `0%..100%` ukuran `(W_so, H_so)`, pasang ke Smart Object, render `scratch/grid_preview.png`, lalu jalankan:
   ```bash
   python3 scripts/verify_mockup_coverage.py --bg <foto_sumber> --render scratch/grid_preview.png --out scratch/qa_coverage.png
   ```
2. Periksa `scratch/qa_coverage.png` dengan `read_file`: pastikan area cyan & tepi magenta menutup **100% permukaan cetak** tanpa celah border/lengan terpotong, bebas dari objek penghalang depan, dan kurva grid mengalir sesuai relief lipatan.
3. Simpan `scratch/qa_coverage.png` untuk dipakai sebagai sisi kiri (`--ref scratch/qa_coverage.png`) saat membuat gambar perbandingan `make_comparison.py` melawan hasil akhir mockup.
3. Setelah lolos, ganti isi Smart Object (`scratch/so_design.psd`, disarankan 1 layer bersih agar mudah diganti pengguna) dengan gambar artwork/placeholder sesuai arahan prompt user, pastikan controller tetap di baris #1 paling atas, bersihkan file uji `scratch/`, dan render preview final `.png`.
