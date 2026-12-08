---
name: yt-memory-and-research
description: Stage 1 of 10. Read persistent .agent/memory/ files, check anti-repetition history, and assemble a verified 8-15 fact spine from 2+ sources before scripting.
---

# Stage 1: Memory & Research (`yt-memory-and-research`)

## Required Reads (Before Research)
1. `.agent/memory/taste_and_dos_donts.md`
2. `.agent/memory/lessons_learned.md` & `.agent/memory/hard_qa_gates.json`
3. `.agent/memory/episode_history.jsonl` (avoid repeating topics, visual tropes, or hooks from the last 10 episodes)
4. `.agent/memory/asset_catalog.json` (know which props/backdrops already exist locally)

## Deliverables
- Verify **8–15 concrete facts** from **2+ independent sources** (exact dates, names, locations, numbers, and any historical uncertainty hedged accurately).
- Score topic candidates on **visual fit**, **twist surprise**, and **evergreen replay value**.
- Save `episodes/<slug>/research.json` with `slug`, `genre`, `sources`, `fact_spine`, and `anti_repetition_check: "PASS"`.
