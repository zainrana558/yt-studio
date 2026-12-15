import json, math, os, subprocess, sys
import numpy as np

subprocess.run("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader", shell=True)

# Persistent Google Drive cache (if mounted via `colab drivemount`) -> saves ~3 min/run!
# NOTE: Keep HF_HOME on local /content/hf_cache because Google Drive FUSE breaks HF symlinks (HeaderTooLarge)!
CACHE_ROOT = "/content/drive/MyDrive/yt_studio_cache"
os.environ["HF_HOME"] = "/content/hf_cache"
if os.path.isdir("/content/drive/MyDrive"):
    os.makedirs(f"{CACHE_ROOT}/ph_studio_assets", exist_ok=True)
    print(f"[CACHE] Google Drive cache active at {CACHE_ROOT} (Blender 4.2.3 + Poly Haven 3D; pip & HF_HOME local NVMe)", flush=True)
else:
    print("[CACHE] Drive not mounted; using ephemeral /content cache", flush=True)


# 0. Clone yt-studio (gives models/voice/chatterbox_turbo_lora.pt + 11 emotion refs + full studio pipeline)
if not os.path.exists("/content/yt-studio"):
    subprocess.run(["git", "clone", "--depth", "1", "https://github.com/zainrana558/yt-studio.git", "/content/yt-studio"], check=True)

studio = "/content/yt-studio/pipeline/flipbook_rig/studio"
for fn, dst in [
    ("/content/motions.py", f"{studio}/motions.py"),
    ("/content/scene.py", f"{studio}/scene.py"),
    ("/content/sheets.py", f"{studio}/sheets.py"),
    ("/content/crimson_brawler.json", f"{studio}/library/looks/crimson_brawler.json"),
    ("/content/cobalt_striker.json", f"{studio}/library/looks/cobalt_striker.json"),
    ("/content/hand_fight_10s.json", f"{studio}/scenes/hand_fight_10s.json"),
]:
    subprocess.run(["cp", "-f", fn, dst], check=True)

# 1. STAGE 1: Fine-Tuned Chatterbox-Turbo LoRA Voiceover + faster-whisper Word Alignment!
print("=== STAGE 1: Chatterbox-Turbo LoRA Voiceover ===", flush=True)
subprocess.run("pip uninstall -y torchvision || true", shell=True)
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "chatterbox-tts", "faster-whisper", "soundfile", "librosa"], check=True)
res_vo = subprocess.run([
    sys.executable, "/content/build_director_audio.py",
    "--plan", "/content/director_plan.json",
    "--out-dir", "/content/vo_out",
    "--lora", "/content/yt-studio/models/voice/chatterbox_turbo_lora.pt",
    "--refs-json", "/content/yt-studio/models/voice/emotion_refs.json",
    "--refs-dir", "/content/yt-studio/models/voice/refs",
    "--device", "cuda",
], capture_output=True, text=True)
print((res_vo.stdout or "")[-2000:], flush=True)
if res_vo.returncode != 0 or not os.path.exists("/content/vo_out/vo_master.wav"):
    print("STDERR:", (res_vo.stderr or "")[-2500:], flush=True)
    print(f"ERROR: build_director_audio.py failed with rc={res_vo.returncode}", flush=True)
    sys.exit(1)

import soundfile as sf
vo_y, vo_sr = sf.read("/content/vo_out/vo_master.wav", dtype="float32")
if vo_y.ndim > 1:
    vo_y = vo_y.mean(axis=1)
vo_dur = len(vo_y) / float(vo_sr)
print(f"[VO] Chatterbox-Turbo LoRA vo_master.wav ready: {vo_dur:.2f}s @ {vo_sr}Hz", flush=True)

# Fit VO cleanly into 10.0s @ 48kHz (subtle atempo only if > 9.9s, else pad silence)
if vo_dur > 9.85:
    tempo = min(1.35, vo_dur / 9.75)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/content/vo_out/vo_master.wav",
                    "-filter:a", f"atempo={tempo:.4f},apad=whole_dur=10.0", "-t", "10.0", "-ar", "48000", "-ac", "1",
                    "/content/vo_10s.wav"], check=True)
else:
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/content/vo_out/vo_master.wav",
                    "-filter:a", "apad=whole_dur=10.0", "-t", "10.0", "-ar", "48000", "-ac", "1",
                    "/content/vo_10s.wav"], check=True)

# 2. STAGE 3: Render 240 frames (24fps) with pipeline/flipbook_rig/studio/scene.py (parallel CPU!)
print("=== STAGE 3: Rendering 240 frames of flipbook_rig RGBA + Shadow ===", flush=True)
subprocess.run("apt-get -qq update && apt-get -qq install -y libcairo2-dev pkg-config > /dev/null 2>&1", shell=True, check=True)
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pycairo", "pillow"], check=True)

