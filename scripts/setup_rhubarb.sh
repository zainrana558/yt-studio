#!/usr/bin/env bash
# Download official offline MIT Rhubarb Lip Sync Linux binary into ~/yt-studio/tools/rhubarb/
# Zero API keys, 100% local offline execution.
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TOOLS_DIR="$PROJECT_DIR/tools/rhubarb"
BIN_PATH="$TOOLS_DIR/rhubarb"

if [[ -x "$BIN_PATH" ]]; then
  echo "[setup_rhubarb] Already installed: $BIN_PATH"
  "$BIN_PATH" --version || true
  exit 0
fi

VERSION="1.13.0"
ZIP_NAME="Rhubarb-Lip-Sync-${VERSION}-Linux.zip"
URL="https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v${VERSION}/${ZIP_NAME}"

mkdir -p "$TOOLS_DIR"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

echo "[setup_rhubarb] Downloading Rhubarb Lip Sync v${VERSION} (MIT, offline)..."
curl -fsSL "$URL" -o "$TMP_DIR/$ZIP_NAME"
python3 -c "
import zipfile, shutil
from pathlib import Path
with zipfile.ZipFile('$TMP_DIR/$ZIP_NAME') as zf:
    zf.extractall('$TMP_DIR/extracted')
src = next(Path('$TMP_DIR/extracted').rglob('rhubarb')).parent
dst = Path('$TOOLS_DIR')
for item in src.iterdir():
    target = dst / item.name
    if target.exists():
        shutil.rmtree(target) if target.is_dir() else target.unlink()
    shutil.move(str(item), str(target))
"
chmod +x "$BIN_PATH"
echo "[setup_rhubarb] Installed successfully -> $BIN_PATH"
"$BIN_PATH" --version
