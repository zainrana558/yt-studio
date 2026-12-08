# yt-studio v2 — 100% Local 2D Animated YouTube Shorts Pipeline

Zero API keys. Zero cloud endpoints. Everything runs locally on CPU (`$0`).

## Stack & Local Tools
- **TTS:** Local `kokoro` (`KPipeline`, `hexgrad/Kokoro-82M`, voice `bm_george`) in `.venv`
- **Word Alignment:** Local `whisper.cpp` (`~/whisper.cpp/build/bin/whisper-cli`, `ggml-base.en.bin`) via `scripts/transcribe.sh`
- **Lip Sync:** Local offline MIT **Rhubarb Lip Sync v1.13.0** (`tools/rhubarb/rhubarb`, installed via `scripts/setup_rhubarb.sh`) with offline `wave`/`numpy` fallback
- **Audio & Mastering:** Local `ffmpeg` (3-act procedural music bed + twist silence drop + `-6.7 dB` sidechain ducking + 7 FFmpeg-synthesized Foley SFX + two-pass EBU R128 `-14.0 LUFS / -1.0 dBTP` master via `scripts/master_audio.sh`)
- **Animation & Render:** Remotion (`remotion/`, Node `v20.20.2` via `~/.nvm`) rendering `1080×1920 @ 60fps`

## Key Architecture & Upgraded Modules
- **Skills & Production Rules:** `.agent/rules/animation-quality.md`, `.agent/rules/skills-notes.md`, `.agent/skills/*`, `skills-lock.json`
- **Art Direction & Depth:**
  - `remotion/src/kit/ArtDirectionStage.tsx` — boiled-line SVG filter (`~7.5 fps`, `scale=2.0`), paper grain (`0.07`), warm vignette (`0.22`), `crispOverlay` slot for razor-sharp captions
  - `remotion/src/kit/camera.ts` — 3-plane parallax (`bgLayer` 0.3x, `midLayer` 1.0x, `fgLayer` 1.35x) + `whipPan`, `zoomPush`, `matchCut` transitions
  - `remotion/src/kit/fonts.ts` — unified `Lilita One` + `Poppins` typography
- **Character Rig, Lip Sync & Acting:**
  - `remotion/src/kit/face.ts`, `remotion/src/kit/v2/FaceV2.tsx` — 9 Preston Blair visemes (`A..H, X`) + 7 storyboard emotions (`neutral`, `explaining`, `skeptical`, `shock`, `excited`, `smug`, `worried`)
  - `remotion/src/kit/rig.ts`, `remotion/src/kit/v2/HostRobes.tsx`, `remotion/src/kit/v2/Sidekick.tsx` — `full` / `waistUp` / `closeupBust` / `offscreen` framing, directional cel-shading, dynamic `hopY` floor shadows, spring squash-and-stretch
- **Compositions:**
  - `RomanConcreteShort` (`remotion/src/compositions/RomanConcreteShort.tsx` + `RomanConcreteScenesA.tsx` / `B.tsx` + `out/storyboard.json`)
  - `NapoleonRabbitsShort` (`remotion/src/compositions/NapoleonRabbitsShort.tsx` + `NapoleonScenes.tsx` + `out/napoleon_rabbits_storyboard.json`)
- **Automated QA Gates:**
  - `scripts/storyboard_qa.py` (invoked by `scripts/motion_qa.py` and `scripts/scene_density_qa.py`): enforces 0 consecutive duplicate framings, `>= 25%` offscreen cutaways, `<= 35%` sidekick screen-time, 0 permanent title banners, space-separated 1–3 word captions at `y = 70–75%`, and 0 character/caption overlaps.

## End-to-End Commands (Example: Napoleon's Rabbit Attack)
```bash
# 1. Local VO + Whisper timestamps + Rhubarb lip sync
nice -n 10 .venv/bin/python scripts/synth_napoleon_vo.py

# 2. Local Foley SFX (one-time or when adding cues)
bash scripts/make_sfx.sh

# 3. 24-shot storyboard + 3-act ducked music bed + QA gate
.venv/bin/python scripts/build_napoleon_storyboard.py

# 4. Typecheck & render 1080x1920 @ 60fps MP4
export NVM_DIR="$HOME/.nvm" && . "$NVM_DIR/nvm.sh"
cd remotion && npx tsc --noEmit
nice -n 10 npx remotion render NapoleonRabbitsShort ../out/napoleon_rabbits_v2.mp4 \
  --codec=h264 --crf=18 --pixel-format=yuv420p --concurrency=3

# 5. Broadcast/Shorts audio master (-14.0 LUFS / -1.0 dBTP, lossless video copy)
cd .. && bash scripts/master_audio.sh out/napoleon_rabbits_v2.mp4
```
