"""
mocap_test.py: drive the face-A stick soldier with recorded motion (BVH) and compare with the hand-made run.

    python3 mocap_test.py BVH_DIR OUT.mp4

BVH files are read as plain data. Retargeting is done in the side view (sagittal plane): each limb's angle
in the forward/up plane becomes the rig's swing and bend keys, the torso angle becomes lean, and hip height
becomes bob. Sideways components become small abduction values.
"""
import math
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.argv_saved = list(sys.argv)
sys.argv = [sys.argv[0], "--stick"]
import action_demo_v3 as AD  # noqa: E402  (hand-made run and the approved stick soldier)
sys.argv = sys.argv_saved
import cairo  # noqa: E402
import rig_stick as STK  # noqa: E402
from rig2d import clamp, lerp  # noqa: E402


# ------------------------------------------------------------------ BVH
class BVH:
    def __init__(self, path):
        toks = open(path).read().split()
        self.joints, self.parent, self.offset, self.chans = [], {}, {}, {}
        stack, i, cur = [], 0, None
        while toks[i] != "MOTION":
            t = toks[i]
            if t in ("ROOT", "JOINT"):
                name = toks[i + 1]
                self.parent[name] = stack[-1] if stack else None
                self.joints.append(name)
                cur = name
                i += 2
            elif t == "End":
                cur = (stack[-1] if stack else "") + "_end"
                self.parent[cur] = stack[-1]
                self.joints.append(cur)
                self.chans[cur] = []
                i += 2
            elif t == "{":
                stack.append(cur)
                i += 1
            elif t == "}":
                stack.pop()
                i += 1
            elif t == "OFFSET":
                self.offset[cur] = np.array([float(x) for x in toks[i + 1:i + 4]])
                i += 4
            elif t == "CHANNELS":
                n = int(toks[i + 1])
                self.chans[cur] = toks[i + 2:i + 2 + n]
                i += 2 + n
            else:
                i += 1
        nf = int(toks[toks.index("Frames:") + 1])
        self.dt = float(toks[toks.index("Time:") + 1])
        start = toks.index("Time:") + 2
        ncol = sum(len(self.chans[j]) for j in self.joints)
        self.data = np.array(toks[start:start + nf * ncol], dtype=float).reshape(nf, ncol)
        self.n = nf

    @staticmethod
    def rot(axis, deg):
        a = math.radians(deg)
        c, s = math.cos(a), math.sin(a)
        if axis == "X":
            return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
        if axis == "Y":
            return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])

    def fk(self, f):
        row = self.data[f]
        col = 0
        world = {}
        for j in self.joints:
            ch = self.chans[j]
            vals = row[col:col + len(ch)]
            col += len(ch)
            pos = self.offset[j].copy()
            R = np.eye(3)
            for c, v in zip(ch, vals):
                if c.endswith("position"):
                    pos["XYZ".index(c[0])] = v
                else:
                    R = R @ self.rot(c[0], v)
            p = self.parent[j]
            if p is None:
                world[j] = (R, pos)
            else:
                PR, PP = world[p]
                world[j] = (PR @ R, PP + PR @ pos)
        return {k: v[1] for k, v in world.items()}


# ------------------------------------------------------------------ retarget
def sag_angle(v, fwd, up):
    """angle of a vector from straight down, forward positive"""
    return math.atan2(float(v @ fwd), float(-(v @ up)))


def side_angle(v, out, up):
    return math.atan2(float(v @ out), float(-(v @ up)))


