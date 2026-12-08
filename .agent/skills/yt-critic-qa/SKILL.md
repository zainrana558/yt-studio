---
name: yt-critic-qa
description: Stage 10 of 10. Run pre-render and post-render hard QA gates, inspect the 4x4 contact sheet, export passed episodes to outbox/, and log feedback via record_feedback.py.
---

# Stage 10: Critic QA & Self-Learning Loop (`yt-critic-qa`)

## Pre-Render Hard Gates
1. Duration strictly `30.0–60.0s` (never under 30s).
2. `0` consecutive duplicate framings, `>= 25%` offscreen cutaways, `<= 35%` sidekick, `0` permanent title banners.
3. Layout bounding-box collision check (host vs. captions vs. split-screen headlines/props).
4. Ground-truth `vo.json` vs. `lines.json` 100% word match (zero ASR typos).
5. All promoted gates in `.agent/memory/hard_qa_gates.json` MUST pass.

## Post-Render Hard Gates & Self-Learning
1. FFmpeg `freezedetect`, `blackdetect`, `silencedetect` (`< 80ms` trailing loop trim), and `ebur128` (`-14.0 LUFS ±0.5`, `<= -2.0 dBFS` true peak).
2. Generate & visually inspect the **4×4 contact sheet** (`contact_sheet_4x4.png`).
3. On PASS: export `final.mp4`, `thumbnail.png`, `contact_sheet_4x4.png`, and `post.txt` to `outbox/<date>_<slug>/` and append a one-line summary to `outbox/README.txt`.
4. Always run `scripts/record_feedback.py` so any flaw seen **3+ times** automatically promotes to a **HARD QA GATE**.
