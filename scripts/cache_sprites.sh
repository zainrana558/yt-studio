#!/usr/bin/env bash
# Pre-render static heavy SVG backdrops to cached 2x draft-res PNG sprites (1440x2560)
# inside remotion/public/sprites/backdrops/ for ultra-fast >=4x realtime draft renders!
set -euo pipefail

export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"

cd "$HOME/yt-studio/remotion"
mkdir -p public/sprites/backdrops

TARGETS=(
  "roman_street:day"
  "greek_cliff:day"
  "greek_cliff:night"
  "egyptian_desert:day"
  "volcano_lake:night"
  "ocean_floor:day"
  "medieval_castle:night"
)

for pair in "${TARGETS[@]}"; do
  id="${pair%%:*}"
  var="${pair##*:}"
  out="public/sprites/backdrops/${id}_${var}.png"
  if [[ -f "$out" && "${FORCE_CACHE:-0}" != "1" ]]; then
    echo "[cache] exists: $out"
    continue
  fi
  echo "[cache] rendering 2x sprite: $out"
  nice -n 10 npx remotion still BackdropSpriteStill "$out" \
    --props="{\"id\":\"$id\",\"variant\":\"$var\"}" \
    --scale=1.3333 \
    --concurrency=3
done
echo "[cache] done!"
ls -lh public/sprites/backdrops/
