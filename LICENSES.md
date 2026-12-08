# YT-Studio License & Commercial-Safety Audit (`LICENSES.md`)

> **Audit Date:** 2026-12-08  
> **Scope:** Every repository, AI model, audio/image tool, and open-source skill evaluated in the YT-Studio Master Dossier (v2.2).  
> **Hard Policy:** Zero API keys, zero `.env` secrets, `$0` local runtime, **100% commercial-safe** for monetized YouTube Shorts, Facebook Reels, and Snapchat Spotlight. Any CC BY-NC, PolyForm Noncommercial, Commons Clause, unverified-rights, or no-license asset/code is **REJECTED** or **CONCEPT-ONLY (never copied)**.

---

## 1. Approved Commercial-Safe AI Models (Voice, Image & Matting)

| Component | Upstream Repo / Model | Verified License (Primary Source) | Commercial Use | Usage Rules & Restrictions |
| :--- | :--- | :--- | :---: | :--- |
| **Qwen3-TTS** (Colab Teacher) | `Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign` | **Apache 2.0** (`huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign/raw/main/README.md`) | **YES** | Approved for one-time Colab forging of dry 6–8s acting reference WAVs. |
| **Orpheus-3B** (Colab Teacher) | `canopyai/Orpheus-TTS` / `canopylabs/orpheus-3b-0.1-ft` | **Apache 2.0** (`raw.githubusercontent.com/canopyai/Orpheus-TTS/main/LICENSE`) | **YES** | Approved for Colab voice reference forging. |
| **Kyutai Pocket TTS** (Local CPU Primary Student) | `kyutai-labs/pocket-tts` + `kyutai/pocket-tts` | **MIT** (code: `raw.githubusercontent.com/kyutai-labs/pocket-tts/main/LICENSE`) / **CC BY 4.0** (model weights) | **YES (with strict ban)** | **HARD BAN:** Kyutai's bundled preset voices (`kyutai/tts-voices`) include **CC BY-NC** voices and are **STRICTLY BANNED**. Use ONLY our own Apache 2.0 Teacher-forged WAVs exported to `.safetensors` states. Include CC BY 4.0 attribution for weights. |
| **Chatterbox Nano / Chatterbox** (Optional Comedy Student) | `resemble-ai/chatterbox` | **MIT** (`raw.githubusercontent.com/resemble-ai/chatterbox/master/LICENSE`) | **YES** | Approved for optional `[chuckle]` / `[laugh]` / `[sigh]` lines on CPU/Colab. |
| **Kokoro-82M & kokoro-onnx** (CPU Failsafe Fallback) | `hexgrad/Kokoro-82M` + `thewh1teagle/kokoro-onnx` | **Apache 2.0** (weights: `huggingface.co/hexgrad/Kokoro-82M/raw/main/README.md`) / **MIT** (runtime: `raw.githubusercontent.com/thewh1teagle/kokoro-onnx/main/LICENSE`) | **YES** | Approved as instant local CPU failsafe TTS. |
| **Rhubarb Lip Sync** | `DanielSWolf/rhubarb-lip-sync` | **MIT** (`raw.githubusercontent.com/DanielSWolf/rhubarb-lip-sync/master/LICENSE.md`) | **YES** | Approved offline CLI for 9 Preston Blair visemes (`A..H, X`). |
| **Z-Image-Turbo** (Colab Prop/Backdrop Forge) | `Tongyi-MAI/Z-Image-Turbo` | **Apache 2.0** (`huggingface.co/Tongyi-MAI/Z-Image-Turbo/raw/main/README.md`) | **YES** | Approved for Colab raster prop & backdrop generation. |
| **FLUX.1-schnell** (Colab Prop/Backdrop Forge) | `black-forest-labs/FLUX.1-schnell` | **Apache 2.0** (`raw.githubusercontent.com/black-forest-labs/flux/main/model_licenses/LICENSE-FLUX1-schnell`) | **YES** | Approved for Colab raster prop & backdrop generation. |
| **rembg + BiRefNet (`birefnet-general`)** | `danielgatis/rembg` + `ZhengPeng7/BiRefNet` | **MIT** (`rembg/main/LICENSE.txt` & `BiRefNet/main/LICENSE`) | **YES** | **MUST pin strictly to `model_name="birefnet-general"`.** Never use default `bria-rmbg`. |

