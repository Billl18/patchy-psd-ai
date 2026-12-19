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

  4) --step <label> [--history-dir scratch/qa_history]
     Saves a timestamped/numbered snapshot (e.g. 01_mask_v1.png, 02_qa_v1.png)
     into --history-dir so the full AI iteration trail is preserved on disk.

  5) --build-progression --bg <src> [--final <final.png>] --out <qa_progression.png>
     Builds a labeled grid strip showing [ASLI] -> [step 1] -> [step 2] -> ... -> [FINAL]
     so every improvement (or lack of progress) is transparently visible.

  6) --measure-mask --mask <obj_mask.png> [--so-long-side 2000]
     Object-name-agnostic geometry analyzer. Splits the mask into connected components,
     computes each surface's true oriented corners (TL, TR, BR, BL), per-side chord
     curvature (max deviation % & signed bow px), true arc-length aspect ratio (W_so x H_so),
     and recommends `planar_quad` vs `bezier_4x4` directly from pixel geometry.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import deque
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


def _record_step_snapshot(
    img: Image.Image,
    history_dir: Path,
    step_label: str,
    metrics: str = "",
) -> Path:
    history_dir.mkdir(parents=True, exist_ok=True)
    meta_path = history_dir / "steps.json"
    entries: list[dict] = []
    if meta_path.is_file():
        try:
            entries = json.loads(meta_path.read_text(encoding="utf-8"))
        except Exception:
            entries = []
    idx = len(entries) + 1
    safe_label = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in step_label.strip()) or "step"
    fname = f"{idx:02d}_{safe_label}.png"
    out_file = history_dir / fname
    img.save(out_file, "PNG")
    entries.append({"index": idx, "label": step_label.strip(), "file": fname, "metrics": metrics})
    meta_path.write_text(json.dumps(entries, indent=2), encoding="utf-8")
    print(f"[ok] Recorded QA step #{idx:02d} ({step_label}): {out_file}")
    return out_file


def _rectangularity_warning(fill_ratio: float, context_label: str) -> str:
    if fill_ratio >= 96.5:
        msg = (
            f"[WARN] {context_label}: shape fills {fill_ratio:.1f}% of its axis-aligned box "
            "(nearly rectangular). For flat boxes/signs this can be normal; for curved objects "
            "(mugs, cups, caps, bottles, garments), refine mask/warp to match the true silhouette!"
        )
        print(msg, file=sys.stderr)
        return msg
    return ""


