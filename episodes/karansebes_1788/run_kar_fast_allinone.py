import json, os, subprocess, sys
os.environ["FAST_MODE"] = "1"
os.environ["BACKDROP_IMG"] = "/content/backdrop.png"

subprocess.run("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader", shell=True)

# Generate flipbook PNGs directly on Colab (zero 35MB zip upload!)
subprocess.run(["python3", "/content/flipbook_engine.py",
                "--plan", "/content/director_plan.json",
                "--timeline", "/content/audio_timeline.json",
                "--out-zip", "/content/flipbook_seqs.zip"], check=True)

subprocess.run("mkdir -p /content/flipbook_seqs && unzip -oq /content/flipbook_seqs.zip -d /content/flipbook_seqs", shell=True, check=True)
shots = json.load(open("/content/shots.json", encoding="utf-8"))
for ch in shots.get("cast", []):
    cid = ch["id"]
    src_dir = f"/content/flipbook_seqs/{cid}"
    dst_dir = f"/content/flipbook_seqs_24/{cid}"
    os.makedirs(dst_dir, exist_ok=True)
    pngs = sorted([f for f in os.listdir(src_dir) if f.endswith(".png")])
    for idx, fn in enumerate(pngs, start=1):
        src = os.path.join(src_dir, fn)
        for k in (2 * idx - 1, 2 * idx):
            d = os.path.join(dst_dir, f"f_{k:04d}.png")
            if not os.path.exists(d):
                os.link(src, d)

if not os.path.exists("/opt/blender/blender"):
    subprocess.run("curl -sL https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz -o /tmp/blender.tar.xz && mkdir -p /opt/blender && tar -xf /tmp/blender.tar.xz -C /opt/blender --strip-components=1 && rm -f /tmp/blender.tar.xz", shell=True, check=True)

log = "/content/blender_run.log"
with open(log, "w") as lf:
    rc = subprocess.run(["/opt/blender/blender", "-b", "-noaudio", "--python-exit-code", "1",
                         "--python", "/content/forge_from_shots_colab.py"],
                        stdout=lf, stderr=subprocess.STDOUT).returncode
txt = open(log, errors="replace").read().splitlines()
print("BLENDER_RC", rc)
print("\n".join(txt[-30:]))
if rc != 0:
    sys.exit(rc)

silent = "/content/studio_render_out/studio_silent.mp4"
audio  = "/content/master_mix_v2.wav"
final  = "/content/karansebes_1788_v2_1080p.mp4"
subprocess.run([
    "ffmpeg", "-y", "-v", "error", "-i", silent, "-i", audio,
    "-vf", "scale=1920:1080:flags=lanczos,setsar=1", "-r", "24",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
    final,
], check=True)

from PIL import Image, ImageDraw
imgs = []
for s in shots.get("shots", []):
    mid = (int(s["frame_start"]) + int(s["frame_end"])) // 2
    p = f"/content/studio_render_out/frames/f_{mid:04d}.png"
    if os.path.exists(p):
        im = Image.open(p).convert("RGB").resize((640, 360), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 240, 30], fill=(20, 20, 28))
        d.text((8, 7), f"Scene {s['shot_index']} ({s['scene_set']})", fill=(255, 220, 80))
        imgs.append(im)
if imgs:
    sheet = Image.new("RGB", (640 * 3, 360 * 2))
    for idx, im in enumerate(imgs[:6]):
        sheet.paste(im, ((idx % 3) * 640, (idx // 3) * 360))
    sheet.save("/content/qa_sheet_v2.jpg", quality=92)

subprocess.run(["ls", "-lh", final, "/content/qa_sheet_v2.jpg"], check=False)
print("ALLINONE_DONE", final, flush=True)