---

## 2. Approved Commercial-Safe 2D Libraries & Core Runtime

| Library / Tool | Upstream Repo | Verified License | Commercial Use | Role in YT-Studio |
| :--- | :--- | :--- | :---: | :--- |
| **d3-geo** | `d3/d3-geo` | **ISC** (`d3/d3-geo/main/LICENSE`) | **YES** | Offline vector map projections & animated campaign routes. |
| **topojson-client** | `topojson/topojson-client` | **ISC** (`topojson/topojson-client/main/LICENSE`) | **YES** | Decode offline TopoJSON map geometry. |
| **world-atlas** | `topojson/world-atlas` | **ISC** (`topojson/world-atlas/main/LICENSE`) | **YES** | Offline real country/continent borders (zero map APIs). |
| **perfect-freehand** | `steveruizok/perfect-freehand` | **MIT** (`steveruizok/perfect-freehand/main/LICENSE`) | **YES** | Tapered variable-width hand-drawn ink strokes. |
| **roughjs** | `rough-stuff/rough` | **MIT** (`rough-stuff/rough/main/LICENSE`) | **YES** | Sketchy cross-hatch fills, paper-craft borders, diagrams. |
| **flubber** | `veltman/flubber` | **MIT** (`veltman/flubber/main/LICENSE`) | **YES** | Smooth SVG shape-to-shape comic gag morphs. |
| **OpenBone (`@openbone/runtime`, `@openbone/render-canvas`)** | `UXCentury/open-bone` | **MIT** (`UXCentury/open-bone/main/LICENSE`, v0.4.18) | **YES** | 2D skeletal rigging, weighted meshes, 1/2-bone IK & spring physics for `.obone` rigs. |
| **VTracer 1.0 (`vtracer`)** | `visioncortex/vtracer` | **MIT** (`visioncortex/vtracer/master/LICENSE`, v1.0.0) | **YES** | Raster-to-vector tracing for matted PNG props/costume parts with OKLab palette lock. |
| **FFmpeg** | `FFmpeg/FFmpeg` | **LGPL v2.1+ / GPL v2+** (CLI invocation) | **YES** | Audio mastering (`loudnorm`), ducking, Foley synthesis, QA (`freezedetect`/`blackdetect`/`silencedetect`). |
| **whisper.cpp** | `ggml-org/whisper.cpp` | **MIT** | **YES** | Local forced-alignment word timing support. |
| **Remotion** | `remotion-dev/remotion` | **Remotion License** (Free for individuals & companies <= 3 employees) | **YES (<=3 ppl)** | Local React-to-MP4 60fps video rendering engine. |
| **Kenney.nl / Sonniss GDC SFX** | CC0 / Royalty-Free Audio Packs | **CC0 1.0 / Royalty-Free Commercial** | **YES** | Optional local Foley library supplementing pure-Python SFX synth. |

---

## 3. REJECTED Tools, Weights & Codebases (DO NOT INSTALL OR USE)

