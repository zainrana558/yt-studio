---
name: yt-foley-and-score
description: Stage 8 of 10. Design the foley spotlist, key-locked stereo SFX, 3-act procedural/CC0 score with 1.0s twist drop, -6 dB ducking, and -14 LUFS / -2 dBFS master.
---

# Stage 8: Foley & Score (`yt-foley-and-score`)

## Commercial-Safe Audio Rules (`LICENSES.md`)
- Use ONLY pure-Python/FFmpeg procedural synthesis or verified **CC0 / Royalty-Free** local packs (Kenney.nl / Sonniss GDC). **NEVER** use `MMAudio` pretrained weights or `bryllim/fun-sfx` bundled WAVs.
- **Foley Spotlist:** Map ambience, hero hits, and intentional silence cues to exact shot timestamps with stereo X-panning matched to on-screen object X position.
- **3-Act Score & Twist Drop:** Build Act 1 (sparse) -> **1.0s true music silence drop** on `beat_type == "twist"` + sub-bass hit -> Act 2/3 groove.
- **Mastering (`OUTPUT_SPEC.md`):** Sidechain-duck music `-6 dB` under speech, verify per-word narration SNR (`level_check.py`), and two-pass master to **`-14.0 LUFS` integrated / `<= -2.0 dBFS` true peak** while preserving whisper-vs-shout dynamics.
