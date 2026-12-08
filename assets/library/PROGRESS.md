# World Kit 1: Backdrops — Progress Checkpoint

**Completed:** `8 / 20` backdrops (`Batch 1` + `Batch 2`)  
**Canvas & Ground Rule:** `1080×1920` (9:16), shared ground plane `BACKDROP_GROUND_Y = 1480` (`Host = 1.00 u`), `6` parallax layers per scene, Espresso Ink `#221B24` outlines, rounded caps/joins, Style Bible 8-color palette harmony, Day + Night variants, 60 fps ambient animation.

---

## Completed Components
- Shared engine & primitives: `remotion/src/kit/backdrops/types.ts`, `remotion/src/kit/backdrops/shared.tsx`, `remotion/src/kit/backdrops/index.tsx`
- Scale-check sheet composition: `remotion/src/compositions/BackdropBatchSheet.tsx` (`BackdropsBatch1`, `BackdropsBatch2`)

### Batch 1 (Scenes 1–4) — DONE & APPROVED
- **File:** `remotion/src/kit/backdrops/batch1.tsx`
- **Scale Sheet:** `out/backdrops_batch1.png`
1. `roman_street` — **Ancient Roman Street** (6 layers, ~38 elements): Aqueduct, Pantheon dome silhouette, Triumphal Arch, cypresses, terracotta insula, awning, Ionic portico, amphorae, cobbled via, flickering braziers, swaying banner/olive sprigs, drifting clouds & birds.
2. `greek_cliff` — **Greek Sea Cliff** (6 layers, ~36 elements): Aegean horizon & islands, rolling waves, 2 bobbing sailboats, rotating Cycladic windmill, cobalt-domed chapel, whitewashed parapet & shuttered house, bougainvillea pots, wall lantern, flagstone terrace, olive framing.
3. `egyptian_desert` — **Egyptian Desert & Pyramids** (6 layers, ~36 elements): 3 Giza pyramids with golden capstones, Sphinx silhouette, camel caravan, oasis pool, hieroglyphic obelisk, swaying date palms, flickering brazier, rippled Sahara floor & blowing sand wisps.
4. `medieval_castle` — **Medieval Castle** (6 layers, ~40 elements): Towering cobalt-spired keep + flanking turrets with flapping banners, portcullis gatehouse, highland pine ridges, heraldic shield, wooden barrel, hanging sign, flickering wall torches, cobbles, Gothic arch framing.

*Batch 1 Critique & Round 1 Fixes Applied:*
- Fixed `<Still>` `staticPose` fps normalization (`effFps = 30, f = 22`) in `gestures.ts` so hero gestures render fully settled on static sheets.
- Raised `greek_cliff` sea horizon to `y = 900` and trimmed left cliff so rolling waves & bobbing sailboats shine clearly behind Cyrus.
- Raised `roman_street` aqueduct (`y = 885`) and Pantheon dome into the open sky gap; raised `medieval_castle` central spire cleanly above Cyrus's head and widened flanking towers; raised `egyptian_desert` Great Pyramid peak and shifted camel caravan left of host.

---

### Batch 2 (Scenes 5–8) — DONE & APPROVED
- **File:** `remotion/src/kit/backdrops/batch2.tsx`
- **Scale Sheet:** `out/backdrops_batch2.png`
5. `jungle` — **Jungle** (6 layers, ~38 elements): Misty rainforest canopy, stepped ancient stone pyramid, cascading animated waterfall & foam mist, emerald lagoon, swaying vines, rainforest trunks with leafy crowns, perched toucan, mossy carved monolith, coral flowers, drifting leaves (day) / glowing fireflies (night), Monstera foreground framing.
6. `snowy_mountain` — **Snowy Mountain** (6 layers, ~38 elements): Jagged cel-shaded alpine peaks, northern aurora (night), snow-laden timber chalet with rising chimney smoke & glowing window, snow-dusted spruce trees, trail signpost & glowing lantern, timber fence, plank snow trail, falling snowflakes.
7. `volcano_lake` — **Volcano Lake** (6 layers, ~36 elements): Active volcanic cone framed right-of-center with billowing smoke plume & pulsing lava veins, caldera crater lake with shimmering molten reflections, hexagonal basalt columns, glowing lava fissures, dark obsidian shore, rising embers.
8. `ocean_floor` — **Deep Ocean Floor** (6 layers, ~40 elements): Sunlit underwater god-rays (day) / bioluminescent jellyfish (night), deep canyons & gliding manta ray, sunken ancient columns & shipwreck ribs, swimming fish school, staghorn/brain coral reefs, swaying kelp forest, anchor & treasure chest, rippled sandy floor with starfish & shell, rising bubbles.

*Batch 2 Critique & Round 1 Fixes Applied:*
- Narrowed `jungle` trunks and added leafy canopy crowns so ruins & waterfall breathe cleanly.
- Enlarged `snowy_mountain` falling snowflakes (`r = 5.5..8.5`) for crisp readability.
- Offset `volcano_lake` cone right-of-center (`x = 650`) so the glowing caldera & lava veins are unobstructed beside Cyrus.
- Enlarged `ocean_floor` swimming fish (`1.25×`) for stronger mid-water read.

---

## Remaining Backdrops (12 / 20 — Ready for Next Sessions)

### Next Session — Batch 3 (Scenes 9–12)
- [ ] `planet_space` — Planet Surface / Space
- [ ] `science_lab` — Science Lab
- [ ] `modern_city` — Modern City
- [ ] `museum_hall` — Museum Hall

