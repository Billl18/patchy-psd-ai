---
name: template-mockup
description: >-
  Universal workflow for creating realistic PSD mockup templates from any product
  or scene image using Patchy Smart Objects, pixel-accurate boundary detection,
  geometric curvature analysis, unwrapped canvas aspect-ratio calculation,
  4x4 Bezier Mesh Warp / safe Displace, and authentic lighting/texture.
---

# Template Mockup Skill

Gunakan skill ini setiap kali user meminta pembuatan **template mockup PSD** dari foto/gambar objek apa pun (kemasan, botol, cup, kaleng, kaos, selimut, bantal, buku, box, layar, dll.).

> **Prinsip Utama**:
> 1. Jangan pernah menebak koordinat batas secara kasar atau menempel `quad` datar sebelum menganalisis geometri 3D objek.
> 2. **Dilarang hardcode rasio kanvas Smart Object (`1:1`)**: ukuran kanvas editable desain wajib dihitung dari rasio bentangan aktual (*unwrapped dimensions*) objek.
> 3. **Wajib** pastikan Smart Object memiliki *bleed* penuh di keempat sisi melampaui siluet aktual objek (termasuk pada gelombang/lekukan kuartil, bukan hanya titik tengah) agar lengkungan tidak berhenti prematur dan tidak muncul celah putih di tepi.

---

## Engine Wajib (Tanpa Compile C++ Manual!)

**Langsung jalankan via Runner CLI lintas platform** yang mendukung `layer.warp`, `layer.getWarp`, dan `patchy.filters.displace`:
- **Eksekusi langsung via Runner CLI**:
  ```bash
  python scripts/run_patchy.py <script.js>
  ```
  (atau `python3 scripts/run_patchy.py <script.js>` di Linux). Otomatis memakai binary prebuilt `bin/patchy/AppRun` (Linux) atau `Patchy-src/build/opt-dev/patchy.exe` (Windows) dengan flag `--headless --run-script ... --script-output ...`.
- Jika memakai MCP `patchy` di desktop lokal, pastikan menunjuk ke build terbaru (`Patchy-src/build/opt-dev/patchy-mcp.exe`).
- **Dilarang** meng-compile ulang C++ (`cmake`/`ninja`) di tengah sesi tugas AI, dan **dilarang** memakai `transform({ quad })` datar untuk permukaan yang melengkung.

---

## Fase 1 — Deteksi Batas Piksel, Proporsi Kanvas, & Analisis Geometri (WAJIB Sebelum Eksekusi)

Buka gambar sumber, inspeksi secara visual dengan `read_file`, lalu lakukan **deteksi tepi piksel aktual** (scanline gradien kontras / profil warna tepi) — bukan sekadar kira-kira koordinat mata.

### 1. Deteksi Batas Piksel Presisi (Anti-Gap & Anti-Overlap)
Untuk setiap zona desain pada gambar:
- Ukur posisi tepi kiri, kanan, atas, dan bawah objek menggunakan **sampling gradien piksel / segmentasi warna** di beberapa titik sepanjang sumbu objek (termasuk kuartil `t = 0.2, 0.5, 0.8` agar gelombang lokal tidak terlewat).
- Verifikasi akurasi deteksi batas dengan menggambar **wireframe 1 px kontras tinggi** di atas foto sumber ke `preview/` sebelum membuat mask atau mesh. Jangan hanya mengandalkan overlay warna transparan 40–50% karena overlay transparan mudah menyamarkan kesalahan batas 5–15 px.
- Pastikan deteksi oklusi latar depan (tangan, cipratan, tali, kerah, daun, dll.) menggunakan ambang warna/luminansi yang bersih dengan transisi anti-aliased tanpa halo gelap atau terpotong.

