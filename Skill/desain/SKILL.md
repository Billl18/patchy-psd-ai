---
name: patchy-graphic-design
description: >-
  Optional technical skill for producing 100% Canva-, Photoshop-, and
  Photopea-compatible editable PSD graphic designs (posters, social feeds,
  stories, banners, flyers, thumbnails) in Patchy.
---

# Skill Teknis Desain Grafis & Layout Canva-Safe

> **Catatan Opsional**: Skill ini berisi teknik komposisi & kompatibilitas PSD-ke-Canva/Photoshop/Photopea di Patchy. Aturan merek, topik, resolusi kustom, atau pengiriman mengikuti prompt pengguna.

## Prinsip Kompatibilitas Media (Canva + Photoshop + Photopea)
1. **Pemisahan Ketat Vector `SolidColor` vs Gradien Raster PNG**:
   - **Vector Shapes (`addShape`) & `addFillLayer`** $\rightarrow$ **Gunakan `SolidColor` (`{ type: "solid", color: "#..." }`) saja!** Hindari `gradient` (`GdFl`) pada vector shape atau fill layer agar tidak berubah menjadi **hitam pekat `#000000`** saat di-import ke Canva.
   - **Gradien Multi-Stop, Readability Scrim, Soft Radial Glow, & Ground Contact Shadow** $\rightarrow$ **Sintesis/render sebagai aset gambar raster PNG** (mis. lewat Python/Pillow atau generator gambar di `scratch/`), lalu masukkan dengan `addSmartObject` / `importFilesAsLayers`!
2. **Headline Tanpa Stencil `Text Effect`**:
   - Gunakan **Native Editable Text Layer** untuk seluruh tipografi (boleh menumpuk duplikat text layer offset `(dx, dy)` di belakang untuk efek faux-3D/shadow; hindari kompositing `Subtract`/`Lighten`/ratusan `Linked SO` stencil yang hilang di Canva).

---

## Teknik Komposisi & Hierarki (`60-30-10`)
1. **Modular Aset**: Pisahkan elemen vector/teks native dari aset foto/ilustrasi utama; bungkus slot foto/produk yang bisa diganti user sebagai Smart Object (`Product Photo (Replace Here)`).
2. **Hierarki 3-Tingkat**:
   - **Level 1 (Focal Visual & Main Headline)**: Ukuran headline `2.5×`–`4×` body text.
   - **Level 2 (Subheadline / Value Prop)**: Ringkas (`<= 8` kata), kontras sedang.
   - **Level 3 (Detail & CTA)**: Tanggal, harga/promo, handle, tombol CTA kapsul *solid* kontras tinggi.
3. **Grid, Safe Margin, & *Breathing Room***: Jaga safe margin **`6%–8%`**, alignment konsisten, ruang negatif **`25%–40%`**, maksimal **2 keluarga font** (`fonts/`), dan gunakan **Readability Scrim raster PNG** bila teks diletakkan di atas foto ramai.
4. **Palet `60-30-10`**: `60%` mood latar (solid + raster PNG gradient/texture), `30%` struktur pembingkai `SolidColor`, `10%` aksen & CTA `SolidColor`.
5. **Susunan Layer (Bawah ke Atas)**:
   `Backdrop & Atmosphere` $\rightarrow$ `Depth Shapes & Framing` $\rightarrow$ `Product Visual (Smart Object)` (+ raster ground shadow) $\rightarrow$ `Readability Scrim` $\rightarrow$ `Typography & CTA` $\rightarrow$ `Foreground Polish & Badges`. Slot warna editable memakai `[COLOR] ... (Double-Click Box)` (`.colorLabel = "orange"`).

---

## Audit 2 Detik
Render preview `.png` dan periksa via `read_file`:
- Fokus utama & CTA langsung jelas dalam 2 detik?
- Kontras teks tinggi dan bebas tabrakan ornamen/margin?
- Bebas Vector Gradient & Stencil `Text Effect` bila targetnya kompatibel Canva?
