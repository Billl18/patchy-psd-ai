#!/usr/bin/env python3
"""
Package deliverable files into a FLAT root-level ZIP (zero `File Asli/` or `Thumbnail/` subfolders)
ready for direct upload to bybill.my.id, Magnific, Adobe Stock, and Freepik:
  - PSD/PSB master: emits `<master_stem>.psd` + Magnific-ready `<master_stem>.jpg` (sRGB, 2000-10000px, >= 1.5MB, 300 PPI)
  - Multiple thumbnails: `<master_stem>.jpg`, `<master_stem>_02.jpg`, `<master_stem>_03.jpg`, ...
  - Validates PSD minimum size warning (`1.5 MB - 250 MB` for Magnific).
"""

from __future__ import annotations

import argparse
import math
import re
import struct
import sys
import tempfile
import zipfile
from pathlib import Path

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
MASTER_EXTS = {".psd", ".psb", ".mp4", ".ttf", ".otf", ".pdf", ".glb", ".stl", ".3mf", ".step", ".obj"}
SKIP_SUBSTRINGS = ("qa_sheet", "clip_audit", "preview_sheet", "comparison", "mask_check", "qa_coverage", ".opt.", "listing_info")

MIN_PSD_BYTES = 1_572_864      # 1.5 MB Magnific min
MAX_PSD_BYTES = 262_144_000    # 250 MB Magnific max
MIN_JPG_BYTES = 1_572_864      # 1.5 MB Magnific preview min
MAX_JPG_BYTES = 83_886_080     # 80 MB Magnific preview max


def should_skip(path: Path) -> bool:
    low = path.name.lower()
    if low.startswith(".") or low.endswith((".log", ".js", ".json", ".txt")):
        return True
    return any(tok in low for tok in SKIP_SUBSTRINGS)


def _srgb_icc_bytes() -> bytes | None:
    try:
        from PIL import ImageCms
        return ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    except Exception:
        return None


_UUID_RE = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.IGNORECASE)


