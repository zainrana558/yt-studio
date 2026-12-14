# Master Zero-Hardcoding Studio Architecture (`yt-studio`)

This document defines the unified, story-agnostic production architecture that fuses all five studio pillars — **Technical Pipeline**, **Cinema Directing**, **Animation Acting**, **Scriptwriting**, and **Custom Voice LoRA + MMAudio Foley** — with **zero hardcoding**, **zero contradictions**, and **millisecond-locked audio-visual sync**.

---

## 1. Core Architectural Laws (Zero Contradictions)

1. **Zero Hardcoding (Story-Agnostic Engine):** No story-specific timestamps, frame numbers, camera coordinates, prompts, or poses are ever hardcoded in Python. Every new episode (history, science, mystery, biography) is driven 100% by declarative JSON artifacts generated from a Director's vision.
2. **Word-Anchored Sync (Voice is the Master Clock):** The Director specifies timing **symbolically** (e.g., `"anchor": "on_word:jammed"`, `"offset_s": -0.35`, `"pre_silence_s": 0.30`). Only *after* real TTS + `faster-whisper` word-level alignment runs do exact millisecond and frame numbers exist (`audio_timeline.json`).
3. **One Star Per Beat (No Camera vs. Acting Fight):**
   - **Acting Beat** (`star: "acting"`): Subtle micro-expressions, eye-darts, double-takes, or lip-sync punchlines → camera stays calm (gentle 3% push-in + Graph Editor `NOISE` micro-float).
   - **Camera Beat** (`star: "camera"`): Whip pans, Dolly Zooms, or sweeping dollies → characters hold bold, high-contrast silhouettes so motion blur doesn't hide facial acting.
4. **Budgeted Signature Moves (No Gimmick Fatigue):** Per 60 seconds, the Director enforces strict quotas: max **1 Dolly Zoom**, **2–3 Silence-Before-Impact drops (`0.25–0.40s`)**, **2–3 Motion-Blurred Whip Pans**, **2–3 Double-Takes**, and **1–2 Background Irony Gags**.
5. **Intentional Audio Restraint:** Both **BGM** and **Foley/SFX** honor explicit `"CUT_TO_SILENCE"` / `"NONE"` zones — true silence and dynamic loudness contrast are what make hero impacts land.

---

## 2. Optimal 5-Stage Production Order

```
[Topic / Brief]
       │
       ▼
Stage 0: DIRECTOR PRE-PRODUCTION (story_sketch.md + director_plan.json)
       │  • Envisions the whole film & sketches scene-by-scene beatboard
       │  • Writes script (Hook + But/Therefore + Comedy + Open Loops)
       │  • Directs per-beat voice emotion from 11 trained LoRA refs:
       │    (calm, chuckling, curious, dramatic, excited, explainer,
       │     natural, reflective, surprised, urgent, witty)
       │    + native paralinguistic tags ([chuckle], [sigh], [gasp], [laugh])
       │  • Maps BGM mood & Silence drops (track, volume_db, fade_s, or NONE)
       │  • Spots Hero SFX with word anchors & loudness tiers + MMAudio scene prompt
       │  • Directs Camera Rigs (lens, move, star) & Character Acting cues
       │
       ▼
Stage 1: VOICE & WORD-LOCK ENGINE (pipeline/studio/build_director_audio.py)
       │  • Loads fine-tuned Chatterbox-Turbo LoRA (models/voice/chatterbox_turbo_lora.pt)
       │    + 11-emotion refs (models/voice/emotion_refs.json)
       │  • Synthesizes every beat in its exact directed emotion + pre/post silence
       │  • Runs faster-whisper word alignment -> resolves EVERY symbolic anchor to ms
       │  • Extracts 12fps lip-sync viseme track shifted 2 FRAMES EARLY
       │  • Outputs: vo_master.wav + audio_timeline.json (Master Clock!)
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
Stage 4A: 3D DIORAMA FORGE (Colab GPUs)
       │  • Loads Poly Haven CC0 diorama kit & lighting mood from director_plan.json
       │  • 1 Blender subprocess per scene (Cycles OPTIX 10 samples, Motion Blur ON)
       │  • Sharded across Colab GPUs (FRAME_START/FRAME_END) -> auto-stop
       │  • Outputs: silent_24fps.mp4
       ▼
Stage 4B: VIDEO-TO-FOLEY (pipeline/studio/run_mmaudio_from_plan.py)
       │  • Feeds lightweight preview of silent_24fps.mp4 + compiled Director foley prompt
       │    into hkchengrex/MMAudio (large_44k_v2) on Colab T4 (~15s inference)
       │  • Outputs: mmaudio_foley.wav (frame-synced 44.1 kHz stereo foley)
       ▼
Stage 4C: 4-STEM MASTER MIX & FINAL ASSEMBLY (pipeline/studio/master_mix_4stem.py)
          • Mixes VO (0 dB) + gated MMAudio foley (-10 dB) + Hero CC0 SFX (-4 dB)
            + sidechain-ducked BGM (-18/-26 dB, cut to -inf on Silence drops)
          • Loudnorm master to -16 LUFS (-1.5 dBTP)
          • FFmpeg mux + Lanczos upscale (1920x1080 16:9 or 1080x1920 9:16) + QA gate
```

