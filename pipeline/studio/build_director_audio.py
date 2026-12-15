#!/usr/bin/env python3
"""
Stage 1: Zero-Hardcoding Master Voice & Word-Lock Engine
- Reads any Director Plan (director_plan.json)
- Synthesizes each beat's narration using the fine-tuned Chatterbox-Turbo LoRA
  (models/voice/chatterbox_turbo_lora.pt) + 11-emotion reference WAVs
  (models/voice/emotion_refs.json) with native [chuckle]/[sigh]/[gasp]/[laugh] support
- Runs faster-whisper word-level alignment to resolve symbolic anchors
  ("on_word:<w>", "beat_start+0.1", "beat_end-0.35") into exact milliseconds
- Extracts a 12fps coarticulated lip-sync viseme track shifted 2 FRAMES EARLY
- Outputs: vo_master.wav (44.1kHz mono) + audio_timeline.json (Master Clock!)
"""
import argparse
import json
import os
import re
import subprocess
import time
import numpy as np
import soundfile as sf
import torch

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DEFAULT_LORA = os.path.join(REPO_ROOT, "models", "voice", "chatterbox_turbo_lora.pt")
DEFAULT_REFS_JSON = os.path.join(REPO_ROOT, "models", "voice", "emotion_refs.json")
DEFAULT_REFS_DIR = os.path.join(REPO_ROOT, "models", "voice", "refs")

# Map Director delivery aliases -> canonical 11 trained emotion refs
DELIVERY_MAP = {
    "calm": "calm",
    "deadpan": "calm",
    "deadpan_sarcastic": "witty",
    "sarcastic": "witty",
    "witty": "witty",
    "chuckling": "chuckling",
    "funny": "chuckling",
    "curious": "curious",
    "hook": "curious",
    "dramatic": "dramatic",
    "suspense": "dramatic",
    "excited": "excited",
    "action": "excited",
    "explainer": "explainer",
    "numbers": "explainer",
    "natural": "natural",
    "reflective": "reflective",
    "outro": "reflective",
    "surprised": "surprised",
    "shock": "surprised",
    "urgent": "urgent",
    "shouting": "urgent",
}


def patch_librosa_float32():
    """Colab/Py3.13 safety: ensure librosa.load & resample always return float32."""
    import librosa
    _orig_load = librosa.load
    _orig_res = librosa.resample

    def _load(*args, **kwargs):
        y, sr = _orig_load(*args, **kwargs)
        return np.asarray(y, dtype=np.float32), sr

    def _res(*args, **kwargs):
        return np.asarray(_orig_res(*args, **kwargs), dtype=np.float32)

    librosa.load = _load
    librosa.resample = _res


def merge_turbo_lora(tfmr, lora_path, r=16, alpha=32.0):
    """Merge GPT-2 Conv1D LoRA weights (in_f, out_f) -> delta = (lora_A @ lora_B) * scale."""
    sd = torch.load(lora_path, map_location="cpu", weights_only=True)
    pairs = {}
    for k, v in sd.items():
        if k.endswith(".lora_A"):
            pairs.setdefault(k[:-7], {})["A"] = v
        elif k.endswith(".lora_B"):
            pairs.setdefault(k[:-7], {})["B"] = v
    merged = 0
    scale = alpha / r
    for mod_name, mod in tfmr.named_modules():
        if mod_name in pairs and hasattr(mod, "weight"):
            A = pairs[mod_name]["A"].to(mod.weight.device, dtype=torch.float32)
            B = pairs[mod_name]["B"].to(mod.weight.device, dtype=torch.float32)
            # GPT-2 Conv1D weight is (in_f, out_f); nn.Linear weight is (out_f, in_f)
            delta = (A @ B) if (A.shape[0] == mod.weight.shape[0] and B.shape[1] == mod.weight.shape[1]) else (B @ A)
            with torch.no_grad():
                mod.weight.data += delta.to(mod.weight.dtype) * scale
            merged += 1
    print(f"[Chatterbox-Turbo LoRA] Merged {merged}/{len(pairs)} layers (0% latency overhead).", flush=True)