### 2. Perhitungan Ukuran Kanvas Editable Smart Object (Anti-Hardcode `1:1`)
**Dilarang keras meng-hardcode ukuran kanvas Smart Object `1:1` (mis. `1200×1200` atau `1500×1500`) tanpa menghitung bentuk objek!**
Hitung ukuran kanvas Smart Object `(W_so, H_so)` langsung dari dimensi bentangan aktual zona desain:
- **Permukaan Datar / Perspektif**: Hitung lebar dan tinggi terrektifikasi dari sisi-sisi batas objek.
- **Silinder / Kerucut**: Lebar tampak depan $W_{\text{front}}$ mewakili setengah keliling $\approx \frac{\pi}{2} W_{\text{front}} \approx 1.57 \, W_{\text{front}}$, sedangkan tinggi bentangan mengikuti panjang sumbu lokal $H_{\text{axis}}$.
- **Kain / Permukaan Bergelombang**: Ukur panjang kurva bentangan horizontal ($W_{\text{arc}}$, menjumlahkan panjang segmen kurva tepi melengkung) dan panjang bentangan vertikal ($H_{\text{arc}}$).
- Tetapkan rasio kanvas Smart Object `W_so : H_so = W_arc : H_arc`, lalu skalakan ke resolusi kerja yang nyaman & tajam (sisi terpanjang `1800–2400 px`):
  - Jika objek lebih lebar (`W_arc > H_arc`) → kanvas Smart Object **landscape** (`W_so > H_so`).
  - Jika objek lebih tinggi (`H_arc > W_arc`) → kanvas Smart Object **portrait** (`H_so > W_so`).
  - Hanya gunakan `1:1` jika rasio bentangan aktual objek memang $\approx 1:1$ (`0.95 <= W_arc / H_arc <= 1.05`).

### 3. Klasifikasi Topologi & Strategi Deformasi Lintas-Aplikasi
Tentukan tipe permukaan 3D objek:
- **Planar / Datar Miring** (kartu nama, poster, bingkai, layar HP, sisi kotak rata):
  - Semua tepi lurus secara perspektif → gunakan `layer.transform({ quad })`.
- **Silinder / Kerucut (Cylindrical / Conical)** (gelas, cup, botol, kaleng, mug, tumbler, pipa, gulungan):
  - Wajib gunakan **4×4 Bezier Mesh Warp** (`layer.warp({ points, uOrder: 4, vOrder: 4, normalized: true })`), **BUKAN** `quad` datar.
- **Sferis / Melengkung Ganda (Spherical / Double-Curved)** (bola, kubah, helm, vas bulat, kemasan pouch cembung):
  - Gunakan mesh Bezier 4×4 custom (`points`) di mana titik kontrol interior melengkung keluar mengikuti kontur kedua sumbu.
- **Organik / Kain / Berlipat (Draped / Wrinkled)** (kaos, hoodie, selimut, bantal, tote bag, tirai, bendera):
  - **Aturan Kritis Kompatibilitas & Anti-Glitch (`Displace` vs `warpCustom`)**:
    - Patchy mengeksekusi Smart Filter `Displace (StretchToFit)` di ruang **dokumen penuh (`docW × docH`)**, sedangkan Adobe Photoshop mengeksekusinya di ruang **Smart Object** (serta `DspFalis` di Patchy menyimpan path teks mentah).
    - **Jika objek hanya menempati sebagian kanvas foto** (`objW < 0.85 * docW` atau `objH < 0.85 * docH`): **JANGAN gunakan Smart Filter `Displace` eksternal berbasis map dokumen penuh**, karena saat dibuka/diedit di Photoshop peta akan terkompresi `docW / objW` kali lipat dan memicu **glitch / sobekan horizontal (Jacobian fold-over)** pada gambar/ilustrasi! Untuk kasus ini, gunakan **4×4 Bezier Mesh Warp (`warpCustom`)** yang presisi (100% kompatibel identik di Patchy & Photoshop) untuk mengikuti lengkungan makro kain + *bleed* penuh + blending pencahayaan & tekstur kain (`multiply`).
    - **Jika objek memenuhi kanvas penuh** (`objW >= 0.85 * docW` dan `objH >= 0.85 * docH`) dan memakai `Displace`, wajib penuhi **3 Syarat Anti-Glitch**:
      1. **Smoothing Tinggi**: Haluskan peta displacement (`sigma >= 20 px` pada resolusi 2K) + *soft-clipping* (`tanh`) agar tidak ada tebing gradien tajam.
      2. **Jacobian Slope Guard**: Verifikasi secara matematis $\frac{1.28 \times S}{128} \cdot \max(|\partial_x D| + |\partial_y D|) \le 0.30$ sehingga mustahil terjadi lipat-balik/sobekan.
      3. **Perimeter Bleed Penuh**: Tambahkan `bleed >= 1.28 * S + 16 px` di **keempat sisi**.
