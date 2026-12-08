# 3D Hybrid Reel Lane Audit (`yt-studio`)

## 1. Existing Repository Inventory
- **Remotion Compositions (`remotion/src/compositions/`):**
  - Production 2D shorts: `UniversalShort.tsx`, `NapoleonRabbitsShort.tsx`, `RomanConcreteShort.tsx`, `ThumbnailAB.tsx`
  - Test/sheet comps: `Phase2VisualKitTest.tsx`, `Phase3CastTest.tsx`, `CharSheetV2.tsx`, `MotionTestV2.tsx`, `SetDressTest15s.tsx`, `BackdropBatchSheet.tsx`, `PropBatchSheet.tsx`
  - UI/Visual kit (`remotion/src/kit/`): `ArtDirectionStage.tsx`, `LayeredBackdrop.tsx`, `RealMapEngine.tsx`, `VaultAssetLoader.tsx`, `ThemeContext.tsx`, `InkPrimitives.tsx`, `v2/MainCharacter.tsx`, `v2/CastRig.tsx`, `v2/motionVerbs.ts`
- **Pipeline Scripts (`scripts/`):**
  - Orchestration: `run_episode.py`, `run_batch.py`, `topic_engine.py`, `index_assets.py`
  - Audio & TTS: `voice_engine.py`, `voice_resolver.py`, `sound_engine.py`, `make_music_bed.py`, `make_sfx.sh`, `master_audio.sh`, `setup_rhubarb.sh`, `transcribe.sh` (whisper.cpp word timestamps), `timewarp.py`
  - QA: `critic_qa.py`, `storyboard_qa.py`, `motion_qa.py`, `scene_density_qa.py`
- **Episodes (`episodes/`):**
  - `napoleon-rabbits/`, `roman-concrete/`, `phase4-fixture/`, `phase5-audio-test/`
  - Current schema: `brief.json`, `cast.json`, `direction.json`, `factcheck.json`, `lines.json`, `storyboard.json` (2D archetype beats, 1080x1920, 30fps)
- **Colab & Vault (`colab/`, `remotion/public/vault/`):**
  - `asset_forge.ipynb`, `prop_manifest.json`, `missing_assets.json`, `voice_manifest.json`, `STYLE_LOCK.md`
  - 20 forged STYLE_LOCK assets already indexed in `.agent/memory/asset_catalog.json`
- **Skills (`.agent/skills/`):**
  - 11 `yt-*` studio skills + 15 motion/viral/remotion/ffmpeg skills

## 2. Reusable Components for the 3D Hybrid Lane (Zero Duplication)
- **Audio & Timing (100% reusable):** `voice_engine.py`, `sound_engine.py`, `master_audio.sh`, `transcribe.sh` (`whisper.cpp` word-level JSON), `assets/music/`, `assets/sfx/`
- **Remotion Toolchain (100% reusable):** `remotion/` project, React 19 + Remotion bundler, `Root.tsx` registration, `public/episodes` symlink
- **Colab GPU Forge Workflow (100% reusable):** `colab/` directory + Colab Pro L4/T4 CLI automation
- **Topic & Episode Storage (100% reusable):** `episodes/<slug>/` directory layout (`brief.json`, `factcheck.json`, `build/vo.wav`, `build/vo.json`)

## 3. Gaps Addressed by the New 3D Hybrid Lane (Additive — Preserves 2D Lane)
- **3D Moving Plates + Camera Tracking:** New `blender/render_plate.py`, 4 CC0 `.blend` kits (`night_sky_plane`, `trench`, `castle_courtyard`, `desert_ruins`), and `colab/forge.ipynb` outputting `plate.mp4` (720x1280 @ 30fps), `anchors.json` (per-frame normalized x/y/scale), and optional `fg_matte` alpha occlusion.
- **2D Cartoon Puppet Rig v2:** New `assets/puppets/` + `remotion/src/kit/v3/Puppet.tsx` (white circle head, 4px black outline, 8 swappable emotions, 5 spring gestures, hat/hair/mustache layers, audio-driven mouth).
- **3D Shot Compositor & Reference Polish:** New `Shot3D.tsx` + `Reel3D.tsx` (lighting tint/rim, depth blur, bloom, vignette, 3% grain, dust, hard cuts, 1-3 word pure-white rounded-sans captions at 70% height, hook card, configurable end card via `channel.json`).
- **Schema v2 & QA Gate:** New `episodes/<slug>/shots.json` schema v2 (`scripts/schemas/shots_v2.schema.json` + `scripts/validate_shots_v2.py`) and `scripts/qa_reference_match.py`.
