#!/usr/bin/env python3
"""Cross-platform Patchy headless script runner for Windows and Linux/cloud agents."""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def sync_repo_fonts_linux(root: Path) -> None:
    """Install bundled fonts/ files into user fontconfig dir if missing or updated."""
    font_src = root / "fonts"
    if not font_src.is_dir():
        return
    font_files = [
        p for p in font_src.iterdir()
        if p.is_file() and p.suffix.lower() in {".ttf", ".otf", ".ttc"}
    ]
    if not font_files:
        return

    data_home = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    font_dst = data_home / "fonts" / "patchy-repo"
    font_dst.mkdir(parents=True, exist_ok=True)

    changed = False
    for src in font_files:
        dst = font_dst / src.name
        if not dst.exists() or dst.stat().st_size != src.stat().st_size:
            shutil.copy2(src, dst)
            changed = True

    if changed and shutil.which("fc-cache"):
        subprocess.run(["fc-cache", "-f", str(font_dst)], check=False)


def find_patchy_binary(root: Path) -> Path | None:
    env_bin = os.environ.get("PATCHY_BIN")
    if env_bin:
        p = Path(env_bin).expanduser()
        if p.is_file():
            return p

    if sys.platform == "win32":
        candidates = [
            root / "bin" / "patchy.exe",
            root / "Patchy-src" / "build" / "opt-dev" / "patchy.exe",
            root / "Patchy-src" / "build" / "windows-release" / "patchy.exe",
            root / "Patchy-src" / "build" / "windows-dev" / "patchy.exe",
        ]
    else:
        candidates = [
            root / "bin" / "patchy" / "AppRun",
            root / "bin" / "patchy" / "usr" / "bin" / "patchy",
            root / "Patchy-src" / "build" / "linux-release" / "patchy",
            root / "Patchy-src" / "build" / "appimage" / "patchy",
        ]

    for cand in candidates:
        if cand.is_file():
            return cand
    return None


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run a Patchy headless .js script cross-platform (Windows & Linux)."
    )
    parser.add_argument("script", help="Path to the Patchy JS script to execute.")
    parser.add_argument(
        "--out",
        default=None,
        help="Optional path for --script-output (default: scratch/<script_stem>_out.txt).",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=600,
        help="Execution timeout in seconds (default: 600).",
    )
    args = parser.parse_args()

    root = repo_root()
    script_path = Path(args.script)
    if not script_path.is_absolute():
        script_path = (Path.cwd() / script_path).resolve()
    if not script_path.is_file():
        print(f"[error] Script not found: {script_path}", file=sys.stderr)
        return 2

    if args.out:
        out_path = Path(args.out)
        if not out_path.is_absolute():
            out_path = (Path.cwd() / out_path).resolve()
    else:
        scratch_dir = root / "scratch"
        scratch_dir.mkdir(parents=True, exist_ok=True)
        out_path = scratch_dir / f"{script_path.stem}_out.txt"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    is_linux = platform.system().lower() == "linux"
    if is_linux:
        sync_repo_fonts_linux(root)

    patchy_bin = find_patchy_binary(root)
    if patchy_bin is None and is_linux:
        setup_sh = root / "scripts" / "setup_linux.sh"
        if setup_sh.is_file():
            print("[info] Patchy Linux binary not found locally; running scripts/setup_linux.sh ...")
            res = subprocess.run(["bash", str(setup_sh)], cwd=str(root), check=False)
            if res.returncode == 0:
                patchy_bin = find_patchy_binary(root)

    if patchy_bin is None:
        print(
            "[error] Patchy executable not found.\n"
            "  - Linux: run `bash scripts/setup_linux.sh` (or set PATCHY_BIN / wait for GitHub Release `linux-latest`).\n"
            "  - Windows: set PATCHY_BIN or build Patchy-src/build/opt-dev/patchy.exe.",
            file=sys.stderr,
        )
        return 3

    env = os.environ.copy()
    if is_linux:
        env.setdefault("QT_QPA_PLATFORM", "offscreen")
        env.setdefault("PATCHY_NO_SOUND", "1")
        env.setdefault("LIBGL_ALWAYS_SOFTWARE", "1")
        settings_dir = root / ".cache" / "patchy-settings"
        settings_dir.mkdir(parents=True, exist_ok=True)
        env.setdefault("PATCHY_SETTINGS_DIR", str(settings_dir))

    cmd = [
        str(patchy_bin),
        "--headless",
        "--run-script",
        str(script_path),
        "--script-output",
        str(out_path),
    ]
    print(f"[run] {' '.join(cmd)}")

    proc = subprocess.run(
        cmd,
        cwd=str(root),
        env=env,
        timeout=args.timeout,
        check=False,
    )

    if out_path.is_file():
        print("=== Patchy Script Output ===")
        text = out_path.read_text(encoding="utf-8", errors="replace")
        print(text.rstrip())
        print("============================")
    else:
        print(f"[warn] Output file not created: {out_path}", file=sys.stderr)
        text = ""

    if proc.returncode != 0:
        print(f"[error] Patchy exited with code {proc.returncode}", file=sys.stderr)
        return proc.returncode

    if "[done]" not in text:
        print("[warn] Script output did not contain '[done]'; inspect output above.", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
