#!/usr/bin/env bash
set -euo pipefail

# Two-pass EBU R128 broadcast/Shorts audio mastering pass (-14.0 LUFS, -2.0 dBTP)
# Preserves video stream bit-for-bit (-c:v copy) when given an MP4, or masters a WAV directly.
if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <input.mp4|wav> [output]" >&2
  exit 2
fi

IN="$1"
OUT="${2:-$IN}"
TMP_OUT="$(mktemp --suffix=".${IN##*.}")"
trap 'rm -f "$TMP_OUT"' EXIT

STATS=$(ffmpeg -hide_banner -nostats -i "$IN" \
  -af "loudnorm=I=-14.0:TP=-2.0:LRA=7:print_format=json" \
  -f null - 2>&1 | awk '/\{/{flag=1} flag{print} /\}/{flag=0}')

MEAS_I=$(echo "$STATS" | python3 -c "import sys,json; print(json.load(sys.stdin)['input_i'])")
MEAS_TP=$(echo "$STATS" | python3 -c "import sys,json; print(json.load(sys.stdin)['input_tp'])")
MEAS_LRA=$(echo "$STATS" | python3 -c "import sys,json; print(json.load(sys.stdin)['input_lra'])")
MEAS_TH=$(echo "$STATS" | python3 -c "import sys,json; print(json.load(sys.stdin)['input_thresh'])")
OFFSET=$(echo "$STATS" | python3 -c "import sys,json; print(json.load(sys.stdin)['target_offset'])")

AF="loudnorm=I=-14.0:TP=-2.0:LRA=7:measured_I=${MEAS_I}:measured_TP=${MEAS_TP}:measured_LRA=${MEAS_LRA}:measured_thresh=${MEAS_TH}:offset=${OFFSET}:linear=true"

if [[ "${IN##*.}" == "wav" ]]; then
  ffmpeg -hide_banner -loglevel error -y -i "$IN" -af "$AF" -ar 48000 -c:a pcm_s16le "$TMP_OUT"
else
  ffmpeg -hide_banner -loglevel error -y -i "$IN" -c:v copy -af "$AF" -c:a aac -b:a 192k -ar 48000 "$TMP_OUT"
fi

mv "$TMP_OUT" "$OUT"
echo "[master_audio] Mastered -> $OUT (source ${MEAS_I} LUFS / ${MEAS_TP} dBTP -> target -14.0 LUFS / -2.0 dBTP)"
ffmpeg -hide_banner -nostats -i "$OUT" -af "ebur128=peak=true" -f null - 2>&1 | grep -A14 "Summary:"
