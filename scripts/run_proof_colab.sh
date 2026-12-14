#!/usr/bin/env bash
set -euo pipefail
GPU="${1:-L4}"
SESSION="${2:-ytstudio_proof}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PROOF="$ROOT/episodes/karansebes_1788/proof_10s"
OUT="$ROOT/out"
mkdir -p "$OUT"

cleanup() { colab stop -s "$SESSION" || true; }
trap cleanup EXIT

echo "1. Creating Colab $GPU session '$SESSION'..."
colab new -s "$SESSION" --gpu "$GPU"

echo "2. Uploading pipeline & 10s proof plan (<35 KB total)..."
colab upload -s "$SESSION" "$ROOT/pipeline/studio/flipbook_engine.py" /content/flipbook_engine.py
colab upload -s "$SESSION" "$ROOT/pipeline/studio/forge_from_shots_colab.py" /content/forge_from_shots_colab.py
colab upload -s "$SESSION" "$PROOF/proof_plan_10s.json" /content/proof_plan_10s.json
colab upload -s "$SESSION" "$PROOF/proof_timeline_10s.json" /content/proof_timeline_10s.json
colab upload -s "$SESSION" "$PROOF/proof_shots_10s.json" /content/proof_shots_10s.json

echo "3. Rendering 240 frames (24fps acting + living PBR world)..."
colab exec -s "$SESSION" --timeout 0 -f "$PROOF/run_proof_10s_colab.py"

echo "4. Downloading proof_10s_1080p.mp4 & qa_proof_10s.jpg..."
colab download -s "$SESSION" /content/proof_10s_1080p.mp4 "$OUT/proof_10s_1080p.mp4"
colab download -s "$SESSION" /content/qa_proof_10s.jpg "$OUT/qa_proof_10s.jpg"
echo "DONE! Outputs in $OUT/"
