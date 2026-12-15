# YT-Studio Lessons Learned (`lessons_learned.md`)

> Self-learning log seeded from **v1 (Roman Concrete)** and **v2 (Napoleon vs. Rabbits)** audits.  
> Managed by `scripts/record_feedback.py`. **Rule:** Any flaw tag observed **3 or more times** is automatically promoted to a **HARD QA GATE** in `.agent/memory/hard_qa_gates.json`.

---

## Seeded Audit Lessons (L001–L007)

| ID | Flaw Tag | Seen | Status | Source Audit | Concrete Root Cause & Permanent Fix |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **L001** | `rigid_puppet_jazz_hands` | 2 | ACTIVE | v1, v2 | Uniform flat strokes and repeated splayed-finger T-pose across appearances. **Fix:** Tapered ink strokes (`perfect-freehand`), directional cel-shading, spring squash-and-stretch, and 6 distinct articulated poses in `MainCharacter.tsx`. |
| **L002** | `timer_eyelids_fake_lipsync` | 1 | RESOLVED | v1 | Timer-based half-closed eyelids made host look sleepy on high-energy lines; generic mouth timer ignored phonemes. **Fix:** Drive eyelids strictly from storyboard `emotion` tags + offline Rhubarb 9-viseme lip sync (`A..H, X`). |
| **L003** | `static_stage_teleporting` | 2 | ACTIVE | v1, v2 | Host stood on same lower-third line in v1 and teleported left-to-right between cuts without motivated entrances in v2. **Fix:** Alternate `framing` on every cut, `>=25%` offscreen cutaways, and motivated enter/exit springs. |
| **L004** | `host_overlay_limb_clipping` | 1 | ACTIVE | v2 | At `00:20`, `closeupBust` pasted over split-screen headline/art; at `00:40`, shoe stubs leaked under a green bar; host stood over Wild Hare label & bunny ears. **Fix:** Explicit bottom `clipPath` on `closeupBust` + pre-render layout bounding-box collision gate. |
| **L005** | `asr_caption_typos_and_overlap` | 2 | ACTIVE | v1, v2 | v1 captions collided with shoes and broke token spaces (`largestunreinforced`); v2 raw ASR printed `"Alexander Bertha"` & `"wild hairs"` with random yellow/green highlights. **Fix:** Lock captions to `y=70–75%`, force-align to ground-truth `lines.json` `display_text`, and lock one consistent highlight color. |
| **L006** | `llm_svg_art_ceiling_hardcoding` | 2 | ACTIVE | v1, v2 | Hand-coded raw TSX `<path>` produced potato-blob Europe map and stick-leg Napoleon, and 27–82 KB per-episode files don't scale. **Fix:** Hybrid "Tactile Illustrated Atlas" — `d3-geo` real maps + Colab `STYLE_LOCK.md` raster props + universal data-driven engine. |
| **L007** | `broken_loop_and_audio_headroom` | 2 | ACTIVE | v1, v2 | v1 had monotone TTS and `-15.8 LUFS / -0.5 dBTP`; v2 ended on `"and that's how."` with downward period cadence that didn't connect grammatically into `"In 1807..."`. **Fix:** Grammatical rising-cadence loop line, `<80ms` trailing trim, `-14.0 LUFS / <= -2.0 dBFS` master, and Teacher–Student prosody. |

---

## Promoted Hard QA Gates (`seen >= 3`)
*(No flaw has reached 3 occurrences yet — auto-promoted here as soon as `seen >= 3`.)*

---

