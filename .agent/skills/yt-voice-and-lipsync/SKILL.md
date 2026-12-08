---
name: yt-voice-and-lipsync
description: Stage 5 of 10. Synthesize multi-voice local CPU TTS (Pocket TTS / Chatterbox Nano / kokoro-onnx failsafe), force-align ground-truth text, and generate Rhubarb 9-viseme lip sync.
---

# Stage 5: Voice & Lip Sync (`yt-voice-and-lipsync`)

## Commercial-Safe Local Stack (`LICENSES.md`)
- **Primary CPU Student:** `kyutai-labs/pocket-tts` loading ONLY our Apache 2.0 Teacher-forged `.safetensors` states (STRICTLY BAN Kyutai CC BY-NC preset voices).
- **Optional Comedy Student:** `Chatterbox Nano` (MIT) for lines with `[chuckle]` / `[laugh]` / `[sigh]`.
- **Automatic CPU Failsafe:** `kokoro-onnx` / `Kokoro-82M` (Apache 2.0).

## Rules
- Synthesize clause-by-clause (4–8 word segments) to prevent accent drift.
- Tighten normal dead air to `120–180ms` while preserving `250–300ms` twist pre-pauses and trimming trailing loop silence to `< 80ms`.
- **Ground-Truth Forced Alignment:** Map timestamps strictly back onto `lines.json` `display_text` so zero raw ASR typos ever reach `vo.json`.
- Run offline Rhubarb Lip Sync (MIT) -> `lipsync.json` covering Preston Blair visemes `A..H, X` (with offline `wave`/`numpy` fallback).