def extract_visemes_12fps(y_44k, sr=44100, fps=12, lead_frames=2):
    """
    Extract coarticulated 12fps mouth visemes shifted `lead_frames` (2 frames) EARLY!
    Avoids robotic open-close flapping by applying smoothing + hysteresis thresholds.
    """
    hop = int(sr / fps)
    n_frames = max(1, int(np.ceil(len(y_44k) / hop)))
    rms = np.zeros(n_frames, dtype=np.float32)
    zcr = np.zeros(n_frames, dtype=np.float32)
    for i in range(n_frames):
        seg = y_44k[i * hop : (i + 1) * hop]
        if len(seg) == 0:
            continue
        rms[i] = float(np.sqrt(np.mean(seg * seg)))
        zcr[i] = float(np.mean(seg[:-1] * seg[1:] < 0)) if len(seg) > 1 else 0.0

    mx = float(np.max(rms)) or 1.0
    norm = rms / mx
    # Smooth slightly for natural coarticulation (no frantic flapping)
    sm = np.convolve(norm, np.array([0.2, 0.6, 0.2], dtype=np.float32), mode="same")

    raw_vis = []
    for i in range(n_frames):
        e = sm[i]
        z = zcr[i]
        if e < 0.08:
            raw_vis.append("closed_M")
        elif e > 0.55:
            raw_vis.append("wide_A")
        elif z > 0.14:
            raw_vis.append("grit_EE")
        else:
            raw_vis.append("round_O")

    # Shift 2 frames EARLY per animation lip-sync 2-frames-early rule!
    shifted = raw_vis[lead_frames:] + ["closed_M"] * min(lead_frames, n_frames)
    return shifted[:n_frames]


def resolve_anchor(anchor_str, beat_start, beat_end, words):
    """Resolve symbolic anchor ('on_word:jammed', 'beat_start+0.15', 'beat_end-0.35') -> seconds."""
    s = (anchor_str or "beat_start").strip()
    m_off = re.search(r"([+-]\d+(?:\.\d+)?)$", s)
    offset = float(m_off.group(1)) if m_off else 0.0
    base = s[: m_off.start()].strip() if m_off else s

    if base == "beat_start":
        return max(0.0, beat_start + offset)
    if base == "beat_end":
        return max(0.0, beat_end + offset)
    if base.startswith("on_word:"):
        target = re.sub(r"[^a-z0-9]", "", base.split(":", 1)[1].lower())
        for w in words:
            clean = re.sub(r"[^a-z0-9]", "", w["word"].lower())
            if clean == target or (target and target in clean):
                return max(0.0, w["start"] + offset)
        # Fallback to beat midpoint if Whisper missed exact word
        return max(0.0, (beat_start + beat_end) * 0.5 + offset)
    return max(0.0, beat_start + offset)


