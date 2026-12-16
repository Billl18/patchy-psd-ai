#!/usr/bin/env python3
"""
Visual coverage, orientation & edge-zoom QA helper for Patchy PSD Mockups.

Modes:
  1) --make-grid <out.png> --grid-size WxH
     Creates a diagnostic calibration grid with directional arrows (TOP/LEFT/RIGHT/BOTTOM),
     corner tags (TL/TR/BL/BR), 10% subdivisions, and a centered 1:1 circle to detect
     aspect-ratio stretching or axis flips immediately.

  2) --bg <src> --render <grid_preview> --out <qa.png> [--zoom-out <qa_zoom.png>]
     Analyzes pixel coverage against the source photo and saves both:
       - <qa.png>      : full-frame cyan coverage tint + 2px magenta contour + bbox metrics
       - <qa_zoom.png> : 5-panel zoomed inspection sheet (TOP, BOTTOM, LEFT, RIGHT, CENTER/SEAM)
                         so thin white edge gaps or foreground bleed are impossible to miss.
  3) --mask-check --bg <src> --mask <obj_mask.png> --out <mask_check.png>
     Pre-warp visual QA comparing the original source photo (left) side-by-side
     against the isolated object selection over bright chroma green (right) with
     a 2px magenta contour so excess table/shadow bleed or missed corners are
     immediately obvious before running warp or Nano Banana.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np


def _load_font(size: int) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
    ]
    for cand in candidates:
        if Path(cand).is_file():
            try:
                return ImageFont.truetype(cand, size=size)
            except Exception:
                pass
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def generate_diagnostic_grid(out_path: Path, width: int, height: int) -> int:
    w = max(256, int(width))
    h = max(256, int(height))
    cell = max(24, min(w, h) // 16)

    yy, xx = np.mgrid[0:h, 0:w]
    checker = (((xx // cell) + (yy // cell)) % 2).astype(np.uint8)
    arr = np.empty((h, w, 3), dtype=np.uint8)
    arr[checker == 0] = [18, 86, 118]
    arr[checker == 1] = [28, 112, 148]
    img = Image.fromarray(arr, mode="RGB")
    draw = ImageDraw.Draw(img)

    # 10% subdivision lines + center axes + diagonals
    for i in range(1, 10):
        px = int(round((w - 1) * (i / 10.0)))
        py = int(round((h - 1) * (i / 10.0)))
        is_mid = i == 5
        col = (0, 255, 255) if is_mid else (210, 235, 110)
        lw = max(3, min(w, h) // 320) if is_mid else max(1, min(w, h) // 640)
        draw.line([(px, 0), (px, h - 1)], fill=col, width=lw)
        draw.line([(0, py), (w - 1, py)], fill=col, width=lw)

    draw.line([(0, 0), (w - 1, h - 1)], fill=(255, 220, 80), width=max(1, min(w, h) // 500))
    draw.line([(w - 1, 0), (0, h - 1)], fill=(255, 220, 80), width=max(1, min(w, h) // 500))

    # Crisp outer border frame
    bw = max(4, min(w, h) // 140)
    draw.rectangle([0, 0, w - 1, h - 1], outline=(255, 0, 170), width=bw)

    # True 1:1 Aspect Ratio Check Circle at dead center
    r = int(round(min(w, h) * 0.24))
    cx, cy = w // 2, h // 2
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255), width=max(4, min(w, h) // 180))

    f_big = _load_font(max(24, min(w, h) // 18))
    f_sm = _load_font(max(16, min(w, h) // 32))

    def _draw_tag(text: str, pos: tuple[int, int], anchor: str = "mm", bg=(15, 23, 42)) -> None:
        tb = draw.textbbox((0, 0), text, font=f_big if anchor == "mm" else f_sm)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        pad_x, pad_y = 12, 8
        tx, ty = pos
        if anchor == "mm":
            rx0, ry0 = tx - tw // 2 - pad_x, ty - th // 2 - pad_y
        elif anchor == "tl":
            rx0, ry0 = tx, ty
        elif anchor == "tr":
            rx0, ry0 = tx - tw - pad_x * 2, ty
        elif anchor == "bl":
            rx0, ry0 = tx, ty - th - pad_y * 2
        else:  # br
            rx0, ry0 = tx - tw - pad_x * 2, ty - th - pad_y * 2
        draw.rectangle([rx0, ry0, rx0 + tw + pad_x * 2, ry0 + th + pad_y * 2], fill=bg, outline=(255, 255, 255), width=2)
        draw.text((rx0 + pad_x - tb[0], ry0 + pad_y - tb[1]), text, fill=(255, 255, 255), font=f_big if anchor == "mm" else f_sm)

    _draw_tag("^ TOP ^", (cx, max(44, h // 10)), "mm", bg=(37, 99, 235))
    _draw_tag("v BOTTOM v", (cx, min(h - 44, h - h // 10)), "mm", bg=(30, 41, 59))
    _draw_tag("LEFT", (max(75, w // 9), cy), "mm", bg=(15, 118, 110))
    _draw_tag("RIGHT", (min(w - 75, w - w // 9), cy), "mm", bg=(180, 83, 9))
    _draw_tag("1:1 CIRCLE", (cx, cy), "mm", bg=(15, 23, 42))

    pad = max(14, bw + 6)
    _draw_tag("TL", (pad, pad), "tl")
    _draw_tag("TR", (w - pad, pad), "tr")
    _draw_tag("BL", (pad, h - pad), "bl")
    _draw_tag("BR", (w - pad, h - pad), "br")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "PNG")
    print(f"[ok] Saved diagnostic grid ({w}x{h}): {out_path}")
    return 0


def _build_zoom_sheet(
    out_img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    metrics_lines: list[str],
    zoom_path: Path,
) -> None:
    w, h = out_img.size
    bw = max(1, x1 - x0 + 1)
    bh = max(1, y1 - y0 + 1)
    cx = (x0 + x1) // 2
    cy = (y0 + y1) // 2

    # Crop half-spans wide enough to show edge contour + adjacent margin without losing detail
    strip_w = max(140, min(w, int(round(bw * 0.48))))
    strip_h = max(110, min(h, int(round(max(80, bh * 0.24)))))
    side_w = max(110, min(w, int(round(max(80, bw * 0.24)))))
    side_h = max(140, min(h, int(round(bh * 0.48))))
    mid_w = max(160, min(w, int(round(bw * 0.38))))
    mid_h = max(160, min(h, int(round(bh * 0.38))))

    def _clamp_crop(rx0: int, ry0: int, cw: int, ch: int) -> Image.Image:
        cw = min(w, max(40, cw))
        ch = min(h, max(40, ch))
        rx0 = max(0, min(w - cw, rx0))
        ry0 = max(0, min(h - ch, ry0))
        return out_img.crop((rx0, ry0, rx0 + cw, ry0 + ch))

    crops = [
        ("TOP EDGE ZOOM", _clamp_crop(cx - strip_w // 2, y0 - strip_h // 2, strip_w, strip_h)),
        ("BOTTOM EDGE ZOOM", _clamp_crop(cx - strip_w // 2, y1 - strip_h // 2, strip_w, strip_h)),
        ("CENTER / SEAM ZOOM", _clamp_crop(cx - mid_w // 2, cy - mid_h // 2, mid_w, mid_h)),
        ("LEFT EDGE ZOOM", _clamp_crop(x0 - side_w // 2, cy - side_h // 2, side_w, side_h)),
        ("RIGHT EDGE ZOOM", _clamp_crop(x1 - side_w // 2, cy - side_h // 2, side_w, side_h)),
    ]

    cell_w, cell_h = 460, 320
    hdr_h = 34
    gap = 16
    pad = 16
    cols = 3
    rows = 2

    sheet_w = pad * 2 + cols * cell_w + (cols - 1) * gap
    sheet_h = pad * 2 + rows * (cell_h + hdr_h) + (rows - 1) * gap
    sheet = Image.new("RGB", (sheet_w, sheet_h), (241, 245, 249))
    draw = ImageDraw.Draw(sheet)
    f_hdr = _load_font(16)
    f_body = _load_font(15)

    for idx in range(6):
        r, c = divmod(idx, cols)
        px = pad + c * (cell_w + gap)
        py = pad + r * (cell_h + hdr_h + gap)
        draw.rectangle([px, py, px + cell_w, py + hdr_h + cell_h], fill=(255, 255, 255), outline=(203, 213, 225), width=2)

        if idx < len(crops):
            title, crop = crops[idx]
            hdr_col = (15, 23, 42)
            draw.rectangle([px, py, px + cell_w, py + hdr_h], fill=hdr_col)
            draw.text((px + 10, py + 7), title, fill=(255, 255, 255), font=f_hdr)

            scale = min((cell_w - 8) / crop.width, (cell_h - 8) / crop.height)
            nw, nh = max(1, int(round(crop.width * scale))), max(1, int(round(crop.height * scale)))
            resized = crop.resize((nw, nh), Image.Resampling.LANCZOS)
            ox = px + (cell_w - nw) // 2
            oy = py + hdr_h + (cell_h - nh) // 2
            sheet.paste(resized, (ox, oy))
        else:
            draw.rectangle([px, py, px + cell_w, py + hdr_h], fill=(37, 99, 235))
            draw.text((px + 10, py + 7), "QA CHECKLIST & METRICS", fill=(255, 255, 255), font=f_hdr)
            ty = py + hdr_h + 18
            for line in metrics_lines:
                draw.text((px + 14, ty), line, fill=(15, 23, 42), font=f_body)
                ty += 26

    zoom_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(zoom_path, "PNG")
    print(f"[ok] Saved zoom QA sheet: {zoom_path}")


def _perimeter_edge(active: np.ndarray) -> np.ndarray:
    padded = np.pad(active, 1, mode="constant", constant_values=False)
    eroded = (
        padded[1:-1, 1:-1]
        & padded[:-2, 1:-1]
        & padded[2:, 1:-1]
        & padded[1:-1, :-2]
        & padded[1:-1, 2:]
    )
    return active & (~eroded)


def check_mask_vs_source(bg_path: Path, mask_path: Path, out_path: Path) -> int:
    bg = Image.open(bg_path).convert("RGB")
    mask_im = Image.open(mask_path).convert("L")
    if mask_im.size != bg.size:
        mask_im = mask_im.resize(bg.size, Image.Resampling.BILINEAR)

    m = np.asarray(mask_im, dtype=np.uint8)
    active = m >= 128
    h, w = active.shape
    ys, xs = np.where(active)
    if len(xs) == 0:
        print("[warn] Mask check detected 0 selected pixels! Fix objectSelect/mask first.", file=sys.stderr)
        bg.save(out_path)
        return 1

    x0, x1 = int(xs.min()), int(xs.max())
    y0, y1 = int(ys.min()), int(ys.max())
    area_pct = (float(active.sum()) / float(w * h)) * 100.0
    bw, bh = x1 - x0 + 1, y1 - y0 + 1

    bg_arr = np.asarray(bg, dtype=np.float32)
    alpha = (m.astype(np.float32) / 255.0)[..., None]
    chroma = np.array([[[0.0, 210.0, 95.0]]], dtype=np.float32)
    cutout_arr = np.clip(bg_arr * alpha + chroma * (1.0 - alpha), 0, 255).astype(np.uint8)
    edge = _perimeter_edge(active)
    cutout_arr[edge] = [255, 0, 140]
    cutout_im = Image.fromarray(cutout_arr, mode="RGB")

    # Side-by-side panel: Original Source vs Cutout Selection Check
    panel_w, panel_h = 720, 720
    scale = min(panel_w / w, panel_h / h)
    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    left_im = bg.resize((nw, nh), Image.Resampling.LANCZOS)
    right_im = cutout_im.resize((nw, nh), Image.Resampling.LANCZOS)

    pad, gap, hdr_h = 20, 18, 42
    total_w = pad * 2 + nw * 2 + gap
    total_h = pad * 2 + hdr_h + nh + 36
    sheet = Image.new("RGB", (total_w, total_h), (241, 245, 249))
    draw = ImageDraw.Draw(sheet)
    f_hdr = _load_font(18)
    f_info = _load_font(15)

    draw.rectangle([pad, pad, pad + nw, pad + hdr_h], fill=(15, 23, 42))
    draw.text((pad + 12, pad + 10), "ASLI (FOTO SUMBER)", fill=(255, 255, 255), font=f_hdr)
    sheet.paste(left_im, (pad, pad + hdr_h))

    rx = pad + nw + gap
    draw.rectangle([rx, pad, rx + nw, pad + hdr_h], fill=(37, 99, 235))
    draw.text((rx + 12, pad + 10), "HASIL SELEKSI MASK (CEK KELEBIHAN/KURANG)", fill=(255, 255, 255), font=f_hdr)
    sheet.paste(right_im, (rx, pad + hdr_h))

    info = f"Mask: {area_pct:.1f}% canvas | BBox: ({x0},{y0})-({x1},{y1}) [{bw}x{bh}] | Hijau = terbuang, Magenta = batas tepi"
    draw.text((pad, pad + hdr_h + nh + 10), info, fill=(15, 23, 42), font=f_info)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, "PNG")
    print(f"[ok] {info}")
    print(f"[ok] Saved pre-warp mask check: {out_path}")
    return 0


def analyze_coverage(
    bg_path: Path,
    render_path: Path,
    out_path: Path,
    zoom_path: Path | None = None,
    diff_thresh: int = 12,
) -> int:
    bg = Image.open(bg_path).convert("RGB")
    ren = Image.open(render_path).convert("RGB")
    if ren.size != bg.size:
        ren = ren.resize(bg.size, Image.Resampling.LANCZOS)

    a = np.asarray(bg, dtype=np.int16)
    b = np.asarray(ren, dtype=np.int16)
    diff = np.max(np.abs(a - b), axis=2)
    active = diff > diff_thresh

    h, w = active.shape
    ys, xs = np.where(active)
    if len(xs) == 0:
        print("[warn] Coverage QA detected 0 changed pixels! Check SO visibility/mask/transform.", file=sys.stderr)
        bg.save(out_path)
        return 1

    x0, x1 = int(xs.min()), int(xs.max())
    y0, y1 = int(ys.min()), int(ys.max())
    area_pct = (float(active.sum()) / float(w * h)) * 100.0
    bw, bh = x1 - x0 + 1, y1 - y0 + 1
    fill_ratio = (float(active.sum()) / float(max(1, bw * bh))) * 100.0

    # Create high-visibility cyan tint over covered mockup region + bright magenta perimeter edges.
    base_rgba = ren.convert("RGBA")
    ov_arr = np.zeros((h, w, 4), dtype=np.uint8)
    ov_arr[active] = [0, 220, 255, 70]

    edge = _perimeter_edge(active)
    ov_arr[edge] = [255, 0, 140, 230]

    overlay = Image.fromarray(ov_arr, mode="RGBA")
    out_img = Image.alpha_composite(base_rgba, overlay).convert("RGB")

    draw = ImageDraw.Draw(out_img)
    draw.rectangle([x0, y0, x1, y1], outline=(255, 215, 0), width=2)
    label = f"Coverage: {area_pct:.1f}% canvas | BBox: ({x0},{y0})-({x1},{y1}) [{bw}x{bh}] | Fill: {fill_ratio:.1f}%"
    draw.rectangle([8, 8, min(w - 8, 16 + len(label) * 7), 32], fill=(15, 23, 42))
    draw.text((14, 14), label, fill=(255, 255, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_img.save(out_path)
    print(f"[ok] {label}")
    print(f"[ok] Saved QA overlay: {out_path}")

    zp = zoom_path or out_path.with_name(f"{out_path.stem}_zoom{out_path.suffix}")
    metrics_lines = [
        f"Canvas: {w} x {h} px",
        f"Coverage: {area_pct:.1f}% canvas",
        f"BBox: ({x0},{y0}) - ({x1},{y1})",
        f"Span: {bw} x {bh} px | Fill: {fill_ratio:.1f}%",
        "",
        "Inspect every zoom panel:",
        "- Zero unmasked gaps along magenta line",
        "- Zero bleed onto bg / hands / rims",
        "- 1:1 circle stays round (not squashed)",
        "- TOP ^ arrow matches true surface up",
    ]
    _build_zoom_sheet(out_img, x0, y0, x1, y1, metrics_lines, zp)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Diagnostic grid generator & edge-zoom coverage QA for Patchy PSD Mockups.")
    parser.add_argument("--make-grid", help="Generate diagnostic 1:1 calibration grid PNG at this path.")
    parser.add_argument("--grid-size", default="1800x1800", help="Grid dimensions WxH for --make-grid (default: 1800x1800).")
    parser.add_argument("--mask-check", action="store_true", help="Compare original photo vs selection mask before warp.")
    parser.add_argument("--mask", help="Path to 8-bit grayscale object mask PNG for --mask-check.")
    parser.add_argument("--bg", help="Clean original source photo.")
    parser.add_argument("--render", help="Rendered Patchy grid/test preview.")
    parser.add_argument("--out", help="Output diagnostic QA overlay PNG.")
    parser.add_argument("--zoom-out", help="Optional path for zoomed 5-panel inspection PNG (default: <out_stem>_zoom.png).")
    parser.add_argument("--threshold", type=int, default=12, help="Per-channel diff threshold (default: 12).")
    args = parser.parse_args()

    if args.make_grid:
        parts = args.grid_size.lower().replace("×", "x").split("x")
        if len(parts) != 2:
            raise SystemExit(f"[error] Invalid --grid-size '{args.grid_size}', expected WxH (e.g. 2000x1400).")
        return generate_diagnostic_grid(Path(args.make_grid), int(parts[0]), int(parts[1]))

    if args.mask_check:
        if not args.bg or not args.mask or not args.out:
            parser.error("--mask-check requires --bg, --mask, and --out.")
        return check_mask_vs_source(Path(args.bg), Path(args.mask), Path(args.out))

    if not args.bg or not args.render or not args.out:
        parser.error("Analysis mode requires --bg, --render, and --out (or use --make-grid / --mask-check).")

    return analyze_coverage(
        Path(args.bg),
        Path(args.render),
        Path(args.out),
        zoom_path=Path(args.zoom_out) if args.zoom_out else None,
        diff_thresh=args.threshold,
    )


if __name__ == "__main__":
    raise SystemExit(main())
