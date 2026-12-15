"""
motionlib.py: the motion library. Clips are JSON files written against a skeleton's channel names, so one clip
fits every body on that skeleton (a child, a giant, a stocky soldier).

    from motionlib import Motions
    M = Motions()
    clip = M.clip("biped", "sword_slash")
    pose, root = M.sample(clip, t)              # pose: channel -> radians (biped), root: x, y, rot, squash
    pose = M.layer(M.sample(walk, t)[0], M.sample(slash, t)[0], "upper")   # legs walk, arms swing

Files: library/motions/<skeleton>/<name>.json, with shared poses in library/motions/<skeleton>/_poses.json.

Clip keys
    skeleton   biped | beast | bird | horse
    duration   seconds;  loop: true for cycles
    mask       full | upper | lower | arms | r_arm | l_arm | head   (which channels the clip owns when layered)
    base       a pose name the keys start from (channels a key leaves out come from here)
    keys       [{"t": s, "pose": name or {channel: degrees}, "ease": linear|in|out|inout|hold}]
    proc       procedural cycle instead of keys: {"type": walk|run|sneak|march|limp, ...params}
    root       {"speed": heights/s} or {"x": [[t, h]...], "y": [[t, h]...], "rot": [[t, deg]...], "squash": [[t, k]...]}
    events     [{"t": s, "type": impact|plant|release|grab, "part": joint, "foot": l|r}]
               impact: reactions start here; plant: a foot lands (dust only when the root is moving)
Beast and bird clips name a gait/action plus extras: {"gait": "walk", "speed": 1.0, "extra": {...}} per key.
Angles are degrees in files and radians after loading; bob is in body heights.
"""
import copy
import json
import math
import os

from rig2d import NEUTRAL, clamp, lerp, walk_pose

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "library", "motions")

UNITLESS = {"bob", "brow", "eyes_open", "pupil_x", "pupil_y", "l_el_abw", "r_el_abw", "hat_jig", "hat_lift", "hem"}

BIPED_CHANNELS = sorted(set(NEUTRAL) | {"spine", "twist", "tilt", "hat_jig", "hat_lift", "hem"})
REST = {k: NEUTRAL.get(k, 0.0) for k in BIPED_CHANNELS}
# r_grip / l_grip: the angle of a held item against the forearm (degrees in files; 90 = a fist grip, 0 = the
# item continues the forearm). Left out = the item's own "hold". They never get a rest value.
GRIP_CHANNELS = {"r_grip", "l_grip", "r_aim", "l_aim"}   # r_aim / l_aim: the item's own direction
# (0 = straight forward, + = up), whatever the forearm does; for aimed rifles and thrown spears

MASKS = {
    "full": None,
    "upper": {"lean", "spine", "twist", "tilt", "head_pitch", "head_yaw", "head_tilt", "brow", "eyes_open",
              "pupil_x", "pupil_y"} | {f"{s}_{k}" for s in "lr" for k in ("sh_sw", "sh_ab", "el", "el_ab", "el_abw", "grip", "aim")},
    "arms": {f"{s}_{k}" for s in "lr" for k in ("sh_sw", "sh_ab", "el", "el_ab", "el_abw", "grip", "aim")} | {"twist"},
    "r_arm": {f"r_{k}" for k in ("sh_sw", "sh_ab", "el", "el_ab", "el_abw", "grip", "aim")},
    "l_arm": {f"l_{k}" for k in ("sh_sw", "sh_ab", "el", "el_ab", "el_abw", "grip", "aim")},
    "lower": {"bob"} | {f"{s}_{k}" for s in "lr" for k in ("hip_sw", "hip_ab", "knee")},
    "head": {"head_pitch", "head_yaw", "head_tilt", "brow", "eyes_open", "pupil_x", "pupil_y"},
}


# ------------------------------------------------------------------ legs: forward kinematics and 2-bone IK
LEG = {"thigh": 0.19, "shin": 0.19, "foot": 0.06}     # the default body's legs, in body heights


def leg_dims(body=None):
    b = dict(LEG)
    for k in LEG:
        if body and k in body:
            b[k] = body[k]
    return b


