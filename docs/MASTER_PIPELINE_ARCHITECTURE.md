# Master Zero-Hardcoding Studio Architecture (`yt-studio`)

This document defines the unified, story-agnostic production architecture that fuses all four studio playbooks — **Technical Pipeline**, **Cinema Directing**, **Animation Acting**, and **Scriptwriting** — with **zero hardcoding**, **zero contradictions**, and **millisecond-locked audio-visual sync**.

---

## 1. Core Architectural Laws (Zero Contradictions)

1. **Zero Hardcoding (Story-Agnostic Engine):** No story-specific timestamps, frame numbers, camera coordinates, or character poses are ever hardcoded in Python. Every new episode (history, science, mystery, biography) is driven 100% by declarative JSON artifacts generated from a Director's vision.
2. **Word-Anchored Sync (Audio is the Master Clock):** The Director specifies timing **symbolically** (e.g., `"anchor": "on_word:jammed"`, `"offset_s": -0.35`, `"pre_silence_s": 0.30`). Only *after* real TTS + Whisper word-level alignment runs do exact millisecond and frame numbers exist (`audio_timeline.json`).
3. **One Star Per Beat (No Camera vs. Acting Fight):**
   - **Acting Beat** (`star: "acting"`): Subtle micro-expressions, eye-darts, double-takes, or lip-sync punchlines → camera stays calm (gentle 3% push-in + Graph Editor `NOISE` micro-float).
   - **Camera Beat** (`star: "camera"`): Whip pans, Dolly Zooms, or sweeping dollies → characters hold bold, high-contrast silhouettes so motion blur doesn't hide facial acting.
4. **Budgeted Signature Moves (No Gimmick Fatigue):** Per 60 seconds, the Director enforces strict quotas: max **1 Dolly Zoom**, **2–3 Silence-Before-Impact drops (`0.25–0.40s`)**, **2–3 Motion-Blurred Whip Pans**, **2–3 Double-Takes**, and **1–2 Background Irony Gags**.
5. **Intentional Audio Restraint:** Both **Music** and **SFX** have explicit `"NONE"` / quiet zones — silence and dynamic loudness contrast are what make hero impacts land.

---

## 2. Optimal 5-Stage Production Order

```
[Topic / Brief]
       │
       ▼
Stage 0: DIRECTOR PRE-PRODUCTION (story_sketch.md + director_plan.json)
       │  • Envisions the whole film & sketches scene-by-scene beatboard
       │  • Writes script (Hook + But/Therefore + Comedy + Open Loops)
       │  • Directs vocal tone/speed per beat (calm, sarcastic, excited, suspense)
       │  • Maps Music states & Silence drops (mood, volume_db, fade_s, or NONE)
       │  • Spots SFX with word anchors & loudness tiers (quiet/foley/hero/NONE)
       │  • Directs Camera Rigs (lens, move, star) & Character Acting cues
       │
       ▼
Stage 1: MASTER AUDIO & WORD-LOCK ENGINE (audio_timeline.json + master_mix.wav)
       │  • Synthesizes directed Kokoro VO with exact mood speed & pause beats
       │  • Runs Whisper word-level alignment -> resolves EVERY symbolic anchor to ms
       │  • Builds dynamic music score (crossfades + true dead silence drops)
       │  • Places real CC0 foley/SFX at exact ms with directed loudness_db & J-cuts
       │  • Extracts 12fps lip-sync viseme track shifted 2 FRAMES EARLY
       │  • Loudnorm master to -16 LUFS (-1.5 dBTP)
       │
       ├─────────────────────────────┐
       ▼                             ▼
Stage 2: CAMERA COMPILER        Stage 3: 2D ACTING & FLIPBOOK ENGINE
(shots.json)                    (flipbook_engine.py -> seqs.zip)
 • Converts director_plan +      • Reads audio_timeline.json (exact visemes!)
   audio_timeline -> exact 24fps • Anti-twinning asymmetric pose grammar
   separate Blender Camera Rigs  • Unified Eye Mask (brows+lids+pupils+cheeks)
 • timeline_markers switching    • Ed Hooks macros: eye_dart, strategic_blink,
 • Sparse BEZIER + NOISE float     double_take, 2-frame hit_stop
 • Cycles Motion Blur + WhipPan  • Automatic 2-frame overlap (hats/necks/tails)
       │                             │
       └──────────────┬──────────────┘
                      ▼
Stage 4: 3D DIORAMA FORGE & MASTERING (Colab GPUs + manhwa-vm)
 • Loads Poly Haven CC0 diorama kit & lighting mood from director_plan.json
 • 1 Blender subprocess per scene (Cycles OPTIX 10 samples, Motion Blur ON)
 • Sharded across Colab GPUs (FRAME_START/FRAME_END) -> auto-download & auto-stop
 • FFmpeg stitch + mux master_mix.wav + Lanczos upscale (1920x1080 16:9 or 1080x1920 9:16)
 • Automated QA gate (duration, loudness, sync, zero blank/corrupt frames)
```