def main():
    ap = argparse.ArgumentParser(description="Stage 1: Director Plan -> Chatterbox-Turbo LoRA VO + Word Timeline")
    ap.add_argument("--plan", required=True, help="Path to director_plan.json")
    ap.add_argument("--out-dir", required=True, help="Output directory for vo_master.wav & audio_timeline.json")
    ap.add_argument("--lora", default=DEFAULT_LORA, help="Path to chatterbox_turbo_lora.pt")
    ap.add_argument("--refs-json", default=DEFAULT_REFS_JSON, help="Path to emotion_refs.json")
    ap.add_argument("--refs-dir", default=DEFAULT_REFS_DIR, help="Directory containing emotion ref WAVs")
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    ap.add_argument("--whisper-model", default="base.en")
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    with open(args.plan, "r", encoding="utf-8") as f:
        plan = json.load(f)
    with open(args.refs_json, "r", encoding="utf-8") as f:
        refs_manifest = json.load(f)

    patch_librosa_float32()
    from chatterbox.tts_turbo import ChatterboxTurboTTS
    from faster_whisper import WhisperModel

    t0 = time.time()
    print(f"[Stage 1] Loading Chatterbox-Turbo on {args.device}...", flush=True)
    tts = ChatterboxTurboTTS.from_pretrained(device=args.device)
    if args.lora and os.path.exists(args.lora):
        merge_turbo_lora(tts.t3.tfmr, args.lora, r=16, alpha=32.0)

    whisper = WhisperModel(args.whisper_model, device="cpu", compute_type="int8")

    sr_tts = tts.sr
    target_sr = 44100
    full_chunks = []
    cursor_s = 0.0
    timeline_beats = []

    for beat in plan.get("beats", []):
        bid = beat["id"]
        vo = beat.get("vo", {})
        text = vo.get("text", "").strip()
        delivery_raw = vo.get("delivery", "natural").lower()
        emo = DELIVERY_MAP.get(delivery_raw, "natural")
        ref_wav = os.path.join(args.refs_dir, refs_manifest[emo]["wav"])
        pre_sil = float(vo.get("pre_silence_s", 0.0))
        post_hold = float(vo.get("post_hold_s", 0.22))

        beat_start = cursor_s
        if pre_sil > 0:
            full_chunks.append(np.zeros(int(target_sr * pre_sil), dtype=np.float32))
            cursor_s += pre_sil

        vo_start = cursor_s
        words_abs = []
        if text:
            # Chatterbox-Turbo asserts audio_prompt > 5.0s; tile short refs (e.g. urgent_04_01.wav 4.4s) cleanly
            ref_use = ref_wav
            ry, rsr = sf.read(ref_wav, dtype="float32")
            if len(ry) / float(rsr) <= 5.2:
                reps = int(np.ceil((5.5 * rsr) / max(1, len(ry))))
                ref_use = os.path.join(args.out_dir, f"_ref5s_{emo}.wav")
                sf.write(ref_use, np.tile(ry, reps)[:int(5.6 * rsr)], rsr)
            wav_t = tts.generate(text, audio_prompt_path=ref_use)
            y = wav_t.squeeze().cpu().numpy().astype(np.float32)
            # Trim outer silence cleanly
            nz = np.where(np.abs(y) > 0.006)[0]
            if len(nz) > 0:
                y = y[max(0, nz[0] - int(sr_tts * 0.04)) : min(len(y), nz[-1] + int(sr_tts * 0.07))]
            fade = min(int(sr_tts * 0.01), len(y) // 4)
            if fade > 1:
                y[:fade] *= np.linspace(0, 1, fade, dtype=np.float32)
                y[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)

            tmp_in = os.path.join(args.out_dir, f"_tmp_{bid}.wav")
            tmp_44 = os.path.join(args.out_dir, f"_tmp_{bid}_44k.wav")
            tmp_16 = os.path.join(args.out_dir, f"_tmp_{bid}_16k.wav")
            sf.write(tmp_in, y, sr_tts)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp_in, "-ar", str(target_sr), "-ac", "1", tmp_44], check=True)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp_in, "-ar", "16000", "-ac", "1", tmp_16], check=True)
            y44, _ = sf.read(tmp_44, dtype="float32")
            y16, _ = sf.read(tmp_16, dtype="float32")

            # Pass 16kHz float32 numpy array directly to faster-whisper (bypasses av.open bug!)
            segs, _ = whisper.transcribe(y16, word_timestamps=True, language="en")
            for seg in segs:
                for w in (seg.words or []):
                    words_abs.append({
                        "word": w.word.strip(),
                        "start": round(vo_start + float(w.start), 4),
                        "end": round(vo_start + float(w.end), 4),
                    })
            full_chunks.append(y44)
            cursor_s += len(y44) / target_sr

        if post_hold > 0:
            full_chunks.append(np.zeros(int(target_sr * post_hold), dtype=np.float32))
            cursor_s += post_hold
        beat_end = cursor_s

        resolved_sfx = []
        for sfx in beat.get("sfx", []):
            t_hit = resolve_anchor(sfx.get("anchor", "beat_start"), beat_start, beat_end, words_abs)
            resolved_sfx.append({
                "tag": sfx["tag"],
                "time_s": round(t_hit, 4),
                "loudness_tier": sfx.get("loudness_tier", "foley"),
                "volume_db": float(sfx.get("volume_db", -10.0)),
            })

        timeline_beats.append({
            "id": bid,
            "start_s": round(beat_start, 4),
            "vo_start_s": round(vo_start, 4),
            "end_s": round(beat_end, 4),
            "emotion_ref": emo,
            "pre_silence_s": pre_sil,
            "music": beat.get("music", {"state": "PLAY", "track": "default", "volume_db": -18.0}),
            "sfx_mute": bool(beat.get("sfx_mute", False)) or (beat.get("music", {}).get("state") == "CUT_TO_SILENCE"),
            "words": words_abs,
            "resolved_sfx": resolved_sfx,
        })
        print(f"  [{bid}] {beat_start:.2f}s->{beat_end:.2f}s | emo={emo} | words={len(words_abs)}", flush=True)

    full_vo = np.concatenate(full_chunks) if full_chunks else np.zeros(target_sr, dtype=np.float32)
    vo_raw = os.path.join(args.out_dir, "vo_master_raw.wav")
    vo_out = os.path.join(args.out_dir, "vo_master.wav")
    sf.write(vo_raw, full_vo, target_sr)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", vo_raw,
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(target_sr), "-ac", "1", vo_out,
    ], check=True)

    visemes_12fps = extract_visemes_12fps(full_vo, sr=target_sr, fps=12, lead_frames=2)
    timeline = {
        "episode_id": plan.get("episode_id", "episode"),
        "fps": int(plan.get("fps", 24)),
        "total_duration_s": round(len(full_vo) / target_sr, 4),
        "total_frames_24fps": int(round((len(full_vo) / target_sr) * int(plan.get("fps", 24)))),
        "vo_wav": vo_out,
        "visemes_12fps_2f_early": visemes_12fps,
        "beats": timeline_beats,
    }
    tl_path = os.path.join(args.out_dir, "audio_timeline.json")
    with open(tl_path, "w", encoding="utf-8") as f:
        json.dump(timeline, f, indent=2)
    print(f"STAGE1_DONE {tl_path} ({timeline['total_duration_s']:.2f}s, {len(visemes_12fps)} visemes, {time.time()-t0:.1f}s)", flush=True)


if __name__ == "__main__":
    main()