os.makedirs("/content/fb_out", exist_ok=True)
cpus = max(2, min(8, os.cpu_count() or 4))
N = 240
step = -(-N // cpus)
procs = [
    subprocess.Popen([sys.executable, "scene.py", "scenes/hand_fight_10s.json", "/content/fb_out",
                      "--frames", f"{a}-{min(N, a + step) - 1}"], cwd=studio)
    for a in range(0, N, step)
]
rcs = [p.wait() for p in procs]
print("FLIPBOOK_RIG_RCS", rcs, flush=True)
if any(r != 0 for r in rcs):
    sys.exit(1)

# 3. STAGE 4A: Render 240-frame Living 3D PBR Night-Camp Background in Blender 4.2.3 Cycles OPTIX
print("=== STAGE 4A: Rendering 3D PBR Living World Background (Blender 4.2.3 Cycles OPTIX) ===", flush=True)
if not os.path.exists("/opt/blender/blender"):
    cached_bl = f"{CACHE_ROOT}/blender-4.2.3-linux-x64.tar.xz"
    if os.path.isdir("/content/drive/MyDrive") and os.path.exists(cached_bl) and os.path.getsize(cached_bl) > 100_000_000:
        print("[CACHE] Restoring Blender 4.2.3 from Drive cache...", flush=True)
        subprocess.run(f"mkdir -p /opt/blender && tar -xf {cached_bl} -C /opt/blender --strip-components=1", shell=True, check=True)
    else:
        subprocess.run("curl -sL https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz -o /tmp/blender.tar.xz && mkdir -p /opt/blender && tar -xf /tmp/blender.tar.xz -C /opt/blender --strip-components=1", shell=True, check=True)
        if os.path.isdir("/content/drive/MyDrive"):
            subprocess.run(f"cp -f /tmp/blender.tar.xz {cached_bl}", shell=True, check=False)
        subprocess.run("rm -f /tmp/blender.tar.xz", shell=True, check=False)

os.environ["FAST_MODE"] = "1"
os.environ["SHOTS_JSON"] = "/content/shots_bg.json"
os.environ["SEQS_DIR"] = "/content/empty_seqs"
os.makedirs("/content/empty_seqs", exist_ok=True)

log = "/content/blender_bg.log"
with open(log, "w") as lf:
    rc_b = subprocess.run(["/opt/blender/blender", "-b", "-noaudio", "--python-exit-code", "1",
                           "--python", "/content/yt-studio/pipeline/studio/forge_from_shots_colab.py"],
                          stdout=lf, stderr=subprocess.STDOUT).returncode
txt = open(log, errors="replace").read().splitlines()
print("BLENDER_RC", rc_b, flush=True)
print("\n".join(txt[-20:]), flush=True)
if rc_b != 0:
    sys.exit(rc_b)

# 4. STAGE 4C: Frame-Locked Combat SFX + Ducked BGM w/ Silence Drop + 3D/2D Composite + -16 LUFS Master!
print("=== STAGE 4C: Compositing 2D Flipbook over 3D PBR World + 4-Stem Audio Mix ===", flush=True)
sr_out = 48000
total_s = 10.0
rng = np.random.default_rng(42)

def make_whoosh(dur=0.22):
    t = np.linspace(0, dur, int(sr_out * dur))
    env = np.sin(np.pi * (t / dur)) ** 1.6
    n = rng.uniform(-1, 1, len(t))
    return np.convolve(n, np.ones(18) / 18.0, mode="same") * env * 0.78

def make_parry(dur=0.18):
    t = np.linspace(0, dur, int(sr_out * dur))
    snap = rng.uniform(-1, 1, len(t)) * np.exp(-t * 38.0)
    ring = np.sin(2 * np.pi * 1650 * t) * np.exp(-t * 26.0) * 0.35
    return (snap * 0.8 + ring) * 0.88

def make_body_thud(dur=0.35):
    t = np.linspace(0, dur, int(sr_out * dur))
    sub = np.sin(2 * np.pi * (95.0 * np.exp(-t * 10.0)) * t) * np.exp(-t * 14.0)
    crack = rng.uniform(-1, 1, len(t)) * np.exp(-t * 42.0) * 0.55
    return (sub * 0.9 + crack) * 0.94

def make_ko_uppercut(dur=0.60):
    t = np.linspace(0, dur, int(sr_out * dur))
    boom = np.sin(2 * np.pi * (120.0 * np.exp(-t * 8.5)) * t) * np.exp(-t * 9.0)
    crack = rng.uniform(-1, 1, len(t)) * (np.exp(-t * 28.0) + 0.3 * np.exp(-np.maximum(0, t - 0.08) * 14.0))
    return (boom * 0.85 + crack * 0.85) * 0.98

sfx_buf = np.zeros(int(sr_out * total_s), dtype=np.float32)
def place_sfx(t_s, wav, gain=1.0):
    i0 = int(t_s * sr_out)
    i1 = min(len(sfx_buf), i0 + len(wav))
    if i1 > i0:
        sfx_buf[i0:i1] += wav[:i1 - i0] * gain

place_sfx(2.38, make_whoosh(0.20), 0.75)        # S2 jab whoosh
place_sfx(3.05, make_whoosh(0.24), 0.95)        # S2 cross whoosh
place_sfx(112 / 24.0, make_parry(0.18), 0.90)   # S3 parry spark (f112)
place_sfx(126 / 24.0, make_body_thud(0.35), 1.1) # S3 rib hook hit-stop (f126)
place_sfx(163 / 24.0, make_ko_uppercut(0.60), 1.3) # S4 KO uppercut hit-stop (f163)
place_sfx(186 / 24.0, make_body_thud(0.28), 0.7)   # S5 dirt fall (f186)
sf.write("/content/combat_sfx.wav", np.clip(sfx_buf, -1.0, 1.0), sr_out)

bgm_mp3 = "/content/clash_defiant.mp3"
subprocess.run(["curl", "-sL", "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Clash%20Defiant.mp3", "-o", bgm_mp3], check=False)

bg_mp4 = "/content/studio_render_out/studio_silent.mp4"
final = "/content/hand_fight_10s_1080p.mp4"

# Composite: 3D PBR bg (hqdn3d + 1080p) -> shadow RGBA -> color RGBA (flipbook_rig) + 4-stem audio!
v_graph = (
    "[0:v]hqdn3d=1.6:1.6:3.5:3.5,scale=1920:1080:flags=lanczos,setsar=1[bg];"
    "[bg][1:v]overlay=0:0:shortest=1[bgsh];"
    "[bgsh][2:v]overlay=0:0:shortest=1[vout]"
)
if os.path.exists(bgm_mp3) and os.path.getsize(bgm_mp3) > 50000:
    a_graph = (
        "[3:a]volume=1.0[vo];"
        "[4:a]volume=0.80[sfx];"
        "[5:a]volume=0.20,volume='if(between(t,6.52,6.79),0,1)':eval=frame,"
        "afade=t=in:st=0:d=0.35,afade=t=out:st=9.3:d=0.7[bgm];"
        "[vo][sfx][bgm]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[aout]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", bg_mp4,
        "-framerate", "24", "-start_number", "0", "-i", "/content/fb_out/shadow/%04d.png",
        "-framerate", "24", "-start_number", "0", "-i", "/content/fb_out/color/%04d.png",
        "-i", "/content/vo_10s.wav",
        "-i", "/content/combat_sfx.wav",
        "-ss", "12.0", "-t", "10.0", "-i", bgm_mp3,
        "-filter_complex", v_graph + ";" + a_graph,
        "-map", "[vout]", "-map", "[aout]", "-r", "24",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium",
        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
        final,
    ], check=True)
