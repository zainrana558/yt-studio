---
name: yt-studio-director
description: Master orchestrator for the 100% local, zero-API-key YT-Studio 2D animated Shorts pipeline. Invokes 10 focused step skills in strict order, loading ONLY 1 skill per stage to prevent context dilution.
---

# YT-Studio Director (Master Orchestrator)

## Non-Negotiable Constraints
- **Zero API Keys / Zero `.env` Secrets / `$0` Local Runtime.**
- **Commercial-Safe Only:** Obey `LICENSES.md` strictly (never use `bria-rmbg`, `MMAudio` weights, Kyutai CC BY-NC preset voices, or unverified audio).
- **One Skill Per Stage:** Read ONLY the single step skill for the active stage—never load all 10 skills at once.
- **Universal Engine:** Never hardcode per-episode `.tsx` scenes; emit data-driven episode JSONs into `episodes/<slug>/`.
- **Universal Output Spec (`OUTPUT_SPEC.md`):** `1080×1920`, `30–60s` (never under 30s), H.264, `-14.0 LUFS / -2.0 dBFS` true peak, `thumbnail.png`, and `post.txt` in `outbox/<date>_<slug>/`.

## Strict 10-Stage Execution Order
1. `yt-memory-and-research` — Read `.agent/memory/*`, verify 8–15 fact spine (2+ sources), avoid last 10 episodes.
2. `yt-script-and-voice-direction` — Write 30–60s hook/setup/twist/payoff/loop script + delivery tags (`whisper_secret`, `fast_chaos`, `dramatic_drop`, `deadpan_comic`, `high_energy_hook`).
3. `yt-art-direction-dna` — Select genre theme palette, `STYLE_LOCK.md` raster vault props, and `d3-geo` map / layered backdrop plates.
4. `yt-character-casting` — Assign Main Character role (cameo/costumed/narrator) + unique supporting cast rigs and voice tags.
5. `yt-voice-and-lipsync` — Run Teacher–Student local CPU TTS (`Pocket TTS` / `Chatterbox Nano` / `kokoro-onnx` failsafe), ground-truth forced alignment, and Rhubarb 9-viseme lip sync.
6. `yt-scenes-camera-motion` — Build 20–28 shot storyboard (`1.2–2.5s` avg cut, 0 consecutive same framing, `>=25%` offscreen, `<=35%` sidekick) using reusable Scene Archetypes.
7. `yt-typography-and-captions` — Lock ground-truth 1–3 word captions at `y=70–75%`, consistent single highlight color, zero permanent top banners, unified `Lilita One` + `Poppins`.
8. `yt-foley-and-score` — Build foley spotlist, key-locked stereo SFX, 1.0s twist music drop, `-6 dB` ducking, and `-14 LUFS / -2 dBFS` master.
9. `yt-thumbnail-ab` — Generate 3 single-variable A/B thumbnail variants (max 3–4 words, max 3 colors, 120px squint test) + `post.txt`.
10. `yt-critic-qa` — Run pre-render & post-render hard QA gates, inspect 4×4 contact sheet, export to `outbox/`, and log outcome via `scripts/record_feedback.py`.
