# Custom Voice Fine-Tuning (Chatterbox-Turbo LoRA) & MMAudio SFX Runbook

This runbook documents the verified, production-ready voice and sound-effects pipeline in `pipeline/voice_turbo_lora/` for **yt-studio**:
- **Voice Model:** Fine-tuned **Chatterbox-Turbo LoRA** (`models/voice/chatterbox_turbo_lora.pt`, 350M GPT-2 T3, 72 Conv1D LoRA layers) + **Standard Chatterbox LoRA** (`models/voice/chatterbox_t3_lora.pt`, 120 Llama Linear LoRA layers) trained on 96 clean multi-emotion chunks (`9.49 min`) across 11 emotions.
- **Vocal Paralinguistic SFX:** Native `[chuckle]`, `[sigh]`, `[gasp]`, `[laugh]`, `[clear throat]` tags via Chatterbox-Turbo.
- **Video-to-Foley SFX:** Frame-synced 44.1 kHz foley via **MMAudio (`large_44k_v2`)**.

---

## 1. Saved Assets in This Repo

| Path | Description |
| :--- | :--- |
| `models/voice/chatterbox_turbo_lora.pt` | Fine-tuned **Chatterbox-Turbo** LoRA adapter (`72` GPT-2 Conv1D layers, `4.33M` params, 8 epochs on 96 clips). **Recommended default** (3× faster on CPU + native `[chuckle]`/`[sigh]`/`[gasp]`/`[laugh]` tags). |
| `models/voice/chatterbox_t3_lora.pt` | Fine-tuned **Standard Chatterbox** LoRA adapter (`120` Llama Linear layers, `3.93M` params, 8 epochs, loss `2.03`). |
| `models/voice/emotion_refs.json` | 11-emotion reference manifest (`calm`, `chuckling`, `curious`, `dramatic`, `excited`, `explainer`, `natural`, `reflective`, `surprised`, `urgent`, `witty`). |
| `models/voice/refs/*.wav` | Clean `32 kHz` mono PCM WAV reference clips matching each of the 11 emotions. |
| `pipeline/voice_turbo_lora/prep_voice_dataset.py` | Cleans, normalizes (`-18 LUFS`), silence-slices (4–10s), and `faster-whisper`-transcribes raw voice recordings. |
| `pipeline/voice_turbo_lora/train_turbo_lora_colab.py` | End-to-end Colab GPU trainer for **Chatterbox-Turbo LoRA** (pure-PyTorch `LoRAConv1D`, zero `peft`/`torchvision` deps). |
| `pipeline/voice_turbo_lora/train_chatterbox_lora_colab.py` | End-to-end Colab GPU trainer for **Standard Chatterbox LoRA** (pure-PyTorch `LoRALinear`). |
| `pipeline/voice_turbo_lora/gen_60s_lora_showcase.py` | Multi-emotion continuous narrator generator with automatic LoRA merge + `-16 LUFS` mastering. |
| `pipeline/voice_turbo_lora/run_mmaudio_colab.py` | Runs `hkchengrex/MMAudio` (`large_44k_v2`) on any silent `.mp4` to produce frame-synced 44.1 kHz foley + WAV stem. |

---

## 2. Inference Speed Benchmarks

Merging LoRA into base Chatterbox weights adds **0% extra latency**:

| Engine | `manhwa-vm` CPU (4 vCPU, 15 GB RAM) | Colab T4 / L4 GPU | Vocal SFX Tags |
| :--- | :--- | :--- | :--- |
| **Chatterbox-Turbo + LoRA** | **~2.5 min** per 60s narration (`8s` in `20.5s`) | **~8–10 sec** per 60s | Yes (`[chuckle]`, `[sigh]`, `[gasp]`, `[laugh]`, `[clear throat]`) |
| **Standard Chatterbox + LoRA** | **~8–9 min** per 60s narration (`4.6s` in `41s`) | **~15 sec** per 60s | Limited |

---

## 3. Step-by-Step Usage