| Rejected Item | Upstream Repo / Model | Verified License / Issue | Commercial Use | Replacement in YT-Studio |
| :--- | :--- | :--- | :---: | :--- |
| **bria-rmbg (`RMBG-1.4` / `2.0`)** | `briaai/RMBG-1.4` | **Non-Commercial** (`bria-rmbg-1.4` / CC BY-NC 4.0) | **NO — REJECTED** | Replaced with MIT-licensed `rembg` pinned to `birefnet-general`. |
| **MMAudio Pretrained Weights** | `hkchengrex/MMAudio` | Code is MIT, **pretrained weights are CC BY-NC 4.0** (trained on AudioSet/Freesound NC) | **NO — REJECTED** | Replaced with pure-Python key-locked procedural SFX + FFmpeg + CC0 packs. |
| **Kyutai Preset Voices (`kyutai/tts-voices`)** | `kyutai/tts-voices` | Mixed licenses including **CC BY-NC** | **NO — BANNED** | Replaced with 100% Apache 2.0 Teacher-forged custom reference WAVs. |
| **bryllim/fun-sfx Bundled Audio** | `bryllim/fun-sfx` | Code is MIT, **bundled WAVs explicitly flagged as unverified copyright** (`ASSET_LICENSE.md`) | **NO — REJECTED** | Replaced with pure-Python SFX synth + FFmpeg + CC0 packs. |
| **feitangyuan/onetake** | `feitangyuan/onetake` | **PolyForm Noncommercial License 1.0.0** (`main/LICENSE`) | **NO — REJECTED** | Zero code copied. Abstract concepts only (read-gate holds, continuity) implemented from scratch. |
| **borghei/Claude-Skills** | `borghei/Claude-Skills` | **Commons Clause v1.0 + MIT** (`main/LICENSE`) | **NO — DO NOT COPY** | Zero code/files copied. Abstract self-learning memory concept implemented cleanly from scratch. |

---

## 4. Evaluated Agent Skill Repositories (Governance & Clean-Room Policy)

| Skill Repository | Root `LICENSE` Verified | Commercial Use | Clean-Room Rule for YT-Studio |
| :--- | :--- | :---: | :--- |
| `JDhruv14/line-art-animation` | **MIT** (`main/LICENSE`) | **YES** | Ideas studied (open-stroke tapered limbs, spring cloth, planted stance). Implemented natively in `yt-studio`. |
| `whaleyxbt/claude-motion` | **MIT** (`main/LICENSE`) | **YES** | Ideas studied (key-locked SFX synth, stereo X-pan, `-14 LUFS / -2 dBFS`, contact-sheet loop). Implemented natively. |
| `deenukhan/animation-styles` | **MIT** (`main/LICENSE`) | **YES** | Ideas studied (Cel Line Boil, Urban Sketch, Watercolor, Papercut). Implemented natively. |
| `fernandokaraka/remotion-motion-graphics-skill` | **MIT** (`main/LICENSE`) | **YES** | Ideas studied (`traps.md` silent Remotion bugs, HIT-hold-build-HIT timing). Implemented natively. |
| `artemnovitckii/claude-animation-skills` | **MIT** (`main/LICENSE`) | **YES** | Ideas studied (modular `castfig` rig, clean word-timing). Implemented natively. |
| `rosasynthesiz/claude-animation-studio` | **MIT** (`main/LICENSE`) | **YES** | Ideas studied (8–15 fact spine, comedy-pause splicer, per-word SNR `level_check.py`). Implemented natively. |
| `sergebulaev/youtube-skills` | **MIT** (`main/LICENSE`) | **YES** | Ideas studied (thumbnail A/B brief, 3–4 words, 120px squint test). Implemented natively. |
| `kulaxyz/self-learning-skills` | **MIT** (`main/LICENSE`) | **YES** | Ideas studied (Remember -> Extract -> Promote -> Review memory loop). Implemented natively. |
| `haiderfarooq3/cel-story` | **MIT** (`main/LICENSE`) | **YES** | Ideas studied (line-by-line TTS alignment). 3D parts deferred. |
| `monu564100/ai-antigravity-video-skill` | **NONE (no root LICENSE file)** | **NO — DO NOT COPY** | **DO NOT copy code or assets.** Only abstract cut-paper staging & contact-sheet concepts noted; implemented cleanly from scratch. |
| `inference-sh/skills` | **NONE (no root LICENSE file)** | **NO — DO NOT COPY** | **DO NOT copy code or assets.** Only abstract thumbnail single-variable A/B concept noted; implemented cleanly from scratch. |
| `borghei/Claude-Skills` | **Commons Clause v1.0 + MIT** | **NO — DO NOT COPY** | **DO NOT copy code or assets.** Only abstract flaw-promotion concept noted; implemented cleanly from scratch. |
