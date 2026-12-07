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
  $\rightarrow$ Baca & patuhi `aturan.md` dan **`skill/text_effect.md`** *(wajib 4K menyeluruh + Smart Object 1:1 4K + label atas `"Text Effect | PSD file"` & bawah `"Editable Text Effect"`, kecuali user minta lain)*.
- **Mockup** (kaos, hoodie, selimut, banner, kemasan, botol, mug, poster, objek bersudut/beroklusi):
  $\rightarrow$ Baca & patuhi `aturan.md` dan **`skill/template_mockup.md`** *(wajib **1 file `.psd` final 2K** rasio asli tanpa `displacement.psd`, Smart Object menyeluruh seluruh permukaan objek, analisa medan relief/gelombang nyata, `4×4` dinamis / Linked Multi-Zone Warp, oklusi masker depan, & loop uji grid)*.
- **Desain Grafis & Layouting** (poster, feed Instagram, story, banner web/promo, flyer, thumbnail, carousel, layout eye-catching):
  $\rightarrow$ Baca & patuhi `aturan.md` dan **`skill/graphic_design.md`**.
- **Tugas desain PSD lainnya**:
  $\rightarrow$ Baca & patuhi `aturan.md`.

## 3. Font & Kompatibilitas Photopea
- Engine Patchy di repo ini sudah memiliki fix native `TySh` (`psd_text_write.cpp`) sehingga layer teks langsung bersih dan bisa diedit di **Photopea** maupun Photoshop.
- Di container Linux, bundel 34 font OFL di `fonts/` (`Montserrat`, `Orbitron`, `Caveat Brush`, `Faster One`, `Fruktur`, `Knewave`, `Leckerli One`, `Oi`, `Permanent Marker`, `Press Start 2P`, `Rubik Glitch`) otomatis diinstall ke fontconfig agar metrik teks stabil. Cek juga `fc-list` bila butuh keluarga font sistem lainnya.

## 4. Aturan Output, Unattended Mode, & Verifikasi
- **Anti-Confirmation / Scheduled Tasks Safety**:
  - **DILARANG keras menjalankan `python3 -c "..."`, `bash -c "..."`, `eval`, atau one-liner shell inline** (terutama untuk membuat ZIP atau mengedit file), karena pola tersebut memicu dialog *"flagged as potentially unsafe"* dan menghentikan tugas terjadwal otomatis!
  - Selalu tulis file `.js` terlebih dahulu lalu jalankan `python3 scripts/run_patchy.py scratch/job.js`.
  - Pastikan output akhir selalu bersih (**1 file `.psd` matang + gambar preview**, tanpa file map eksternal `displacement.psd` maupun file bantu `scratch/`). Jangan membuat `.zip` kecuali chat membutuhkan; jika butuh `.zip`, panggil script bersih `python3 scripts/pack_output.py <folder_output>`.
- Semua nama layer dan group wajib dalam **Bahasa Inggris**.
- Selalu render preview `.png` / `.jpg` dan inspeksi secara visual sebelum melaporkan selesai.
