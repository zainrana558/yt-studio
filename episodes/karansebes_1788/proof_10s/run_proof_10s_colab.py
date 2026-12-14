import json, math, os, struct, subprocess, sys, wave, random
os.environ["FAST_MODE"] = "1"
os.environ["SHOTS_JSON"] = "/content/proof_shots_10s.json"
os.environ["SEQS_DIR"] = "/content/flipbook_seqs_24"

subprocess.run("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader", shell=True)

# 1. Generate TRUE 24fps keyframed acting PNGs directly on Colab (zero 12-vs-24 judder!)
subprocess.run(["python3", "/content/flipbook_engine.py",
                "--plan", "/content/proof_plan_10s.json",
                "--timeline", "/content/proof_timeline_10s.json",
                "--out-zip", "/content/flipbook_seqs.zip",
                "--fps", "24"], check=True)
subprocess.run("rm -rf /content/flipbook_seqs_24 && mkdir -p /content/flipbook_seqs_24 && unzip -oq /content/flipbook_seqs.zip -d /content/flipbook_seqs_24", shell=True, check=True)

# 2. Install Blender 4.2.3
if not os.path.exists("/opt/blender/blender"):
    subprocess.run("curl -sL https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz -o /tmp/blender.tar.xz && mkdir -p /opt/blender && tar -xf /tmp/blender.tar.xz -C /opt/blender --strip-components=1 && rm -f /tmp/blender.tar.xz", shell=True, check=True)

# 3. Render 240 frames @ 24 samples + persistent BVH + fixed noise seed (~4 min on L4!)
log = "/content/blender_proof.log"
with open(log, "w") as lf:
    rc = subprocess.run(["/opt/blender/blender", "-b", "-noaudio", "--python-exit-code", "1",
                         "--python", "/content/forge_from_shots_colab.py"],
                        stdout=lf, stderr=subprocess.STDOUT).returncode
txt = open(log, errors="replace").read().splitlines()
print("BLENDER_RC", rc)
print("\n".join(txt[-25:]))
if rc != 0:
    sys.exit(rc)

# 4. Build crisp 10s cinema audio directly on Colab (zero 6MB upload!):
# Serious human-composed BGM (Kevin MacLeod - Clash Defiant) + exact-frame barrel thud (4.84s) + punchy musket crack (6.96s)
bgm_mp3 = "/content/clash_defiant.mp3"
subprocess.run(["curl", "-sL", "https://incompetech.com/music/royalty-free/mp3-royaltyfree/Clash%20Defiant.mp3", "-o", bgm_mp3], check=False)

# Synthesize sharp realistic musket crack (transient noise burst + low cannon thump) & wood thud at 48kHz
sr = 48000
def write_wav(path, samples):
    with wave.open(path, "w") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(struct.pack("<" + "h" * len(samples), *[max(-32767, min(32767, int(s * 32767))) for s in samples]))

random.seed(42)
# 0.55s musket crack + echo
crack = []
for i in range(int(sr * 0.55)):
    t = i / sr
    n = random.uniform(-1.0, 1.0)
    env = math.exp(-t * 14.0) + 0.35 * math.exp(-max(0.0, t - 0.14) * 9.0) * (1.0 if t > 0.14 else 0.0)
    thump = math.sin(2 * math.pi * (110.0 * math.exp(-t * 12.0)) * t) * math.exp(-t * 18.0)
    crack.append((0.75 * n * env + 0.55 * thump) * 0.92)
write_wav("/content/musket_crack.wav", crack)

# 0.25s wooden barrel thud
thud = [math.sin(2 * math.pi * (85.0 * math.exp(-i / sr * 10.0)) * (i / sr)) * math.exp(-i / sr * 22.0) * 0.85 for i in range(int(sr * 0.25))]
write_wav("/content/barrel_thud.wav", thud)

silent = "/content/studio_render_out/studio_silent.mp4"
final = "/content/proof_10s_1080p.mp4"
if os.path.exists(bgm_mp3) and os.path.getsize(bgm_mp3) > 50000:
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", silent,
        "-ss", "12.0", "-t", "10.0", "-i", bgm_mp3,
        "-i", "/content/barrel_thud.wav",
        "-i", "/content/musket_crack.wav",
        "-filter_complex",
        "[1:a]volume=0.55,afade=t=in:st=0:d=0.4,afade=t=out:st=9.3:d=0.7[bgm];"
        "[2:a]adelay=4840|4840,volume=0.9[s1];"
        "[3:a]adelay=6960|6960,volume=1.1[s2];"
        "[bgm][s1][s2]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[aout]",
        "-map", "0:v", "-map", "[aout]",
        "-vf", "hqdn3d=1.6:1.6:3.5:3.5,scale=1920:1080:flags=lanczos,setsar=1", "-r", "24",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium",
        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
        final,
    ], check=True)
else:
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", silent,
        "-vf", "hqdn3d=1.6:1.6:3.5:3.5,scale=1920:1080:flags=lanczos,setsar=1", "-r", "24",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium",
        "-movflags", "+faststart", final,
    ], check=True)

# 5. Build Visual QA Sheet (5 scenes + Shot 4 exact muzzle-flash frame 168!)
from PIL import Image, ImageDraw
shots = json.load(open("/content/proof_shots_10s.json", encoding="utf-8"))
picks = [(f"S{s['shot_index']} {s['scene_set']}", (int(s["frame_start"]) + int(s["frame_end"])) // 2) for s in shots["shots"]]
picks.append(("S4 BANG (f168)", 168))
imgs = []
for label, fr in picks:
    p = f"/content/studio_render_out/frames/f_{fr:04d}.png"
    if os.path.exists(p):
        im = Image.open(p).convert("RGB").resize((640, 360), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 260, 30], fill=(16, 18, 24))
        d.text((8, 7), label, fill=(255, 220, 80))
        imgs.append(im)
if imgs:
    sheet = Image.new("RGB", (640 * 3, 360 * 2))
    for idx, im in enumerate(imgs[:6]):
        sheet.paste(im, ((idx % 3) * 640, (idx // 3) * 360))
    sheet.save("/content/qa_proof_10s.jpg", quality=93)

subprocess.run(["ls", "-lh", final, "/content/qa_proof_10s.jpg"], check=False)
print("PROOF_10S_DONE", final, flush=True)