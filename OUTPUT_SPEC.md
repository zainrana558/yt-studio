# YT-Studio Universal Output & Outbox Specification (`OUTPUT_SPEC.md`)

> Locked in Phase 0. Every episode exported by `run_episode.py` / `run_batch.py` MUST satisfy 100% of these constraints before entering `outbox/`.

---

## 1. Master Video & Audio Specification (LOCKED)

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

## 2. Outbox Delivery Layout (`outbox/<YYYY-MM-DD>_<slug>/`)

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
