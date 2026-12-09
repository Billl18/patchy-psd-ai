# Patchy PSD Designer — Engine & Skills Workspace

Repository ini adalah **Mesin (Patchy Headless Engine) + Kumpulan Keahlian Desain (Skills)** siap pakai untuk produksi `.psd` yang kompatibel penuh dengan **Adobe Photoshop dan Photopea**.

> **Fleksibilitas Produksi (User Prompt Always Wins)**:
> Repo ini sengaja berperan murni sebagai **mesin dan skill**. Arahan topik, asal gambar referensi (folder mana pun, lampiran chat, URL, atau generate), aturan penjadwalan 24 jam, ukuran khusus, hingga cara/lokasi pengiriman hasil yang diberikan oleh user di prompt **selalu menjadi prioritas utama** dan mengalahkan aturan default workspace jika ada yang berbeda.

## 1. Aturan Eksekusi Kritis (JANGAN COMPILE C++)
- **DILARANG meng-compile C++ (`cmake` / `ninja`)** di dalam sesi tugas! Compile membutuhkan 20+ menit.
- Selalu jalankan script `.js` Patchy melalui wrapper lintas-platform:
  ```bash
  python3 scripts/run_patchy.py scratch/my_job.js
  ```
  (atau `python scripts/run_patchy.py ...` di Windows).
- Wrapper ini otomatis memasang font di `fonts/`, mengunduh binary Linux prebuilt (`bin/patchy/AppRun`) dari GitHub Releases (`linux-latest`) bila belum ada, mengatur `QT_QPA_PLATFORM=offscreen`, menjalankan Patchy, dan memverifikasi `[done]`.

## 2. Routing Skill Wajib (Baca Dulu Sebelum Coding!)
Setiap permintaan user **wajib** dirutekan ke skill yang sesuai sebelum menulis kode:
- **Text Effect** (efek teks 3D, metallic, neon, chrome, komik, gold, dll.):
  $\rightarrow$ Baca & patuhi `aturan.md` dan **`skill/text_effect.md`**.
- **Mockup** (kaos, hoodie, selimut, banner, kemasan, botol, mug, poster, objek bersudut/beroklusi):
  $\rightarrow$ Baca & patuhi `aturan.md` dan **`skill/template_mockup.md`** *(wajib **1 file `.psd` final** tanpa `displacement.psd`, Smart Object menyeluruh seluruh permukaan objek, analisa medan relief/gelombang nyata, `4×4` dinamis / Linked Multi-Zone Warp, oklusi masker depan, & loop uji grid)*.
- **Desain Grafis & Layouting** (poster, feed Instagram, story, banner web/promo, flyer, thumbnail, carousel, layout eye-catching):
  $\rightarrow$ Baca & patuhi `aturan.md` dan **`skill/graphic_design.md`** *(100% Canva-compatible: pakai Native Text Layer untuk headline tanpa `Text Effect` stencil `Subtract`/`Lighten`/`Linked SO`, dan wajib `SolidColor` pada semua Vector Shape — dilarang Gradient Shape agar tidak jadi hitam saat di-upload ke Canva)*.
- **Tugas desain PSD lainnya**:
  $\rightarrow$ Baca & patuhi `aturan.md`.

## 3. Font & Kompatibilitas Photopea
- Engine Patchy di repo ini sudah memiliki fix native `TySh` (`psd_text_write.cpp`) sehingga layer teks langsung bersih dan bisa diedit di **Photopea** maupun Photoshop.
- Di container Linux, bundel 34 font OFL di `fonts/` (`Montserrat`, `Orbitron`, `Caveat Brush`, `Faster One`, `Fruktur`, `Knewave`, `Leckerli One`, `Oi`, `Permanent Marker`, `Press Start 2P`, `Rubik Glitch`) otomatis diinstall ke fontconfig agar metrik teks stabil. Cek juga `fc-list` bila butuh keluarga font sistem lainnya.

## 4. Aturan Output, Unattended Mode, & Verifikasi
- **Anti-Confirmation / Scheduled Tasks Safety**:
  - **DILARANG keras menjalankan `python3 -c "..."`, `bash -c "..."`, `eval`, atau one-liner shell inline** (terutama untuk membuat ZIP atau mengedit file), karena pola tersebut memicu dialog *"flagged as potentially unsafe"* dan menghentikan tugas terjadwal otomatis!
  - Selalu tulis file `.js` terlebih dahulu lalu jalankan `python3 scripts/run_patchy.py scratch/job.js` (JANGAN jalankan perintah multi-baris, `cp`/`mv`, atau chaining `&&`/`;`!).
  - Pastikan output akhir selalu bersih (**1 file `.psd` matang + gambar preview**, tanpa file map eksternal `displacement.psd` maupun file bantu `scratch/`). Kemas ke **1 file `.zip`** menggunakan `python3 scripts/pack_output.py <folder_output>` — di dalam `.zip` langsung berisi folder **`File Asli/`** (`.psd`) dan **`Thumbnail/`** (`.png`) tanpa folder pembungkus ekstra!
- Semua nama layer dan group wajib dalam **Bahasa Inggris**.
- **UX Ganti Warna Wajib Mudah & Anti-Jebakan**: Setiap layer warna yang boleh diubah user wajib memakai awalan `[COLOR] ... (Double-Click Box)`, diset `layer.colorLabel = "orange"`, memakai `SolidColor` bila warnanya solid (bukan gradasi putih-ke-putih!), diletakkan di **baris paling atas** grupnya (di atas `[AUTO] Stencil Mask`), struktur grup maksimal dangkal, dan **DILARANG** membuat layer mati `[OPTIONAL COLOR] (blendMode: "color", visible: false)`.
- Selalu render preview `.png` / `.jpg` dan inspeksi secara visual sebelum melaporkan selesai. Saat menyerahkan hasil `.zip`, unggah ke **`Psd Maker Gemini Web App / Hasil PSD / <Hari>, DD-MM-YYYY/`** (auto-create jika belum ada) **DAN** kirimkan `.zip` tersebut di chat beserta **panduan singkat 2 baris** tentang cara edit teks (`[DOUBLE-CLICK] EDIT TEXT HERE`) dan cara cepat ubah semua warna (filter `Name: [COLOR]` -> klik 2× kotak oranye).

## 5. Aturan Google Drive Otonom (Auto-Create Tanpa Duplikat)
Jika task memakai alur antrean Google Drive **`Psd Maker Gemini Web App`**:
1. Cari folder bernama **`Psd Maker Gemini Web App`** di Google Drive akun yang aktif. Jika **belum ada**, buat dulu; jika **sudah ada**, langsung gunakan (**JANGAN** buat folder duplikat).
2. Di dalam **`Psd Maker Gemini Web App`**, pastikan tersedia tepat 5 subfolder berikut (cek dulu masing-masing: **buat otomatis hanya yang belum ada**, kalau sudah ada **jangan dibuat ulang**):
   - `Text Effect`
   - `Mockup`
   - `Desain`
   - `Hasil PSD` *(tujuan upload `.zip` hasil akhir ke dalam folder tanggal WIB `<Hari>, DD-MM-YYYY`!)*
   - `Sudah Di Eksekusi`
3. Setelah kelima subfolder dipastikan ada, periksa antrean FIFO di `Text Effect`, `Mockup`, dan `Desain`. Bila ketiga folder antrean masih kosong, laporkan ke user bahwa struktur folder Drive sudah siap diisi gambar referensi lalu hentikan task dengan rapi.
