# Flipbook 24fps 3D-Diorama Production Runbook

This runbook documents the verified, zero-loop Shorts/Reels production pipeline developed in `pipeline/flipbook_24fps/`: **hand-drawn 2D flat-ink cartoon puppets acting "on twos" (`12 fps`) inside a rich, warm, real-CC0 Poly Haven 3D miniature toy-diorama rendered at true `24 fps`**.

---

## 1. Core Architecture ("Spider-Verse" On-Twos Technique)

| Layer | Frame Rate | Why |
| :--- | :--- | :--- |
| **3D Camera, Lighting, 3D Props & Brass Bullets** | **True `24 fps`** (`360` unique frames / 15s) | Eliminates camera pan stutter and gives buttery-smooth projectile motion and recoil shake. |
| **2D Cartoon Character Acting (Flipbook)** | **`12 fps` stepped "on twos"** (`180` unique drawings / 15s) | Gives expressive, hand-animated cartoon acting with zero looping while halving 2D drawing cost. |
| **Audio** | **Continuous 44.1 kHz Stereo (`-16 LUFS`)** | Continuous Kokoro `bm_george` narrator + real recorded CC0 foley + sidechain-ducked music bed. |

### Zero-Loop Rule
Never loop short 1–2s clips inside longer shots. Every second of action gets unique flipbook poses (`gen_flipbook_15s.py`) and continuous seconds-based 3D locomotion (`flipbook_15s_eevee30_colab.py`).

---

## 2. Step-by-Step Pipeline

### Step 1 — Generate 2D Flipbook Character Sequences (`12 fps`)
```bash
python3 pipeline/flipbook_24fps/gen_flipbook_15s.py
# Produces 180 unique transparent PNGs per character (mer_15s, oh_15s, emu_15s)
# Zip to flipbook_15s_seqs.zip (~13 MB)
```
**Visual baseline:**
- Crisp flat-ink `#1B1620` outline, pale warm head `#ECEAE4` + hard shadow crescent `#C9C6BE`, peach blush `#F2A5A0`, no gradients.
- Native Blender `IMAGE SEQUENCE` reads hard-linked "on twos" frames (`f_0001..f_0360` hard-linked from `1..180` in `run_fb24_part*.py`).

### Step 2 — Build & Render True-24fps 3D Diorama on Colab GPU
- **3D Assets:** Direct 1K `.gltf` downloads from `https://api.polyhaven.com/files/<asset_id>` (`wooden_military_crate`, `old_military_crate`, `ammo_box`, `Lantern_01`, `cement_bag`, `wooden_barrels_01`, `tree_small_02`, `namaqualand_rocks_01`, `grass_medium_01`, `flower_gazania`).
- **Sandbag material fix:** Override `cement_bag` with procedural woven tan burlap (`#A48452`–`#D4B47E` wave + noise bump). Never use `fabric_pattern_07` (red/white gingham).
- **9:16 Vertical Framing:** Keep character standoff tight (`~1.4m`) with a `38mm` lens and shallow DoF (`f/2.0`) focused on the hero action.
- **Parallel Sharding:** Use `FRAME_START` / `FRAME_END` env vars to split across 2 Colab GPUs (`run_fb24_part1.py` = `1–180`, `run_fb24_part2.py` = `181–360`).

### Step 3 — Build Real Recorded CC0 Audio Mix (`-16 LUFS`)
```bash
# 1. Fetch real recorded CC0 Kenney Impact & RPG foley (181 .ogg files) + PD Gunshots
mkdir -p /tmp/cc0_foley && cd /tmp/cc0_foley
git clone --depth 1 https://github.com/Boyquotes/kenney-impact-sounds-for-godot.git impact
git clone --depth 1 https://github.com/Boyquotes/kenney-rpg-audio-for-godot.git rpg
curl -sSL -A 'yt-studio-foley/1.0' -o /tmp/cc0_foley/gunshots_pd.ogg \
  'https://upload.wikimedia.org/wikipedia/commons/e/ee/Gunshots_8.ogg'

# 2. Mix continuous Kokoro bm_george VO + CC0 foley + ducked music bed
/home/azureuser/yt-studio/.venv/bin/python pipeline/flipbook_24fps/mix_flipbook_15s_cc0.py
```

### Step 4 — Stitch, Mux & Upscale to `1080×1920`
```bash
ffmpeg -y -i /tmp/fb24_part1.mp4 -i /tmp/fb24_part2.mp4 -i /tmp/flipbook_15s_cc0_mix.wav \
  -filter_complex "[0:v][1:v]concat=n=2:v=1:a=0,scale=1080:1920:flags=lanczos,setsar=1[v]" \
  -map "[v]" -map 2:a -r 24 \
  -c:v libx264 -pix_fmt yuv420p -crf 18 -preset medium \
  -c:a aac -b:a 192k -shortest -movflags +faststart \
  /tmp/flipbook_15s_24fps_final.mp4
```

