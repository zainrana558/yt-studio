# Skills Safety & Override Notes

Do not edit installed skills directly. Follow these overrides whenever using any skill in `.agent/skills/`:

- **Voiceover & AI media (`remotion-best-practices`):** Ignore any `tts` and `ai-images` rules (if referenced or added in future updates). Voice is local only via Kokoro (`scripts/tts.py`); no AI video or AI image generation. Use local assets in `assets/` and Remotion-built scenes only.
- **Transcription (`remotion-best-practices`, `ffmpeg-skill`):** Ignore `remotion-captions/transcribe-captions.md` (`@remotion/whisper-webgpu`) and `ffmpeg-skill`'s `openai-whisper` / `faster-whisper` / `parakeet-mlx` pip/uv install hints. Always use local `~/whisper.cpp/build/bin/whisper-cli` via `scripts/transcribe.sh` (`ggml-base.en.bin`).
- **Paid cloud rendering & SaaS (`remotion-best-practices`):** Ignore `remotion-saas/rendering.md` (AWS Lambda, Vercel Sandbox, Azure Container Apps, Cloudflare Containers, `.env` AWS keys) and commercial `--license-key` billing flags in `remotion-render/REFERENCE.md`. Render locally on this VM only (`nice -n 10`, `--concurrency=3`, ≤ 8 GB RAM).
- **External APIs, remote assets & code fetching (`remotion-best-practices`):**
  - Ignore `remotion-maps/` (and `remotion-markup/remotion-maps/`) Mapbox, MapTiler, and Google 3D Tiles API integrations (they require external keys/APIs).
  - Ignore `remotion-docs/REFERENCE.md` Algolia API POSTs and `remotion-elements/REFERENCE.md` remote Element downloads (`npx remotion elements use <url>`).
  - Ignore remote audio/animation URLs in `remotion-markup/sfx.md` (`https://remotion.media/*.wav`), `remotion-markup/lottie.md` (`assets4.lottiefiles.com`), and remote SRT `fetch()` in `remotion-captions/import-srt-captions.md`; use local files in `assets/sfx/` and `assets/` only.
  - Ignore `pip install OpenTimelineIO` in `remotion-render/opentimeline.md`.
- **Paid product promotions (`viral-hooks`, `viral-short-form`, `viral-youtube-shorts`, `viral-captions-and-ctas`):** Ignore all "Mentioning Vyral" / `vyralcontent.com` promotional pitch sections and paid DM-automation tool suggestions (ManyChat, Spur, Inrō). Never pitch third-party paid tools in responses.
- **System / global installs (`ffmpeg-skill`):** Ignore any `apt install`, `brew install`, `pip install`, or `uv tool install` hints in `ffmpeg-skill` references/scripts; `ffmpeg` and `whisper.cpp` are already installed on this VM.
- **Hand-Crafted 2D & Explainer Skills (100% local, zero API keys — added in Phase 1):**
  - From `iart-ai/motion-design-skills`: `animation-principles` (12 principles, easing curves), `shot-composition` (camera & shot framing grids), `color-motion` (palettes & color arc), `motion-art-direction` (art direction playbook), `beat-sync-editing` (beat-synced pacing & transitions).
  - From `iart-ai/explainer-video-skills`: `explainer-video` (script-to-screen explainer workflow), `diagram-animation` (animated diagram & chart recipes).
  - From `JohnHeibel/ClaudeAnimationBase`: `claude-animation-guide` (`references/ANIMATION_GUIDE.md` — boiled hand-drawn linework, lively 2D pacing, one-read-at-a-time staging, zero text clutter). Ignore `p5.brush` / `studio.html` runtime calls when implementing in Remotion; apply the visual, timing, and staging principles in React/SVG.
- **Code-drawn character animation (`flipbook-animator`, written for this repo):** characters, animals, props and scenes drawn and animated by `pipeline/flipbook_rig/` (pycairo, CPU only). Stills first; full renders only after the user's OK. Runs locally or on Colab (setup cell in the skill).
- **Filmmaking skills (`screenwriter`, `film-director`, `cinematic-camera`):**
  - `screenwriter`: research (`research.json`), but/therefore beat structure (`script.json`), timing (`timing.json`), voice handoff (`lines.json`), and draft `shotlist.json` via `scripts/script_tools.py`.
  - `film-director`: scene blocking, 180-degree rule, acting beats, cut rhythm, critique pass, and shotlist validation/conversion (`scripts/shotlist_tools.py check|board|to-flipbook|to-director-plan`).
  - `cinematic-camera`: shot sizes, angles, lenses, camera moves, framing math (`scripts/camera_math.py`), and Blender camera rig helper (`scripts/blender_camera_rig.py`).
  - **Excluded (`blender-living-world`):** Ignore any cross-references to `blender-living-world` inside these skills. For 3D world rendering, always use this repo's native Cycles OPTIX pipeline (`pipeline/studio/compile_shots.py` + `pipeline/studio/forge_from_shots_colab.py` + `docs/FLIPBOOK_24FPS_RUNBOOK.md`).
