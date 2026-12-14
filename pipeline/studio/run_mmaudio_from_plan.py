#!/usr/bin/env python3
"""
Stage 4B: Zero-Hardcoding MMAudio Video-to-Foley Runner (Colab GPU)
- Reads director_plan.json + audio_timeline.json to dynamically compile the exact
  duration and foley prompt (zero hardcoded prompts or durations!)
- Runs hkchengrex/MMAudio (large_44k_v2) on the silent rendered preview MP4
- Outputs: /content/mmaudio_foley_bundle.zip containing mmaudio_foley.wav (44.1 kHz stereo)
"""
import glob
import json
import os
import subprocess
import zipfile

REPO = "/content/MMAudio"
IN_MP4 = os.environ.get("IN_MP4", "/content/input_silent.mp4")
PLAN_JSON = os.environ.get("PLAN_JSON", "/content/director_plan.json")
TIMELINE_JSON = os.environ.get("TIMELINE_JSON", "/content/audio_timeline.json")
OUT_DIR = "/content/mmaudio_out"
OUT_ZIP = "/content/mmaudio_foley_bundle.zip"
os.makedirs(OUT_DIR, exist_ok=True)


def sh(cmd, cwd=None):
    print(f"\n>>> {cmd}", flush=True)
    r = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        out = (r.stdout or "") + "\n" + (r.stderr or "")
        print("\n".join(out.splitlines()[-35:]), flush=True)
        raise RuntimeError(f"Failed (rc={r.returncode}): {cmd}")
    if r.stdout:
        lines = r.stdout.strip().splitlines()
        if lines:
            print("\n".join(lines[-8:]), flush=True)


def compile_foley_prompt(plan):
    explicit = plan.get("mmaudio_prompt")
    if explicit:
        return explicit
    cues = []
    for beat in plan.get("beats", []):
        if beat.get("foley_cue"):
            cues.append(beat["foley_cue"])
        elif beat.get("visual_sketch"):
            cues.append(beat["visual_sketch"].split(".")[0])
    joined = ", ".join(cues[:8])
    return f"crisp cinematic foley sound effects, {joined}" if joined else "crisp cinematic foley sound effects"


def main():
    sh("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader")
    if not os.path.exists(REPO):
        sh(f"git clone --depth 1 https://github.com/hkchengrex/MMAudio.git {REPO}")
    sh("pip install -q -e . --no-deps || true", cwd=REPO)
    sh("pip install -q open_clip_torch timm einops av torchaudio soundfile scipy huggingface_hub omegaconf hydra-core colorlog tensordict torchdiffeq")

    plan = json.load(open(PLAN_JSON, encoding="utf-8")) if os.path.exists(PLAN_JSON) else {}
    tl = json.load(open(TIMELINE_JSON, encoding="utf-8")) if os.path.exists(TIMELINE_JSON) else {}
    dur = float(tl.get("total_duration_s", 15.0))
    prompt = compile_foley_prompt(plan).replace('"', "'")
    neg_prompt = "music, singing, speech, talking, voice, narrator, distortion, static"

    sh(
        f'python3 demo.py '
        f'--duration {dur:.2f} '
        f'--video "{IN_MP4}" '
        f'--prompt "{prompt}" '
        f'--negative_prompt "{neg_prompt}" '
        f'--variant large_44k_v2 '
        f'--num_steps 25 '
        f'--cfg_strength 4.5 '
        f'--output "{OUT_DIR}"',
        cwd=REPO,
    )

    files = sorted(glob.glob(f"{OUT_DIR}/*"))
    mp4s = [f for f in files if f.endswith(".mp4")]
    wav_out = os.path.join(OUT_DIR, "mmaudio_foley.wav")
    if mp4s:
        sh(f"ffmpeg -y -v error -i '{mp4s[0]}' -vn -ar 44100 -ac 2 '{wav_out}'")
    else:
        flacs = [f for f in files if f.endswith((".flac", ".wav"))]
        if flacs:
            sh(f"ffmpeg -y -v error -i '{flacs[0]}' -ar 44100 -ac 2 '{wav_out}'")

    with zipfile.ZipFile(OUT_ZIP, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(glob.glob(f"{OUT_DIR}/*")):
            zf.write(f, os.path.basename(f))
    print(f"MMAUDIO_PLAN_DONE {OUT_ZIP} ({os.path.getsize(OUT_ZIP)//1024} KB)", flush=True)


if __name__ == "__main__":
    main()
