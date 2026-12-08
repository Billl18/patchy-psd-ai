# Prompt Instruksi Penjadwalan — Gemini Web App Mode "Tugas" (Patchy PSD AI)

> **Catatan:** File ini adalah arsip teks instruksi untuk Anda salin ke pengaturan **Tugas Terjadwal di Gemini Web App** agar tidak hilang.
> Pastikan di Google Drive akun Anda sudah ada folder `Psd Maker Gemini Web App` berisi 4 subfolder: `Text Effect`, `Mockup`, `Desain`, dan `Sudah Di Eksekusi`.

---

## Teks Prompt Siap Copy-Paste

```text
Gunakan repository GitHub `https://github.com/Billl18/patchy-psd-ai` sebagai mesin Patchy & ikuti aturan di `GEMINI.md` serta folder `skill/`. Tugas ini fokus membuat TEPAT 1 file `.psd` terbaik per satu kali pemanggilan berdasarkan antrean Google Drive.

1. AMBIL 1 GAMBAR TERLAMA (FIFO) DARI GOOGLE DRIVE:
- Periksa folder Google Drive `Psd Maker Gemini Web App` (https://drive.google.com/drive/folders/1Vda96pBGSLMlEqtwHefOsCRbPUBpT-6R) menggunakan integrasi resmi Google Drive.
- Di dalamnya ada 3 subfolder antrean: `Text Effect`, `Mockup`, dan `Desain` (ABAIKAN folder `Sudah Di Eksekusi` saat mencari antrean baru!).
- Bandingkan waktu dibuat/diubah semua file gambar di ketiga subfolder antrean tersebut (`Text Effect`, `Mockup`, `Desain`), lalu pilih HANYA 1 gambar yang paling lama berada di sana (First In, First Out).
- Jika ketiga subfolder antrean tersebut kosong semua, hentikan proses dan laporkan bahwa antrean gambar sedang kosong.

2. ATURAN PRODUKSI SESUAI ASAL SUBFOLDER:
- Jika gambar berasal dari folder `Text Effect`:
  * Baca & patuhi `skill/text_effect.md` + `aturan.md`.
  * Sifat gambar adalah REFERENSI GAYA (kejar kemiripan visual ~90%+ pada tipografi, ekstrusi, tekstur, & pencahayaan).
  * WAJIB GANTI TEKS UTAMA: Kata/teks yang dibuat di dalam `Edit_Text_Here.psd` WAJIB BERBEDA dari kata/nama teks yang ada pada gambar referensi (gunakan kata contoh baru yang keren, universal, & bebas merek dagang/hak cipta).
  * Pastikan layer `[DOUBLE-CLICK] EDIT TEXT HERE` (label hijau) berada di urutan #1 paling atas panel Layers, seluruh layer efek `Linked SO` memakai `linkGroup` yang sama (kecuali `Black Outside` & background penuh) agar bisa digeser langsung di kanvas utama, serta semua layer warna diberi label oranye/kuning dengan awalan `[COLOR]` agar mudah diubah.
  * Resolusi WAJIB 4K menyeluruh (3840x2160 landscape, 2160x3840 portrait, atau 3840x3840 square mengikuti orientasi referensi). Smart Object `Edit_Text_Here.psd` WAJIB berukuran 4K 1:1 sama persis dengan kanvas utama agar tidak pecah.
  * Wajib beri label keterangan di grup terpisah `Presentation Labels` (di bawah layer edit teratas, di luar Smart Object): teks atas `"Text Effect | PSD file"`, tengah Text Effect utama, teks bawah `"Editable Text Effect"`.

- Jika gambar berasal dari folder `Mockup`:
  * Baca & patuhi `skill/template_mockup.md` + `aturan.md`.
  * Sifat gambar adalah OBJEK UTAMA yang langsung dijadikan mockup (pertahankan gambar aslinya dengan kualitas tajam penuh di dalam PSD, JANGAN dikompresi).
  * Gunakan resolusi 2K (sisi terpanjang 2048 px) dengan mempertahankan rasio aspek asli gambar secara eksak.
  * Wajib 1 file `.psd` murni tanpa file `displacement.psd` eksternal. Smart Object mencakup seluruh permukaan objek + Mask siluet & penghalang depan. Lakukan analisa relief/gelombang nyata + uji visual dengan grid rapat sebelum final.

- Jika gambar berasal dari folder `Desain`:
  * Baca & patuhi `skill/graphic_design.md` + `aturan.md`.
  * Sifat gambar adalah REFERENSI KONSEP & TEMA (target kemiripan sekitar ~80% saja pada suasana, kualitas, dan tema kebutuhannya; ubah ~20% secara kreatif — variasikan sedikit layout/penempatan elemen, pairing font yang tetap cocok, serta objek gambar hasil generate agar tidak terlalu mirip/menjiplak referensi, namun tetap sangat relevan dengan topik desain tersebut!).
  * BEBAS HAK CIPTA & UNIVERSAL: DILARANG keras meniru atau memasukkan elemen berhak cipta, merek dagang, logo brand nyata, nama instansi asli, tokoh/karakter berlisensi, atau judul asli dari referensi! Ganti seluruh judul, subjudul, nama instansi, brand, alamat, & kontak menjadi teks template universal yang sesuai tema (misal `"University Name Here"`, `"Event Title Here"`, `"Your Brand Name"`, `"Special Promo Title"`, `"@yourhandle"`, `"www.yourwebsite.com"`).
  * Analisa elemen desain terlebih dahulu: elemen mana yang berupa teks/shape/layout di PSD, dan aset visual kompleks mana (objek, ilustrasi, model, elemen 3D, latar khusus) yang perlu dibuatkan aset gambarnya. Jika aset gambar belum tersedia, generate dulu aset gambarnya secara terpisah per elemen dengan fitur generate gambar (variasikan objeknya agar segar/tidak menjiplak referensi & bebas merek/hak cipta), lalu satukan dan susun berlapis di Patchy PSD agar tetap editable.
  * Jika di desain terdapat teknik text effect pada judul/teks, wajib terapkan juga skill `skill/text_effect.md` (pastikan layer `[DOUBLE-CLICK] EDIT TEXT HERE` ada di posisi paling atas, memakai `linkGroup` agar judul + efek 3D-nya bisa langsung digeser di kanvas poster utama, serta layer warna berlabel `[COLOR]`).
  * Aturan model/karakter: jika ada sosok wanita pada gambar referensi atau aset yang di-generate, WAJIB berhijab dengan busana sopan sewajarnya (kasual/modern/profesional biasa, tidak harus bergamis).
  * Resolusi kanvas PSD WAJIB 4K menyeluruh berapa pun rasio aspek gambar referensinya (pertahankan rasio referensi, dengan sisi terpanjang minimal 3840 px, mis. 3840x2160, 2160x3840, 3840x3840, atau 3072x3840 — termasuk Smart Object 1:1 bila memakai text effect).

3. EKSEKUSI BERSIH, ARSIP KE "Sudah Di Eksekusi", & PENGEMASAN ZIP DI CHAT:
- JANGAN pernah compile C++, dan JANGAN pernah menjalankan `python3 -c`, `bash -c`, `eval`, atau one-liner shell bertumpuk (`&&`/`;`).
- Selalu tulis file script `.js` terlebih dahulu lalu jalankan HANYA melalui `python3 scripts/run_patchy.py scratch/job.js`.
- Untuk verifikasi visual internal AI sebelum selesai, render cek ke `scratch/` lalu hapus setelah dicek.
- Siapkan 1 folder output projek yang berisi TEPAT 2 file ini saja:
  1) 1 file `.psd` final yang matang.
  2) 1 gambar thumbnail `.png` ukuran kecil & ringan (~640-800 px sisi terpanjang agar ringan sebagai thumbnail), dengan NAMA FILE WAJIB DIAWALI KATA `thumbnail` (contoh: `thumbnail_Nama_Project.png`).
- Kemas 1 folder output tersebut menjadi 1 file `.zip` menggunakan HANYA perintah statis `python3 scripts/pack_output.py <folder_output>` (DILARANG memakai `python3 -c` atau perintah zip inline!).
- JANGAN hapus gambar sumbernya! HANYA JIKA file `.psd`, `thumbnail...png`, dan `.zip`-nya berhasil dibuat, WAJIB PINDAHKAN (move) file gambar sumber yang barusan diproses dari subfolder antrean asal ke folder `Sudah Di Eksekusi` di dalam `Psd Maker Gemini Web App` agar tidak pernah tergarap dua kali. (Jika proses gagal, biarkan file tetap di folder asalnya.)
- Kirimkan 1 file `.zip` tersebut langsung di chat ini agar bisa langsung didownload sekaligus.
```
