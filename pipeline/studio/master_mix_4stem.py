#!/usr/bin/env python3
"""
Stage 4C: Zero-Hardcoding 4-Stem Master Audio Mixer (Multi-Track BGM + Acoustic Pocket EQ)
Mixes 4 clean stems driven 100% by audio_timeline.json:
  1. VO Master (Chatterbox-Turbo LoRA 11-emotion narrator, 80Hz HPF, 0 dB anchor)
  2. MMAudio Video-to-Foley Stem (-10 dB, automatically gated to silence on CUT_TO_SILENCE beats)
  3. Director-Spotted Hero CC0 SFX Accents (word-anchored at exact volume_db)
  4. Multi-Track Dynamic BGM (-18 dB open / -26 dB sidechain-ducked / -3 dB @ 2.4kHz Voice Pocket EQ
     / smooth crossfades between tracks / -inf on CUT_TO_SILENCE!)
Masters cleanly to -16 LUFS (-1.5 dBTP) stereo 44.1 kHz WAV.
"""
import argparse
import json
import os
import subprocess
import numpy as np
import soundfile as sf

SR = 44100


def db_to_lin(db):
    if db <= -80.0:
        return 0.0
    return float(10.0 ** (db / 20.0))


def load_stereo(path, dur_s=None, af=None):
    tmp = "/tmp/_mix4_tmp.wav"
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", path]
    if dur_s is not None:
        cmd += ["-t", str(dur_s)]
    if af:
        cmd += ["-af", af]
    cmd += ["-ar", str(SR), "-ac", "2", tmp]
    subprocess.run(cmd, check=True)
    y, _ = sf.read(tmp, dtype="float32")
    if y.ndim == 1:
        y = np.stack([y, y], axis=1)
    return y