- **Multi-Bidang / Lipatan Tajam** (halaman buku terbuka, brosur lipat, sudut kemasan):
  - Pisahkan menjadi beberapa Smart Object per bidang (atau linked Smart Object berbagi sumber yang sama), masing-masing dengan arah lengkungannya sendiri.

### 4. Analisis Arah Lengkungan & Polaritas Kamera (CRITICAL)
Tentukan arah lengkungan garis desain dengan membaca petunjuk visual objek:
- **Elips Atas Terlihat (Kamera melihat dari ATAS objek)** → garis horizontal pada badan objek melengkung **KE BAWAH di bagian tengah** (kurva U / tersenyum relatif terhadap sumbu atas lokal objek).
- **Elips Bawah Terlihat / Sisi Bawah Mendongak (Kamera melihat dari BAWAH objek)** → bagian tengah melengkung **KE ATAS** (kurva ∩ / cemberut).
- **Sejajar Mata (Eye-level)** → tepi atas/bawah tampak lurus (`sag ≈ 0`), namun untuk objek silinder tetap terapkan *foreshortening* horizontal pada kolom kontrol dalam.
- **Gelombang / Drape Kain Asimetris** → ukur apakah kurva tepi atas atau bawah memiliki titik puncak/lembah di luar titik tengah (`t = 0.25` atau `0.75`). Pastikan kurva Bezier luar selalu berada **di luar seluruh kontur tepi** (dengan *bleed* cukup pada sudut + `rowSag` yang tidak menarik kurva masuk ke dalam mask pada kuartil `t = 0.2..0.8`), lalu biarkan Layer Mask memotong kontur gelombang secara persisi!

### 5. Rumus Umum 4×4 Bezier Mesh Presisi (Anti-"Melengkungnya Kecepetan" & Anti-Celah Tepi!)
1. Tentukan 6 titik terukur dari deteksi tepi piksel: `TL, TM, TR` (tepi atas) dan `BL, BM, BR` (tepi bawah), serta titik kontrol samping `L_1/3, L_2/3, R_1/3, R_2/3` bila sisi kiri/kanan melengkung.
2. Tambahkan **bleed keluar di keempat sisi** (`bleedLeft, bleedRight, bleedTop, bleedBot`) agar Smart Object dipastikan melampaui batas siluet di seluruh keliling `t = 0..1` sebelum dipotong bersih oleh Layer Mask.
3. Hitung vektor *sag* atas & bawah:
   - $\vec{s}_{\text{top}} = \text{TM} - \frac{\text{TL}+\text{TR}}{2}$, $\quad \vec{s}_{\text{bot}} = \text{BM} - \frac{\text{BL}+\text{BR}}{2}$
   - Geser kedua titik kontrol tengah sebesar $\frac{4}{3}\,\vec{s}$ (karena titik tengah Bezier kubik adalah $0.75 \times$ pergeseran handle), sambil mengecek bahwa kurva tidak masuk ke dalam siluet di sekitar $t = 0.2$ atau $0.8$.
