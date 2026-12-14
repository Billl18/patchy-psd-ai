#!/usr/bin/env python3
"""
Visual coverage & occlusion QA helper for Patchy PSD Mockups.

Compares the clean source photo against the Phase-2 wireframe/grid test render
and produces a high-contrast overlay (`--out`) + pixel coverage metrics so the AI
can immediately spot unmasked edges, missed sleeves/faces, or foreground bleed
before embedding the final "Mockup Here" artwork.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np


def analyze_coverage(bg_path: Path, render_path: Path, out_path: Path, diff_thresh: int = 12) -> int:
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
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ov_arr = np.zeros((h, w, 4), dtype=np.uint8)
    ov_arr[active] = [0, 220, 255, 70]

    # Detect outer boundary of active region for crisp 2px inspection contour.
    padded = np.pad(active, 1, mode="constant", constant_values=False)
    eroded = (
        padded[1:-1, 1:-1]
        & padded[:-2, 1:-1]
        & padded[2:, 1:-1]
        & padded[1:-1, :-2]
        & padded[1:-1, 2:]
    )
    edge = active & (~eroded)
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
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify mockup warp + mask pixel coverage against source photo.")
    parser.add_argument("--bg", required=True, help="Clean original source photo.")
    parser.add_argument("--render", required=True, help="Rendered Patchy grid/test preview.")
    parser.add_argument("--out", required=True, help="Output diagnostic QA overlay PNG.")
    parser.add_argument("--threshold", type=int, default=12, help="Per-channel diff threshold (default: 12).")
    args = parser.parse_args()

    return analyze_coverage(Path(args.bg), Path(args.render), Path(args.out), diff_thresh=args.threshold)


if __name__ == "__main__":
    raise SystemExit(main())