else:
    a_graph = "[3:a]volume=1.0[vo];[4:a]volume=0.85[sfx];[vo][sfx]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[aout]"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", bg_mp4,
        "-framerate", "24", "-start_number", "0", "-i", "/content/fb_out/shadow/%04d.png",
        "-framerate", "24", "-start_number", "0", "-i", "/content/fb_out/color/%04d.png",
        "-i", "/content/vo_10s.wav",
        "-i", "/content/combat_sfx.wav",
        "-filter_complex", v_graph + ";" + a_graph,
        "-map", "[vout]", "-map", "[aout]", "-r", "24",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium",
        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
        final,
    ], check=True)

# 5. Build 6-panel 3D-composited QA Contact Sheet from the final 1080p MP4!
from PIL import Image, ImageDraw
picks = [
    ("S1 Standoff (f20)", 20),
    ("S2 Jab-Cross (f76)", 76),
    ("S3 Parry Spark (f112)", 112),
    ("S3 Rib Hook Hit-Stop (f127)", 127),
    ("S4 Uppercut KO! (f164)", 164),
    ("S5 Payoff (f216)", 216),
]
os.makedirs("/content/qa_frames", exist_ok=True)
W, H = 640, 360
sheet = Image.new("RGB", (W * 3, H * 2))
for idx, (lbl, fr) in enumerate(picks):
    out_p = f"/content/qa_frames/q_{idx}.png"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", final,
                    "-vf", f"select='eq(n\\,{fr})',scale={W}:{H}", "-vframes", "1", out_p], check=True)
    im = Image.open(out_p).convert("RGB")
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 310, 30], fill=(16, 18, 24))
    d.text((8, 7), lbl, fill=(255, 220, 80))
    sheet.paste(im, ((idx % 3) * W, (idx // 3) * H))
sheet.save("/content/qa_hand_fight_10s.jpg", quality=93)

subprocess.run(["ls", "-lh", final, "/content/qa_hand_fight_10s.jpg"], check=False)
print("FULL_HAND_FIGHT_DONE", final, flush=True)
