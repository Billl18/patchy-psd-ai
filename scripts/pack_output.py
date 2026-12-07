#!/usr/bin/env python3
"""Safely package an output project folder into a ZIP archive without inline python3 -c."""

from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Zip a project folder inside output/.")
    parser.add_argument("folder", help="Path to output project folder (e.g. output/001_...).")
    parser.add_argument("--dest", default=None, help="Optional output zip path.")
    args = parser.parse_args()

    src_dir = Path(args.folder).resolve()
    if not src_dir.is_dir():
        print(f"[error] Folder not found: {src_dir}", file=sys.stderr)
        return 1

    zip_path = Path(args.dest).resolve() if args.dest else src_dir.parent / f"{src_dir.name}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_STORED) as zf:
        for item in sorted(src_dir.rglob("*")):
            if item.is_file():
                zf.write(item, arcname=f"{src_dir.name}/{item.relative_to(src_dir).as_posix()}")

    print(f"[ok] Created archive: {zip_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
