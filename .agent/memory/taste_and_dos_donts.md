# YT-Studio Creative Constitution: Taste, Do's & Don'ts (`taste_and_dos_donts.md`)

> **Core Aesthetic:** *"Tactile Illustrated Atlas"* — warm, editorial, hand-crafted 2D storytelling (Vox History × vintage storybook × cut-paper diorama).

---

## HARD BANS (NEVER DO THESE)
1. **NO Glassmorphism:** Never use frosted-glass translucent cards, `backdrop-filter: blur()`, glowing white hairline borders, or SaaS-dashboard UI overlays.
2. **NO Cyberpunk Neon:** Never use neon cyan/magenta/lime glow, dark synthwave grids, laser gradients, or pure `#000000` neon-pop backgrounds.
3. **NO LLM-Hand-Coded Complex Art in TSX:** Never ask an LLM to hand-code complex historical figures, animals, crowds, or continents as raw SVG `<path>` blobs. Use offline `d3-geo` maps for geography and Colab-forged `STYLE_LOCK.md` raster props for hero art.
4. **NO Per-Episode Hardcoded TSX:** Episodes are data-driven JSON configs rendered by one universal engine—never write 30–80 KB custom `.tsx` files per topic.
5. **NO Raw ASR Captions:** Never render raw speech-recognition output directly (`"Alexander Bertha"`, `"wild hairs"`). Always force-align timestamps onto ground-truth `lines.json` `display_text`.
6. **NO Random/Timer Eyelids or Static T-Poses:** Every facial expression must come from storyboard `emotion` tags; never repeat the same splayed-finger jazz-hands pose or teleport the host between cuts without motivated entrances.
7. **NO Unmasked Limb Clipping or Host-Over-Art Collisions:** `closeupBust` must have an explicit bottom `clipPath` (zero shoe stubs leaking above captions). Never paste the host over split-screen labels or in front of props.
8. **NO Non-Commercial Tools or API Keys:** Zero API keys, zero `.env` secrets, `$0` local runtime. Ban `bria-rmbg`, `MMAudio` pretrained weights, Kyutai CC BY-NC preset voices, and unverified SFX packs.

---

## ALWAYS DO THESE
1. **Warm Editorial Craft:** Espresso ink (`#221B24`), warm parchment (`#FFF4E4`), terracotta (`#D95D39`), royal cobalt (`#2E5B9A`), saffron (`#F4B942`), muted teal (`#3D6B7D`), subtle paper grain, and warm vignette.
2. **Dynamic Shot Grammar:** Alternate `framing` (`full`, `waistUp`, `closeupBust`, `offscreen`) on every cut (0 consecutive duplicates), `>= 25%` offscreen visual cutaways, `1.5–2.5s` average pacing, and `<= 35%` active-only sidekick reactions.
3. **Single Focal Text Track:** Lock captions to `y = 70%–75%`, 1–3 space-separated words per chunk, consistent active-word highlight color (never random alternating colors), zero permanent top banners.
4. **Broadcast Audio Finish:** Teacher–Student multi-voice prosody (or Kokoro failsafe), 1.0s music drop on the twist beat, `-6 dB` sidechain ducking, `-14.0 LUFS` integrated loudness, `<= -2.0 dBFS` true peak, and `< 80 ms` trailing loop silence.
5. **Seamless Grammatical Loops:** The final clause must flow grammatically and prosodically (rising/open cadence, never downward period intonation) straight back into the opening hook.
