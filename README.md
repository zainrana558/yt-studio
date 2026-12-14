# YT-Studio — Zero-Hardcoding 24fps Animated Storytelling Pipeline

A **VM-independent, 5-stage Director-driven animated storytelling studio** that turns any history/science script into a `1920×1080` (`16:9`), `24 fps` animated video combining:

- **24 fps Multi-Phase Keyframed 2D Acting** (`pipeline/studio/flipbook_engine.py`) — anticipation → action → reaction easing curves, lip-sync, eye darts, blinks, and follow-through props.
- **Realistic, Living 3D PBR Worlds in Blender 4.2.3 Cycles** (`pipeline/studio/forge_from_shots_colab.py`) — Poly Haven PBR props & HDRI skies, wind-swaying foliage, flickering lantern/campfire lights, rising embers, physical prop reactions, persistent OptiX BVH (`14×` speedup), fixed noise seed + `hqdn3d` temporal denoise.
- **Fine-Tuned Chatterbox-Turbo LoRA Voiceover** (`models/voice/chatterbox_turbo_lora.pt`, 11 trained emotions + reference WAVs) + `faster-whisper` word alignment + 4-stem cinema audio mixer (`-16 LUFS`).

---

## Quick Start (Clone & Run Anywhere)

### 1. Clone & Install CLI Prerequisites
```bash
git clone https://github.com/zainrana558/yt-studio.git
cd yt-studio
pip install colab-cli pillow opencv-python numpy
colab auth   # one-time Google Colab OAuth sign-in
```

### 2. Run the 10-Second Living-World Proof Clip (One Command)
**Windows (PowerShell):**
```powershell
.\scripts\run_proof_colab.ps1 -Gpu L4
```
**Linux / macOS:**
```bash
bash scripts/run_proof_colab.sh L4
```
This spins up a Colab GPU, uploads only `<35 KB` of scripts/JSONs (zero large-upload timeouts), renders 240 frames (`24 fps` characters + `24 fps` living PBR world), denoises + upscales to `1080p`, builds `qa_proof_10s.jpg`, downloads both outputs into `out/`, and **automatically terminates the Colab GPU**.

### 3. Optional: Enable Google Drive Caching (Saves ~90s per run)
Mount Google Drive in your Colab session (`colab drivemount -s <session>`) — `forge_from_shots_colab.py` automatically caches Poly Haven 3D models & HDRIs in `/content/drive/MyDrive/yt_studio_cache/ph_studio_assets`.

---

## Repository Map

| Folder | Contents |
|---|---|
| `pipeline/studio/` | Complete 5-stage zero-hardcoding pipeline (`validate_director_plan.py`, `build_director_audio.py`, `compile_shots.py`, `flipbook_engine.py`, `forge_from_shots_colab.py`, `run_mmaudio_from_plan.py`, `master_mix_4stem.py`) |
| `models/voice/` | Fine-tuned **Chatterbox-Turbo LoRA** (`chatterbox_turbo_lora.pt`, `chatterbox_t3_lora.pt`), `emotion_refs.json`, and all 11 emotion reference WAVs |
| `docs/` | All 5 production playbooks & runbooks: `FLIPBOOK_24FPS_RUNBOOK.md`, `MASTER_PIPELINE_ARCHITECTURE.md`, `CINEMA_DIRECTING_PLAYBOOK.md`, `ANIMATION_ACTING_PLAYBOOK.md`, `SCRIPTWRITING_STORYTELLING_PLAYBOOK.md` |
| `episodes/karansebes_1788/` | Full Karánsebes (1788) episode (`director_plan.json`, `audio_timeline.json`, `shots.json`, `master_mix_v2.wav`, `run_kar_fast_allinone.py`, QA sheets) + `proof_10s/` 5-shot living-world proof package |
| `refs/` | Reference videos (`proof_10s_1080p.mp4`, `ref_cartoon.mp4`) and visual QA contact sheets (`qa_proof_10s.jpg`, `qa_sheet_v2.jpg`) |
| `scripts/` | One-command Colab launchers (`run_proof_colab.ps1`, `run_proof_colab.sh`) |
| `.agent/skills/` | Integrated studio agent skills including `screenwriter`, `film-director`, `cinematic-camera`, and `flipbook-animator` (plus rules in `.agent/rules/skills-notes.md`) |

---

## Performance & Quality Benchmarks

| Setting | Speed | Notes |
|---|---|---|
| Cycles `use_persistent_data = True` + GPU prototype instancing | **`0.57s/frame`** (L4, 10s) / **`~1.2s/frame`** (L4, 24s) / **`2.12s/frame`** (T4, 24s) | **14× faster** than non-persistent BVH rebuilds (`7.88s/frame`). |
| Characters `24 fps` ("on ones") inside `24 fps` camera | **Zero extra Blender render time** | Eliminates 12-vs-24 panning judder completely. |
| `24` samples + `use_animated_seed = False` + `hqdn3d` | Clean, zero boiling noise | Avoids Colab OptiX denoiser crashes & slow CPU OIDN (`+5s/frame`). |
