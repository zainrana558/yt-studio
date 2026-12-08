---
name: yt-script-and-voice-direction
description: Stage 2 of 10. Turn the verified fact spine into a 30-60s 3-act script with grammatical seamless loop and per-line delivery/prosody tags.
---

# Stage 2: Script & Voice Direction (`yt-script-and-voice-direction`)

## Story Structure (Target 38–55s, Hard Bounds 30–60s)
- **Hook (`0–4s`, `high_energy_hook`):** Contrarian or absurd tension landing in `<1.5s`, zero leading dead air.
- **Setup (`setup`):** Concrete stakes, dates, and setup leading toward the turn.
- **Twist (`dramatic_drop`):** 250–300ms dead silence + 1.0s music mute right before the twist line.
- **Payoff (`fast_chaos` / `deadpan_comic`):** Escalating visual gags or mechanism reveal.
- **Seamless Loop (`loop`):** Final clause MUST connect grammatically and prosodically (rising/open cadence, NEVER a downward period full-stop like `"and that's how."`) directly into Word 1 of the Hook.

## Delivery Tags (Attach to Every Line in `lines.json`)
`high_energy_hook`, `whisper_secret`, `fast_chaos`, `dramatic_drop`, `deadpan_comic`, `neutral`.
Save `episodes/<slug>/lines.json` with `display_text` (exact ground-truth spelling for captions), `spoken_text`, `speaker`, `beat_type`, and `delivery`.
