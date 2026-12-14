# YT-Studio Output & Outbox Specification (`OUTPUT_SPEC.md`)

The repo has two pipelines with two output profiles. Pick the profile by pipeline, not by date:

| Profile | Pipeline | Format | Section |
| :--- | :--- | :--- | :--- |
| **Shorts** (vertical) | `scripts/run_episode.py` / `run_batch.py` + Remotion (`PIPELINE_CONTEXT.md`) | `1080×1920`, `60 fps`, `30–60 s`, `-14 LUFS` | §1–2 |
| **Studio** (horizontal) | `pipeline/studio/` + Blender on Colab (`README.md`) | `1920×1080`, `24 fps`, `-16 LUFS` | §3 |

---

## 1. Shorts Profile: Master Video & Audio Specification (LOCKED)

> Locked in Phase 0. Every episode exported by `run_episode.py` / `run_batch.py` MUST satisfy 100% of these constraints before entering `outbox/`. Enforced by `scripts/critic_qa.py`. These rules do **not** apply to the Studio pipeline (§3).

| Parameter | Locked Requirement | QA Enforcement |
| :--- | :--- | :--- |
| **Resolution** | `1080×1920` (9:16 vertical) | Hard fail if mismatch |
| **Frame Rate** | `60 fps` (or `30 fps` draft only — final master `60 fps`) | Hard fail if mismatch |
| **Duration** | **`30.0s – 60.0s` (NEVER under 30s, NEVER over 60s)** | Hard fail (`critic_qa.py`) |
| **Video Codec** | `H.264` (`libx264`), `yuv420p`, `crf 18–22`, `+faststart` | Hard fail if non-yuv420p |
| **Audio Codec** | `AAC-LC`, `192 kbps`, `48 kHz`, stereo | Hard fail if silent/missing |
| **Integrated Loudness** | **`-14.0 LUFS`** (`±0.5 LU` tolerance) | Verified via FFmpeg `ebur128` |
| **True Peak Ceiling** | **`<= -2.0 dBFS` (`-2.0 dBTP`)** | Hard fail if `> -1.8 dBTP` |
| **Loop Trim** | Trailing silence `< 80 ms` for seamless loop | Hard fail (`silencedetect`) |
| **Caption Safe Zone** | `y = 70%–75%` of frame height (`1344–1440px`), zero bottom-20% intrusion, zero character/headline collision | Hard fail (bounding-box check) |

---

## 2. Shorts Profile: Outbox Delivery Layout (`outbox/<YYYY-MM-DD>_<slug>/`)

Every QA-passed episode is packaged into a self-contained folder for zero-API manual posting to **Facebook Reels**, **Snapchat Spotlight**, and optional **YouTube Shorts**:

```text
outbox/
├── README.txt                      # Append-only daily summary log (PASS / QUARANTINE)
└── 2026-12-08_napoleon-rabbits/
    ├── final.mp4                   # 1080x1920, 30-60s, H.264, -14 LUFS / -2 dBFS
    ├── thumbnail.png               # 1080x1920 (or 1280x720) winner from Thumbnail A/B
    ├── contact_sheet_4x4.png       # 16-frame visual QA sheet
    └── post.txt                    # Copy-paste metadata for manual posting
```

### Required `post.txt` Schema
```text
TITLE: <Punchy <=60 char title, curiosity gap>

CAPTION:
<2-3 short lines summarizing the hook and twist without spoiling the punchline.>

HASHTAGS:
#history #shorts #animatedhistory #facts #storytime

FACEBOOK_HOOK:
<1-line scroll-stopping opening text overlay / first comment for Facebook Reels>

SNAPCHAT_HOOK:
<1-line ultra-punchy 4-7 word hook tailored for Snapchat Spotlight>
```

---

## 3. Studio Profile: 16:9 Master Specification (`pipeline/studio/`)

Documents what the Studio pipeline produces today (`pipeline/studio/master_mix_4stem.py`, `episodes/karansebes_1788/run_kar_fast_allinone.py`, `episodes/karansebes_1788/proof_10s/run_proof_10s_colab.py`, `docs/MASTER_PIPELINE_ARCHITECTURE.md`). It is not checked by `critic_qa.py`; there is no automated Studio QA gate yet.

| Parameter | Requirement | Set in |
| :--- | :--- | :--- |
| **Resolution** | `1920×1080` (16:9), Lanczos upscale, `setsar=1` | final FFmpeg mux |
| **Frame Rate** | `24 fps` (characters animated on ones, camera at 24) | `flipbook_engine.py`, final mux `-r 24` |
| **Duration** | No fixed rule yet (Karánsebes episode `34.4 s`, proof clip `10 s`) | `audio_timeline.json` `total_duration_s` |
| **Video Codec** | `H.264` (`libx264`), `yuv420p`, `crf 17` | final mux |
| **Audio Codec** | `AAC`, `192 kbps`, `44.1 kHz`, stereo | final mux |
| **Integrated Loudness** | **`-16 LUFS`**, `LRA 11` | `master_mix_4stem.py` (`loudnorm=I=-16:TP=-1.5:LRA=11`) |
| **True Peak Ceiling** | **`-1.5 dBTP`** | `master_mix_4stem.py` |

A vertical `1080×1920` upscale of a Studio render is allowed (`MASTER_PIPELINE_ARCHITECTURE.md`), but if it is posted as a Short it must then meet §1 (60 fps, 30–60 s, -14 LUFS) before entering `outbox/`.
