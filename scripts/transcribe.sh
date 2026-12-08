#!/usr/bin/env bash
set -euo pipefail

# Transcribe assets/vo.wav with local whisper.cpp (base.en) -> assets/vo.json as [{word,start,end}]
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

IN_WAV="${1:-$PROJECT_DIR/assets/vo.wav}"
OUT_JSON="${2:-$PROJECT_DIR/assets/vo.json}"
WHISPER_BIN="${WHISPER_BIN:-$HOME/whisper.cpp/build/bin/whisper-cli}"
WHISPER_MODEL="${WHISPER_MODEL:-$HOME/whisper.cpp/models/ggml-base.en.bin}"
PYTHON_BIN="${PYTHON_BIN:-$PROJECT_DIR/.venv/bin/python}"

if [[ ! -f "$IN_WAV" ]]; then
  echo "ERROR: Input audio not found: $IN_WAV" >&2
  exit 1
fi
if [[ ! -x "$WHISPER_BIN" ]]; then
  echo "ERROR: whisper-cli binary not found or not executable: $WHISPER_BIN" >&2
  exit 1
fi
if [[ ! -f "$WHISPER_MODEL" ]]; then
  echo "ERROR: Whisper model not found: $WHISPER_MODEL" >&2
  exit 1
fi

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT
TMP_PREFIX="$TMP_DIR/raw"

nice -n 10 "$WHISPER_BIN" \
  -m "$WHISPER_MODEL" \
  -f "$IN_WAV" \
  -ojf -ml 1 -sow -t 3 \
  -of "$TMP_PREFIX" >/dev/null 2>&1

mkdir -p "$(dirname "$OUT_JSON")"

"$PYTHON_BIN" - "$TMP_PREFIX.json" "$OUT_JSON" <<'PY'
import json
import sys
from pathlib import Path

raw_path = Path(sys.argv[1])
out_path = Path(sys.argv[2])

data = json.loads(raw_path.read_text(encoding="utf-8"))
words = []
for seg in data.get("transcription", []):
    text = seg.get("text", "").strip()
    if not text:
        continue
    offsets = seg.get("offsets") or {}
    start_ms = offsets.get("from", 0)
    end_ms = offsets.get("to", start_ms)
    start = round(float(start_ms) / 1000.0, 3)
    end = round(float(end_ms) / 1000.0, 3)
    if end < start:
        end = start
    # Attach stray standalone punctuation to previous word if any
    if words and text in (".", ",", "!", "?", ";", ":", "—", "-"):
        words[-1]["word"] += text
        words[-1]["end"] = max(words[-1]["end"], end)
        continue
    words.append({"word": text, "start": start, "end": end})

out_path.write_text(json.dumps(words, indent=2) + "\n", encoding="utf-8")
print(f"[transcribe] wrote {len(words)} words -> {out_path}")
PY
