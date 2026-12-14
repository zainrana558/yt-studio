import os, subprocess, sys
os.environ["FRAME_START"] = "139"
os.environ["FRAME_END"] = "276"
subprocess.run("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader", shell=True)
subprocess.run("mkdir -p /content/flipbook_15s_seqs && unzip -oq /content/flipbook_11s_wide_seqs.zip -d /content/flipbook_15s_seqs", shell=True, check=True)
for sub in ("mer_15s", "oh_15s", "emu_15s"):
    dst = f"/content/flipbook_15s_seqs_24/{sub}"
    os.makedirs(dst, exist_ok=True)
    for i in range(1, 139):
        src = f"/content/flipbook_15s_seqs/{sub}/f_{i:04d}.png"
        for k in (2*i - 1, 2*i):
            d = f"{dst}/f_{k:04d}.png"
            if not os.path.exists(d):
                os.link(src, d)
if not os.path.exists("/opt/blender/blender"):
    subprocess.run("curl -sL https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz -o /tmp/blender.tar.xz && mkdir -p /opt/blender && tar -xf /tmp/blender.tar.xz -C /opt/blender --strip-components=1 && rm -f /tmp/blender.tar.xz", shell=True, check=True)

log = "/content/blender_run.log"
with open(log, "w") as lf:
    rc = subprocess.run(["/opt/blender/blender", "-b", "-noaudio", "--python-exit-code", "1",
                         "--python", "/content/flipbook_11s_wide_colab.py"],
                        stdout=lf, stderr=subprocess.STDOUT).returncode
txt = open(log, errors="replace").read().splitlines()
print("BLENDER_RC", rc)
print("\n".join(txt[-30:]))
if rc != 0:
    sys.exit(rc)
subprocess.run("ls -lh /content/flipbook_15s_30fps_out/flipbook_15s_30fps_silent.mp4", shell=True, check=True)