---

## 3. The Director's Master Contract (`director_plan.json`)

Every beat in `director_plan.json` is completely self-contained and story-agnostic:

```json
{
  "episode_id": "emu-war-60s",
  "aspect": "16:9",
  "fps": 24,
  "budget_audit": {
    "dolly_zooms": 1,
    "whip_pans": 2,
    "silence_drops": 3,
    "double_takes": 2
  },
  "beats": [
    {
      "id": "b04_gun_jam",
      "connector": "BUT",
      "star": "acting",
      "visual_sketch": "Meredith aims smugly; O'Halloran pulls trigger -> dry metallic click -> 2f eye dart down to crooked drum -> blink -> explosive panic.",
      "world_kit": "outback_sandbag_ambush",
      "lighting": "golden_day",
      "vo": {
        "text": "The machine gun jammed after twelve rounds.",
        "delivery": "deadpan_sarcastic",
        "speed": 1.15,
        "pre_silence_s": 0.30,
        "post_hold_s": 0.35
      },
      "music": {
        "state": "CUT_TO_SILENCE",
        "track": "NONE",
        "volume_db": -99,
        "fade_out_s": 0.08
      },
      "sfx": [
        {
          "anchor": "beat_start+0.05",
          "tag": "metal_click_dry",
          "loudness_tier": "hero",
          "volume_db": -4.0
        },
        {
          "anchor": "on_word:twelve",
          "tag": "metal_clunk_jam",
          "loudness_tier": "foley",
          "volume_db": -10.0
        }
      ],
      "camera": {
        "rig_type": "tight_cu",
        "lens_mm": 54,
        "fstop": 1.8,
        "move": "subtle_push_in_3pct",
        "roll_deg": 3.0,
        "transition_in": "hard_cut"
      },
      "acting": [
        {
          "char": "ohalloran",
          "pose": "gun_jam_freeze",
          "emotion": "shock",
          "macro": "eye_dart_down_then_blink",
          "asymmetry": 0.7,
          "lip_sync_source": "none"
        },
        {
          "char": "meredith",
          "pose": "slow_burn_stare",
          "emotion": "deadpan_to_angry",
          "macro": "double_take",
          "lip_sync_source": "none"
        }
      ]
    }
  ]
}
```

---

## 4. Standardized Audio Mixing & Loudness Tiers

To guarantee crystal-clear voice intelligibility, real suspense, and zero muddy noise:

| Layer | Role | Target Level (Relative to VO `0 dB`) | When to Use / Mute |
| :--- | :--- | :--- | :--- |
| **Voiceover (`bm_george`)** | Anchor | **`0 dB` (Master `-16 LUFS`)** | Modulate speed & pause per delivery: `calm/deadpan` (`1.08×`), `suspense` (`0.98×` + pauses), `sarcastic` (`1.15×`), `excited` (`1.24×`). |
| **Music Bed** | Emotional glue | **`-18 dB` open / `-26 dB` ducked under VO** | Match scene mood (`sneaky`, `tense_pulse`, `epic_build`, `chase`). **CUT TO `NONE` (`-inf`)** for `0.25–0.40s` before major punchlines or deadpan drops! |
| **SFX — Ambient** | World texture | **`-22 dB` to `-18 dB`** | Subtle wind, distant footsteps, rustling cloth. Mute completely during silence drops. |
| **SFX — Foley** | Grounding motion | **`-12 dB` to `-9 dB`** | Footsteps, leather/belt, reload clicks, swishes. Only spot on **visible actions** — never spam every frame. |
| **SFX — Hero Impact** | Punctuation | **`-5 dB` to `-3 dB`** | Gunshots, dry jam *CLICK* in silence, hat-snatch slap, whip-pan whoosh. Reserved for 1–2 focal hits per beat! |

---

## 5. Build Checklist for Scaling Any New Episode
1. **Generate `story_sketch.md` + `director_plan.json`** (reviewed & linted against `SCRIPTWRITING_STORYTELLING_PLAYBOOK.md` and `budget_audit` quotas).
2. **Run `build_master_audio.py`** → outputs `audio_timeline.json` (with exact Whisper word timestamps + 2-frame-early lip-sync visemes) + `master_mix.wav` (`-16 LUFS`).
3. **Run `compile_shots.py` + `flipbook_engine.py`** → generates exact beat-locked `shots.json` and zero-loop `12 fps` character flipbook PNGs.
4. **Run `forge_colab.py`** → renders true `24 fps` Cycles OPTIX scenes (`16:9` or `9:16`), stops all GPUs, muxes `master_mix.wav`, upscales, and runs QA.