### A. Retraining on New / Additional Voice Clips
1. Put raw `.mp3`/`.wav` recordings into `/tmp/voice_raw/` on `manhwa-vm` (filename keywords auto-tag emotions: `calm`, `excited`, `curious`, `dramatic`, `chuckling`, `urgent`, `thoughtful`, `surprised`, `witty`, `explainer`).
2. Run dataset prep:
   ```bash
   /home/azureuser/yt-studio/.venv/bin/python pipeline/voice_turbo_lora/prep_voice_dataset.py
   # Produces /tmp/voice_dataset.zip (clean 32kHz WAV chunks + dataset.list + emotion_refs.json)
   ```
3. Upload `/tmp/voice_dataset.zip` and `pipeline/voice_turbo_lora/train_turbo_lora_colab.py` to a Colab L4 GPU and run:
   ```bash
   colab new -s turbo_lora --gpu L4
   colab upload -s turbo_lora voice_dataset.zip /content/voice_dataset.zip
   colab upload -s turbo_lora pipeline/voice_turbo_lora/train_turbo_lora_colab.py /content/train_turbo_lora_colab.py
   colab exec -s turbo_lora --timeout 0 -f pipeline/voice_turbo_lora/train_turbo_lora_colab.py
   colab download -s turbo_lora /content/turbo_lora_bundle.zip ./turbo_lora_bundle.zip
   colab stop -s turbo_lora
   ```

### B. Generating Video-Synced Foley with MMAudio
1. Strip audio and scale a lightweight preview (`480×854`) of your rendered clip:
   ```bash
   ffmpeg -y -i final_silent.mp4 -an -vf "scale=480:854" -c:v libx264 -crf 24 input_silent.mp4
   ```
2. Run `pipeline/voice_turbo_lora/run_mmaudio_colab.py` on Colab T4 (~4 min including setup; ~15s inference).
3. Download `mmaudio_test_bundle.zip` → extract `mmaudio_15s_foley.wav` (44.1 kHz stereo) and mix under your narrator track at `-16 LUFS`.

### C. Background Music (BGM) Soundtracks
Store instrumental beds in `assets/music/`. Recommended 100% copyright-safe sources:
- **Gemini Lyria (`lyria-3.5`):** `gemini-api music "<prompt>" --out assets/music/suspense_tension.wav`
- **FreePD (`freepd.com`):** 100% CC0 Public Domain (*Suspense*, *Comedy*, *Epic*)
- **YouTube Audio Library:** Content-ID whitelisted beds

---

## 4. Battle-Tested Gotchas & Fixes

1. **Avoid `peft` / `torchvision` conflicts on Colab Python 3.13:** Installing `chatterbox-tts` changes `torch` without updating `torchvision`, breaking `peft` (`operator torchvision::nms does not exist`). Always uninstall `torchvision` and use our dependency-free pure-PyTorch `LoRAConv1D` / `LoRALinear` modules.
2. **Global `librosa` float32 patch for `ChatterboxTurboTTS` on CUDA:** On Colab Python 3.13, `librosa.load`/`resample` can return `float64`, causing `RuntimeError: expected scalar type Double but found Float` in `s3tokenizer` and `voice_encoder`. Wrap `librosa.load` and `librosa.resample` to cast outputs to `np.float32`.
3. **GPT-2 `Conv1D` weight orientation in Turbo:** Unlike `nn.Linear` (`out_f × in_f`), HuggingFace GPT-2 `Conv1D` weights are `(in_f, out_f)` — so LoRA update is `(lora_A @ lora_B) * (alpha / r)`.
4. **Chatterbox `.loss()` logit transpose & BOT/EOT tokens:** Pad text tokens with `start_text_token` / `stop_text_token`, call `model.t3.forward(..., training=True)`, and compute shifted cross-entropy explicitly with `.transpose(1, 2).float()` and `.long()` targets.
5. **VRAM safety during Turbo training:** Offload unused `model.s3gen` and `model.ve` to CPU, cast frozen `model.t3` to `bf16`/`fp16`, and enable `gradient_checkpointing_enable()` (~4 GB VRAM total).
6. **`faster-whisper` on `manhwa-vm`:** Pass a `16 kHz` `float32` numpy array (`y32[::2]`) directly to `model.transcribe(...)` to bypass `av.open(metadata_errors=...)` version mismatches.
7. **Always stop Colab GPUs immediately** after downloading artifacts (`colab stop -s <name>`).
