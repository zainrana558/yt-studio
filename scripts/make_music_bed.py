#!/home/azureuser/yt-studio/.venv/bin/python
"""3-act local music bed (100% offline, no API keys).

Sources, in order:
  1. A local CC0 track dropped in assets/music/ named  cc0_*.{wav,mp3,flac,ogg}  (looped + act-shaped), OR
  2. A procedural multi-layer bed: warm sub-bass pulse + soft detuned pad + percussive tick/kick/clap/hats
     (NO repeating hold-music arpeggio).

Structure is read from out/storyboard.json + remotion/public/timewarp.json (real VO timeline):
  Act 1  hook/setup     : sparse pad + slow bass pulse + quiet tick
  DROP   beat_type twist: 1.0 s of total music silence right on the twist line, then a sub-bass hit
  Act 2  twist..payoff  : kick + bass pulse + tick + brighter pad
  Act 3  payoff..end    : adds 16th hats, clap on 2/4, wider pad  (higher energy groove)

Outputs: remotion/public/music_bed.wav (raw, -14 LUFS), assets/music/procedural_bed_v2.wav,
         remotion/public/music_bed_ducked.wav (sidechain-ducked under vo.wav).
"""

from __future__ import annotations

import json
import math
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parent.parent
STORYBOARD = PROJECT / "out" / "storyboard.json"
TIMEWARP = PROJECT / "remotion" / "public" / "timewarp.json"
PUB = PROJECT / "remotion" / "public"
OUT_RAW = PUB / "music_bed.wav"
OUT_DUCKED = PUB / "music_bed_ducked.wav"
ASSETS_OUT = PROJECT / "assets" / "music" / "procedural_bed_v2.wav"
VO_WAV = PUB / "vo.wav"
MUSIC_DIR = PROJECT / "assets" / "music"

SR = 44100
BPM = 100.0
BEAT = 60.0 / BPM
DROP_SEC = 1.0


def ref_to_real(t: float) -> float:
    d = json.loads(TIMEWARP.read_text())
    real = [p[0] for p in d["pairs"]]
    ref = [p[1] for p in d["pairs"]]
    if t <= ref[0]:
        return real[0]
    for i in range(1, len(ref)):
        if t <= ref[i]:
            u = (t - ref[i - 1]) / max(1e-9, ref[i] - ref[i - 1])
            return real[i - 1] + u * (real[i] - real[i - 1])
    return real[-1] + (t - ref[-1])


def structure() -> dict:
    sb = json.loads(STORYBOARD.read_text())
    beats = sb["beats"]
    twist = next(b for b in beats if b["beat_type"] == "twist")
    payoff = next(b for b in beats if b["beat_type"] == "payoff")
    dur = json.loads(TIMEWARP.read_text())["durationSec"]
    return {
        "dur": dur + 1.5,
        "twist": ref_to_real(twist["startSec"]),
        "payoff": ref_to_real(payoff["startSec"]),
    }


def hz(m: float) -> float:
    return 440.0 * 2.0 ** ((m - 69.0) / 12.0)


class Mix:
    def __init__(self, n: int):
        self.n = n
        self.b = np.zeros((n, 2), dtype=np.float64)

    def add(self, t0: float, sig: np.ndarray, amp: float, pan: float = 0.0):
        i0 = int(round(t0 * SR))
        if i0 >= self.n or i0 < 0:
            return
        i1 = min(self.n, i0 + len(sig))
        seg = sig[: i1 - i0] * amp
        self.b[i0:i1, 0] += seg * math.cos((pan + 1) * math.pi / 4)
        self.b[i0:i1, 1] += seg * math.sin((pan + 1) * math.pi / 4)


def tt(d: float) -> np.ndarray:
    return np.arange(int(d * SR), dtype=np.float64) / SR


def bass_note(m: float, d: float) -> np.ndarray:
    t = tt(d)
    env = (1 - np.exp(-t / 0.01)) * np.exp(-t / (d * 0.55))
    return (np.sin(2 * math.pi * hz(m) * t) + 0.18 * np.sin(4 * math.pi * hz(m) * t) * np.exp(-t / 0.15)) * env


