#!/usr/bin/env python3
"""
Test MMAudio (hkchengrex/MMAudio) video-to-foley on the 15s flipbook_15s_24fps clip!
- Watches the actual 15s video frames + prompt to generate frame-synced 44.1 kHz foley
- Saves both the pure MMAudio foley video AND the standalone 44.1 kHz WAV foley stem
"""
import os, sys, glob, zipfile, subprocess

REPO = "/content/MMAudio"
IN_MP4 = "/content/input_15s_silent.mp4"
OUT_DIR = "/content/mmaudio_out"
OUT_ZIP = "/content/mmaudio_test_bundle.zip"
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
        if lines: print("\n".join(lines[-8:]), flush=True)

def main():
    sh("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader")
    if not os.path.exists(REPO):
        sh(f"git clone --depth 1 https://github.com/hkchengrex/MMAudio.git {REPO}")
    sh("pip install -q -e . --no-deps || true", cwd=REPO)
    sh("pip install -q open_clip_torch timm einops av torchaudio soundfile scipy huggingface_hub omegaconf hydra-core colorlog tensordict torchdiffeq")

    prompt = (
        "foley sound effects, soldiers sneaking footsteps on dirt behind sandbags, "
        "WW1 Lewis machine gun bursts firing, bullet zip whooshes, metallic gun jam clicks, "
        "bird leaping swish, frantic running footsteps on dirt"
    )
    neg_prompt = "music, singing, speech, talking, voice, narrator, distortion"

    sh(
        f"python3 demo.py "
        f"--duration 15.0 "
        f"--video {IN_MP4} "
        f"--prompt \"{prompt}\" "
        f"--negative_prompt \"{neg_prompt}\" "
        f"--variant large_44k_v2 "
        f"--num_steps 25 "
        f"--cfg_strength 4.5 "
        f"--output {OUT_DIR}",
        cwd=REPO,
    )

    files = sorted(glob.glob(f"{OUT_DIR}/*"))
    print("GENERATED:", files, flush=True)
    # Extract standalone WAV if demo.py produced mp4/flac
    mp4s = [f for f in files if f.endswith(".mp4")]
    if mp4s:
        sh(f"ffmpeg -y -v error -i '{mp4s[0]}' -vn -ar 44100 -ac 2 '{OUT_DIR}/mmaudio_15s_foley.wav'")

    with zipfile.ZipFile(OUT_ZIP, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(glob.glob(f"{OUT_DIR}/*")):
            zf.write(f, os.path.basename(f))
    print(f"MMAUDIO_DONE {OUT_ZIP} ({os.path.getsize(OUT_ZIP)//1024} KB)", flush=True)

if __name__ == "__main__":
    main()