4. Untuk setiap baris $j = 0..3$ ($v = j / 3$):
   - $P_{0,j} = L(v)$, $\quad P_{3,j} = R(v)$
   - $P_{1,j} = \text{lerp}(L(v), R(v), \text{edgeInset}) + \vec{h}(v)$
   - $P_{2,j} = \text{lerp}(L(v), R(v), 1 - \text{edgeInset}) + \vec{h}(v)$
   - **Nilai `edgeInset` berdasarkan topologi**:
     - Untuk **silinder/kerucut**: `edgeInset = 0.06–0.10` (menciptakan *foreshortening* 3D menuju siluet tanpa menjepit 10% area tepi menjadi nol piksel).
     - Untuk **permukaan kain/datar bergelombang (non-silinder)**: `edgeInset = 1/3` (`0.3333`) agar distribusi horizontal tetap seragam tanpa distorsi silinder palsu.
5. Tempatkan Smart Object pada bounding box `[minX, minY, boxW, boxH]` yang melingkupi 16 titik tersebut, lalu panggil:
   `so.warp({ points: normalizedPoints, uOrder: 4, vOrder: 4, normalized: true })`.

### 6. Oklusi, Smart Object, & Material Pencahayaan
- **Smart Object di Paling Atas**: Seluruh Smart Object editable wajib ditaruh di **paling atas layer stack** dengan nama layer/group **Bahasa Inggris**.
- **Oklusi via Layer Mask**: Elemen latar depan yang melintas di depan zona desain ditangani dengan **Layer Mask presisi** pada Smart Object agar elemen penghalang tetap tampil di depan tanpa memindahkan Smart Object ke bawah.
- **Material & Tekstur**:
  - Permukaan terang/putih matte → `blendMode: "multiply"` (`88%–95%` opacity) dengan background `#FFFFFF` pada Smart Object agar serat tekstur, highlight lembut, dan bayangan objek menyatu otomatis.
  - Permukaan gelap/mengilap → kombinasikan blending yang mempertahankan highlight dan shadow tanpa menenggelamkan desain.

---

## Fase 2 — Verifikasi Visual Wajib (Anti-Flat, Anti-Empty-Gap, & Anti-Glitch)

1. **Uji Wajib dengan Grid Full-Bleed (`0%..100%`) + Gambar Tes Penuh**:
   - **Sebelum** merilis PSD final, uji mesh dan mask menggunakan desain uji *full-bleed* (`0..100%` kanvas Smart Object) berisi grid horizontal/vertikal + border tepi + konten detail (teks lebar / ilustrasi penuh).
   - Render preview ke folder projek output (atau scratch saat uji coba) dan periksa dengan `read_file`:
     - [ ] **Rasio Kanvas Akurat**: Ukuran Smart Object sesuai rasio bentangan aktual objek (bukan dipaksa `1:1`).
     - [ ] **Zero White/Empty Gap**: Seluruh keliling tepi (atas, bawah, kiri, kanan, termasuk lekukan gelombang) tertutup penuh 100% oleh area desain tanpa celah putih/kosong.
     - [ ] **No Premature Pinch & No Glitch**: Tidak ada lipatan balik, sobekan horizontal/tangga, atau kompresi mendadak sebelum batas siluet.
     - [ ] **Curvature Match & Clean Mask**: Arah lengkungan mengikuti elips/drape objek dan mask tepi/oklusi bersih tanpa halo.
2. **Pasang Desain Placeholder Final & Verifikasi Ulang**:
   - Setelah uji *full-bleed* lolos 100%, pasang isi Smart Object placeholder yang rapi (desain ditaruh dalam margin aman dari area *bleed*), render ulang preview ke folder projek output, dan periksa bahwa tekstur, shadow, dan pencahayaan tampak asli.

---

## Fase 3 — Penyimpanan Output

- Ikuti aturan pada `aturan.md`:
  - Simpan file `.psd` final dan preview-nya langsung ke `output/<Angka3digit>_Template Mockup_<Judul Project>/` dengan nomor urut global 3 digit (kecuali user meminta lokasi lain saat memberi perintah).
  - Jangan membuat file `.zip` dan bersihkan file sementara yang tidak diperlukan di folder output final.