def kick() -> np.ndarray:
    t = tt(0.22)
    ph = 2 * math.pi * (48 * t + 62 * 0.04 * (1 - np.exp(-t / 0.04)))
    return np.sin(ph) * np.exp(-t / 0.07) * (1 - np.exp(-t / 0.002))


def tick(rng: np.random.Generator, dur: float = 0.03) -> np.ndarray:
    t = tt(dur)
    n = np.diff(rng.standard_normal(len(t) + 1))
    return n * np.exp(-t / 0.007)


def clap(rng: np.random.Generator) -> np.ndarray:
    t = tt(0.16)
    n = rng.standard_normal(len(t))
    n = np.convolve(n, np.ones(3) / 3, mode="same")
    env = np.exp(-t / 0.045) + 0.6 * np.exp(-np.clip(t - 0.012, 0, None) / 0.03) * (t > 0.012)
    return n * env * 0.7


def pad_chord(midis: list[float], d: float, bright: float) -> np.ndarray:
    t = tt(d)
    sig = np.zeros_like(t)
    for m in midis:
        for det in (-0.07, 0.0, 0.07):
            f = hz(m + det)
            for h, a in ((1, 1.0), (2, 0.35 * bright), (3, 0.16 * bright), (4, 0.07 * bright)):
                sig += a * np.sin(2 * math.pi * f * h * t + det * 20)
    lfo = 0.85 + 0.15 * np.sin(2 * math.pi * 0.18 * t)
    a_t, r_t = min(0.9, d / 3), min(0.9, d / 3)
    env = np.minimum(1, t / a_t) * np.minimum(1, (d - t) / r_t)
    return sig / (len(midis) * 3) * env * lfo


def sub_hit() -> np.ndarray:
    t = tt(1.1)
    s = np.sin(2 * math.pi * (70 * t - 30 * t * t)) * np.exp(-t / 0.35)
    rng = np.random.default_rng(5)
    n = np.convolve(rng.standard_normal(len(t)), np.ones(8) / 8, mode="same") * np.exp(-t / 0.05) * 0.35
    return s + n


def load_cc0(n: int) -> np.ndarray | None:
    for ext in ("wav", "mp3", "flac", "ogg"):
        for f in sorted(MUSIC_DIR.glob(f"cc0_*.{ext}")):
            raw = subprocess.check_output(
                ["ffmpeg", "-v", "error", "-i", str(f), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
            )
            a = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)
            reps = int(math.ceil(n / len(a)))
            print(f"[music] using local CC0 track {f.name} ({len(a) / SR:.1f}s, looped x{reps})")
            return np.tile(a, (reps, 1))[:n]
    return None


def procedural(st: dict, n: int) -> np.ndarray:
    rng = np.random.default_rng(2024)
    m = Mix(n)
    twist, payoff, dur = st["twist"], st["payoff"], st["dur"]
    act1 = [(38, [50, 53, 57, 62]), (34, [46, 50, 53, 58]), (31, [43, 46, 50, 55]), (33, [45, 49, 52, 57])]  # Dm Bb Gm A
    act2 = [(38, [50, 53, 57, 62]), (41, [53, 57, 60, 65]), (36, [48, 52, 55, 60]), (34, [46, 50, 53, 58])]  # Dm F C Bb
    bar = BEAT * 4
    nbars = int(dur / bar) + 1
    for k in range(nbars):
        t0 = k * bar
        if t0 >= dur:
            break
        act = 1 if t0 < twist else (2 if t0 < payoff else 3)
        root, chord = (act1 if act == 1 else act2)[k % 4]
        m.add(t0 - 0.2, pad_chord(chord, bar + 0.5, 0.6 if act == 1 else 1.0), 0.20 if act < 3 else 0.24)
        if act == 3:
            m.add(t0 - 0.2, pad_chord([c + 12 for c in chord], bar + 0.5, 1.2), 0.07, pan=0.3)
        pulses = [0, 2] if act == 1 else [0, 1, 2, 3]
        for b in pulses:
            m.add(t0 + b * BEAT, bass_note(root, BEAT * 0.9), 0.30 if act == 1 else 0.34)
        if act >= 2:
            m.add(t0 + 3.5 * BEAT, bass_note(root + 7, BEAT * 0.4), 0.18)
            for b in (0, 2) if act == 2 else (0, 1, 2, 3):
                m.add(t0 + b * BEAT, kick(), 0.40)
        steps = 8 if act < 3 else 16
        for s in range(steps):
            if act == 1 and s % 2 == 0:
                continue
            ts = t0 + s * (bar / steps)
            m.add(ts, tick(rng), 0.10 if act == 1 else (0.13 if s % 2 else 0.07), pan=0.25 if s % 2 else -0.25)
        if act == 3:
            for b in (1, 3):
                m.add(t0 + b * BEAT, clap(rng), 0.13, pan=0.1)
    return m.b


