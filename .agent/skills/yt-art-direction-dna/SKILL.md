---
name: yt-art-direction-dna
description: Stage 3 of 10. Select the episode's Tactile Illustrated Atlas theme tokens, vault raster props, offline d3-geo maps, and layered backdrops without breaking STYLE_LOCK.md.
---

# Stage 3: Art Direction DNA (`yt-art-direction-dna`)

## Rules
- Follow `STYLE_LOCK.md` and `.agent/memory/taste_and_dos_donts.md` strictly (**NO glassmorphism, NO cyberpunk neon, NO LLM-hand-coded complex SVG blobs**).
- Select one cohesive genre theme palette (e.g., *Archival Cut-Paper History* or *Drafted Blueprint Science*) anchored to `#221B24` espresso ink and warm paper grain.
- Map every visual noun in `lines.json` to an existing prop in `.agent/memory/asset_catalog.json` or queue missing prompts to `colab/missing_assets.json` using the verbatim `STYLE_LOCK.md` suffix.
- Use offline `d3-geo` + `world-atlas` for all real geography/maps—never draw continent polygons by hand.
- Save `episodes/<slug>/art_dna.json`.