def validate_psd_integrity(psd_path: Path) -> None:
    """
    Fail fast before packaging if a PSD/PSB has:
      1) any layer/group literally named '[object Object]', or
      2) any Smart Object controller (opacity == 0, 'place your design here' / 'double click to edit')
         whose SoLd/SoLE Idnt UUID has NO visible (opacity > 0) duplicated Smart Object clone.
    """
    with psd_path.open("rb") as f:
        hdr = f.read(26)
        if len(hdr) < 26:
            return
        sig, ver = struct.unpack(">4sH", hdr[:6])
        if sig != b"8BPS" or ver not in (1, 2):
            return
        is_psb = ver == 2
        len_fmt = ">Q" if is_psb else ">I"
        len_sz = 8 if is_psb else 4

        cm_len = struct.unpack(">I", f.read(4))[0]
        f.seek(cm_len, 1)
        ir_len = struct.unpack(">I", f.read(4))[0]
        f.seek(ir_len, 1)
        lm_len = struct.unpack(len_fmt, f.read(len_sz))[0]
        if lm_len < 6:
            return
        li_len = struct.unpack(len_fmt, f.read(len_sz))[0]
        if li_len < 2:
            return
        data = f.read(li_len)

    if len(data) < 2:
        return
    n_layers = abs(struct.unpack(">h", data[:2])[0])
    pos = 2
    bad_names: list[str] = []
    controllers: list[tuple[str, str | None]] = []
    visible_idnts: set[str] = set()

    for _ in range(n_layers):
        if pos + 18 > len(data):
            break
        nch = struct.unpack(">H", data[pos + 16 : pos + 18])[0]
        pos += 18 + nch * (10 if is_psb else 6)
        if pos + 16 > len(data):
            break
        _, _, opacity, _, _, _, extra_len = struct.unpack(">4s4sBBBBI", data[pos : pos + 16])
        pos += 16
        extra_end = min(len(data), pos + extra_len)
        if pos + 4 > extra_end:
            pos = extra_end
            continue
        mask_len = struct.unpack(">I", data[pos : pos + 4])[0]
        pos += 4 + mask_len
        if pos + 4 > extra_end:
            pos = extra_end
            continue
        br_len = struct.unpack(">I", data[pos : pos + 4])[0]
        pos += 4 + br_len
        if pos >= extra_end:
            pos = extra_end
            continue
        name_len = data[pos]
        pos += 1
        name = data[pos : pos + name_len].decode("latin1", "replace")
        pos += name_len + ((4 - ((name_len + 1) % 4)) % 4)

        luni_name = None
        so_idnt = None
        while pos + 12 <= extra_end:
            _, bkey, = struct.unpack(">4s4s", data[pos : pos + 8])
            if is_psb and bkey in (b"LMsk", b"Lr16", b"Lr32", b"Layr", b"Mt16", b"Mt32", b"Mtrn", b"Alph", b"FMsk", b"lnk2", b"FEid", b"FXid", b"PxSD"):
                if pos + 16 > extra_end:
                    break
                blen = struct.unpack(">Q", data[pos + 8 : pos + 16])[0]
                pos += 16
            else:
                blen = struct.unpack(">I", data[pos + 8 : pos + 12])[0]
                pos += 12
            bdata = data[pos : min(extra_end, pos + blen)]
            pos += blen + (blen & 1)
            if bkey == b"luni" and len(bdata) >= 4:
                ul = struct.unpack(">I", bdata[:4])[0]
                luni_name = bdata[4 : 4 + ul * 2].decode("utf-16-be", "replace").rstrip("\x00")
            elif bkey in (b"SoLd", b"SoLE") and so_idnt is None:
                uuids = _UUID_RE.findall(bdata.decode("utf-16-be", "ignore"))
                if not uuids:
                    uuids = _UUID_RE.findall(bdata.decode("latin1", "ignore"))
                if uuids:
                    so_idnt = uuids[0].lower()
        pos = extra_end

        dname = (luni_name or name).strip()
        if "[object Object]" in dname:
            bad_names.append(dname)
        if so_idnt is not None:
            low = dname.lower()
            is_ctrl = opacity == 0 and ("place your design here" in low or "double click to edit" in low)
            if is_ctrl:
                controllers.append((dname, so_idnt))
            elif opacity > 0:
                visible_idnts.add(so_idnt)

    errors: list[str] = []
    if bad_names:
        errors.append(
            f"Found {len(bad_names)} layer/group(s) named '[object Object]' — pass a string name instead of an object to addGroup/addLayer."
        )
    orphans = [f"{nm} (Idnt={uid})" for nm, uid in controllers if not uid or uid not in visible_idnts]
    if orphans:
        errors.append(
            "Unlinked Smart Object controller(s) detected (editing the controller will NOT update the mockup!): "
            + "; ".join(orphans)
            + ". Create the warped/placed layer via `controller.duplicate()`, NEVER call `doc.addSmartObject()` twice for the same surface!"
        )
    if errors:
        raise ValueError("PSD integrity check failed:\n- " + "\n- ".join(errors))
    if controllers:
        print(f"[ok] Smart Object link check passed: {len(controllers)}/{len(controllers)} controller(s) linked to visible clone(s).")


def _render_magnific_jpg(src_img_path: Path, dst_jpg_path: Path, ppi: int = 300) -> tuple[int, int, int]:
    """Convert any preview image into Magnific-compliant sRGB JPEG (2000-10000px, >=4MP, >=1.5MB)."""
    from PIL import Image

    with Image.open(src_img_path) as raw:
        if raw.mode in ("RGBA", "LA") or "transparency" in raw.info:
            rgba = raw.convert("RGBA")
            base = Image.new("RGB", rgba.size, (255, 255, 255))
            base.paste(rgba, mask=rgba.split()[3])
        else:
            base = raw.convert("RGB")

    w, h = base.size
    base_scale = max(1.0, 2048.0 / max(1, min(w, h)))
    max_side_cap = 9800.0 / max(1, max(w, h))
    max_mp_cap = math.sqrt(95_000_000.0 / max(1, w * h))
    base_scale = min(base_scale, max_side_cap, max_mp_cap)

    icc = _srgb_icc_bytes()
    final_w, final_h = w, h

    for mult, qual in ((1.0, 98), (1.35, 100), (1.75, 100), (2.25, 100)):
        scale = min(base_scale * mult, max_side_cap, max_mp_cap)
        nw = max(1, int(round(w * scale)))
        nh = max(1, int(round(h * scale)))
        im = base if (nw, nh) == (w, h) else base.resize((nw, nh), Image.Resampling.LANCZOS)
        save_kw = {"format": "JPEG", "quality": qual, "subsampling": 0, "dpi": (ppi, ppi)}
        if icc:
            save_kw["icc_profile"] = icc
        im.save(dst_jpg_path, **save_kw)
        final_w, final_h = nw, nh
        if dst_jpg_path.stat().st_size >= MIN_JPG_BYTES:
            break

    return final_w, final_h, dst_jpg_path.stat().st_size