def retarget(P, fwd, up, stand_h, rig_hip=0.41):
    left = np.cross(up, fwd)            # character's left in a right-handed, y-up world
    pose = {}
    torso = P["Neck"] - P["Hips"]
    lean = math.atan2(float(torso @ fwd), float(torso @ up))
    pose["lean"] = lean
    head = P["Head_end"] - P["Neck"]
    pose["head_pitch"] = clamp(math.atan2(float(head @ fwd), float(head @ up)) - lean, -0.6, 0.6)
    for sd, S in (("l", "L"), ("r", "R")):
        th = P[f"LowerLeg_{S}"] - P[f"UpperLeg_{S}"]
        sh = P[f"Foot_{S}"] - P[f"LowerLeg_{S}"]
        a_t, a_s = sag_angle(th, fwd, up), sag_angle(sh, fwd, up)
        pose[f"{sd}_hip_sw"] = a_t
        pose[f"{sd}_knee"] = max(0.0, a_t - a_s)
        out = left if sd == "l" else -left
        pose[f"{sd}_hip_ab"] = clamp(side_angle(th, out, up), -0.1, 0.4) + 0.05
        ua = P[f"LowerArm_{S}"] - P[f"UpperArm_{S}"]
        fa = P[f"Hand_{S}"] - P[f"LowerArm_{S}"]
        a_u, a_f = sag_angle(ua, fwd, up), sag_angle(fa, fwd, up)
        pose[f"{sd}_sh_sw"] = a_u - lean
        pose[f"{sd}_el"] = max(0.0, a_f - a_u)
        pose[f"{sd}_sh_ab"] = clamp(side_angle(ua, out, up), 0.0, 1.2) + 0.08
    pose["bob"] = (float(P["Hips"] @ up) - stand_h) / stand_h * rig_hip
    return pose


def mirror(p):
    q = {}
    for k, v in p.items():
        if k.startswith("l_"):
            q["r_" + k[2:]] = v
        elif k.startswith("r_"):
            q["l_" + k[2:]] = v
        else:
            q[k] = v
    return q


def load(path):
    b = BVH(path)
    frames = [b.fk(f) for f in range(b.n)]
    up = np.array([0.0, 1.0, 0.0])
    # forward = where the toes point, averaged over the clip
    v = sum((fr["Toes_L"] - fr["Foot_L"]) + (fr["Toes_R"] - fr["Foot_R"]) for fr in frames)
    v[1] = 0
    fwd = v / np.linalg.norm(v)
    stand_h = max(float(fr["Hips"] @ up) for fr in frames)
    poses = [retarget(fr, fwd, up, stand_h) for fr in frames]
    return poses, b.dt


def sample(poses, dt, t, loop=True):
    n = len(poses)
    x = t / dt
    if loop:
        x %= n
    else:
        x = min(x, n - 1.001)
    i = int(x)
    k = x - i
    a, b = poses[i], poses[(i + 1) % n]
    return {key: lerp(a[key], b[key], k) for key in a}


# ------------------------------------------------------------------ render
W, H, FPS = 1920, 1080, 24
SCALE = 520


def label(c, x, y, text, size=34):
    c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    c.set_source_rgb(0.15, 0.13, 0.12)
    c.move_to(x, y)
    c.show_text(text)
    c.new_path()


def ground(c, x0, x1, y, scroll):
    c.set_source_rgba(0, 0, 0, 0.35)
    c.set_line_width(3)
    c.move_to(x0, y)
    c.line_to(x1, y)
    c.stroke()
    step = 120
    off = scroll % step
    c.set_line_width(2)
    xx = x0 - off
    while xx < x1:
        if xx > x0:
            c.move_to(xx, y + 4)
            c.line_to(xx - 18, y + 22)
            c.stroke()
        xx += step


def spear(c, wrist, elbow, sc, shoulder=None):
    a, b0 = (shoulder or elbow), wrist
    ang = math.atan2(b0[1] - a[1], b0[0] - a[0])
    ang = 0.6 * ang                                      # keep the spear nearer level than the forearm
    ca, sa = math.cos(ang), math.sin(ang)
    L = 0.95 * sc
    b = (wrist[0] - ca * L * 0.35, wrist[1] - sa * L * 0.35)
    h = (wrist[0] + ca * L * 0.65, wrist[1] + sa * L * 0.65)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgb(0.17, 0.15, 0.14)
    c.set_line_width(0.026 * sc)
    c.move_to(*b)
    c.line_to(*h)
    c.stroke()
    c.set_source_rgb(0.45, 0.3, 0.18)
    c.set_line_width(0.014 * sc)
    c.move_to(*b)
    c.line_to(*h)
    c.stroke()
    nx, ny = -sa, ca
    tip = (h[0] + ca * 0.09 * sc, h[1] + sa * 0.09 * sc)
    c.move_to(*tip)
    c.line_to(h[0] + nx * 0.022 * sc, h[1] + ny * 0.022 * sc)
    c.line_to(h[0] - ca * 0.03 * sc, h[1] - sa * 0.03 * sc)
    c.line_to(h[0] - nx * 0.022 * sc, h[1] - ny * 0.022 * sc)
    c.close_path()
    c.set_source_rgb(0.75, 0.77, 0.78)
    c.fill_preserve()
    c.set_source_rgb(0.17, 0.15, 0.14)
    c.set_line_width(0.008 * sc)
    c.stroke()