def leg_points(pose, body=None):
    """side-view foot points of a biped pose, same maths as the rig's solve(): {"l_ankle": (fwd, up), ...}"""
    b = leg_dims(body)
    P = dict(NEUTRAL)
    P.update(pose)
    hip_h = b["thigh"] + b["shin"] + 0.03 + P["bob"]
    out = {}
    for s in "lr":
        sw, ab, kn = P[s + "_hip_sw"], P[s + "_hip_ab"], P[s + "_knee"]
        kx, ky = math.cos(ab) * math.sin(sw) * b["thigh"], hip_h - math.cos(ab) * math.cos(sw) * b["thigh"]
        ax = kx + math.cos(ab) * math.sin(sw - kn) * b["shin"]
        ay = ky - math.cos(ab) * math.cos(sw - kn) * b["shin"]
        out[s + "_ankle"], out[s + "_toe"] = (ax, ay), (ax + b["foot"], ay - 0.01)
    return out


def leg_ik(dx, down, thigh, shin):
    """hip swing and knee bend that put the ankle `dx` forward of and `down` below the hip (knee bends back)"""
    D = clamp(math.hypot(dx, down), abs(thigh - shin) + 1e-4, (thigh + shin) * 0.9995)
    th = math.atan2(dx, down)
    a = math.acos(clamp((thigh * thigh + D * D - shin * shin) / (2 * thigh * D), -1, 1))
    k = math.pi - math.acos(clamp((thigh * thigh + shin * shin - D * D) / (2 * thigh * shin), -1, 1))
    return th + a, k


# gait shapes: share of the cycle each foot is on the ground, swing lift (body heights), how far the hip may rise
# (share of the leg), where the feet sit against the hip, and how much the swing foot leads with the heel
GAITS = {
    "walk":  {"duty": 0.60, "lift": 0.055, "reach": 0.985, "offset": 0.0},
    "run":   {"duty": 0.42, "lift": 0.12, "reach": 0.93, "offset": 0.01},
    "sneak": {"duty": 0.70, "lift": 0.06, "reach": 0.80, "offset": -0.01},
    "march": {"duty": 0.58, "lift": 0.09, "reach": 0.99, "offset": 0.0},
    "limp":  {"duty": 0.70, "duty_r": 0.45, "lift": 0.045, "lift_r": 0.04, "reach": 0.975, "offset": 0.0},
    "push":  {"duty": 0.75, "lift": 0.045, "reach": 0.95, "offset": -0.08},
    "pull":  {"duty": 0.75, "lift": 0.04, "reach": 0.95, "offset": 0.06},
}


def gait_legs(typ, phase, speed, period, body=None, over=None):
    """leg channels and bob for one moment of a gait whose root moves at `speed` body heights a second.
    A foot on the ground moves back against the hip at exactly the root speed, so it never slides; the
    other foot swings forward on an arc. The hip rides as high as the planted leg allows (natural bob)."""
    g = dict(GAITS.get(typ, GAITS["walk"]))
    g.update(over or {})
    b = leg_dims(body)
    L = b["thigh"] + b["shin"]
    feet = {}
    for s, ph0 in (("l", 0.0), ("r", 0.5)):
        duty = g.get("duty_" + s, g["duty"])
        lift = g.get("lift_" + s, g["lift"])
        u = (phase - ph0) % 1.0
        travel = speed * duty * period                 # how far the foot slides back against the hip in stance
        front, back = g["offset"] + travel / 2, g["offset"] - travel / 2
        if u < duty:                                    # on the ground: moves back at the root speed
            x = front - speed * u * period
            y, ground = 0.0, True
        else:                                           # in the air: forward on an eased arc
            w = (u - duty) / (1 - duty)
            wx = clamp((w - 0.04) / 0.82)              # lift first, reach, then set the foot straight down
            e = wx * wx * (3 - 2 * wx)
            x = lerp(back, front, e)
            y = lift * math.sin(math.pi * w) ** 0.8 + 0.25 * lift * math.sin(math.pi * w) * (1 - w)
            ground = False
        feet[s] = (x, y, ground)
    # hip height: as high as every planted leg allows, never above `reach` of the leg
    reach = lambda x: math.sqrt(max(0.0, (L * 0.985) ** 2 - x * x))  # noqa: E731
    h = L * g["reach"]
    air = 0.0
    if any(f[2] for f in feet.values()):
        for s, (x, y, ground) in feet.items():
            if ground:
                h = min(h, reach(x))
    else:
        # both feet up (a run's flight): the hip goes from the take-off height to the landing height, the
        # lowest foot rides above the ground and the whole body is lifted by that much (root y)
        duty = g["duty"]
        w = ((phase % 0.5) - duty) / max(1e-6, 0.5 - duty)
        travel = speed * duty * period
        h = min(L * g["reach"], lerp(reach(g["offset"] - travel / 2), reach(g["offset"] + travel / 2), clamp(w)))
        air = min(f[1] for f in feet.values())
        feet = {s: (x, y - air, gr) for s, (x, y, gr) in feet.items()}
        air += 0.35 * g["lift"] * math.sin(math.pi * clamp(w))
    out = {"bob": h - L, "_air": air}
    for s, (x, y, ground) in feet.items():
        sw, kn = leg_ik(x, h - y, b["thigh"], b["shin"])
        out[s + "_hip_sw"], out[s + "_knee"] = sw, kn
    return out


