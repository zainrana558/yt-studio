#!/usr/bin/env python3
"""
Test #3: Fine-Tune Chatterbox T3 Backbone with LoRA on the user's full 9.5-min (96-clip) dataset!
- Uses official chatterbox-tts + peft LoRA on T3 Llama attention projections (q/k/v/o_proj)
- Trains 6 epochs in bf16 on Colab L4 (~4-5 min)
- Saves portable LoRA weights + generates T3_chatterbox_lora_{calm,excited,chuckling}.wav
- Bundles everything into /content/chatterbox_lora_bundle.zip
"""
import os, sys, json, time, zipfile, subprocess

DS_DIR = "/content/dataset"
OUT_DIR = "/content/t3_lora_out"
BUNDLE_ZIP = "/content/chatterbox_lora_bundle.zip"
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
import os, sys, json, time, math, random
import numpy as np
import soundfile as sf
import librosa
import torch
import torch.nn as nn
import torch.nn.functional as F
from chatterbox.tts import ChatterboxTTS, punc_norm
from chatterbox.models.t3.modules.cond_enc import T3Cond

class LoRALinear(nn.Module):
    def __init__(self, base: nn.Linear, r: int = 16, alpha: float = 32.0):
        super().__init__()
        self.base = base
        self.r = r
        self.scale = alpha / r
        dev, dt = base.weight.device, base.weight.dtype
        self.lora_A = nn.Parameter(torch.empty((r, base.in_features), device=dev, dtype=torch.float32))
        self.lora_B = nn.Parameter(torch.zeros((base.out_features, r), device=dev, dtype=torch.float32))
        nn.init.kaiming_uniform_(self.lora_A, a=math.sqrt(5))
    def forward(self, x):
        out = self.base(x)
        delta = F.linear(F.linear(x.float(), self.lora_A), self.lora_B) * self.scale
        return out + delta.to(out.dtype)
    def merge_into_base(self):
        with torch.no_grad():
            self.base.weight.data += (self.lora_B @ self.lora_A).to(self.base.weight.dtype) * self.scale
        return self.base

def inject_lora(module, targets=("q_proj", "k_proj", "v_proj", "o_proj"), r=16, alpha=32.0):
    n = 0
    for name, child in list(module.named_children()):
        if isinstance(child, nn.Linear) and name in targets:
            setattr(module, name, LoRALinear(child, r=r, alpha=alpha))
            n += 1
        else:
            n += inject_lora(child, targets, r, alpha)
    return n

def merge_lora(module):
    for name, child in list(module.named_children()):
        if isinstance(child, LoRALinear):
            setattr(module, name, child.merge_into_base())
        else:
            merge_lora(child)

DS_DIR = "/content/dataset"
OUT_DIR = "/content/t3_lora_out"
device = "cuda"

print("[1/4] Loading ChatterboxTTS...", flush=True)
model = ChatterboxTTS.from_pretrained(device=device)

# Load dataset.list: /content/dataset/wavs/xxx.wav|narrator|EN|text
items = []
with open(f"{DS_DIR}/dataset.list", encoding="utf-8") as f:
    for line in f:
        parts = line.strip().split("|")
        if len(parts) >= 4 and os.path.exists(parts[0]):
            items.append((parts[0], parts[3].strip()))
print(f"[dataset] {len(items)} training clips loaded", flush=True)

# Precompute speaker embedding, text tokens, and S3 speech tokens once!
print("[2/4] Extracting speech & text tokens for all 96 clips...", flush=True)
t3 = model.t3
s3gen = model.s3gen
ve = model.ve
tokenizer = model.tokenizer

# Use calm reference clip as anchor for speaker prompt tokens
with open(f"{DS_DIR}/emotion_refs.json") as f:
    refs = json.load(f)
anchor_wav = f"{DS_DIR}/wavs/{refs['calm']['wav']}"
model.prepare_conditionals(anchor_wav, exaggeration=0.50)

cached = []
with torch.no_grad():
    for wp, text in items:
        y16, _ = librosa.load(wp, sr=16000, mono=True)
        if len(y16) < 16000 * 1.5 or len(y16) > 16000 * 11.5:
            continue
        # Speaker embedding for this clip
        spk_emb = torch.from_numpy(ve.embeds_from_wavs([y16], sample_rate=16000)).mean(dim=0, keepdim=True).to(device)
        # S3 speech tokens (25 Hz)
        s3_toks, s3_lens = s3gen.tokenizer(torch.from_numpy(y16).unsqueeze(0).to(device))
        # Text tokens
        txt_norm = punc_norm(text)
        txt_toks = tokenizer.text_to_tokens(txt_norm).to(device)
        sot = t3.hp.start_text_token
        eot = t3.hp.stop_text_token
        txt_toks = F.pad(txt_toks, (1, 0), value=sot)
        txt_toks = F.pad(txt_toks, (0, 1), value=eot)
        # Speech tokens with start/stop
        sos = t3.hp.start_speech_token
        eos = t3.hp.stop_speech_token
        sp_toks = F.pad(s3_toks.long(), (1, 0), value=sos)
        sp_toks = F.pad(sp_toks, (0, 1), value=eos)
        cached.append({
            "spk_emb": spk_emb.cpu(),
            "txt_toks": txt_toks.squeeze(0).cpu(),
            "sp_toks": sp_toks.squeeze(0).cpu(),
        })
