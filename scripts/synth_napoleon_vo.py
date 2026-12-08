#!/home/azureuser/yt-studio/.venv/bin/python
"""Synthesize paced local Kokoro VO + Whisper word timestamps + Rhubarb lip sync
for 'Napoleon's Rabbit Attack (1807)' — 100% local, zero API keys.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from kokoro import KPipeline

from tts import BEAT_PACING, NORMAL_GAP_MS, TARGET_LUFS, loudness_normalize, tighten_silence

torch.set_num_threads(3)

PROJECT = Path(__file__).resolve().parent.parent
ASSET_DIR = PROJECT / "assets" / "napoleon"
PUB_DIR = PROJECT / "remotion" / "public" / "napoleon"
OUT_WAV = ASSET_DIR / "vo.wav"
OUT_JSON = ASSET_DIR / "vo.json"
OUT_LIPSYNC = ASSET_DIR / "lipsync.json"
OUT_LINES = ASSET_DIR / "lines.json"
RHUBARB_BIN = PROJECT / "tools" / "rhubarb" / "rhubarb"

SAMPLE_RATE = 24000
VOICE = "bm_george"

# (spoken_text, base_speed, beat_type, tag)
LINES: list[tuple[str, float, str, str]] = [
    (
        "In 1807, Napoleon conquered half of Europe, and then lost a battle to a horde of fluffy rabbits.",
        1.12,
        "hook",
        "s1_hook",
    ),
    (
        "After signing the Treaties of Tilsit, Napoleon wanted a grand rabbit hunt to celebrate with his top generals.",
        1.11,
        "setup",
        "s2_treaty",
    ),
    (
        "His chief of staff, Alexandre Berthier, gathered hundreds of rabbits in wooden cages across a grassy field.",
        1.11,
        "setup",
        "s3_cages",
    ),
    (
        "He made one hilarious mistake. Instead of trapping wild hares, Berthier bought tame farm rabbits from local farmers.",
        1.10,
        "twist",
        "s4_twist",
    ),
    (
        "So when the cages opened, the rabbits didn't run away. They saw Napoleon, thought he was bringing dinner, and charged straight at him.",
        1.12,
        "payoff",
        "s5_charge",
    ),
    (
        "At first, Napoleon laughed. Then hundreds of hungry bunnies swarmed his boots, climbed his coat, and forced the Emperor to swat them with his riding crop.",
        1.12,
        "payoff",
        "s6_swarm",
    ),
    (
        "Even his generals couldn't stop the furry stampede. Napoleon retreated to his carriage, flinging rabbits out the windows. And that's how...",
        1.10,
        "loop",
        "s7_retreat",
    ),
]


def trim_silence(arr: np.ndarray, thresh: float = 0.008, pad_ms: int = 30) -> np.ndarray:
    idx = np.where(np.abs(arr) > thresh)[0]
    if len(idx) == 0:
        return arr
    pad = int(SAMPLE_RATE * pad_ms / 1000)
    return arr[max(0, int(idx[0]) - pad) : min(len(arr), int(idx[-1]) + pad)]


def main() -> None:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    PUB_DIR.mkdir(parents=True, exist_ok=True)

    pipeline = KPipeline(lang_code="b", repo_id="hexgrad/Kokoro-82M")
    parts: list[np.ndarray] = []
    line_timings: list[dict] = []
    cursor = 0.0

    print("[napoleon_vo] Synthesizing paced local Kokoro VO...")
    with tempfile.TemporaryDirectory() as td:
        for idx, (text, base_speed, beat, tag) in enumerate(LINES):
            pace = BEAT_PACING[beat]
            speed = round(base_speed * pace["speed_mult"], 3)
            pieces = []
            for _, _, audio in pipeline(text, voice=VOICE, speed=speed, split_pattern=r"\n+"):
                arr = audio.detach().cpu().numpy() if hasattr(audio, "detach") else np.asarray(audio, dtype=np.float32)
                pieces.append(arr.astype(np.float32))
            clip = trim_silence(np.concatenate(pieces))
            raw_c, tight_c = Path(td) / f"c{idx}.wav", Path(td) / f"t{idx}.wav"
            sf.write(str(raw_c), clip, SAMPLE_RATE, subtype="PCM_16")
            tighten_silence(raw_c, tight_c, NORMAL_GAP_MS)
            clip = sf.read(str(tight_c), dtype="float32")[0]

            if idx > 0:
                gap_ms = max(NORMAL_GAP_MS, pace["pre_pause_ms"])
                parts.append(np.zeros(int(SAMPLE_RATE * gap_ms / 1000), dtype=np.float32))
                cursor += gap_ms / 1000.0

            dur = len(clip) / SAMPLE_RATE
            line_timings.append({
                "tag": tag,
                "beat_type": beat,
                "startSec": round(cursor, 3),
                "endSec": round(cursor + dur, 3),
                "text": text,
            })
            print(f"  {tag:12s} | {beat:6s} | {cursor:5.2f}s -> {cursor + dur:5.2f}s (speed={speed})")
            parts.append(clip)
            cursor += dur

        full = np.concatenate(parts + [np.zeros(int(SAMPLE_RATE * 0.05), dtype=np.float32)])
        raw_wav = Path(td) / "full_raw.wav"
        sf.write(str(raw_wav), full, SAMPLE_RATE, subtype="PCM_16")
        loudness_normalize(raw_wav, OUT_WAV, target_lufs=TARGET_LUFS)

        # Save line timings & copy VO
        OUT_LINES.write_text(json.dumps(line_timings, indent=2) + "\n", encoding="utf-8")
        shutil.copy2(OUT_WAV, PUB_DIR / "vo.wav")

        # Run local whisper.cpp alignment
        subprocess.run(["bash", str(PROJECT / "scripts" / "transcribe.sh"), str(OUT_WAV), str(OUT_JSON)], check=True)
        shutil.copy2(OUT_JSON, PUB_DIR / "vo.json")

        # Run local offline Rhubarb lip sync
        dlg_file = Path(td) / "dialogue.txt"
        dlg_file.write_text("\n".join(t for t, _, _, _ in LINES), encoding="utf-8")
        subprocess.run([str(RHUBARB_BIN), "-f", "json", "-d", str(dlg_file), str(OUT_WAV), "-o", str(OUT_LIPSYNC)], check=True)
        shutil.copy2(OUT_LIPSYNC, PUB_DIR / "lipsync.json")

    cues = json.loads(OUT_LIPSYNC.read_text())["mouthCues"]
    words = json.loads(OUT_JSON.read_text())
    print(f"[napoleon_vo] Done! dur={cursor + 0.05:.2f}s | {len(words)} words | {len(cues)} Rhubarb cues")


if __name__ == "__main__":
    main()