## Phase 7 Dual-Genre Proof Test Polish Notes (2026-12-08)
- **Zero-hardcoding proven:** Both `napoleon-rabbits` (`history`, 42.16s) and `roman-concrete` (`science`, 56.85s) rendered cleanly through `UniversalShort.tsx` + `run_episode.py` with 0 QA flaws, 0 collisions, and 100% ground-truth captions.
- **Polish note 1 (Colab Vault Props):** `VaultAssetLoader` cleanly rendered circular-hatch stand-ins and queued `prop_02_fluffy_rabbit`, `prop_03_wild_hare`, `prop_08_pantheon_dome`, `prop_11_rusted_rebar` into `colab/missing_assets.json`. Running `colab/asset_forge.ipynb` on Colab L4/T4 will replace stand-ins with `STYLE_LOCK.md` illustrations in both scenes and 120px thumbnails automatically.
- **Polish note 2 (Beat-to-Line Timestamp Alignment):** Proportional scaling of `storyboard.json` to `vo.wav` duration can drift ~1s relative to individual speaker pacing (e.g. `nr_05_twist` graphic landing ~1s ahead of the spoken phrase `"one hilarious mistake"`). Future upgrade: snap beat `startSec` directly to `vo_report.json` `line_spans` when beats declare `lineIds`.
- **Polish note 3 (Mid-ground Backdrop Richness):** `CharacterConfrontationScene` has clean safe lanes and open upper sky; once Colab vertical background plates (`bg_*.png`) are forged, mid-ground architectural silhouettes will add depth without cluttering character lanes.
---

## Colab, Voice LoRA & Flipbook Rig Production Lessons (L008–L012, 2026-12-15)

| ID | Flaw Tag | Seen | Status | Source Audit | Concrete Root Cause & Permanent Fix |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **L008** | `wrong_engine_shortcut` | 1 | RESOLVED | hand_fight_10s | Used legacy OpenCV `pipeline/studio/flipbook_engine.py` and Kokoro TTS instead of the repo's `pipeline/flipbook_rig/studio/` pycairo rig and fine-tuned `models/voice/chatterbox_turbo_lora.pt`. **Fix:** Always use `pipeline/flipbook_rig/studio/` (`Biped`, `parts.py`, `motions.py`, `scene.py`, `sheets.py`) for 2D characters and `pipeline/studio/build_director_audio.py` with `chatterbox_turbo_lora.pt` + 11 emotion refs for VO; always show look sheet + storyboard stills and wait for user OK before full render. |
| **L009** | `colab_torchvision_conflict` | 1 | RESOLVED | hand_fight_10s | Installing `chatterbox-tts` on Colab Python 3.13 breaks `torchvision` (`operator torchvision::nms does not exist`). **Fix:** Always run `pip uninstall -y torchvision || true` before `pip install -q chatterbox-tts faster-whisper soundfile librosa` (see `docs/VOICE_AND_SFX_RUNBOOK.md` Gotcha #1). |
| **L010** | `short_emotion_ref_wav` | 1 | RESOLVED | hand_fight_10s | `ChatterboxTurboTTS.prepare_conditionals` asserts `audio_prompt > 5.0s`, crashing on `urgent_04_01.wav` (4.4s). **Fix:** Permanently patched `pipeline/studio/build_director_audio.py` to auto-tile any `< 5.2s` emotion ref WAV to `5.5s` before calling `tts.generate()`. |
| **L011** | `drive_fuse_symlinks_and_pip` | 1 | RESOLVED | hand_fight_10s | Setting `HF_HOME` or `PIP_CACHE_DIR` on Google Drive FUSE breaks HuggingFace `safetensors` symlinks (`HeaderTooLarge`) and stalls `pip` on thousands of small metadata writes. **Fix:** Keep `HF_HOME` (`/content/hf_cache`) and `pip` on fast local NVMe; cache ONLY large flat/single files on Drive (`/content/drive/MyDrive/yt_studio_cache/`: `blender-4.2.3-linux-x64.tar.xz` and `ph_studio_assets/`). |
| **L012** | `unverified_schema_before_colab` | 1 | RESOLVED | hand_fight_10s | `shots_bg.json` lacked `camera_name` and `noise_seed` required by `forge_from_shots_colab.py`, and `cobalt_striker.json` used unregistered part names (`sash`/`high` instead of `sash_knot`/`high_collar`). **Fix:** Always read the exact target consumer script (`forge_from_shots_colab.py`, `parts.py`) and validate every JSON schema locally BEFORE spinning up a Colab GPU. |
