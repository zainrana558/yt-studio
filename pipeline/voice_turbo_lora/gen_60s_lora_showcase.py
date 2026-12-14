#!/usr/bin/env python3
"""
Generate a 60+ second continuous narrator showcase using the fine-tuned Chatterbox T3 LoRA
(chatterbox_t3_lora.pt), shifting cleanly across 10 expressions (~6-7s each) using the user's
uncut 13-26s emotion reference clips from /tmp/voice_raw/.
"""
import os, math, time, subprocess
import numpy as np
import soundfile as sf
import torch
import torch.nn as nn
import torch.nn.functional as F
from chatterbox.tts import ChatterboxTTS

RAW_DIR = "/tmp/voice_raw"
LORA_PT = "/tmp/chatterbox_t3_lora.pt"
OUT_DIR = "/tmp/showcase_60s"
OUT_RAW = f"{OUT_DIR}/narrator_60s_raw.wav"
OUT_WAV = f"{OUT_DIR}/narrator_60s_emotions_showcase.wav"
os.makedirs(OUT_DIR, exist_ok=True)


class LoRALinear(nn.Module):
    def __init__(self, base: nn.Linear, r: int = 16, alpha: float = 32.0):
        super().__init__()
        self.base = base
        self.scale = alpha / r
        dev, dt = base.weight.device, base.weight.dtype
        self.lora_A = nn.Parameter(torch.empty((r, base.in_features), device=dev, dtype=torch.float32))
        self.lora_B = nn.Parameter(torch.zeros((base.out_features, r), device=dev, dtype=torch.float32))
    def merge_into_base(self):
        with torch.no_grad():
            self.base.weight.data += (self.lora_B @ self.lora_A).to(self.base.weight.dtype) * self.scale
        return self.base


def load_and_merge_lora(tfmr, lora_path, r=16, alpha=32.0):
    sd = torch.load(lora_path, map_location="cpu", weights_only=True)
    # Collect prefix -> (lora_A, lora_B)
    pairs = {}
    for k, v in sd.items():
        if k.endswith(".lora_A"):
            pairs.setdefault(k[:-7], {})["A"] = v
        elif k.endswith(".lora_B"):
            pairs.setdefault(k[:-7], {})["B"] = v
    merged = 0
    scale = alpha / r
    for mod_name, mod in tfmr.named_modules():
        if mod_name in pairs and isinstance(mod, nn.Linear):
            A = pairs[mod_name]["A"].to(mod.weight.device)
            B = pairs[mod_name]["B"].to(mod.weight.device)
            with torch.no_grad():
                mod.weight.data += (B @ A).to(mod.weight.dtype) * scale
            merged += 1
    print(f"[LoRA] Merged {merged}/{len(pairs)} trained LoRA layers into Chatterbox T3!", flush=True)


SEGMENTS = [
    ("01_calm",       "Voice 6.1 - Calm & Warm Storytelling.mp3",        0.45,
     "November 1932. Across the dry golden plains of Western Australia, farmers were facing an enemy nobody in London would ever believe."),
    ("02_curious",    "Voice 8.1 - Curious & Questioning.mp3",           0.52,
     "How on earth do twenty thousand flightless birds outsmart an entire modern military regiment armed with automatic weapons?"),
    ("03_explainer",  "Voice 15.1 - Clear Explainer (Numbers &.mp3",     0.45,
     "Here were the exact numbers on paper. Three Royal Australian Artillery soldiers, two Lewis machine guns, and ten thousand rounds of ammunition."),
    ("04_witty",      "Voice 14.1 - Witty & Conversational Banter_.mp3", 0.55,
     "Oh sure, sending three guys with machine guns against twenty thousand giant birds sounded like an easy afternoon. Spoiler alert, it was not."),
    ("05_dramatic",   "Voice 9.2 - Dramatic & Suspenseful_.mp3",         0.56,
     "At dawn, Major Meredith crouched behind the sandbags. Silence hung over the wheat fields. Then, out of the dust, the first flock appeared."),
    ("06_urgent",     "Voice 11.1 - Fast-Paced & Urgent_.mp3",           0.58,
     "Hold your position! Load the pan magazine, steady the tripod, aim low at the lead runner, three, two, one, open fire!"),
    ("07_excited",    "Voice 7.2 - Excited & High-Energy.mp3",           0.58,
     "The Lewis gun roars to life, bullets tearing across the dirt, and the giant emu ducks flat, leaps straight into the air, and sprints away untouched!"),
    ("08_surprised",  "Voice 13.1 - Surprised & Disbelief_.mp3",         0.58,
     "Wait a second! Did that bird just dodge a machine gun burst? And now the gun is completely jammed right in the middle of the ambush!"),
    ("09_chuckling",  "Voice 10.1 - Lighthearted & Chuckling_.mp3",      0.54,
     "Before Meredith could even clear the bolt, the emu vaulted over the sandbags, snatched his slouch hat right off his head, and bolted down the road."),
    ("10_reflective", "Voice 12.1 - Thoughtful & Reflective_.mp3",       0.48,
     "In the end, the army packed up its guns and went home. Sometimes history reminds you that nature doesn't care how big your budget is."),
]


def main():
    t0 = time.time()
    model = ChatterboxTTS.from_pretrained(device="cpu")
    load_and_merge_lora(model.t3.tfmr, LORA_PT, r=16, alpha=32.0)
    sr = model.sr
    pause = np.zeros(int(sr * 0.28), dtype=np.float32)

    pieces = []
    tot_dur = 0.0
    for tag, mp3_name, exag, text in SEGMENTS:
        ts = time.time()
        ref_wav = f"{OUT_DIR}/ref_{tag}.wav"
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", os.path.join(RAW_DIR, mp3_name),
            "-ac", "1", "-ar", "24000", "-af", "highpass=f=65,loudnorm=I=-18:TP=-1.5",
            ref_wav,
        ], check=True)
        wav = model.generate(text, audio_prompt_path=ref_wav, exaggeration=exag, cfg_weight=0.78, temperature=0.65)
        y = wav.squeeze().cpu().numpy().astype(np.float32)
        # Trim outer silence cleanly & add tiny 10ms fade to prevent clicks
        nz = np.where(np.abs(y) > 0.006)[0]
        if len(nz) > 0:
            y = y[max(0, nz[0] - int(sr * 0.05)) : min(len(y), nz[-1] + int(sr * 0.08))]
        fade = min(int(sr * 0.01), len(y) // 4)
        y[:fade] *= np.linspace(0, 1, fade, dtype=np.float32)
        y[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
        sf.write(f"{OUT_DIR}/{tag}.wav", y, sr)
        dur = len(y) / sr
        tot_dur += dur + 0.28
        pieces.append(y)
        pieces.append(pause)
        print(f"[{tag}] {dur:.2f}s audio (cum {tot_dur:.1f}s) generated in {time.time()-ts:.1f}s", flush=True)

    full = np.concatenate(pieces)
    sf.write(OUT_RAW, full, sr)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", OUT_RAW,
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100", "-ac", "1",
        OUT_WAV,
    ], check=True)
    print(f"SHOWCASE_DONE {OUT_WAV} ({len(full)/sr:.2f}s total, elapsed {time.time()-t0:.1f}s)", flush=True)


if __name__ == "__main__":
    main()
