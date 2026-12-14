#!/usr/bin/env python3
"""
Fine-Tune Chatterbox-Turbo (350M GPT-2 T3) with pure-PyTorch LoRAConv1D on all 96 clips (9.49 min):
- Preserves native [chuckle], [sigh], [gasp], [laugh], [clear throat] tags & 3x CPU speed
- Trains 8 epochs on Colab L4 (~3 min)
- Exports chatterbox_turbo_lora.pt + generates 4 fine-tuned Turbo vocal-SFX WAVs
"""
import os, sys, json, time, zipfile, subprocess

DS_DIR = "/content/dataset"
OUT_DIR = "/content/turbo_lora_out"
BUNDLE_ZIP = "/content/turbo_lora_bundle.zip"
os.makedirs(DS_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

def sh(cmd):
    print(f"\n>>> {cmd}", flush=True)
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if r.returncode != 0:
        out = (r.stdout or "") + "\n" + (r.stderr or "")
        print("\n".join(out.splitlines()[-35:]), flush=True)
        raise RuntimeError(f"Failed (rc={r.returncode}): {cmd}")
    if r.stdout:
        lines = r.stdout.strip().splitlines()
        if lines: print("\n".join(lines[-8:]), flush=True)

def main():
    sh("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader")
    sh(f"unzip -oq /content/voice_dataset.zip -d {DS_DIR}")
    sh("pip uninstall -y torchvision || true")
    sh("pip install -q chatterbox-tts soundfile librosa")

    train_code = r'''
import os, json, time, math, random, subprocess
import numpy as np
import soundfile as sf
import librosa
_orig_lr = librosa.resample
librosa.resample = lambda *a, **kw: _orig_lr(*a, **kw).astype(np.float32)
_orig_ll = librosa.load
def _safe_ll(*a, **kw):
    y, sr = _orig_ll(*a, **kw)
    return y.astype(np.float32), sr
librosa.load = _safe_ll
import torch
import torch.nn as nn
import torch.nn.functional as F
from chatterbox.tts_turbo import ChatterboxTurboTTS, punc_norm
from chatterbox.models.t3.modules.cond_enc import T3Cond

class LoRAConv1D(nn.Module):
    """Pure-PyTorch LoRA wrapper for HuggingFace GPT-2 Conv1D (weight shape: in_f x out_f)."""
    def __init__(self, base, r=16, alpha=32.0):
        super().__init__()
        self.base = base
        self.scale = alpha / r
        in_f, out_f = base.weight.shape
        dev = base.weight.device
        self.lora_A = nn.Parameter(torch.empty((in_f, r), device=dev, dtype=torch.float32))
        self.lora_B = nn.Parameter(torch.zeros((r, out_f), device=dev, dtype=torch.float32))
        nn.init.kaiming_uniform_(self.lora_A, a=math.sqrt(5))
    def forward(self, x):
        out = self.base(x)
        delta = (x.float() @ self.lora_A @ self.lora_B) * self.scale
        return out + delta.to(out.dtype)
    def merge_into_base(self):
        with torch.no_grad():
            self.base.weight.data += (self.lora_A @ self.lora_B).to(self.base.weight.dtype) * self.scale
        return self.base

def inject_lora_gpt2(module, targets=("c_attn", "c_proj"), r=16, alpha=32.0):
    n = 0
    for name, child in list(module.named_children()):
        if child.__class__.__name__ == "Conv1D" and name in targets:
            setattr(module, name, LoRAConv1D(child, r=r, alpha=alpha))
            n += 1
        else:
            n += inject_lora_gpt2(child, targets, r, alpha)
    return n

def merge_lora_gpt2(module):
    for name, child in list(module.named_children()):
        if isinstance(child, LoRAConv1D):
            setattr(module, name, child.merge_into_base())
        else:
            merge_lora_gpt2(child)

DS_DIR = "/content/dataset"
OUT_DIR = "/content/turbo_lora_out"
device = "cuda"

print("[1/4] Loading ChatterboxTurboTTS...", flush=True)
model = ChatterboxTurboTTS.from_pretrained(device=device)
model.s3gen.tokenizer._mel_filters = model.s3gen.tokenizer._mel_filters.float()
_orig_s3_fwd = model.s3gen.tokenizer.forward
def _safe_s3_fwd(wavs, *a, **kw):
    model.s3gen.tokenizer._mel_filters = model.s3gen.tokenizer._mel_filters.float()
    if isinstance(wavs, list):
        wavs = [w.astype(np.float32) if isinstance(w, np.ndarray) else (w.float() if torch.is_tensor(w) else w) for w in wavs]
    elif torch.is_tensor(wavs):
        wavs = wavs.float()
    return _orig_s3_fwd(wavs, *a, **kw)
model.s3gen.tokenizer.forward = _safe_s3_fwd

items = []
with open(f"{DS_DIR}/dataset.list", encoding="utf-8") as f:
    for line in f:
        parts = line.strip().split("|")
        if len(parts) >= 4 and os.path.exists(parts[0]):
            items.append((parts[0], parts[3].strip()))
print(f"[dataset] {len(items)} clips loaded", flush=True)

with open(f"{DS_DIR}/emotion_refs.json") as f:
    refs = json.load(f)
anchor_wav = f"{DS_DIR}/wavs/{refs['calm']['wav']}"
model.prepare_conditionals(anchor_wav)

print("[2/4] Tokenizing all 96 clips for Turbo T3...", flush=True)
t3 = model.t3
s3gen = model.s3gen
ve = model.ve
tok = model.tokenizer
prompt_sp = model.conds.t3.cond_prompt_speech_tokens.to(device)

cached = []
with torch.no_grad():
    for wp, text in items:
        y16, _ = librosa.load(wp, sr=16000, mono=True)
        if len(y16) < 16000 * 1.5 or len(y16) > 16000 * 11.5:
            continue
        spk_emb = torch.from_numpy(ve.embeds_from_wavs([y16], sample_rate=16000)).mean(dim=0, keepdim=True).to(device)
        s3_toks, _ = s3gen.tokenizer(torch.from_numpy(y16).unsqueeze(0).to(device))
        txt_norm = punc_norm(text)
        txt_toks = tok(txt_norm, return_tensors="pt", padding=False, truncation=True).input_ids.to(device)
        txt_toks = F.pad(txt_toks, (1, 0), value=t3.hp.start_text_token)
        txt_toks = F.pad(txt_toks, (0, 1), value=t3.hp.stop_text_token)
        sos = t3.hp.start_speech_token
        eos = t3.hp.stop_speech_token
        sp_toks = F.pad(s3_toks.long(), (1, 0), value=sos)
        sp_toks = F.pad(sp_toks, (0, 1), value=eos)
        cached.append({
            "spk_emb": spk_emb.cpu(),
            "txt_toks": txt_toks.squeeze(0).cpu(),
            "sp_toks": sp_toks.squeeze(0).cpu(),
        })
print(f"[cached] {len(cached)} clips ready", flush=True)

print("[3/4] Injecting LoRA (r=16, alpha=32) into Turbo GPT-2 T3...", flush=True)
for p in model.t3.parameters(): p.requires_grad = False
for p in model.s3gen.parameters(): p.requires_grad = False
for p in model.ve.parameters(): p.requires_grad = False

# Offload unused s3gen & ve to CPU + cast frozen T3 to fp16/bf16 + gradient checkpointing (<4 GB VRAM!)
model.s3gen.to("cpu")
model.ve.to("cpu")
amp_dt = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
model.t3.to(dtype=amp_dt)
try:
    model.t3.tfmr.gradient_checkpointing_enable()
except Exception:
    pass
torch.cuda.empty_cache()

n_inj = inject_lora_gpt2(model.t3.tfmr, targets=("c_attn", "c_proj"), r=16, alpha=32.0)
trainable = [p for p in model.t3.parameters() if p.requires_grad]
print(f"[LoRA] Injected into {n_inj} Conv1D layers ({sum(p.numel() for p in trainable)/1e6:.2f}M trainable params)", flush=True)

opt = torch.optim.AdamW(trainable, lr=1.5e-4, weight_decay=0.01)
EPOCHS = 8
sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=EPOCHS * len(cached), eta_min=1.5e-5)

model.t3.train()
t_start = time.time()
for ep in range(1, EPOCHS + 1):
    random.shuffle(cached)
    ep_loss = 0.0
    for ex in cached:
        opt.zero_grad()
        spk = ex["spk_emb"].to(device)
        txt = ex["txt_toks"].unsqueeze(0).to(device)
        sp  = ex["sp_toks"].unsqueeze(0).to(device)
        txt_lens = torch.tensor([txt.shape[1]], device=device)
        sp_lens  = torch.tensor([sp.shape[1]], device=device)
        t3_cond = T3Cond(
            speaker_emb=spk,
            cond_prompt_speech_tokens=prompt_sp,
            emotion_adv=0.5 * torch.ones(1, 1, 1, device=device),
        )
        amp_dt = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        with torch.amp.autocast("cuda", dtype=amp_dt):
            out = model.t3.forward(
                t3_cond=t3_cond,
                text_tokens=txt,
                text_token_lens=txt_lens,
                speech_tokens=sp,
                speech_token_lens=sp_lens,
                training=True,
            )
            loss_sp = F.cross_entropy(out.speech_logits[:, :-1, :].transpose(1, 2).float(), sp[:, 1:].long())
            loss = loss_sp
        loss.backward()
        torch.nn.utils.clip_grad_norm_(trainable, 1.0)
        opt.step()
        sched.step()
        ep_loss += float(loss.item())
    print(f"Epoch {ep}/{EPOCHS} | avg_sp_loss={ep_loss/len(cached):.4f} | elapsed={time.time()-t_start:.1f}s", flush=True)

lora_pt = f"{OUT_DIR}/chatterbox_turbo_lora.pt"
lora_sd = {k: v.detach().cpu() for k, v in model.t3.tfmr.state_dict().items() if "lora_" in k}
torch.save(lora_sd, lora_pt)
print(f"[SAVED] Turbo LoRA -> {lora_pt} ({os.path.getsize(lora_pt)//1024} KB)", flush=True)

print("[4/4] Generating Fine-Tuned Turbo vocal-SFX showcase...", flush=True)
merge_lora_gpt2(model.t3.tfmr)
try:
    model.t3.tfmr.gradient_checkpointing_disable()
except Exception:
    pass
model.t3.to(dtype=torch.float32)
model.t3.eval()
model.s3gen.to(device)
model.ve.to(device)
torch.cuda.empty_cache()

tests = [
    ("01_chuckle", "chuckling", "Oh sure, [chuckle] sending three soldiers with machine guns against twenty thousand birds sounded brilliant on paper."),
    ("02_sigh",    "reflective", "[sigh] Honestly, by day three, even Major Meredith realized the emus were running circles around them."),
    ("03_gasp",    "surprised", "[gasp] Wait a second! Did that emu just dodge a full burst and steal his hat right off his head?!"),
    ("04_laugh",   "witty", "The official military report called it a tactical withdrawal [laugh] which is army-speak for losing to a flock of birds."),
    ("05_combo",   "explainer", "[clear throat] Final score of the Great Emu War: ten thousand bullets fired, and the emus [chuckle] walked away victorious. [sigh]"),
]
sr = model.sr
pieces = []
pause = np.zeros(int(sr * 0.32), dtype=np.float32)
for tag, emo, text in tests:
    r = refs.get(emo) or next(iter(refs.values()))
    ref_p = f"{DS_DIR}/wavs/{r['wav']}"
    wav = model.generate(text, audio_prompt_path=ref_p)
    y = wav.squeeze().cpu().numpy().astype(np.float32)
    nz = np.where(np.abs(y) > 0.005)[0]
    if len(nz) > 0:
        y = y[max(0, nz[0]-int(sr*0.05)):min(len(y), nz[-1]+int(sr*0.08))]
    sf.write(f"{OUT_DIR}/turbo_lora_{tag}.wav", y, sr)
    pieces.extend([y, pause])
    print(f"TURBO_LORA_OK {tag} ({len(y)/sr:.2f}s)", flush=True)

full = np.concatenate(pieces)
sf.write(f"{OUT_DIR}/_raw.wav", full, sr)
subprocess.run([
    "ffmpeg", "-y", "-v", "error", "-i", f"{OUT_DIR}/_raw.wav",
    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100", "-ac", "1",
    f"{OUT_DIR}/turbo_lora_vocal_sfx_showcase.wav",
], check=True)
os.remove(f"{OUT_DIR}/_raw.wav")
'''
    with open("/content/do_turbo_lora.py", "w", encoding="utf-8") as f:
        f.write(train_code)
    sh("python3 /content/do_turbo_lora.py")

    with zipfile.ZipFile(BUNDLE_ZIP, "w", zipfile.ZIP_DEFLATED) as zf:
        for fn in sorted(os.listdir(OUT_DIR)):
            zf.write(os.path.join(OUT_DIR, fn), fn)
    print(f"TURBO_LORA_DONE {BUNDLE_ZIP} ({os.path.getsize(BUNDLE_ZIP)//1024} KB)", flush=True)

if __name__ == "__main__":
    main()