---

## 3. Wired Voice & SFX Engines (`docs/VOICE_AND_SFX_RUNBOOK.md`)

| Component | Default Engine | Location |
| :--- | :--- | :--- |
| **Narrator Voice (11 Emotions)** | **Chatterbox-Turbo + LoRA** (`72` GPT-2 Conv1D layers, `0%` latency overhead after merge, supports `[chuckle]`, `[sigh]`, `[gasp]`, `[laugh]`, `[clear throat]`) | `models/voice/chatterbox_turbo_lora.pt` + `models/voice/emotion_refs.json` |
| **Fallback Voice** | Standard Chatterbox T3 LoRA (`models/voice/chatterbox_t3_lora.pt`) or Kokoro `bm_george` | `models/voice/chatterbox_t3_lora.pt` |
| **Video-Synced Foley** | **MMAudio (`large_44k_v2`)** watching actual rendered frames + Director foley prompt | `pipeline/studio/run_mmaudio_from_plan.py` |
| **Hero SFX Accents** | Real recorded CC0 Kenney Impact/RPG + PD gunshots + whip-pan whoosh | `assets/sfx/` & `/tmp/cc0_foley/` |
| **Background Music (BGM)** | Copyright-safe instrumental beds (Gemini Lyria `lyria-3.5` / FreePD / YT Audio Library) | `assets/music/` |

---

## 4. Standardized 4-Stem Audio Mixing & Loudness Tiers

| Stem | Role | Target Level (Relative to VO `0 dB`) | Restraint / Silence Rule |
| :--- | :--- | :--- | :--- |
| **1. Voiceover (Chatterbox-Turbo LoRA)** | Primary Anchor | **`0 dB` (Master `-16 LUFS`)** | Each beat selects one of 11 trained emotion refs (`calm`, `witty`, `chuckling`, `dramatic`, `excited`, `urgent`, `surprised`, `curious`, `explainer`, `natural`, `reflective`). |
| **2. MMAudio Video-to-Foley** | Organic world foley | **`-11 dB` to `-9 dB`** | Automatically gated to `-inf` during any beat with `music.state == "CUT_TO_SILENCE"` or `sfx_mute: true` so dead-silence punches stay razor clean. |
| **3. Hero CC0 SFX Accents** | Comedic / Action punctuation | **`-5 dB` to `-3 dB`** | Word-anchored (`on_word:jammed`, `beat_start-0.35` J-cut) for whip-pan whooshes, dry clicks in silence, and impacts. Max 1–2 hero hits per beat. |
| **4. Music Bed (BGM)** | Suspense & Pace | **`-18 dB` open / `-26 dB` ducked under VO** | Crossfades by beat mood. **CUTS TO `-inf`** for `0.25–0.40s` before major punchlines or deadpan drops. |