def pack_folder(src_dir: Path, zip_path: Path, raw_thumbs: bool = False) -> list[str]:
    masters: list[Path] = []
    thumbs: list[Path] = []

    for item in sorted(src_dir.rglob("*")):
        if not item.is_file() or item.resolve() == zip_path.resolve() or should_skip(item):
            continue
        ext = item.suffix.lower()
        if item.parent.name.lower() == "thumbnail" or ext in IMAGE_EXTS:
            thumbs.append(item)
        elif ext in MASTER_EXTS:
            masters.append(item)

    if len(masters) != 1:
        names = [m.name for m in masters]
        raise ValueError(
            f"Folder output wajib berisi TEPAT 1 file master, ditemukan {len(masters)}: {names}"
        )
    if not thumbs:
        raise ValueError(f"Tidak ditemukan gambar thumbnail (.png/.jpg) di {src_dir}")

    m = masters[0]
    m_size = m.stat().st_size
    is_psd = m.suffix.lower() in {".psd", ".psb"}
    if is_psd:
        if m_size < MIN_PSD_BYTES:
            print(f"[warn] PSD size {m_size / 1024 / 1024:.2f} MB < 1.5 MB Magnific minimum!")
        elif m_size > MAX_PSD_BYTES:
            print(f"[warn] PSD size {m_size / 1024 / 1024:.1f} MB > 250 MB Magnific maximum!")
        validate_psd_integrity(m)

    entries: list[str] = []
    zip_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            comp_m = zipfile.ZIP_STORED if m.suffix.lower() == ".mp4" else zipfile.ZIP_DEFLATED
            zf.write(m, arcname=m.name, compress_type=comp_m)
            entries.append(m.name)

            for idx, t in enumerate(thumbs, start=1):
                if is_psd and not raw_thumbs:
                    arc_t = f"{m.stem}.jpg" if idx == 1 else f"{m.stem}_{idx:02d}.jpg"
                    tmp_jpg = td_p / arc_t
                    jw, jh, jb = _render_magnific_jpg(t, tmp_jpg, ppi=300)
                    if jb < MIN_JPG_BYTES:
                        print(f"[warn] JPG preview {arc_t} size {jb / 1024 / 1024:.2f} MB < 1.5 MB Magnific min!")
                    elif jb > MAX_JPG_BYTES:
                        print(f"[warn] JPG preview {arc_t} size {jb / 1024 / 1024:.2f} MB > 80 MB Magnific max!")
                    else:
                        print(f"[ok] Magnific preview JPG: {arc_t} ({jw}x{jh}px, {jb / 1024 / 1024:.2f} MB)")
                    zf.write(tmp_jpg, arcname=arc_t, compress_type=zipfile.ZIP_DEFLATED)
                    entries.append(arc_t)
                else:
                    arc_t = f"{m.stem}_{idx:02d}{t.suffix.lower()}" if len(thumbs) > 1 else f"{m.stem}{t.suffix.lower()}"
                    zf.write(t, arcname=arc_t, compress_type=zipfile.ZIP_DEFLATED)
                    entries.append(arc_t)

    return entries