def build_progression_strip(
    bg_path: Path,
    history_dir: Path,
    out_path: Path,
    final_path: Path | None = None,
) -> int:
    panels: list[tuple[str, Image.Image, str, tuple[int, int, int]]] = []
    bg = Image.open(bg_path).convert("RGB")
    panels.append(("ASLI (SUMBER)", bg, f"{bg.width}x{bg.height} px", (15, 23, 42)))

    meta_path = history_dir / "steps.json"
    entries: list[dict] = []
    if meta_path.is_file():
        entries = json.loads(meta_path.read_text(encoding="utf-8"))
    for ent in entries:
        fp = history_dir / ent["file"]
        if fp.is_file():
            im = Image.open(fp).convert("RGB")
            lbl = f"#{ent['index']:02d} {ent['label'].upper()}"
            col = (15, 118, 110) if "mask" in ent["label"].lower() else (180, 83, 9)
            panels.append((lbl, im, ent.get("metrics", ""), col))

    if final_path and final_path.is_file():
        fin = Image.open(final_path).convert("RGB")
        panels.append(("HASIL FINAL", fin, f"{fin.width}x{fin.height} px", (37, 99, 235)))

    if len(panels) <= 1:
        print("[warn] No QA step snapshots found in history directory.", file=sys.stderr)

    n = len(panels)
    cols = min(n, 4 if n > 4 else n)
    rows = (n + cols - 1) // cols
    cell_w, cell_h = 520, 360
    hdr_h, ftr_h, pad, gap = 36, 30, 20, 16

    sheet_w = pad * 2 + cols * cell_w + (cols - 1) * gap
    sheet_h = pad * 2 + rows * (hdr_h + cell_h + ftr_h) + (rows - 1) * gap
    sheet = Image.new("RGB", (sheet_w, sheet_h), (241, 245, 249))
    draw = ImageDraw.Draw(sheet)
    f_hdr = _load_font(17)
    f_ftr = _load_font(13)

    for idx, (title, im, metric, col) in enumerate(panels):
        r, c = divmod(idx, cols)
        px = pad + c * (cell_w + gap)
        py = pad + r * (hdr_h + cell_h + ftr_h + gap)
        draw.rectangle([px, py, px + cell_w, py + hdr_h + cell_h + ftr_h], fill=(255, 255, 255), outline=(203, 213, 225), width=2)
        draw.rectangle([px, py, px + cell_w, py + hdr_h], fill=col)
        draw.text((px + 12, py + 9), title[:42], fill=(255, 255, 255), font=f_hdr)

        scale = min((cell_w - 8) / max(1, im.width), (cell_h - 8) / max(1, im.height))
        nw, nh = max(1, int(round(im.width * scale))), max(1, int(round(im.height * scale)))
        resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
        sheet.paste(resized, (px + (cell_w - nw) // 2, py + hdr_h + (cell_h - nh) // 2))

        if metric:
            draw.text((px + 10, py + hdr_h + cell_h + 7), metric[:66], fill=(51, 65, 85), font=f_ftr)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, "PNG")
    print(f"[ok] Saved QA progression strip ({n} panels): {out_path}")
    return 0


def _extract_components(active: np.ndarray, max_dim: int = 480) -> list[dict]:
    """Find connected components on a downsampled grid for fast pure-NumPy/PIL execution."""
    h, w = active.shape
    scale = min(1.0, float(max_dim) / float(max(h, w)))
    sw = max(16, int(round(w * scale)))
    sh = max(16, int(round(h * scale)))
    sx = float(w) / float(sw)
    sy = float(h) / float(sh)

    small_im = Image.fromarray((active.astype(np.uint8) * 255), mode="L").resize((sw, sh), Image.Resampling.NEAREST)
    sm = np.asarray(small_im, dtype=np.uint8) >= 128
    total_px = int(sm.sum())
    if total_px == 0:
        return []
    min_px = max(25, int(total_px * 0.015))

    visited = np.zeros_like(sm, dtype=bool)
    comps: list[dict] = []
    for y in range(sh):
        row = sm[y]
        if not row.any():
            continue
        for x in range(sw):
            if not row[x] or visited[y, x]:
                continue
            q = deque([(y, x)])
            visited[y, x] = True
            ys_c: list[int] = []
            xs_c: list[int] = []
            while q:
                cy, cx = q.popleft()
                ys_c.append(cy)
                xs_c.append(cx)
                if cy > 0 and sm[cy - 1, cx] and not visited[cy - 1, cx]:
                    visited[cy - 1, cx] = True
                    q.append((cy - 1, cx))
                if cy + 1 < sh and sm[cy + 1, cx] and not visited[cy + 1, cx]:
                    visited[cy + 1, cx] = True
                    q.append((cy + 1, cx))
                if cx > 0 and sm[cy, cx - 1] and not visited[cy, cx - 1]:
                    visited[cy, cx - 1] = True
                    q.append((cy, cx - 1))
                if cx + 1 < sw and sm[cy, cx + 1] and not visited[cy, cx + 1]:
                    visited[cy, cx + 1] = True
                    q.append((cy, cx + 1))

            if len(xs_c) < min_px:
                continue
            c_mask = np.zeros_like(sm, dtype=bool)
            c_mask[ys_c, xs_c] = True
            bx0 = max(0, int(round(min(xs_c) * sx)))
            by0 = max(0, int(round(min(ys_c) * sy)))
            bx1 = min(w - 1, int(round((max(xs_c) + 1) * sx)) - 1)
            by1 = min(h - 1, int(round((max(ys_c) + 1) * sy)) - 1)
            comps.append({
                "mask": c_mask,
                "sx": sx,
                "sy": sy,
                "bbox": [bx0, by0, bx1, by1],
                "area_px": int(round(len(xs_c) * sx * sy)),
            })

    comps.sort(key=lambda c: (c["bbox"][0], c["bbox"][1]))
    return comps


def _line_intersection(p1: np.ndarray, d1: np.ndarray, p2: np.ndarray, d2: np.ndarray) -> np.ndarray:
    mat = np.array([[d1[0], -d2[0]], [d1[1], -d2[1]]], dtype=np.float64)
    det = float(np.linalg.det(mat))
    if abs(det) < 1e-6:
        return (p1 + p2) * 0.5
    t = float(np.linalg.solve(mat, p2 - p1)[0])
    return p1 + t * d1


def _order_corners_tl_tr_br_bl(pts: np.ndarray) -> list[list[float]]:
    c = pts.mean(axis=0)
    angles = np.arctan2(pts[:, 1] - c[1], pts[:, 0] - c[0])
    idx = np.argsort(angles)
    ordered = pts[idx]
    # Rotate cyclic list so TL (minimum x+y) is first
    sums = ordered[:, 0] + ordered[:, 1]
    tl_i = int(np.argmin(sums))
    ordered = np.roll(ordered, -tl_i, axis=0)
    # Ensure clockwise order (TL -> TR -> BR -> BL)
    v1 = ordered[1] - ordered[0]
    v2 = ordered[3] - ordered[0]
    if v1[0] * v2[1] - v1[1] * v2[0] < 0:
        ordered = ordered[[0, 3, 2, 1]]
    return [[round(float(p[0]), 1), round(float(p[1]), 1)] for p in ordered]


def _envelope_stats(coord: np.ndarray, val: np.ndarray, is_horizontal: bool, is_min: bool) -> dict:
    order = np.argsort(coord)
    cs = coord[order]
    vs = val[order]
    c0, c1 = float(cs[0]), float(cs[-1])
    span = max(1e-6, c1 - c0)

    # Bin along primary axis and keep outer envelope so inner holes/corners don't bias fit
    bins = max(12, min(40, int(span / 4)))
    edges = np.linspace(c0, c1, bins + 1)
    ec: list[float] = []
    ev: list[float] = []
    for b in range(bins):
        sel = (cs >= edges[b]) & (cs <= edges[b + 1] if b == bins - 1 else cs < edges[b + 1])
        if np.any(sel):
            ec.append(float(cs[sel].mean()))
            ev.append(float(vs[sel].min() if is_min else vs[sel].max()))
    ec_a = np.asarray(ec, dtype=np.float64)
    ev_a = np.asarray(ev, dtype=np.float64)
    if len(ec_a) < 4:
        return {"pts": np.column_stack([ec_a, ev_a]) if is_horizontal else np.column_stack([ev_a, ec_a]), "max_dev_pct": 0.0, "bow_px": 0.0, "arc_len": span, "line": (np.array([c0, 0.0]), np.array([1.0, 0.0]))}

    # Trim outer 12% corners so local rounded corners aren't misread as full-side curvature
    lo = c0 + 0.12 * span
    hi = c1 - 0.12 * span
    mid_sel = (ec_a >= lo) & (ec_a <= hi)
    if int(mid_sel.sum()) < 4:
        mid_sel = np.ones_like(ec_a, dtype=bool)
    mc = ec_a[mid_sel]
    mv = ev_a[mid_sel]

    # Straight chord between ends of the trimmed envelope to measure true bow amplitude
    p_s = np.array([mc[0], mv[0]], dtype=np.float64)
    p_e = np.array([mc[-1], mv[-1]], dtype=np.float64)
    chord = p_e - p_s
    chord_len = max(1e-6, float(np.linalg.norm(chord)))
    normal = np.array([-chord[1] / chord_len, chord[0] / chord_len], dtype=np.float64)
    signed_dists = (np.column_stack([mc, mv]) - p_s) @ normal
    max_i = int(np.argmax(np.abs(signed_dists)))
    signed_bow = float(signed_dists[max_i])
    max_dev_pct = (abs(signed_bow) / chord_len) * 100.0

    # Least-squares line fit on the trimmed envelope for corner extrapolation
    slope, intercept = np.polyfit(mc, mv, 1)
    if is_horizontal:
        p0 = np.array([mc[0], slope * mc[0] + intercept], dtype=np.float64)
        d_vec = np.array([1.0, float(slope)], dtype=np.float64)
        arc_pts = np.column_stack([ec_a, ev_a])
    else:
        p0 = np.array([slope * mc[0] + intercept, mc[0]], dtype=np.float64)
        d_vec = np.array([float(slope), 1.0], dtype=np.float64)
        arc_pts = np.column_stack([ev_a, ec_a])
    d_vec /= max(1e-6, float(np.linalg.norm(d_vec)))

    # Arc length along full side envelope
    diffs = np.diff(arc_pts, axis=0)
    arc_len = float(np.sum(np.linalg.norm(diffs, axis=1)))
    return {
        "max_dev_pct": round(max_dev_pct, 2),
        "bow_px": round(signed_bow, 1),
        "arc_len": arc_len,
        "line": (p0, d_vec),
    }


def _measure_component_geometry(comp: dict, so_long_side: int = 2000) -> dict:
    cm = comp["mask"]
    sx, sy = comp["sx"], comp["sy"]
    edge = _perimeter_edge(cm)
    eys, exs = np.where(edge)
    pts = np.column_stack([exs.astype(np.float64) * sx, eys.astype(np.float64) * sy])
    center = pts.mean(axis=0)
    rel = pts - center

    # Sweep orientation 0..89 deg to align tilted/isometric shapes cleanly
    best_area = float("inf")
    best_theta = 0.0
    for deg in range(90):
        th = np.deg2rad(deg)
        ct, st = float(np.cos(th)), float(np.sin(th))
        u = rel[:, 0] * ct + rel[:, 1] * st
        v = -rel[:, 0] * st + rel[:, 1] * ct
        area = (float(u.max()) - float(u.min())) * (float(v.max()) - float(v.min()))
        if area < best_area:
            best_area = area
            best_theta = th

    ct, st = float(np.cos(best_theta)), float(np.sin(best_theta))
    u = rel[:, 0] * ct + rel[:, 1] * st
    v = -rel[:, 0] * st + rel[:, 1] * ct
    u0, u1 = float(u.min()), float(u.max())
    v0, v1 = float(v.min()), float(v.max())
    uw, vh = max(1e-6, u1 - u0), max(1e-6, v1 - v0)

    top_sel = v <= v0 + 0.35 * vh
    bot_sel = v >= v1 - 0.35 * vh
    left_sel = u <= u0 + 0.35 * uw
    right_sel = u >= u1 - 0.35 * uw

    top_st = _envelope_stats(u[top_sel], v[top_sel], True, True)
    bot_st = _envelope_stats(u[bot_sel], v[bot_sel], True, False)
    left_st = _envelope_stats(v[left_sel], u[left_sel], False, True)
    right_st = _envelope_stats(v[right_sel], u[right_sel], False, False)

    # Intersect fitted edge lines in rotated frame to obtain sharp corners (ignoring local corner rounding)
    c_uv = np.array([
        _line_intersection(*top_st["line"], *left_st["line"]),
        _line_intersection(*top_st["line"], *right_st["line"]),
        _line_intersection(*bot_st["line"], *right_st["line"]),
        _line_intersection(*bot_st["line"], *left_st["line"]),
    ], dtype=np.float64)

    # Rotate back to full-res image coordinates
    c_xy = np.column_stack([
        c_uv[:, 0] * ct - c_uv[:, 1] * st + center[0],
        c_uv[:, 0] * st + c_uv[:, 1] * ct + center[1],
    ])
    # Compute paired lengths BEFORE cyclic reordering so top/bottom & left/right always match c_xy edges
    len_top = max(float(np.linalg.norm(c_xy[1] - c_xy[0])), top_st["arc_len"])
    len_bot = max(float(np.linalg.norm(c_xy[2] - c_xy[3])), bot_st["arc_len"])
    len_left = max(float(np.linalg.norm(c_xy[3] - c_xy[0])), left_st["arc_len"])
    len_right = max(float(np.linalg.norm(c_xy[2] - c_xy[1])), right_st["arc_len"])
    edge_w = 0.5 * (len_top + len_bot)
    edge_h = 0.5 * (len_left + len_right)

    quad = _order_corners_tl_tr_br_bl(c_xy)
    # Match SO canvas orientation to the ordered quad's top edge (quad[0]->quad[1])
    ord_top_len = float(np.linalg.norm(np.array(quad[1]) - np.array(quad[0])))
    if abs(ord_top_len - len_left) < abs(ord_top_len - len_top) and abs(ord_top_len - len_top) > 10.0:
        edge_w, edge_h = edge_h, edge_w
    long_side = max(1.0, edge_w, edge_h)
    scale_so = float(so_long_side) / long_side
    so_w = max(256, int(round(edge_w * scale_so)))
    so_h = max(256, int(round(edge_h * scale_so)))

    sides = {
        "top": {"max_dev_pct": top_st["max_dev_pct"], "bow_px": top_st["bow_px"], "arc_len_px": round(top_st["arc_len"], 1)},
        "bottom": {"max_dev_pct": bot_st["max_dev_pct"], "bow_px": bot_st["bow_px"], "arc_len_px": round(bot_st["arc_len"], 1)},
        "left": {"max_dev_pct": left_st["max_dev_pct"], "bow_px": left_st["bow_px"], "arc_len_px": round(left_st["arc_len"], 1)},
        "right": {"max_dev_pct": right_st["max_dev_pct"], "bow_px": right_st["bow_px"], "arc_len_px": round(right_st["arc_len"], 1)},
    }
    max_curve_pct = max(s["max_dev_pct"] for s in sides.values())
    rec_mode = "bezier_4x4" if max_curve_pct >= 2.0 else "planar_quad"

    return {
        "bbox": comp["bbox"],
        "tilt_deg": round(float(np.rad2deg(best_theta)), 1),
        "quad_tl_tr_br_bl": quad,
        "measured_size_px": [round(edge_w, 1), round(edge_h, 1)],
        "recommended_so_size": [so_w, so_h],
        "recommended_aspect_w_over_h": round(edge_w / max(1e-6, edge_h), 3),
        "max_side_curve_pct": max_curve_pct,
        "recommended_mode": rec_mode,
        "sides": sides,
    }


def measure_mask_geometry(mask_path: Path, so_long_side: int = 2000) -> int:
    mask_im = Image.open(mask_path).convert("L")
    m = np.asarray(mask_im, dtype=np.uint8)
    active = m >= 128
    comps = _extract_components(active)
    if not comps:
        print("[error] Mask contains 0 measurable components.", file=sys.stderr)
        return 1

    results = []
    for idx, comp in enumerate(comps, start=1):
        geom = _measure_component_geometry(comp, so_long_side=so_long_side)
        geom["surface_index"] = idx
        results.append(geom)

    print(json.dumps({"image_size": [mask_im.width, mask_im.height], "surface_count": len(results), "surfaces": results}, indent=2))
    for g in results:
        if g["recommended_mode"] == "bezier_4x4":
            print(
                f"[hint] Surface #{g['surface_index']}: max side curve {g['max_side_curve_pct']:.2f}% -> "
                f"use 4x4 Bezier Warp and bend inner control points (rows/cols 1..2) to match bow_px; "
                f"SO={g['recommended_so_size'][0]}x{g['recommended_so_size'][1]}",
                file=sys.stderr,
            )
        else:
            print(
                f"[hint] Surface #{g['surface_index']}: max side curve {g['max_side_curve_pct']:.2f}% -> "
                f"use exact 1:1 planar quad (NO over-span; let Layer Mask clip any local rounded corners); "
                f"SO={g['recommended_so_size'][0]}x{g['recommended_so_size'][1]}",
                file=sys.stderr,
            )
    return 0


def check_mask_vs_source(
    bg_path: Path,
    mask_path: Path,
    out_path: Path,
    step_label: str | None = None,
    history_dir: Path | None = None,
) -> int:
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
    fill_ratio = (float(active.sum()) / float(max(1, bw * bh))) * 100.0
    _rectangularity_warning(fill_ratio, "mask-check")
    draw.text((pad, pad + hdr_h + nh + 10), info, fill=(15, 23, 42), font=f_info)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, "PNG")
    if step_label and history_dir is not None:
        _record_step_snapshot(
            cutout_im,
            history_dir,
            step_label,
            metrics=f"Mask {area_pct:.1f}% | Fill {fill_ratio:.1f}% | [{bw}x{bh}]",
        )
    print(f"[ok] {info}")
    print(f"[ok] Saved pre-warp mask check: {out_path}")
    return 0


