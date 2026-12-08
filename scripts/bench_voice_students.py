#!/home/azureuser/yt-studio/.venv/bin/python
"""Phase 5 Student Benchmark Script (`scripts/bench_voice_students.py`).

Renders the exact same ~15-second multi-character test script (1 whisper, 1 shock,
1 accented line, and 1 `[chuckle]` line) across available local CPU students
(Pocket TTS, Chatterbox Nano if installed, and Kokoro Apache 2.0), reporting
CPU realtime factor (RTF) and saving WAVs to `out/qa_phase5_bench/`.
"""

from __future__ import annotations

import json
import shutil
import tempfile
import time
from pathlib import Path

from voice_engine import run_episode_voice

PROJECT = Path(__file__).resolve().parent.parent
OUT_DIR = PROJECT / "out" / "qa_phase5_bench"

BENCH_LINES = [
    {
        "id": "b1_whisper",
        "speaker": "narrator",
        "delivery": "whisper_secret",
        "display_text": "Here is the secret Alexandre Berthier tried to hide from history.",
    },
    {
        "id": "b2_accent",
        "speaker": "napoleon",
        "delivery": "dramatic_drop",
        "cast_profile": {"gender": "male", "accent": "french", "archetype": "ruler"},
        "display_text": "Bring me the wild hares for my grand victory hunt!",
    },
    {
        "id": "b3_chuckle",
        "speaker": "berthier",
        "delivery": "deadpan_comic",
        "cast_profile": {"gender": "male", "accent": "british_rp", "archetype": "clerk"},
        "display_text": "Actually, I bought tame farm rabbits instead.",
        "tts_text": "[chuckle] Actually, I bought tame farm rabbits instead.",
    },
    {
        "id": "b4_shock",
        "speaker": "rabbit",
        "delivery": "fast_chaos",
        "cast_profile": {"species": "small_animal", "archetype": "hyper_sidekick"},
        "display_text": "Dinner is here! Charge straight for the Emperor's boots!",
    },
]


def is_installed(mod: str) -> bool:
    try:
        __import__(mod)
        return True
    except ImportError:
        return False


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    students = [
        ("pocket_tts", is_installed("pocket_tts")),
        ("chatterbox_nano", is_installed("chatterbox")),
        ("kokoro", is_installed("kokoro")),
    ]

    results = []
    for name, avail in students:
        if not avail:
            results.append({"student": name, "status": "not_installed_locally", "cpu_rtf": None})
            print(f"[bench] {name:16s} | SKIPPED (not installed in local .venv — ready for Colab/VM install)")
            continue

        with tempfile.TemporaryDirectory() as td:
            ep = Path(td) / f"bench_{name}"
            ep.mkdir(parents=True)
            (ep / "lines.json").write_text(json.dumps(BENCH_LINES, indent=2), encoding="utf-8")
            t0 = time.perf_counter()
            summary = run_episode_voice(ep, student=name)
            wall = time.perf_counter() - t0
            out_wav = OUT_DIR / f"bench_{name}.wav"
            shutil.copy2(ep / "build" / "vo.wav", out_wav)
            rec = {
                "student": name,
                "status": "OK",
                "duration_sec": summary["duration_sec"],
                "wall_sec": round(wall, 2),
                "cpu_rtf": round(wall / max(0.01, summary["duration_sec"]), 3),
                "wav": str(out_wav),
                "ground_truth_match_pct": summary["ground_truth_match_pct"],
            }
            results.append(rec)
            print(f"[bench] {name:16s} | OK | dur={rec['duration_sec']}s | wall={rec['wall_sec']}s | CPU RTF={rec['cpu_rtf']}x -> {out_wav}")

    report_path = OUT_DIR / "bench_report.json"
    report_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"[bench] Saved benchmark report -> {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