def apply_gate(buf, start_s, end_s, fade_s=0.05):
    i0 = max(0, int(start_s * SR))
    i1 = min(len(buf), int(end_s * SR))
    if i1 <= i0:
        return
    f = min(int(fade_s * SR), (i1 - i0) // 2)
    if f > 1:
        buf[i0 : i0 + f] *= np.linspace(1.0, 0.0, f, dtype=np.float32)[:, None]
        buf[i1 - f : i1] *= np.linspace(0.0, 1.0, f, dtype=np.float32)[:, None]
        buf[i0 + f : i1 - f] = 0.0
    else:
        buf[i0:i1] = 0.0


def main():
    ap = argparse.ArgumentParser(description="Stage 4C: 4-Stem Master Audio Mixer")
    ap.add_argument("--timeline", required=True, help="Path to audio_timeline.json")
    ap.add_argument("--mmaudio", default="", help="Optional path to mmaudio_foley.wav")
    ap.add_argument("--bgm", default="", help="Fallback single BGM bed path")
    ap.add_argument("--bgm-map", default="", help="JSON mapping music.track -> file path for multi-track mood switching")
    ap.add_argument("--sfx-map", default="", help="Optional JSON mapping sfx tag -> file path")
    ap.add_argument("--out", required=True, help="Output master_mix.wav path")
    args = ap.parse_args()

    tl = json.load(open(args.timeline, encoding="utf-8"))
    dur_s = float(tl["total_duration_s"])
    N = int(round(dur_s * SR))

    # Stem 1: VO (80Hz HPF + 0 dB anchor)
    vo = load_stereo(tl["vo_wav"], dur_s=dur_s, af="highpass=f=80")
    vo = np.pad(vo, ((0, max(0, N - len(vo))), (0, 0)))[:N]

    # Stem 2: MMAudio Video-to-Foley (-10 dB, gated during Silence-Before-Impact)
    foley = np.zeros((N, 2), dtype=np.float32)
    if args.mmaudio and os.path.exists(args.mmaudio):
        fm = load_stereo(args.mmaudio, dur_s=dur_s)
        fm = np.pad(fm, ((0, max(0, N - len(fm))), (0, 0)))[:N]
        foley = fm * db_to_lin(-10.0)
        for beat in tl.get("beats", []):
            if beat.get("pre_silence_s", 0.0) > 0.0:
                apply_gate(foley, beat["start_s"], beat["start_s"] + beat["pre_silence_s"])
            if beat.get("sfx_mute", False):
                apply_gate(foley, beat["start_s"], beat["end_s"])

    # Stem 3: Director-Spotted Hero CC0 SFX Accents
    hero_sfx = np.zeros((N, 2), dtype=np.float32)
    sfx_map = json.load(open(args.sfx_map, encoding="utf-8")) if (args.sfx_map and os.path.exists(args.sfx_map)) else {}
    for beat in tl.get("beats", []):
        for s in beat.get("resolved_sfx", []):
            p = sfx_map.get(s["tag"])
            if p and os.path.exists(p):
                clip = load_stereo(p) * db_to_lin(float(s.get("volume_db", -6.0)))
                idx = int(float(s["time_s"]) * SR)
                end = min(N, idx + len(clip))
                if end > idx >= 0:
                    hero_sfx[idx:end] += clip[: end - idx]

    # Stem 4: Multi-Track BGM with Acoustic Voice Pocket EQ (-3 dB @ 2.4kHz) + Smooth Crossfades + Ducking
    bgm = np.zeros((N, 2), dtype=np.float32)
    bgm_map = json.load(open(args.bgm_map, encoding="utf-8")) if (args.bgm_map and os.path.exists(args.bgm_map)) else {}
    loaded_tracks = {}

    def get_track(track_key):
        p = bgm_map.get(track_key) or (args.bgm if args.bgm else None)
        if not p or not os.path.exists(p):
            return None
        if p not in loaded_tracks:
            # Carve -3 dB Acoustic Voice Pocket around 2.4kHz so VO cuts through cleanly!
            y = load_stereo(p, af="equalizer=f=2400:t=q:w=1.2:g=-3.0")
            while len(y) < N:
                y = np.concatenate([y, y], axis=0)
            loaded_tracks[p] = y[:N]
        return loaded_tracks[p]

    xfade = int(SR * 0.28)
    for beat in tl.get("beats", []):
        m = beat.get("music", {})
        if m.get("state") == "CUT_TO_SILENCE" or m.get("track") == "NONE":
            continue
        trk = get_track(m.get("track", "default"))
        if trk is None:
            continue
        gain = db_to_lin(float(m.get("volume_db", -18.0)))
        i0 = max(0, int((beat["start_s"] + beat.get("pre_silence_s", 0.0)) * SR))
        i1 = min(N, int(beat["end_s"] * SR))
        if i1 <= i0:
            continue
        seg = trk[i0:i1].copy() * gain
        f = min(xfade, len(seg) // 3)
        if f > 1:
            seg[:f] *= np.linspace(0.0, 1.0, f, dtype=np.float32)[:, None]
            seg[-f:] *= np.linspace(1.0, 0.0, f, dtype=np.float32)[:, None]
        bgm[i0:i1] += seg

    # Smooth sidechain ducking under VO (250ms release feel) + pause swells!
    vo_mono = np.abs(vo.mean(axis=1))
    win = int(SR * 0.22)
    env = np.convolve(vo_mono, np.ones(win, dtype=np.float32) / win, mode="same")
    duck = np.clip(1.0 - env * 5.0, 0.36, 1.0).astype(np.float32)[:, None]
    bgm *= duck

    mix = vo + foley + hero_sfx + bgm
    pk = float(np.max(np.abs(mix))) or 1.0
    if pk > 0.95:
        mix = mix / pk * 0.95

    raw_out = args.out + ".raw.wav"
    sf.write(raw_out, mix, SR)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", raw_out,
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2", args.out,
    ], check=True)
    os.remove(raw_out)
    print(f"MASTER_4STEM_DONE {args.out} ({os.path.getsize(args.out)//1024} KB, {dur_s:.2f}s)", flush=True)


if __name__ == "__main__":
    main()
