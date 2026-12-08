#!/home/azureuser/yt-studio/.venv/bin/python
"""Local CPU TTS generator using Kokoro-82M + ffmpeg loudnorm (-16 LUFS, mono, 24 kHz).

Usage:
  .venv/bin/python scripts/tts.py                       # reads out/script.md -> assets/vo.wav
  .venv/bin/python scripts/tts.py --voice bm_george     # choose voice
  .venv/bin/python scripts/tts.py --text "..." --output assets/tts_sample_male.wav --voice bm_george
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from kokoro import KPipeline

SAMPLE_RATE = 24000
DEFAULT_VOICE = "bm_george"
DEFAULT_SPEED = 0.94
CHUNK_PAUSE_MS = 250
PAYOFF_PAUSE_MS = 600
TARGET_LUFS = -14.0  # Shorts-loud speech target

# Per-beat delivery pacing driven by storyboard beat_type (storyboard.json).
#   speed_mult: multiplies the base speed; pre_pause_ms: silence inserted BEFORE the beat's line.
BEAT_PACING = {
    "hook": {"speed_mult": 1.06, "pre_pause_ms": 0},
    "setup": {"speed_mult": 1.0, "pre_pause_ms": 0},
    "twist": {"speed_mult": 0.98, "pre_pause_ms": 250},
    "payoff": {"speed_mult": 1.03, "pre_pause_ms": 0},  # punchier emphasis
    "loop": {"speed_mult": 1.0, "pre_pause_ms": 0},
}
NORMAL_GAP_MS = 150  # dead air between normal sentences: 120-180 ms
GAP_MIN_MS, GAP_MAX_MS = 120, 180


def tighten_silence(wav_in: Path, wav_out: Path, keep_ms: int = NORMAL_GAP_MS) -> None:
    """FFmpeg silenceremove: collapse internal dead air longer than 180 ms down to keep_ms (120-180 ms band)."""
    keep = max(GAP_MIN_MS, min(GAP_MAX_MS, keep_ms)) / 1000.0
    af = (
        "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.02:"
        f"stop_periods=-1:stop_duration={GAP_MAX_MS / 1000.0}:stop_threshold=-45dB:stop_silence={keep}"
    )
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(wav_in), "-af", af, str(wav_out)],
        check=True,
    )

# Keep CPU usage polite on shared 4-core VM
torch.set_num_threads(3)

VOICE_LANG_PREFIX = {
    "a": "a",  # American English
    "b": "b",  # British English
    "e": "e",  # Spanish
    "f": "f",  # French
    "h": "h",  # Hindi
    "i": "i",  # Italian
    "j": "j",  # Japanese
    "p": "p",  # Brazilian Portuguese
    "z": "z",  # Mandarin Chinese
}


def lang_code_for_voice(voice: str) -> str:
    if not voice:
        return "a"
    return VOICE_LANG_PREFIX.get(voice[0].lower(), "a")


def extract_spoken_chunks(markdown_text: str) -> list[str]:
    """Extract spoken lines only from out/script.md (no headings, timestamps, stage notes, or metadata)."""
    # Drop fenced code blocks and HTML comments
    text = re.sub(r"```.*?```", "", markdown_text, flags=re.S)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)

    chunks: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        # Skip markdown headings, horizontal rules, tables, metadata lists
        if line.startswith("#") or line.startswith("---") or line.startswith("***") or line.startswith("|"):
            continue
        if re.match(r"^[-*]\s+\*\*[^*]+:\*\*", line):
            continue
        if re.match(r"^(word count|duration|format|topic|tone|voice|notes?)\s*:", line, re.I):
            continue

        # Strip blockquote prefix
        line = re.sub(r"^>\s*", "", line)
        # Strip leading list bullet if spoken lines are bulleted
        line = re.sub(r"^[-*]\s+", "", line)
        # Strip leading bold/plain beat or timestamp labels:
        # e.g. "**0-4s (Hook):** ...", "[0:00-0:04] ...", "(0-4s) ...", "0–4s: ...", "Beat 1 (0-4s):"
        line = re.sub(
            r"^(?:\*\*|__)?(?:beat\s*\d+|hook|payoff|loop(?:-back)?|intro|outro|vo|voiceover)?\s*"
            r"[\[\(]?\s*\d{1,2}(?::\d{2})?\s*[-–—]\s*\d{1,2}(?::\d{2})?\s*s?\s*[\]\)]?"
            r"(?:\s*\([^)]*\))?\s*:?(?:\*\*|__)?\s*",
            "",
            line,
            flags=re.I,
        )
        # Strip standalone bracketed stage directions like [pause] or (pause 600ms)
        line = re.sub(r"\[[^\]]*\]", "", line)
        line = re.sub(r"\((?:pause|beat|sfx|visual|cut|b-roll)[^)]*\)", "", line, flags=re.I)
        # Strip markdown emphasis/backticks
        line = re.sub(r"[*_`]+", "", line)
        # Strip surrounding quotes if whole line is quoted
        line = line.strip()
        if len(line) >= 2 and line[0] in '""\'' and line[-1] in '""\'':
            line = line[1:-1].strip()
        # Normalize whitespace
        line = re.sub(r"\s+", " ", line).strip()

        if line and re.search(r"[A-Za-z0-9]", line):
            chunks.append(line)

    return chunks


def synth_chunks(
    chunks: list[str],
    voice: str,
    speed: float,
    chunk_pause_ms: int = CHUNK_PAUSE_MS,
    payoff_pause_ms: int = PAYOFF_PAUSE_MS,
) -> np.ndarray:
    lang_code = lang_code_for_voice(voice)
    pipeline = KPipeline(lang_code=lang_code, repo_id="hexgrad/Kokoro-82M")

    rendered: list[np.ndarray] = []
    for idx, chunk in enumerate(chunks):
        pieces: list[np.ndarray] = []
        for _, _, audio in pipeline(chunk, voice=voice, speed=speed, split_pattern=r"\n+"):
            arr = audio.detach().cpu().numpy() if hasattr(audio, "detach") else np.asarray(audio, dtype=np.float32)
            pieces.append(arr.astype(np.float32))
        if not pieces:
            continue
        chunk_audio = np.concatenate(pieces)
        # Trim leading/trailing near-silence gently so pauses are deterministic
        nz = np.where(np.abs(chunk_audio) > 1e-4)[0]
        if nz.size > 0:
            start = max(0, int(nz[0]) - int(0.015 * SAMPLE_RATE))
            end = min(len(chunk_audio), int(nz[-1]) + int(0.025 * SAMPLE_RATE))
            chunk_audio = chunk_audio[start:end]
        rendered.append(chunk_audio)

    if not rendered:
        raise RuntimeError("No audio was synthesized from input text.")

    assembled: list[np.ndarray] = []
    for i, clip in enumerate(rendered):
        assembled.append(clip)
        if i < len(rendered) - 1:
            is_before_payoff = (i == len(rendered) - 2) and (len(rendered) >= 2)
            pause_ms = payoff_pause_ms if is_before_payoff else chunk_pause_ms
            assembled.append(np.zeros(int(SAMPLE_RATE * pause_ms / 1000.0), dtype=np.float32))

    # Add tiny clean tail pad (100 ms)
    assembled.append(np.zeros(int(SAMPLE_RATE * 0.1), dtype=np.float32))
    return np.concatenate(assembled)


def loudness_normalize(raw_wav: Path, out_wav: Path, target_lufs: float = TARGET_LUFS) -> dict[str, str]:
    """Two-pass ffmpeg loudnorm to ~-16 LUFS, mono, 24 kHz PCM16."""
    pass1 = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-y",
            "-i",
            str(raw_wav),
            "-af",
            f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11:print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )

    import json

    match = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", pass1.stderr)
    if match:
        stats = json.loads(match.group(0))
        af = (
            f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11:linear=true:"
            f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
            f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
            f"offset={stats['target_offset']}"
        )
    else:
        stats = {}
        af = f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11"

    pass2 = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-y",
            "-i",
            str(raw_wav),
            "-af",
            af,
            "-ac",
            "1",
            "-ar",
            str(SAMPLE_RATE),
            "-c:a",
            "pcm_s16le",
            str(out_wav),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    _ = pass2
    return stats


def measure_wav(path: Path) -> tuple[float, int, int]:
    info = sf.info(str(path))
    return info.duration, info.samplerate, info.channels


def main() -> int:
    parser = argparse.ArgumentParser(description="Synthesize voiceover locally with Kokoro-82M.")
    parser.add_argument("--input", type=Path, default=Path("out/script.md"), help="Input script markdown file.")
    parser.add_argument("--text", type=str, default=None, help="Direct text override (use '||' to separate chunks).")
    parser.add_argument("--output", type=Path, default=Path("assets/vo.wav"), help="Output WAV path.")
    parser.add_argument("--voice", type=str, default=DEFAULT_VOICE, help="Kokoro voice name.")
    parser.add_argument("--speed", type=float, default=DEFAULT_SPEED, help="Speech speed multiplier.")
    parser.add_argument("--chunk-pause-ms", type=int, default=CHUNK_PAUSE_MS)
    parser.add_argument("--payoff-pause-ms", type=int, default=PAYOFF_PAUSE_MS)
    args = parser.parse_args()

    if args.text is not None:
        chunks = [c.strip() for c in args.text.split("||") if c.strip()]
    else:
        if not args.input.exists():
            print(f"ERROR: Script file not found: {args.input}", file=sys.stderr)
            return 2
        chunks = extract_spoken_chunks(args.input.read_text(encoding="utf-8"))

    if not chunks:
        print("ERROR: No spoken lines extracted.", file=sys.stderr)
        return 2

    print(f"[tts] engine=kokoro voice={args.voice} speed={args.speed} chunks={len(chunks)}")
    audio = synth_chunks(
        chunks,
        voice=args.voice,
        speed=args.speed,
        chunk_pause_ms=args.chunk_pause_ms,
        payoff_pause_ms=args.payoff_pause_ms,
    )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".wav", dir=str(args.output.parent), delete=False) as tmp:
        raw_path = Path(tmp.name)

    try:
        sf.write(str(raw_path), audio, SAMPLE_RATE, subtype="PCM_16")
        loudness_normalize(raw_path, args.output, target_lufs=TARGET_LUFS)
    finally:
        if raw_path.exists():
            os.unlink(raw_path)

    dur, sr, ch = measure_wav(args.output)
    print(f"[tts] saved={args.output} duration={dur:.2f}s rate={sr}Hz channels={ch}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