def apply_acts_and_drop(buf: np.ndarray, st: dict) -> np.ndarray:
    n = len(buf)
    t = np.arange(n) / SR
    twist, payoff = st["twist"], st["payoff"]
    g = np.where(t < twist, 0.80, np.where(t < payoff, 1.0, 1.08))
    d0, d1 = twist - 0.15, twist - 0.15 + DROP_SEC
    fade = int(0.03 * SR)
    mask = np.ones(n)
    i0, i1 = int(d0 * SR), int(d1 * SR)
    mask[i0:i1] = 0.0
    mask[i0 - fade : i0] = np.linspace(1, 0, fade)
    mask[i1 : i1 + fade] = np.linspace(0, 1, fade)
    out = buf * (g * mask)[:, None]
    hit = sub_hit()
    j = int(d1 * SR)
    seg = hit[: n - j] * 0.75
    out[j : j + len(seg), 0] += seg * 0.707
    out[j : j + len(seg), 1] += seg * 0.707
    return out


def write_wav(path: Path, buf: np.ndarray) -> None:
    pcm = np.clip(buf * 32767.0, -32768, 32767).astype(np.int16)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def main() -> None:
    st = structure()
    n = int(st["dur"] * SR)
    buf = load_cc0(n)
    if buf is None:
        buf = procedural(st, n)
    buf = apply_acts_and_drop(buf, st)
    buf /= np.max(np.abs(buf)) + 1e-9
    buf *= 0.8
    xf = int(0.02 * SR)
    buf[:xf] *= np.linspace(0, 1, xf)[:, None]
    buf[-xf:] *= np.linspace(1, 0, xf)[:, None]
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / "raw.wav"
        write_wav(raw, buf)
        subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(raw), "-af",
             "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(OUT_RAW)],
            check=True,
        )
    ASSETS_OUT.parent.mkdir(parents=True, exist_ok=True)
    ASSETS_OUT.write_bytes(OUT_RAW.read_bytes())
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(OUT_RAW), "-i", str(VO_WAV),
         "-filter_complex",
         "[1:a]aresample=44100,aformat=channel_layouts=stereo[sc];"
         "[0:a][sc]sidechaincompress=threshold=0.06:ratio=3:attack=15:release=350:makeup=1[duck];"
         "[duck]alimiter=limit=0.95[o]",
         "-map", "[o]", "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(OUT_DUCKED)],
        check=True,
    )
    print(f"[music] twist@{st['twist']:.2f}s payoff@{st['payoff']:.2f}s dur={st['dur']:.2f}s")
    print(f"[music] drop {st['twist'] - 0.15:.2f}s -> {st['twist'] - 0.15 + DROP_SEC:.2f}s ({DROP_SEC}s silence) then sub-bass hit")
    print(f"[music] wrote {OUT_RAW}, {OUT_DUCKED}, {ASSETS_OUT}")


if __name__ == "__main__":
    main()