def prepare_flat_files(src_dir: Path, raw_thumbs: bool = False) -> list[Path]:
    """Validate PSD & produce Magnific-ready <master_stem>.jpg beside <master_stem>.psd without creating a ZIP."""
    masters: list[Path] = []
    thumbs: list[Path] = []
    for item in sorted(src_dir.rglob("*")):
        if not item.is_file() or should_skip(item):
            continue
        ext = item.suffix.lower()
        if item.parent.name.lower() == "thumbnail" or ext in IMAGE_EXTS:
            thumbs.append(item)
        elif ext in MASTER_EXTS:
            masters.append(item)
    if len(masters) != 1:
        raise ValueError(f"Folder output wajib berisi TEPAT 1 file master, ditemukan {len(masters)}: {[m.name for m in masters]}")
    if not thumbs:
        raise ValueError(f"Tidak ditemukan gambar thumbnail (.png/.jpg) di {src_dir}")

    m = masters[0]
    m_size = m.stat().st_size
    is_psd = m.suffix.lower() in {".psd", ".psb"}
    if is_psd:
        if m_size < MIN_PSD_BYTES:
            print(f"[warn] PSD size {m_size / 1024 / 1024:.2f} MB < 1.5 MB Magnific minimum!")
        elif m_size > MAX_PSD_BYTES:
            print(f"[warn] PSD size {m_size / 1024 / 1024:.1f} MB > 250 MB Magnific maximum!")
        validate_psd_integrity(m)

    out_files: list[Path] = [m]
    for idx, t in enumerate(thumbs, start=1):
        if is_psd and not raw_thumbs:
            arc_t = f"{m.stem}.jpg" if idx == 1 else f"{m.stem}_{idx:02d}.jpg"
            dst = m.parent / arc_t
            jw, jh, jb = _render_magnific_jpg(t, dst, ppi=300)
            if jb < MIN_JPG_BYTES:
                print(f"[warn] JPG preview {arc_t} size {jb / 1024 / 1024:.2f} MB < 1.5 MB Magnific min!")
            elif jb > MAX_JPG_BYTES:
                print(f"[warn] JPG preview {arc_t} size {jb / 1024 / 1024:.2f} MB > 80 MB Magnific max!")
            else:
                print(f"[ok] Magnific preview JPG: {arc_t} ({jw}x{jh}px, {jb / 1024 / 1024:.2f} MB)")
            out_files.append(dst)
        else:
            out_files.append(t)
    return out_files


def main() -> int:
    parser = argparse.ArgumentParser(description="Package deliverable folder into flat ZIP (or validate flat files with --no-zip).")
    parser.add_argument("folder", help="Path to output folder containing master & thumbnail files.")
    parser.add_argument("--name", default=None, help="Optional output zip stem name (default: folder name).")
    parser.add_argument("--dest", default=None, help="Optional exact output .zip file path.")
    parser.add_argument("--raw-thumbs", action="store_true", help="Keep original PNG/JPG thumbnails without Magnific JPG conversion.")
    parser.add_argument("--no-zip", action="store_true", help="Prepare flat <stem>.psd + <stem>.jpg directly without creating a ZIP.")
    args = parser.parse_args()

    src_dir = Path(args.folder).resolve()
    if not src_dir.is_dir():
        print(f"[error] Folder not found: {src_dir}", file=sys.stderr)
        return 1

    if args.no_zip:
        try:
            out_files = prepare_flat_files(src_dir, raw_thumbs=args.raw_thumbs)
        except ValueError as exc:
            print(f"[error] {exc}", file=sys.stderr)
            return 1
        print("[ok] Flat deliverables ready (no ZIP):")
        for f in out_files:
            print(f"     - {f}")
        return 0

    if args.dest:
        zip_path = Path(args.dest).resolve()
    else:
        stem = args.name.strip() if args.name else src_dir.name
        zip_path = src_dir.parent / f"{stem}.zip"

    try:
        entries = pack_folder(src_dir, zip_path, raw_thumbs=args.raw_thumbs)
    except ValueError as exc:
        print(f"[error] {exc}", file=sys.stderr)
        return 1

    print(f"[ok] Created flat archive: {zip_path} ({zip_path.stat().st_size} bytes)")
    for e in entries:
        print(f"     - {e}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
