---
name: yt-character-casting
description: Stage 4 of 10. Cast the locked Main Character narrator role and unique supporting cast rigs + voice tags without hardcoding voice filenames.
---

# Stage 4: Character Casting (`yt-character-casting`)

## Rules
- **Main Character Anchor:** Keep the same recognizable narrator identity across episodes, choosing a genre-appropriate staging mode (`cameo`, `costumed`, or `full_host`) and assigning varied articulated poses (never repeat the default jazz-hands T-pose).
- **Supporting Cast:** Assign distinct body builds, outfits, and props via `CastRig` tags so historical figures, scientists, and talking animals look distinct.
- **Voice Tagging (Zero Hardcoded Filenames):** Tag every speaker by `{gender, age, species, accent, archetype, delivery, pace, formant_shift}` for weighted lookup in `assets/voice_bank/voice_catalog.json`.
- **Sidekick Restraint:** Sidekick appears in `<= 35%` of shots and ONLY when actively reacting to a prop or gag.
- Save `episodes/<slug>/cast.json`.
