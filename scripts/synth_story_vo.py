#!/home/azureuser/yt-studio/.venv/bin/python
"""Synthesize punchy, viral-retention 44s storytelling VO for 'How Roman Concrete Heals Itself'.

Crafted with viral-hooks + viral-youtube-shorts principles:
  - 3-layer contrarian hook landing in <1.5s ("Every bridge we build today is dying...")
  - Specific stakes & odd numbers ("zero steel", "125 AD", "2023", "half-millimeter", "two weeks")
  - Escalation turn at ~5s & pattern-interrupt twist at ~15s ("They were completely wrong.")
  - Fact-checked hedging ("likely", "researchers believe", "in MIT lab tests")
  - Seamless verbal + visual loop ("And that's why..." -> "Every bridge we build today is dying...")
  - Natural Kokoro bm_george storyteller pacing with deliberate breath pauses (~44s sweet spot!)
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from kokoro import KPipeline

from tts import BEAT_PACING, NORMAL_GAP_MS, TARGET_LUFS, loudness_normalize, tighten_silence

torch.set_num_threads(3)

PROJECT = Path(__file__).resolve().parent.parent
OUT_WAV = PROJECT / "assets" / "vo.wav"
PUB_WAV = PROJECT / "remotion" / "public" / "vo.wav"
PUB_LIPSYNC = PROJECT / "remotion" / "public" / "lipsync.json"
ASSETS_LIPSYNC = PROJECT / "assets" / "lipsync.json"
SCRIPT_MD = PROJECT / "out" / "script.md"
RHUBARB_BIN = PROJECT / "tools" / "rhubarb" / "rhubarb"

SAMPLE_RATE = 24000
VOICE = "bm_george"

# (spoken_text, speed, trailing_pause_ms, scene_tag)
LINES: list[tuple[str, float, int, str]] = [
    (
        "Every bridge we build today is dying, while Rome's concrete still heals itself after two thousand years.",
        1.14,
        220,
        "s1_hook_contrast",
    ),
    (
        "Look at Rome's Pantheon. The world's largest unreinforced concrete dome, zero steel, standing since 125 AD.",
        1.13,
        220,
        "s2_pantheon",
    ),
    (
        "For decades, scientists saw white lime chunks inside Roman walls, and blamed sloppy mixing.",
        1.12,
        300,
        "s3_lime_myth",
    ),
    (
        "They were completely wrong. In 2023, MIT researchers discovered those mistakes were a superpower.",
        1.12,
        240,
        "s4_mit_twist",
    ),
    (
        "Romans likely hot-mixed dry quicklime and volcanic ash with intense fire, locking reactive crystal pockets inside.",
        1.13,
        240,
        "s5_hot_mix_crystals",
    ),
    (
        "So when a crack opens and rain rushes in, researchers believe the lime dissolves into calcium, growing calcite crystals that seal it shut.",
        1.13,
        240,
        "s6_self_healing",
    ),
    (
        "In MIT lab tests, a half-millimeter crack healed in just two weeks, using only water.",
        1.12,
        240,
        "s7_lab_timelapse",
    ),
    (
        "Water destroys our concrete. Rome turned water into its shield. And that's why...",
        1.10,
        30,
        "s8_shield_loop",
    ),
]


# storyboard beat_type per line (hook / setup / twist / payoff / loop) -> per-beat delivery pacing
LINE_BEATS = {
    "s1_hook_contrast": "hook",
    "s2_pantheon": "setup",
    "s3_lime_myth": "setup",
    "s4_mit_twist": "twist",
    "s5_hot_mix_crystals": "payoff",
    "s6_self_healing": "payoff",
    "s7_lab_timelapse": "payoff",
    "s8_shield_loop": "loop",
}


def trim_silence(arr: np.ndarray, thresh: float = 0.008, pad_ms: int = 30) -> np.ndarray:
    idx = np.where(np.abs(arr) > thresh)[0]
    if len(idx) == 0:
        return arr
    pad = int(SAMPLE_RATE * pad_ms / 1000)
    s = max(0, int(idx[0]) - pad)
    e = min(len(arr), int(idx[-1]) + pad)
    return arr[s:e]


def fallback_envelope_lipsync(wav_path: Path, out_json: Path) -> None:
    """Offline numpy amplitude-envelope phoneme fallback (Preston Blair A..H, X) if Rhubarb binary is unavailable."""
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        n_ch = wf.getnchannels()
        raw = wf.readframes(wf.getnframes())
    samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if n_ch > 1:
        samples = samples.reshape(-1, n_ch).mean(axis=1)
    dur = len(samples) / float(sr)
    step = 0.05  # 50ms analysis window
    n_win = max(1, int(np.ceil(dur / step)))
    cues: list[dict] = []
    cycle = ["B", "C", "D", "E", "F", "G", "H"]
    prev_val = None
    for i in range(n_win):
        t0 = round(i * step, 3)
        t1 = round(min(dur, (i + 1) * step), 3)
        seg = samples[int(t0 * sr):int(t1 * sr)]
        rms = float(np.sqrt(np.mean(seg * seg))) if len(seg) else 0.0
        zcr = float(np.mean(np.abs(np.diff(np.sign(seg))) > 0)) if len(seg) > 1 else 0.0
        if rms < 0.015:
            val = "X"
        elif rms < 0.04:
            val = "A"
        elif zcr > 0.22:
            val = "G" if rms < 0.09 else "B"
        elif rms > 0.16:
            val = "D"
        elif rms > 0.11:
            val = "C"
        elif rms > 0.075:
            val = "E"
        else:
            val = cycle[i % len(cycle)]
        if val == prev_val and cues:
            cues[-1]["end"] = t1
        else:
            cues.append({"start": t0, "end": t1, "value": val})
            prev_val = val
    payload = {
        "metadata": {"soundFile": str(wav_path), "duration": round(dur, 3), "engine": "numpy-envelope-fallback"},
        "mouthCues": cues,
    }
    out_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def generate_lipsync(wav_path: Path, dialogue_text: str, out_json: Path) -> None:
    """Run local offline Rhubarb Lip Sync (or graceful numpy envelope fallback) -> lipsync.json."""
    rhubarb_exe = shutil.which("rhubarb") or (str(RHUBARB_BIN) if RHUBARB_BIN.is_file() else None)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    if rhubarb_exe:
        with tempfile.TemporaryDirectory() as td:
            dlg_file = Path(td) / "dialogue.txt"
            dlg_file.write_text(dialogue_text, encoding="utf-8")
            # Rhubarb requires 16-bit PCM WAV; pass dialogue text for accurate phonetic alignment
            cmd = [rhubarb_exe, "-f", "json", "-d", str(dlg_file), str(wav_path), "-o", str(out_json)]
            print(f"[lipsync] Running offline Rhubarb: {' '.join(cmd)}")
            try:
                subprocess.run(cmd, check=True)
                shutil.copy2(out_json, ASSETS_LIPSYNC)
                data = json.loads(out_json.read_text(encoding="utf-8"))
                print(f"[lipsync] Rhubarb generated {len(data.get('mouthCues', []))} phoneme cues -> {out_json}")
                return
            except subprocess.CalledProcessError as exc:
                print(f"[lipsync] Rhubarb failed ({exc}); falling back to offline numpy envelope.")
    else:
        print("[lipsync] Rhubarb binary not found; using offline numpy amplitude-envelope fallback.")
    fallback_envelope_lipsync(wav_path, out_json)
    shutil.copy2(out_json, ASSETS_LIPSYNC)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lipsync-only", action="store_true", help="Only run Rhubarb lip sync on existing vo.wav")
    args = ap.parse_args()

    dialogue_text = "\n".join(text for text, _, _, _ in LINES)
    if args.lipsync_only:
        generate_lipsync(PUB_WAV, dialogue_text, PUB_LIPSYNC)
        return

    pipeline = KPipeline(lang_code="b", repo_id="hexgrad/Kokoro-82M")
    parts: list[np.ndarray] = []

    print("[synth_story_vo] Generating storyteller VO with per-beat pacing (local Kokoro, no API)...")
    cursor = 0.0
    with tempfile.TemporaryDirectory() as td_clip:
        for li, (text, base_speed, _old_pause, tag) in enumerate(LINES):
            beat = LINE_BEATS[tag]
            pace = BEAT_PACING[beat]
            speed = round(base_speed * pace["speed_mult"], 3)
            pieces = []
            for _, _, audio in pipeline(text, voice=VOICE, speed=speed, split_pattern=r"\n+"):
                arr = audio.detach().cpu().numpy() if hasattr(audio, "detach") else np.asarray(audio, dtype=np.float32)
                pieces.append(arr.astype(np.float32))
            clip = trim_silence(np.concatenate(pieces))
            # FFmpeg silenceremove: tighten internal dead air to 120-180 ms
            raw_c, tight_c = Path(td_clip) / f"c{li}.wav", Path(td_clip) / f"t{li}.wav"
            sf.write(str(raw_c), clip, SAMPLE_RATE, subtype="PCM_16")
            tighten_silence(raw_c, tight_c, NORMAL_GAP_MS)
            clip = sf.read(str(tight_c), dtype="float32")[0]
            # gap BEFORE this line: normal 150 ms, twist gets a deliberate 250 ms pre-pause
            if li > 0:
                gap_ms = max(NORMAL_GAP_MS, pace["pre_pause_ms"])
                parts.append(np.zeros(int(SAMPLE_RATE * gap_ms / 1000), dtype=np.float32))
                cursor += gap_ms / 1000.0
            dur = len(clip) / SAMPLE_RATE
            print(f"  {tag:22s} | {beat:6s} | {cursor:5.2f}s -> {cursor + dur:5.2f}s (speed={speed})")
            parts.append(clip)
            cursor += dur

    full = np.concatenate(parts + [np.zeros(int(SAMPLE_RATE * 0.05), dtype=np.float32)])
    print(f"[synth_story_vo] Total duration: {len(full) / SAMPLE_RATE:.2f}s")

    md_lines = ["# How Roman Concrete Heals Itself (Viral 44s Living-World Short)\n"]
    for text, _, _, _ in LINES:
        md_lines.append(text)
    SCRIPT_MD.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    with tempfile.TemporaryDirectory() as td:
        raw_wav = Path(td) / "raw.wav"
        sf.write(str(raw_wav), full, SAMPLE_RATE, subtype="PCM_16")
        OUT_WAV.parent.mkdir(parents=True, exist_ok=True)
        loudness_normalize(raw_wav, OUT_WAV, target_lufs=TARGET_LUFS)  # -14 LUFS speech
    shutil.copy2(OUT_WAV, PUB_WAV)
    print(f"[synth_story_vo] Saved -> {OUT_WAV} & {PUB_WAV}")
    # Re-run alignment so every downstream timestamp stays locked to the new audio
    subprocess.run(["bash", str(PROJECT / "scripts" / "transcribe.sh")], check=True)
    shutil.copy2(PROJECT / "assets" / "vo.json", PROJECT / "remotion" / "public" / "vo.json")
    subprocess.run([str(PROJECT / ".venv" / "bin" / "python"), str(PROJECT / "scripts" / "timewarp.py")], check=True)
    generate_lipsync(PUB_WAV, dialogue_text, PUB_LIPSYNC)


if __name__ == "__main__":
    main()
