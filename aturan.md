# Aturan & Panduan Workspace Patchy PSD Designer (Engine & Skills)

> Dokumen ini menjelaskan struktur repo, kemampuan mesin **Patchy CLI**, dan standar UX global lintas kategori.
> **Prinsip Utama**: Arahan khusus user di prompt (*sumber bahan, tema, dimensi, atau lokasi pengiriman*) selalu mengalahkan pengaturan default di dokumen ini.

---

## 1. Struktur Folder Workspace
- `bin/` — Binary Linux prebuilt (`bin/patchy/AppRun`, otomatis diunduh oleh `scripts/setup_linux.sh` dari GitHub Releases `linux-latest` — tidak di-commit ke git).
- `fonts/` — Bundel 34 font open-source (OFL): `Montserrat`, `Orbitron`, `Caveat Brush`, `Faster One`, `Fruktur`, `Knewave`, `Leckerli One`, `Oi`, `Permanent Marker`, `Press Start 2P`, `Rubik Glitch`. Otomatis terpasang ke fontconfig Linux lewat `scripts/run_patchy.py`.
- `scripts/` — Runner & utilitas statis:
  - `scripts/run_patchy.py` — Eksekutor `.js` headless lintas-platform (`Windows` & `Linux`).
  - `scripts/text_effect_kit.js` — Toolkit modular `TEKit` berbasis native Layer Style (`lfx2`) untuk `Text Effect`.
  - `scripts/verify_mockup_coverage.py` — Overlay inspeksi coverage piksel mask & warp untuk `Mockup`.
  - `scripts/make_comparison.py` — Generator perbandingan 1 frame (`Referensi` vs `Hasil PSD`).
  - `scripts/pack_output.py` — Pengemas `.zip` (`File Asli/` tepat 1 file + `Thumbnail/`).
- `Patchy-src/` — *Source code* C++ Patchy. **Jangan compile ulang di dalam sesi tugas AI**; build Linux otomatis diurus GitHub Actions (`.github/workflows/build-linux.yml`).
- `skill/` — **Satu-satunya rumah aturan teknis** per kategori:
  - `skill/text_effect.md` — Template Text Effect 4K (`TEKit` native `lfx2`, Smart Object 1:1).
  - `skill/template_mockup.md` — Template Mockup 1 `.psd` murni (tanpa `displacement.psd`, `"Mockup Here"`, analisa gelombang & coverage QA).
  - `skill/graphic_design.md` — Desain Grafis & Layouting 4K (Canva-ready, hierarki `60-30-10`).
- `assets/` — Folder cadangan opsional untuk bahan gambar lokal.
- `output/` — Lokasi penyimpanan default (jika user tidak menunjuk Drive/folder khusus), berformat **`Angka3digit_ID Name_Judul Project`** dengan nomor urut global (`001`, `002`, `003`, ...) untuk `ID Name`: `Template Mockup`, `Template Text Effect`, atau `Design`.

---

## 2. Kemampuan Mesin & Target Kompatibilitas Software
- **Target Utama Penuh**: **Adobe Photoshop** & **Photopea**. Mesin Patchy mendukung penuh:
  - Native Editable Text (`TySh` fix untuk Photoshop & Photopea)
  - Smart Objects (`doc.addSmartObject`), Linked Duplicates (`layer.duplicate()` berbagi `source uuid`), & Group Linking (`linkGroup`)
  - Preset Warp & **4×4 Bezier Mesh Warp** penuh 16 titik (`layer.warp`, `layer.getWarp`)
  - Native Layer Styles (`lfx2` via `layer.setLayerStyle` + `fillOpacity`)
  - Blend modes lengkap (`normal`, `multiply`, `screen`, `overlay`, `soft-light`, dll.), Layer Mask, Group, Vector Shape, & Fill Layer.
- **Catatan Affinity Designer V3**: File `.psd` tetap dijaga terstruktur bersih dan kompatibel dibuka di Affinity, namun tidak perlu mengorbankan kualitas kurva `4×4` Bezier Warp pada Mockup demi perilaku render Smart Object pihak ketiga yang mengabaikan `warpCustom`. Aturan teknis spesifik Canva dan Photoshop berada di masing-masing file `skill/`.

---

## 3. Standar UX Layer Global (Lintas Semua Kategori PSD)
1. **Bahasa**: Semua nama layer dan group wajib dalam **Bahasa Inggris**.
2. **UX Ganti Warna (`[COLOR]`)**:
   - Layer warna yang dapat dikustomisasi user memakai penamaan **`[COLOR] ... (Double-Click Box)`** dengan `.colorLabel = "orange"`.
   - **DILARANG** membuat layer mati bertipe `[OPTIONAL COLOR] (blendMode: "color", visible: false)`.
3. **UX Controller Teratas (`[DOUBLE-CLICK]`)**:
   - Smart Object controller utama selalu diberi label hijau (`.colorLabel = "green"`), ditaruh di **baris #1 paling atas** root panel Layers (panggil `doc.moveLayers([masterSO], { parentId: null })` paling akhir sebelum `saveAs`), memakai `.opacity = 0` (`visible: true`, `blendMode: "normal"`).
   - **Perbedaan `linkGroup` antara Text Effect vs Mockup** *(jangan tertukar!)*:
     - Di **`Text Effect`**: **WAJIB** beri `linkGroup = 1` pada controller & semua slice/layer efek turunan agar user bisa menggeser posisi seluruh teks 3D secara serempak.
     - Di **`Mockup`**: **DILARANG** memberi `linkGroup` pada controller baris #1 agar posisi mockup ter-warp di bawah tetap terkunci pada foto produk.
4. **Inspeksi Visual Wajib**: Selalu render hasil preview `.png`/`.jpg` dan periksa dengan `read_file`, lalu bersihkan file uji di `scratch/` setelah perbandingan `make_comparison.py` selesai.