---

## 3. Battle-Tested Gotchas & Safeguards

1. **Blender 4.2.3 `--cycles` CLI collision:** Never pass `--cycles` after `--`; Blender's Cycles add-on parses `argv` and crashes with `SystemExit: 2`. Always pass engine flags via env vars (`USE_EEVEE=0`).
2. **Headless `BLENDER_EEVEE_NEXT` hang on Colab:** Headless EEVEE Next stalls at 0 frames on Colab L4. Use **Cycles OPTIX at 10 samples** (~4s/frame on L4, proven reliable).
3. **Always pass `--python-exit-code 1` to Blender** and capture stdout/stderr to a log file; otherwise Blender exits `0` on Python exceptions.
4. **Multi-scene VRAM segfault (`exit 139`):** Running >12 scenes in one Blender process causes OPTIX VRAM SIGSEGV. Always spawn 1 Blender subprocess per scene.
5. **Colab CLI reliability:**
   - Wait 6s after `colab new` and retry uploads 3× to avoid proxy DNS `NameResolutionError`.
   - Always download from the exact output path (`/content/flipbook_15s_30fps_out/flipbook_15s_30fps_silent.mp4`).
   - If `colab exec` drops websocket mid-run, poll `colab download` before stopping the session.
   - Always run `colab stop -s <name>` immediately after verifying the local download.
6. **Windows PowerShell 5.1 UTF-8 BOM:** `Set-Content -Encoding UTF8` writes a BOM (`U+FEFF`) that breaks Python on Colab. Always write scripts without BOM.
7. **TTS voice overlap:** Always trim silence and place lines using a dynamic cursor (`t_start = max(target_t, cursor + 0.18)`) rather than hardcoded timestamps.
8. **NEVER upload >25 MB zips to Colab:** Colab's upload proxy drops large HTTP POSTs (`ConnectionAbortedError 10053`). Upload only tiny JSON/Python files and run `flipbook_engine.py` directly inside Colab.
9. **NEVER use `OPTIX` denoiser on Colab:** Colab's driver lacks OptiX AI Denoiser (`Failed to create OptiX denoiser`). Always use `OPENIMAGEDENOISE` (`denoising_use_gpu = False`) with `8` samples at `960×540` → Lanczos `1920×1080` (~3× faster & cleaner).
10. **Mandatory Visual QA Gate:** Never deliver a full video without first rendering and visually inspecting a 6-scene contact sheet (`PREVIEW_MODE=1` / `qa_sheet_v2.jpg`) to verify lighting, sky/landmark backdrop, stylized materials, and physical acting.
11. **Single-hit SFX only:** Never feed multi-second unedited gunshot compilations directly into `sfx_map.json`; always slice crisp `0.4–0.5s` single hits with clean tail fades, and avoid cartoonish BGM tracks (*Sneaky Snitch*) on serious history/war stories.


---

## v3 Battle-Tested Production Safeguards (24fps Living-World Upgrade)

12. **ALWAYS Enable `scene.render.use_persistent_data = True` + True GPU Prototype Instancing:** Without `use_persistent_data = True`, Cycles rebuilds all OptiX BVHs from scratch on every single frame (`6.37s/frame` overhead). Enabling it + sharing mesh data across prototypes cuts render time **14×** (`7.88s` → `0.57s/frame` on L4).
13. **Characters at True `24 fps` ("on ones") Inside `24 fps` Camera:** Running `flipbook_engine.py --fps 24` eliminates `12-vs-24` panning judder at **zero extra Blender render cost**, paired with multi-phase keyframed acting (`anticipation → action → reaction` using `ease_io` / `ease_out_back`).
14. **Zero Boiling Noise Without Slow CPU OIDN:** Use `24` Cycles samples + `scene.cycles.use_animated_seed = False` (`seed = 0`) + `ffmpeg -vf "hqdn3d=1.6:1.6:3.5:3.5,scale=1920:1080:flags=lanczos"`. Avoids Colab OptiX denoiser crashes and avoids `+5s/frame` CPU OIDN stalls.
15. **Zero Large Uploads to Colab (`>5 MB`):** Never upload big `.zip` or `.wav` files over `colab upload` (Windows proxy can drop with `ConnectionAbortedError 10053`). Upload only `<50 KB` JSON/Python scripts and generate flipbooks + download BGM directly inside Colab.
16. **Realistic Living PBR World (Never Flatten Poly Haven Shaders):** Keep native PBR materials (no matte-toy override, no primitive cube buildings), and animate the world: wind-swaying trees/grass (`NOISE` f-curves), flickering lantern & distant campfire lights, rising glowing embers, and synced physical prop reactions + muzzle-flash light spikes.
17. **Google Drive Asset Cache:** When Drive is mounted (`colab drivemount`), `forge_from_shots_colab.py` automatically caches Poly Haven 3D models & HDRIs in `/content/drive/MyDrive/yt_studio_cache/ph_studio_assets`.
