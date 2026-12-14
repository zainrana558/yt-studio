#!/usr/bin/env python3
"""
Clean, normalize, silence-slice (4-10s), and Whisper-transcribe a voice folder
into a GPT-SoVITS training dataset + per-emotion reference bank.
"""
import os
import re
import json
import subprocess
import zipfile
import numpy as np
import soundfile as sf

RAW_DIR = "/tmp/voice_raw"
OUT_DIR = "/tmp/voice_dataset"
WAV_DIR = os.path.join(OUT_DIR, "wavs")
os.makedirs(WAV_DIR, exist_ok=True)
SR = 32000


def emotion_tag(fname):
    f = fname.lower()
    for k, tag in [
        ("calm", "calm"), ("excited", "excited"), ("curious", "curious"),
        ("dramatic", "dramatic"), ("chuckl", "chuckling"), ("urgent", "urgent"),
        ("thoughtful", "reflective"), ("surprised", "surprised"),
        ("witty", "witty"), ("explainer", "explainer"),
    ]:
        if k in f:
            return tag
    return "natural"


def clean_and_slice(mp3_path, prefix):
    tmp = "/tmp/_clean32k.wav"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", mp3_path,
        "-ac", "1", "-ar", str(SR),
        "-af", "highpass=f=65,loudnorm=I=-18:TP=-1.5:LRA=11",
        tmp,
    ], check=True)
    y, _ = sf.read(tmp, dtype="float32")
    hop = int(SR * 0.02)
    n_frames = len(y) // hop
    rms = np.array([np.sqrt(np.mean(y[i * hop : (i + 1) * hop] ** 2) + 1e-12) for i in range(n_frames)])
    thr = max(0.012, float(np.percentile(rms, 15)) * 2.2)
    is_sil = rms < thr

    cuts = [0]
    i = 0
    while i < n_frames:
        if is_sil[i]:
            j = i
            while j < n_frames and is_sil[j]:
                j += 1
            if (j - i) >= 12:
                cuts.append((i + j) // 2)
            i = j
        else:
            i += 1
    cuts.append(n_frames)

    raw_segs = [[a, b] for a, b in zip(cuts[:-1], cuts[1:]) if (b - a) * 0.02 >= 0.4]
    merged = []
    for seg in raw_segs:
        if not merged:
            merged.append(seg)
        else:
            cur_dur = (merged[-1][1] - merged[-1][0]) * 0.02
            add_dur = (seg[1] - merged[-1][0]) * 0.02
            if cur_dur < 4.5 and add_dur <= 10.0:
                merged[-1][1] = seg[1]
            else:
                merged.append(seg)
    if len(merged) >= 2 and (merged[-1][1] - merged[-1][0]) * 0.02 < 3.0:
        if (merged[-1][1] - merged[-2][0]) * 0.02 <= 11.5:
            merged[-2][1] = merged[-1][1]
            merged.pop()

    out_files = []
    for idx, (a, b) in enumerate(merged):
        sub_segs = [(a, b)]
        if (b - a) * 0.02 > 10.5:
            mid_lo = a + int((b - a) * 0.35)
            mid_hi = a + int((b - a) * 0.65)
            m = mid_lo + int(np.argmin(rms[mid_lo:mid_hi]))
            sub_segs = [(a, m), (m, b)]
        for s_idx, (sa, sb) in enumerate(sub_segs):
            seg_y = y[sa * hop : min(len(y), sb * hop)]
            nz = np.where(np.abs(seg_y) > 0.01)[0]
            if len(nz) < SR * 1.5:
                continue
            seg_y = seg_y[max(0, nz[0] - int(SR * 0.1)) : min(len(seg_y), nz[-1] + int(SR * 0.1))]
            dur = len(seg_y) / SR
            if dur < 2.2 or dur > 11.5:
                continue
            suf = chr(97 + s_idx) if len(sub_segs) > 1 else ""
            fn = f"{prefix}_{idx:02d}{suf}.wav"
            out_p = os.path.join(WAV_DIR, fn)
            sf.write(out_p, seg_y, SR, subtype="PCM_16")
            out_files.append((fn, round(dur, 2)))
    return out_files


def main():
    files = sorted(f for f in os.listdir(RAW_DIR) if f.lower().endswith(".mp3"))
    all_chunks = []
    for ci, f in enumerate(files):
        tag = emotion_tag(f)
        prefix = f"{tag}_{ci:02d}"
        for fn, dur in clean_and_slice(os.path.join(RAW_DIR, f), prefix):
            all_chunks.append((tag, fn, dur))

    tot_s = sum(d for _, _, d in all_chunks)
    print(f"SLICED: {len(all_chunks)} clean chunks, total {tot_s:.1f}s ({tot_s/60:.2f} min), avg {tot_s/max(1,len(all_chunks)):.2f}s", flush=True)

    try:
        from faster_whisper import WhisperModel
        model = WhisperModel("base.en", device="cpu", compute_type="int8")
        transcriber = "faster_whisper"
    except Exception:
        import whisper
        model = whisper.load_model("base.en")
        transcriber = "whisper"
    print("USING TRANSCRIBER:", transcriber, flush=True)

    lines = []
    emotion_refs = {}
    for tag, fn, dur in all_chunks:
        p = os.path.join(WAV_DIR, fn)
        if transcriber == "faster_whisper":
            y32, _ = sf.read(p, dtype="float32")
            audio_16k = y32[::2].copy()
            segs, _ = model.transcribe(audio_16k, language="en", beam_size=5, vad_filter=False)
            txt = " ".join(s.text.strip() for s in segs).strip()
        else:
            res = model.transcribe(p, language="en", fp16=False)
            txt = res["text"].strip()
        txt = re.sub(r"\s+", " ", txt)
        if len(txt) < 6:
            continue
        lines.append(f"/content/dataset/wavs/{fn}|narrator|EN|{txt}")
        if 4.5 <= dur <= 8.5:
            if tag not in emotion_refs or abs(dur - 6.5) < abs(emotion_refs[tag]["dur"] - 6.5):
                emotion_refs[tag] = {"wav": fn, "dur": dur, "text": txt}

    list_path = os.path.join(OUT_DIR, "dataset.list")
    with open(list_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(OUT_DIR, "emotion_refs.json"), "w", encoding="utf-8") as f:
        json.dump(emotion_refs, f, indent=2)

    zip_p = "/tmp/voice_dataset.zip"
    with zipfile.ZipFile(zip_p, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(list_path, "dataset.list")
        zf.write(os.path.join(OUT_DIR, "emotion_refs.json"), "emotion_refs.json")
        for fn in sorted(os.listdir(WAV_DIR)):
            zf.write(os.path.join(WAV_DIR, fn), f"wavs/{fn}")

    print(f"TRANSCRIBED: {len(lines)} lines, {len(emotion_refs)} emotion refs -> {zip_p} ({os.path.getsize(zip_p)//1024} KB)")
    for k, v in sorted(emotion_refs.items()):
        print(f"  REF [{k:10s}] ({v['dur']:4.1f}s) {v['wav']}: {v['text'][:70]}")


if __name__ == "__main__":
    main()