def analyze_coverage(
    bg_path: Path,
    render_path: Path,
    out_path: Path,
    zoom_path: Path | None = None,
    diff_thresh: int = 12,
    step_label: str | None = None,
    history_dir: Path | None = None,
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
    comps = _extract_components(active)
    if len(comps) > 1:
        for idx, comp in enumerate(comps, start=1):
            cx0, cy0, cx1, cy1 = comp["bbox"]
            draw.rectangle([cx0, cy0, cx1, cy1], outline=(255, 215, 0), width=2)
            draw.rectangle([cx0, max(0, cy0 - 20), cx0 + 46, max(18, cy0)], fill=(15, 23, 42))
            draw.text((cx0 + 6, max(2, cy0 - 17)), f"S{idx}", fill=(255, 215, 0))
    else:
        draw.rectangle([x0, y0, x1, y1], outline=(255, 215, 0), width=2)
    label = f"Coverage: {area_pct:.1f}% canvas | Surfaces: {max(1, len(comps))} | BBox: ({x0},{y0})-({x1},{y1}) [{bw}x{bh}] | Fill: {fill_ratio:.1f}%"
    if len(comps) <= 1:
        _rectangularity_warning(fill_ratio, "coverage-qa")
    draw.rectangle([8, 8, min(w - 8, 16 + len(label) * 7), 32], fill=(15, 23, 42))
    draw.text((14, 14), label, fill=(255, 255, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_img.save(out_path)
    if step_label and history_dir is not None:
        _record_step_snapshot(
            out_img,
            history_dir,
            step_label,
            metrics=f"Cov {area_pct:.1f}% | Fill {fill_ratio:.1f}% | [{bw}x{bh}]",
        )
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
    parser.add_argument("--measure-mask", action="store_true", help="Measure per-surface tilt, side curvature, true arc-length ratio, and recommended SO size.")
    parser.add_argument("--so-long-side", type=int, default=2000, help="Target longer side in px for --measure-mask recommended SO size (default: 2000).")
    parser.add_argument("--mask", help="Path to 8-bit grayscale object mask PNG for --mask-check / --measure-mask.")
    parser.add_argument("--build-progression", action="store_true", help="Assemble all recorded --step snapshots into one progression strip PNG.")
    parser.add_argument("--final", help="Optional final rendered mockup PNG for --build-progression.")
    parser.add_argument("--step", help="Optional iteration label (e.g. mask_v1, qa_v1, qa_v2) to record in --history-dir.")
    parser.add_argument("--history-dir", default="scratch/qa_history", help="Directory storing step snapshots (default: scratch/qa_history).")
    parser.add_argument("--bg", help="Clean original source photo.")
    parser.add_argument("--render", help="Rendered Patchy grid/test preview (prefer FX layers hidden so highlights do not create false holes).")
    parser.add_argument("--out", help="Output diagnostic QA overlay PNG.")
    parser.add_argument("--zoom-out", help="Optional path for zoomed 5-panel inspection PNG (default: <out_stem>_zoom.png).")
    parser.add_argument("--threshold", type=int, default=12, help="Per-channel diff threshold (default: 12).")
    args = parser.parse_args()

    history_dir = Path(args.history_dir)

    if args.make_grid:
        parts = args.grid_size.lower().replace("×", "x").split("x")
        if len(parts) != 2:
            raise SystemExit(f"[error] Invalid --grid-size '{args.grid_size}', expected WxH (e.g. 2000x1400).")
        return generate_diagnostic_grid(Path(args.make_grid), int(parts[0]), int(parts[1]))

    if args.build_progression:
        if not args.bg or not args.out:
            parser.error("--build-progression requires --bg and --out.")
        return build_progression_strip(
            Path(args.bg),
            history_dir,
            Path(args.out),
            final_path=Path(args.final) if args.final else None,
        )

    if args.measure_mask:
        if not args.mask:
            parser.error("--measure-mask requires --mask.")
        return measure_mask_geometry(Path(args.mask), so_long_side=args.so_long_side)

    if args.mask_check:
        if not args.bg or not args.mask or not args.out:
            parser.error("--mask-check requires --bg, --mask, and --out.")
        return check_mask_vs_source(
            Path(args.bg),
            Path(args.mask),
            Path(args.out),
            step_label=args.step,
            history_dir=history_dir,
        )

    if not args.bg or not args.render or not args.out:
        parser.error("Analysis mode requires --bg, --render, and --out (or use --make-grid / --mask-check / --build-progression).")

    return analyze_coverage(
        Path(args.bg),
        Path(args.render),
        Path(args.out),
        zoom_path=Path(args.zoom_out) if args.zoom_out else None,
        diff_thresh=args.threshold,
        step_label=args.step,
        history_dir=history_dir,
    )


if __name__ == "__main__":
    raise SystemExit(main())