def main():
    src, out = sys.argv[1], sys.argv[2]
    global FRAMES
    FRAMES = os.path.join(os.path.dirname(os.path.abspath(out)), "mocap_frames")
    run_p, run_dt = load(os.path.join(src, "dataset-1_run_normal_001.bvh"))
    run2_p, run2_dt = load(os.path.join(src, "dataset-1_run_masculinity_001.bvh"))
    pun_p, pun_dt = load(os.path.join(src, "dataset-1_punch_normal_001.bvh"))
    # pick the strongest punch: largest right-hand reach forward
    # the clip punches with the LEFT hand; mirror it so the jab lands on the spear (right) arm
    pun_p = [mirror(p) for p in pun_p]
    best = max(range(len(pun_p)), key=lambda i: pun_p[i]["r_sh_sw"] - 0.4 * pun_p[i]["r_el"])
    pun_t0 = max(0.0, best * pun_dt - 1.4)

    heroes = [STK.StickWW1Character("hero", scale=SCALE, seed=11) for _ in range(3)]
    for h in heroes:
        h.face_style = "A"
    yaw = math.pi / 2 - 0.35
    dur_run, dur_pun = 4.0, 3.5
    n = int((dur_run + dur_pun) * FPS)
    os.makedirs(FRAMES, exist_ok=True)
    proc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s",
                             f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                             "-crf", "18", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    speed = 2.4 * SCALE / 0.8 * 0.45      # ground scroll, px/s
    for i in range(n):
        t = i / FPS
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(s)
        c.set_source_rgb(0.86, 0.84, 0.8)
        c.paint()
        gy = 930
        if t < dur_run:
            c.set_source_rgb(0.62, 0.6, 0.57)
            c.rectangle(W / 3 - 1, 0, 2, H)
            c.rectangle(2 * W / 3 - 1, 0, 2, H)
            c.fill()
            label(c, 40, 70, "Hand-made run (ours)")
            label(c, W / 3 + 40, 70, "Recorded run (normal)")
            label(c, 2 * W / 3 + 40, 70, "Recorded run (bold style)")
            x_hand = t * AD.STRIDE * 2.6 * SCALE / AD.SC
            p0 = AD.run(x_hand * AD.SC / SCALE)
            p1 = sample(run_p, run_dt, t)
            p2 = sample(run2_p, run2_dt, t)
            for k, (pose, cx) in enumerate(((p0, W / 6), (p1, W / 2), (p2, 5 * W / 6))):
                c.save()
                c.rectangle(k * W / 3 + 2, 0, W / 3 - 4, H)
                c.clip()
                ground(c, k * W / 3, (k + 1) * W / 3, gy, t * speed)
                pose = dict(pose)
                pose["brow"] = -0.3
                heroes[k].draw(c, cx, gy, t, pose, yaw, viseme="E")
                c.restore()
        else:
            u = t - dur_run
            label(c, 40, 70, "Recorded punch used as a spear thrust (mirrored to the spear arm, no other edits)")
            ground(c, 0, W, gy, 0)
            p = sample(pun_p, pun_dt, pun_t0 + u, loop=False)
            p["brow"] = -0.8
            pts = heroes[1].draw(c, W / 2 - 150, gy, t, p, yaw, viseme="A")
            spear(c, pts["r_wrist"], pts["r_elbow"], SCALE, pts.get("r_shoulder") or pts.get("r_sh"))
        proc.stdin.write(bytes(s.get_data()))
        if i in (20, 60, 120):
            s.write_to_png(os.path.join(FRAMES, f"f{i:03d}.png"))
        if i in (int((dur_run + 0.6) * FPS), int((dur_run + 1.4) * FPS), int((dur_run + 2.0) * FPS)):
            s.write_to_png(os.path.join(FRAMES, f"f{i:03d}.png"))
    proc.stdin.close()
    proc.wait()


if __name__ == "__main__":
    main()