def ss(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def ease(u, kind):
    u = clamp(u)
    if kind == "in":
        return u * u
    if kind == "out":
        return 1 - (1 - u) ** 2
    if kind == "inout":
        return ss(u)
    if kind == "hold":
        return 0.0
    if kind == "back":           # overshoot a little, then settle (for snappy hits)
        return 1 - (1 - u) ** 2 * (1 - 2.2 * u)
    return u


def to_rad(pose):
    return {k: (v if k in UNITLESS else math.radians(v)) for k, v in pose.items()}


def track(keys, t, default=0.0):
    """piecewise-linear [[t, v], ...]"""
    if not keys:
        return default
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return lerp(v0, v1, ss((t - t0) / max(1e-6, t1 - t0)))
    return keys[-1][1]


class Motions:
    def __init__(self, root=None):
        self.root = root or ROOT
        self._poses = {}
        self._clips = {}

    def names(self, skeleton):
        d = os.path.join(self.root, skeleton)
        if not os.path.isdir(d):
            return []
        return sorted(f[:-5] for f in os.listdir(d) if f.endswith(".json") and not f.startswith("_"))

    def poses(self, skeleton):
        if skeleton not in self._poses:
            p = os.path.join(self.root, skeleton, "_poses.json")
            raw = json.load(open(p)) if os.path.exists(p) else {}
            self._poses[skeleton] = {k: to_rad(v) for k, v in raw.items()} if skeleton == "biped" else raw
        return self._poses[skeleton]

    def clip(self, skeleton, name):
        key = (skeleton, name)
        if key not in self._clips:
            with open(os.path.join(self.root, skeleton, name + ".json")) as f:
                c = json.load(f)
            c["name"] = name
            c.setdefault("skeleton", skeleton)
            c.setdefault("mask", "full")
            c.setdefault("loop", False)
            c.setdefault("events", [])
            self._clips[key] = self._prepare(c)
        return self._clips[key]

    def _pose_of(self, skeleton, p):
        """a named pose is a whole pose (channels it leaves out are at rest); a dict without "use" only changes
        the channels it names, on top of the key before it"""
        if isinstance(p, str):
            out = dict(REST) if skeleton == "biped" else {}
            out.update(self.poses(skeleton).get(p, {}))
            return out
        if skeleton == "biped":
            out = {}
            if "use" in p:              # {"use": "guard", "r_el": 30} = a named pose with changes
                out = dict(REST)
                out.update(self.poses(skeleton).get(p["use"], {}))
            out.update(to_rad({k: v for k, v in p.items() if k != "use"}))
            return out
        return dict(p)

    def _prepare(self, c):
        sk = c["skeleton"]
        if "keys" in c:
            base = self._pose_of(sk, c["base"]) if c.get("base") else {}
            keys = []
            prev = dict(base)
            for k in c["keys"]:
                pz = dict(prev) if sk == "biped" else {}
                pz.update(self._pose_of(sk, k.get("pose", {})))
                if sk != "biped":
                    pz = dict(k)
                keys.append({"t": k["t"], "pose": pz, "ease": k.get("ease", "inout")})
                prev = pz
            c["_keys"] = keys
            c.setdefault("duration", keys[-1]["t"] if keys else 1.0)
        return c

    # ------------------------------------------------------------------ sampling
    def local_t(self, clip, t):
        d = clip.get("duration", 1.0)
        return (t % d) if clip["loop"] else clamp(t, 0.0, d)

    def sample(self, clip, t, seed=3, body=None):
        """(pose, root) at clip time t. Biped pose: channel -> radians. root: x, y (body heights), rot, squash.
        body: the character's proportions (its look["prop"]) so gaits and the foot lock fit its legs exactly."""
        pose, root = self._sample(clip, t, seed, body)
        if clip["skeleton"] == "biped" and "gait" in clip and "proc" not in clip:
            # a keyed upper body (pushing a cart, hauling a rope) on walking legs
            gt = clip["gait"]
            d = clip.get("duration", 1.0)
            pose.update(gait_legs(gt.get("type", "walk"), (t / d) % 1.0, clip.get("root", {}).get("speed", 0.0), d,
                                  body, gt))
            root["y"] += pose.pop("_air", 0.0)
        if clip["skeleton"] == "biped" and self._locks(clip):
            root["x"], ll, lr = self._lock_at(clip, t, body)
            if ll > 0.001 or lr > 0.001:
                b = leg_dims(body)
                pts = leg_points(pose, body)
                hip_h = b["thigh"] + b["shin"] + 0.03 + pose.get("bob", NEUTRAL["bob"])
                for s_, lf in (("l", ll), ("r", lr)):
                    if lf > 0.001:
                        ax, ay = pts[s_ + "_ankle"]
                        pose[s_ + "_hip_sw"], pose[s_ + "_knee"] = leg_ik(ax, hip_h - ay - lf, b["thigh"], b["shin"])
        return pose, root

    def thrown(self, clip, t):
        """hands whose item has left them by time t (a release event with "thrown": true), e.g. {"r"}"""
        out = set()
        lt = self.local_t(clip, t) if clip.get("loop") else t
        for e in clip.get("events", []):
            if e.get("type") == "release" and e.get("thrown") and lt >= e["t"]:
                out.add(e.get("part", "r_wrist")[0])
        return out

    def _locks(self, clip):
        """keyed biped clips keep their planted feet still: the body travels only as the legs carry it.
        Off for clips that roll the body (falls) and for clips that ask for "lock_feet": false."""
        if "proc" in clip or "gait" in clip or "speed" in clip.get("root", {}):
            return False
        if "rot" in clip.get("root", {}):
            return False
        return clip.get("lock_feet", True)

    def _lock(self, clip, body):
        key = (clip["name"], tuple(sorted(leg_dims(body).items())))
        if not hasattr(self, "_lock_cache"):
            self._lock_cache = {}
        if key not in self._lock_cache:
            self._lock_cache[key] = self._lock_table(clip, body)
        return self._lock_cache[key]

    def _lock_at(self, clip, t, body):
        """(root x, lift of the left foot, lift of the right foot) at time t"""
        tab = self._lock(clip, body)
        d = clip.get("duration", 1.0)
        n = len(tab["x"]) - 1
        cycles = 0.0
        if clip["loop"]:
            cycles = math.floor(t / d) if d else 0
            t = t - cycles * d
        f = clamp(t / d if d else 0.0, 0.0, 1.0) * n
        i = min(int(f), n - 1)
        u = f - i
        return (lerp(tab["x"][i], tab["x"][i + 1], u) + cycles * tab["x"][-1],
                lerp(tab["l"][i], tab["l"][i + 1], u), lerp(tab["r"][i], tab["r"][i + 1], u))

    def _lock_x(self, clip, t, body):
        return self._lock_at(clip, t, body)[0]

    def _lock_table(self, clip, body):
        """Foot lock for keyed clips. One planted foot is the anchor and stays put in the world: the body
        travels only as far as that leg carries it. A foot that has to move while it is still at ground level
        (a step that a pose author drew flat) gets a small automatic lift, so it steps instead of skating.
        While the body is in the air the keyed root x carries it."""
        d = clip.get("duration", 1.0)
        n = max(8, int(d * 120))
        frames = []
        for i in range(n + 1):
            pose, root = self._sample(clip, d * i / n, 3, body)
            pts = leg_points(pose, body)
            foot = {s: ((pts[s + "_ankle"][0] + pts[s + "_toe"][0]) / 2,
                        min(pts[s + "_ankle"][1], pts[s + "_toe"][1])) for s in "lr"}
            frames.append((foot, root))
        xs, anchors, x, anchor = [0.0], [None], 0.0, None
        for i in range(1, n + 1):
            (f0, r0), (f1, r1) = frames[i - 1], frames[i]
            low = min(f1["l"][1], f1["r"][1])
            if r1["y"] > 0.004:
                anchor = None
                x += r1["x"] - r0["x"]
            else:
                on = [s for s in "lr" if f1[s][1] - low < 0.012]
                if anchor not in on:
                    anchor = min(on, key=lambda s: abs(f1[s][0] - f0[s][0]))
                x -= f1[anchor][0] - f0[anchor][0]
            xs.append(x)
            anchors.append(anchor)
        # lift for a foot that moves along the ground while the other foot holds the body
        lift = {"l": [0.0] * (n + 1), "r": [0.0] * (n + 1)}
        dt = d / n
        for i in range(1, n + 1):
            f0, f1 = frames[i - 1][0], frames[i][0]
            low = min(f1["l"][1], f1["r"][1])
            for s in "lr":
                if anchors[i] is None or s == anchors[i] or f1[s][1] - low > 0.03:
                    continue
                v = abs((xs[i] + f1[s][0]) - (xs[i - 1] + f0[s][0])) / dt
                lift[s][i] = 0.0 if v < 0.04 else clamp(0.022 + v * 0.05, 0.0, 0.05)
        k = max(1, int(0.07 / dt))                 # smooth: the foot rises before it moves and settles after
        for s in "lr":
            raw = lift[s]
            lift[s] = [max(raw[max(0, i - k):i + k + 1]) * 0.5 +
                       sum(raw[max(0, i - k):i + k + 1]) / (2 * k + 1) * 0.5 for i in range(n + 1)]
            lift[s] = [sum(lift[s][max(0, i - k):i + k + 1]) / len(lift[s][max(0, i - k):i + k + 1])
                       for i in range(n + 1)]
        return {"x": xs, "l": lift["l"], "r": lift["r"]}

    def _sample(self, clip, t, seed=3, body=None):
        sk = clip["skeleton"]
        lt = self.local_t(clip, t)
        root = {"x": 0.0, "y": 0.0, "rot": 0.0, "squash": 1.0}
        r = clip.get("root", {})
        if "speed" in r:
            root["x"] = r["speed"] * t
        for k in ("x", "y", "rot", "squash"):
            if k in r:
                v = track(r[k], lt, root[k])
                root[k] = math.radians(v) if k == "rot" else v
        if sk == "biped" and "proc" in clip:
            pose = self._proc(clip, t, seed, body)
            root["y"] += pose.pop("_air", 0.0)
            return pose, root
        if sk != "biped" and "proc" in clip:
            return dict(clip["proc"], phase=(t / clip.get("duration", 1.0)) % 1.0), root
        keys = clip["_keys"]
        if lt <= keys[0]["t"]:
            return dict(keys[0]["pose"]), root
        for a, b in zip(keys, keys[1:]):
            if lt <= b["t"]:
                u = ease((lt - a["t"]) / max(1e-6, b["t"] - a["t"]), b["ease"])
                if sk == "biped":
                    out = dict(a["pose"])
                    for k in set(a["pose"]) | set(b["pose"]):
                        if k in GRIP_CHANNELS:      # a grip on one side only: hold it
                            va = a["pose"].get(k, b["pose"].get(k))
                            vb = b["pose"].get(k, va)
                            out[k] = lerp(va, vb, u)
                            continue
                        out[k] = lerp(a["pose"].get(k, NEUTRAL.get(k, 0.0)), b["pose"].get(k, NEUTRAL.get(k, 0.0)), u)
                    return out, root
                return self._blend_other(a["pose"], b["pose"], u), root
        return dict(keys[-1]["pose"]), root

    def _blend_other(self, a, b, u):
        out = dict(b if u >= 0.5 else a)
        ea, eb = a.get("extra", {}), b.get("extra", {})
        out["extra"] = {k: lerp(ea.get(k, 0.0), eb.get(k, 0.0), u) for k in set(ea) | set(eb)}
        if "speed" in a or "speed" in b:
            out["speed"] = lerp(a.get("speed", 0.0), b.get("speed", 0.0), u)
        return out

    def _proc(self, clip, t, seed, body=None):
        p = clip["proc"]
        typ = p.get("type", "walk")
        period = clip.get("duration", 1.0)
        ph = t / period
        run = typ == "run"
        pose = walk_pose(ph, run=run, intensity=p.get("intensity", 1.0), asym=p.get("asym", 1.0), seed=seed)
        if typ == "sneak":
            pose["lean"] += 0.35
            pose["bob"] -= 0.05
            for s in "lr":
                pose[s + "_knee"] += 0.55
                pose[s + "_hip_sw"] = pose[s + "_hip_sw"] * 0.8 + 0.3
                pose[s + "_el"] = 1.4
                pose[s + "_sh_sw"] = 0.5 + pose[s + "_sh_sw"] * 0.3
            pose["head_pitch"] = -0.25
        elif typ == "march":
            ang = 2 * math.pi * ph
            for s, o in (("l", 0.0), ("r", math.pi)):
                lift = max(0.0, math.sin(ang + o))
                pose[s + "_hip_sw"] = 0.55 * math.sin(ang + o) + 0.25 * lift
                pose[s + "_knee"] = 0.15 + 0.5 * lift
                pose[s + "_el"] = 0.1
                pose[s + "_sh_sw"] = -0.55 * math.sin(ang + o)
            pose["lean"] = -0.02
            pose["head_pitch"] = -0.06
        elif typ == "limp":
            ang = 2 * math.pi * ph
            pose["r_knee"] = 0.12
            pose["r_hip_sw"] *= 0.55
            pose["bob"] = -0.03 * max(0.0, math.sin(ang)) - 0.008
            pose["tilt"] = 0.08 * math.sin(ang)
            pose["lean"] = 0.12 + 0.05 * max(0.0, math.sin(ang))
            pose["l_el"] = 0.6
        for k, v in p.get("add", {}).items():
            pose[k] = pose.get(k, 0.0) + (v if k in UNITLESS else math.radians(v))
        if p.get("hold"):               # a named pose for the arms (a rifle at port arms while running)
            held = self.poses(clip.get("skeleton", "biped")).get(p["hold"], {})
            sway = 0.06 * math.sin(2 * math.pi * ph * 2)          # the arms bounce a little with each step
            for k in MASKS["arms"]:
                if k in held:
                    pose[k] = held[k] + (sway if k.endswith("sh_sw") else 0.0)
        # legs: planted feet move back at exactly the root speed (no skating), the hip bobs over them
        speed = clip.get("root", {}).get("speed", 0.0)
        pose.update(gait_legs(p.get("gait", typ), ph % 1.0, speed, period, body, p.get("gait_shape")))
        return pose

    def drive(self, rig, clip, t):
        """pose an animal rig from a beast or bird clip: returns the rig's own state for rig.draw()"""
        d, root = self.sample(clip, t)
        phase = d.get("phase", (t / clip.get("duration", 1.0)) % 1.0)
        extra = d.get("extra", {})
        if clip["skeleton"] == "bird":
            return rig.pose(d.get("action", "stand"), phase, t, extra), root
        return rig.pose(d.get("gait", "stand"), phase, d.get("speed", 0.0), t, extra), root

    # ------------------------------------------------------------------ layering and events
    def layer(self, base, over, mask="upper", weight=1.0):
        """put `over` on top of `base` for the channels in mask (legs keep walking while the arms attack)"""
        chans = MASKS.get(mask) if isinstance(mask, str) else set(mask)
        out = dict(base)
        for k, v in over.items():
            if chans is None or k in chans:
                out[k] = lerp(base.get(k, NEUTRAL.get(k, 0.0)), v, weight)
        return out

    def events(self, clip, kind=None):
        return [e for e in clip["events"] if kind is None or e["type"] == kind]

    def impact_time(self, clip):
        ev = self.events(clip, "impact")
        return ev[0]["t"] if ev else None

    def react_start(self, attack, attack_start, react_clip=None):
        """when a hit reaction should begin: on the attack's impact frame (minus the reaction's own lead-in)"""
        it = self.impact_time(attack)
        if it is None:
            return None
        lead = 0.0
        if react_clip is not None:
            lead = (self.impact_time(react_clip) or 0.0)
        return attack_start + it - lead

    def plants(self, clip, t0, t1):
        """foot plants between t0 and t1 (story times); dust only when the root moves"""
        out = []
        moving = clip.get("root", {}).get("speed", 0.0) != 0.0 or "x" in clip.get("root", {})
        d = clip.get("duration", 1.0)
        for e in self.events(clip, "plant"):
            n0 = math.floor(t0 / d) if clip["loop"] else 0
            for n in (n0, n0 + 1):
                te = n * d + e["t"]
                if t0 <= te < t1:
                    out.append(dict(e, at=te, dust=moving))
        return out


def blend_clips(a_pose, b_pose, u):
    out = dict(a_pose)
    for k in set(a_pose) | set(b_pose):
        out[k] = lerp(a_pose.get(k, NEUTRAL.get(k, 0.0)), b_pose.get(k, NEUTRAL.get(k, 0.0)), u)
    return out