print(f"[cached] {len(cached)} clips tokenized cleanly", flush=True)

# Inject LoRA into T3 Llama transformer
print("[3/4] Injecting LoRA (r=16, alpha=32) into Chatterbox T3...", flush=True)
for p in model.t3.parameters():
    p.requires_grad = False
for p in model.s3gen.parameters():
    p.requires_grad = False
for p in model.ve.parameters():
    p.requires_grad = False

n_inj = inject_lora(model.t3.tfmr, r=16, alpha=32.0)
trainable = sum(p.numel() for p in model.t3.parameters() if p.requires_grad)
print(f"[LoRA] Injected into {n_inj} linear layers ({trainable/1e6:.2f}M trainable params)", flush=True)

# Prompt speech tokens from anchor
prompt_sp = model.conds.t3.cond_prompt_speech_tokens.to(device)
opt = torch.optim.AdamW([p for p in model.t3.parameters() if p.requires_grad], lr=2e-4, weight_decay=0.01)
EPOCHS = 8
total_steps = EPOCHS * len(cached)
sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=total_steps, eta_min=2e-5)

model.t3.train()
t_start = time.time()
for ep in range(1, EPOCHS + 1):
    random.shuffle(cached)
    ep_loss = 0.0
    for step, ex in enumerate(cached):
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
        with torch.amp.autocast("cuda", dtype=torch.bfloat16):
            out = model.t3.forward(
                t3_cond=t3_cond,
                text_tokens=txt,
                text_token_lens=txt_lens,
                speech_tokens=sp,
                speech_token_lens=sp_lens,
                training=True,
            )
            loss_txt = F.cross_entropy(out.text_logits[:, :-1, :].transpose(1, 2).float(), txt[:, 1:].long())
            loss_sp  = F.cross_entropy(out.speech_logits[:, :-1, :].transpose(1, 2).float(), sp[:, 1:].long())
            loss = loss_sp + 0.1 * loss_txt
        loss.backward()
        torch.nn.utils.clip_grad_norm_([p for p in model.t3.parameters() if p.requires_grad], 1.0)
        opt.step()
        sched.step()
        ep_loss += float(loss.item())
    print(f"Epoch {ep}/{EPOCHS} | avg_loss={ep_loss/len(cached):.4f} | elapsed={time.time()-t_start:.1f}s", flush=True)

# Save LoRA adapter weights (pure PyTorch .pt)
lora_pt = f"{OUT_DIR}/chatterbox_t3_lora.pt"
lora_sd = {k: v.detach().cpu() for k, v in model.t3.tfmr.state_dict().items() if "lora_" in k}
torch.save(lora_sd, lora_pt)
print(f"[SAVED] LoRA adapter -> {lora_pt} ({os.path.getsize(lora_pt)//1024} KB)", flush=True)

# Merge LoRA into T3 for clean inference and generate the 3 test lines!
print("[4/4] Generating Test #3 fine-tuned Chatterbox LoRA samples...", flush=True)
merge_lora(model.t3.tfmr)
model.t3.eval()

tests = [
    ("calm",      "November 1932. Major Meredith sets the perfect ambush in Western Australia.", 0.45),
    ("excited",   "He opens fire, and the emu dodges every single round!", 0.58),
    ("chuckling", "Then the machine gun jams, and the emu steals his hat right off his head.", 0.52),
]
for emo, text, exag in tests:
    r = refs.get(emo) or next(iter(refs.values()))
    ref_p = f"{DS_DIR}/wavs/{r['wav']}"
    wav = model.generate(text, audio_prompt_path=ref_p, exaggeration=exag, cfg_weight=0.75, temperature=0.65)
    out_p = f"{OUT_DIR}/T3_chatterbox_lora_{emo}.wav"
    sf.write(out_p, wav.squeeze().cpu().numpy(), model.sr)
    print(f"T3_OK {out_p} ({wav.shape[-1]/model.sr:.2f}s)", flush=True)
'''
    with open("/content/do_cb_lora.py", "w", encoding="utf-8") as f:
        f.write(train_code)
    sh("python3 /content/do_cb_lora.py")

    with zipfile.ZipFile(BUNDLE_ZIP, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(OUT_DIR):
            for fn in files:
                full = os.path.join(root, fn)
                zf.write(full, os.path.relpath(full, OUT_DIR))
    print(f"CB_LORA_DONE {BUNDLE_ZIP} ({os.path.getsize(BUNDLE_ZIP)//1024} KB)", flush=True)

if __name__ == "__main__":
    main()
