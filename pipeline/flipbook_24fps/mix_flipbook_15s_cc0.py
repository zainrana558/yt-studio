#!/usr/bin/env python3
"""
15s Flipbook Short Film Audio Mixer:
- Continuous deadpan Kokoro bm_george narrator (non-overlapping dynamic cursor)
- Real recorded CC0 Kenney Impact & RPG foley (.ogg) + Public Domain PDSounds gunshots
- Sidechain-ducked continuous music bed
- Master loudnorm to -16 LUFS (-1.5 dBTP)
"""
import os
import subprocess
import numpy as np
import soundfile as sf
from kokoro import KPipeline

SR = 44100
DUR = 15.0
N = int(SR * DUR)

FOLEY_ROOT = os.environ.get("FOLEY_ROOT", "/tmp/cc0_foley")
BED_PATH = os.environ.get("BED_PATH", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "music", "curiosity_bed.wav"))
OUT_WAV = os.environ.get("OUT_WAV", "/tmp/flipbook_15s_cc0_mix.wav")


def load_audio(path, gain=1.0, start_s=0.0, dur_s=None):
    tmp = "/tmp/_foley_tmp.wav"
    cmd = ["ffmpeg", "-y", "-v", "error", "-ss", str(start_s)]
    if dur_s is not None:
        cmd += ["-t", str(dur_s)]
    cmd += ["-i", path, "-ac", "1", "-ar", str(SR), tmp]
    subprocess.run(cmd, check=True)
    y, _ = sf.read(tmp, dtype="float32")
    if y.ndim > 1:
        y = y.mean(axis=1)
    fade = min(int(SR * 0.008), len(y) // 4)
    if fade > 1:
        y[:fade] *= np.linspace(0, 1, fade, dtype="float32")
        y[-fade:] *= np.linspace(1, 0, fade, dtype="float32")
    return y * gain


def place(buf, clip, t_s):
    idx = int(t_s * SR)
    if idx < 0 or idx >= len(buf):
        return
    end = min(len(buf), idx + len(clip))
    buf[idx:end] += clip[: end - idx]


def main():
    gun_full = load_audio(f"{FOLEY_ROOT}/gunshots_pd.ogg", gain=1.0)
    env = np.abs(gun_full)
    win = int(SR * 0.02)
    smooth = np.convolve(env, np.ones(win) / win, mode="same")
    peaks, work = [], smooth.copy()
    for _ in range(3):
        p = int(np.argmax(work))
        if work[p] < 0.05:
            break
        peaks.append(p)
        work[max(0, p - int(SR * 0.45)) : min(len(work), p + int(SR * 0.45))] = 0
    peaks.sort()

    gun_clips = []
    for p in peaks:
        c = gun_full[max(0, p - int(SR * 0.03)) : min(len(gun_full), p + int(SR * 0.55))].copy()
        c = c / (float(np.max(np.abs(c))) or 1.0) * 0.85
        fade = int(SR * 0.04)
        c[-fade:] *= np.linspace(1, 0, fade, dtype="float32")
        gun_clips.append(c)

    pipe = KPipeline(lang_code="b", repo_id="hexgrad/Kokoro-82M")
    lines = [
        (0.20, "November 1932. Major Meredith sets the ambush."),
        (4.35, "He opens fire, and the emu dodges every single round."),
        (8.45, "Then the gun jams, and the emu steals his hat."),
        (11.95, "The Australian army gives chase."),
    ]
    vo_buf = np.zeros(N, dtype="float32")
    cursor = 0.0
    for target_t, text in lines:
        chunks = [audio for _, _, audio in pipe(text, voice="bm_george", speed=1.18)]
        y24 = np.concatenate(chunks).astype("float32")
        sf.write("/tmp/_vo24.wav", y24, 24000)
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", "/tmp/_vo24.wav", "-ar", str(SR), "-ac", "1", "/tmp/_vo44.wav"],
            check=True,
        )
        y44, _ = sf.read("/tmp/_vo44.wav", dtype="float32")
        nz = np.where(np.abs(y44) > 0.008)[0]
        if len(nz) > 0:
            y44 = y44[max(0, nz[0] - 1500) : min(len(y44), nz[-1] + 1500)]
        y44 = y44 / (float(np.max(np.abs(y44))) or 1.0) * 0.82
        t_start = max(target_t, cursor + 0.18)
        cursor = t_start + len(y44) / SR
        place(vo_buf, y44, t_start)

    imp = f"{FOLEY_ROOT}/impact/addons/kenney impact sounds"
    rpg = f"{FOLEY_ROOT}/rpg/addons/kenney rpg audio"
    sfx_buf = np.zeros(N, dtype="float32")

    for i, t in enumerate([0.3, 0.75, 1.2, 1.65, 2.1]):
        place(sfx_buf, load_audio(f"{imp}/footstep_grass_00{i%5}.ogg", 0.38), t)
    place(sfx_buf, load_audio(f"{rpg}/cloth_1.ogg", 0.30), 0.9)
    place(sfx_buf, load_audio(f"{imp}/impact_soft_heavy_000.ogg", 0.35), 2.35)

    for i, t in enumerate([2.85, 3.25, 3.65]):
        place(sfx_buf, load_audio(f"{rpg}/footstep_{i}.ogg", 0.34), t)
    place(sfx_buf, load_audio(f"{rpg}/metal_latch.ogg", 0.48), 3.95)
    place(sfx_buf, load_audio(f"{rpg}/metal_click.ogg", 0.45), 4.25)

    for idx, t in enumerate([4.60, 5.80, 7.00]):
        place(sfx_buf, gun_clips[idx % len(gun_clips)] * 0.65, t)
        kfile = "knife_slice.ogg" if idx % 2 == 0 else "knife_slice_2.ogg"
        place(sfx_buf, load_audio(f"{rpg}/{kfile}", 0.32), t + 0.14)
        place(sfx_buf, load_audio(f"{imp}/impact_wood_heavy_00{idx%5}.ogg", 0.34), t + 0.32)

    place(sfx_buf, load_audio(f"{rpg}/metal_click.ogg", 0.52), 8.35)
    place(sfx_buf, load_audio(f"{rpg}/metal_click.ogg", 0.50), 8.65)
    place(sfx_buf, load_audio(f"{imp}/impact_metal_light_001.ogg", 0.48), 9.05)
    place(sfx_buf, load_audio(f"{imp}/impact_metal_heavy_000.ogg", 0.46), 9.45)

    place(sfx_buf, load_audio(f"{rpg}/book_flip_1.ogg", 0.45), 10.15)
    place(sfx_buf, load_audio(f"{rpg}/cloth_belt.ogg", 0.50), 10.65)
    place(sfx_buf, load_audio(f"{imp}/impact_punch_medium_001.ogg", 0.45), 10.85)
    place(sfx_buf, load_audio(f"{imp}/impact_soft_heavy_002.ogg", 0.42), 11.45)

    for i, t in enumerate([12.15, 12.42, 12.70, 12.98, 13.26, 13.55, 13.85, 14.15, 14.45]):
        place(sfx_buf, load_audio(f"{imp}/footstep_grass_00{i%5}.ogg", 0.38), t)
        place(sfx_buf, load_audio(f"{rpg}/footstep_{(i+3)%10}.ogg", 0.25), t + 0.08)

    bed = load_audio(BED_PATH, gain=0.22, start_s=0.0, dur_s=DUR)
    bed = np.pad(bed, (0, max(0, N - len(bed))))[:N]
    fin, fout = int(SR * 0.4), int(SR * 0.8)
    bed[:fin] *= np.linspace(0, 1, fin, dtype="float32")
    bed[-fout:] *= np.linspace(1, 0, fout, dtype="float32")

    vo_env = np.convolve(np.abs(vo_buf), np.ones(int(SR * 0.18)) / (SR * 0.18), mode="same")
    duck = np.clip(1.0 - vo_env * 4.5, 0.30, 1.0).astype("float32")
    mix = vo_buf + sfx_buf * 0.85 + bed * duck
    pk = float(np.max(np.abs(mix))) or 1.0
    if pk > 0.95:
        mix = mix / pk * 0.95

    raw_wav = "/tmp/flipbook_15s_cc0_raw.wav"
    sf.write(raw_wav, mix, SR)
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", raw_wav,
            "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2",
            OUT_WAV,
        ],
        check=True,
    )
    print("READY", OUT_WAV, os.path.getsize(OUT_WAV), "bytes")


if __name__ == "__main__":
    main()