### Next Session — Batch 4 (Scenes 13–16)
- [ ] `countryside_farm` — Countryside Farm
- [ ] `train_station` — Train Station
- [ ] `ship_deck` — Ship Deck at Sea
- [ ] `cave` — Cave

### Final Session — Batch 5 (4 Abstract Explainer Backdrops, 17–20)
- [ ] `blueprint_grid` — Blueprint Grid
- [ ] `chalkboard` — Chalkboard
- [ ] `map_table` — Map Table
- [ ] `pop_art_burst` — Pop-Art Burst

---

# World Kit 2: Props, Animals, Extras, FX — Progress Checkpoint

**Completed in Session 1:** `3 batches` (`60 / 150` Props) + Reusable Prop Motion Engine + `assets/library/props.json` manifest  
**Remaining:** `90` Props (`5` batches of `20` or `4.5`), `14` Rigged Vector Animals (`5` batches of `3`), Parametric Crowd Extras Generator (`1` batch), `12` Ambient FX (`1` batch)

## Completed Prop Engine & Manifest
- Motion preset engine: `remotion/src/kit/props/motion.ts` (`idle`: `bob`, `spin`, `pulse`, `wobble`, `flicker`; `enter`: `pop`, `drop-bounce`, `slide-in`, `spin-in`)
- Types & unified `<Prop />` component: `remotion/src/kit/props/types.ts`, `remotion/src/kit/props/index.tsx`
- Contact sheet renderer: `remotion/src/compositions/PropBatchSheet.tsx` (`PropsBatch1`, `PropsBatch2`, `PropsBatch3`)
- Manifest: `assets/library/props.json` (`60` entries with `{id, label, category, batch, tags, nouns, size, anchor, idle, enter}`)

### Prop Batch 1: History (`20 / 150`) — DONE & APPROVED
- **File:** `remotion/src/kit/props/batch1_history.tsx` | **Sheet:** `out/props_batch1.png`
- Items: `amphora`, `roman_column`, `gold_coin`, `parchment_scroll`, `tower_shield`, `roman_helmet`, `trireme_ship`, `catapult`, `royal_crown`, `wax_candle`, `feather_quill`, `treasure_map`, `brass_compass`, `oil_lantern`, `blacksmith_anvil`, `hourglass`, `gladius_sword`, `stone_tablet`, `laurel_wreath`, `wax_seal_letter`
- *Round 1 Fixes Applied:* Fixed `catapult` throwing arm outline layering; upgraded `laurel_wreath` to 5 pairs of pointed overlapping leaves + bow; added visor shadow & crest bracket to `roman_helmet`.

### Prop Batch 2: Science (`40 / 150`) — DONE & APPROVED
- **File:** `remotion/src/kit/props/batch2_science.tsx` | **Sheet:** `out/props_batch2.png`
- Items: `erlenmeyer_flask`, `microscope`, `atom_model`, `dna_helix`, `brass_telescope`, `space_rocket`, `ringed_planet`, `horseshoe_magnet`, `battery_cell`, `brass_gear`, `lightbulb`, `mini_volcano`, `test_tube_rack`, `beaker_cup`, `magnifying_glass`, `thermometer`, `prism_beam`, `balance_scale`, `satellite`, `fossil_ammonite`
- *Round 1 Fixes Applied:* Rebuilt `dna_helix` with exact symmetric sine-wave strands; added radial prehistoric chamber ribs to `fossil_ammonite`.

### Prop Batch 3: Nature (`60 / 150`) — DONE & APPROVED
- **File:** `remotion/src/kit/props/batch3_nature.tsx` | **Sheet:** `out/props_batch3.png`
- Items: `oak_tree`, `pine_tree`, `palm_tree`, `cypress_tree`, `boulder_rock`, `crystal_cluster`, `daisy_flower`, `coral_tulip`, `spotted_mushroom`, `ocean_wave`, `fluffy_cloud`, `storm_cloud`, `bright_sun`, `crescent_moon`, `lightning_bolt`, `campfire`, `cactus_saguaro`, `fern_frond`, `seashell_scallop`, `acorn_nut`
- *Round 1 Fixes Applied:* Tapered pointed fern pinnae + curled tip on `fern_frond`; merged trunk cleanly over arm roots + added spine ticks on `cactus_saguaro`.

## Remaining World Kit 2 Queue (Next Sessions — 3 Batches per Session)
- [ ] **Prop Batch 4 (20 Tech/UI Props):** phone, laptop, graph, chart arrow, clock, calendar, warning sign, checkmark, question mark, money, trophy, microphone, camera, speaker, WiFi, lock, key, bell, speech bubble, target bullseye
- [ ] **Prop Batch 5 (20 Vehicles & Buildings):** train, car, plane, boat, house, tower, bridge, submarine, hot air balloon, bicycle, sailboat, rocket pad, windmill, lighthouse, barn, skyscraper, tent, pyramid, arch gate, crane
- [ ] **Prop Batches 6–8 (50 Additional Everyday / History / Science / Nature Props -> reach 150 total)**
- [ ] **Rigged Vector Animals (14 total — 5 batches of 3):** octopus, shark, pigeon | cat, dog, horse | bird, fish, crab | snake, bear, owl | elephant, frog (each with idle, blink, head turn, signature action, optional mouth)
- [ ] **Parametric Crowd Extras Generator:** 3 body types × 6 outfits × 8 hats/hair × color sets + idle sway, cheer, gasp, walk + ancient/medieval/1800s/modern/scientist costumes
- [ ] **12 Ambient FX:** dust motes, bubbles, sparkles, rain, snow, smoke, steam, fire, leaves, stars, confetti, lightning flash
