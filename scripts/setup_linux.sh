#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BIN_DIR="$ROOT/bin/patchy"

# 1. Install bundled repository fonts into user fontconfig directory
FONT_DEST="${XDG_DATA_HOME:-$HOME/.local/share}/fonts/patchy-repo"
if [ -d "$ROOT/fonts" ]; then
  mkdir -p "$FONT_DEST"
  shopt -s nullglob
  font_files=("$ROOT/fonts"/*.ttf "$ROOT/fonts"/*.otf "$ROOT/fonts"/*.ttc)
  if [ ${#font_files[@]} -gt 0 ]; then
    cp -u "${font_files[@]}" "$FONT_DEST/" 2>/dev/null || cp -f "${font_files[@]}" "$FONT_DEST/"
    if command -v fc-cache >/dev/null 2>&1; then
      fc-cache -f "$FONT_DEST" >/dev/null 2>&1 || true
    fi
    echo "[ok] Installed ${#font_files[@]} font(s) into $FONT_DEST"
  fi
fi

# 2. Check if binary already exists
if [ -n "${PATCHY_BIN:-}" ] && [ -x "${PATCHY_BIN}" ]; then
  echo "[ok] Using PATCHY_BIN=$PATCHY_BIN"
  exit 0
fi
if [ -x "$BIN_DIR/AppRun" ] || [ -x "$BIN_DIR/usr/bin/patchy" ]; then
  echo "[ok] Patchy Linux binary already present in $BIN_DIR"
  exit 0
fi

# 3. Resolve prebuilt GitHub Release tarball URL
URL="${PATCHY_RELEASE_URL:-}"
if [ -z "$URL" ]; then
  REMOTE_URL="$(git -C "$ROOT" config --get remote.origin.url 2>/dev/null || true)"
  if [[ "$REMOTE_URL" =~ github\.com[:/]([^/]+)/([^/.]+)(\.git)?$ ]]; then
    OWNER="${BASH_REMATCH[1]}"
    REPO="${BASH_REMATCH[2]}"
    URL="https://github.com/$OWNER/$REPO/releases/download/linux-latest/patchy-linux-x86_64.tar.gz"
  fi
fi

if [ -z "$URL" ]; then
  echo "[error] Cannot determine GitHub Release URL automatically." >&2
  echo "Set PATCHY_RELEASE_URL=https://github.com/<user>/<repo>/releases/download/linux-latest/patchy-linux-x86_64.tar.gz" >&2
  exit 1
fi

echo "[info] Downloading prebuilt Linux Patchy binary from:"
echo "       $URL"
ARCHIVE="$ROOT/bin/patchy-linux-x86_64.tar.gz"
mkdir -p "$BIN_DIR"

downloaded=0
if command -v curl >/dev/null 2>&1; then
  if curl -fL --retry 3 -o "$ARCHIVE" "$URL"; then
    downloaded=1
  fi
elif command -v wget >/dev/null 2>&1; then
  if wget -O "$ARCHIVE" "$URL"; then
    downloaded=1
  fi
fi

if [ "$downloaded" -ne 1 ] && command -v gh >/dev/null 2>&1 && [ -n "${OWNER:-}" ] && [ -n "${REPO:-}" ]; then
  if gh release download linux-latest -R "$OWNER/$REPO" -p "patchy-linux-x86_64.tar.gz" -D "$ROOT/bin" --clobber; then
    downloaded=1
  fi
fi

if [ "$downloaded" -ne 1 ] || [ ! -s "$ARCHIVE" ]; then
  rm -rf "$BIN_DIR" "$ARCHIVE"
  echo "[error] Failed to download prebuilt Patchy binary." >&2
  echo "  1. Pastikan GitHub Actions workflow '.github/workflows/build-linux.yml' sudah sukses dan membuat release tag 'linux-latest'." >&2
  echo "  2. Jika repo private, autentikasikan 'gh auth login' atau set PATCHY_RELEASE_URL." >&2
  echo "  3. Do NOT compile C++ inside a Gemini task session unless explicitly requested." >&2
  exit 1
fi

tar -xzf "$ARCHIVE" -C "$BIN_DIR"
rm -f "$ARCHIVE"
chmod +x "$BIN_DIR/AppRun" "$BIN_DIR/usr/bin/patchy" 2>/dev/null || true
echo "[ok] Patchy Linux binary extracted to $BIN_DIR"
