"""
beast.py: the "beast" skeleton, one rig for every four-legged animal except the horse (which keeps its own,
more detailed rig in quadruped.py). A species is a JSON file of proportions, parts and colours
(library/species/<name>.json with "skeleton": "beast"), so a new animal is a new file.

Units are the animal's shoulder height (withers = 1.0 at default size; "size" scales the whole animal).
Local 3D frame: fwd (toward the nose), up, lat (+ is the far side when facing right).
yaw follows the biped: +pi/2 faces screen right, -pi/2 faces left; values between give a 3/4 view.

Fixed joint names (motions and attach points use these):
    hip, chest, neck_base, head, snout, tail_base, tail_tip,
    fl_top fl_knee fl_ankle fl_foot   (front left)   fr_...   hl_...   hr_...  (hind)
Attach points: saddle (rider seat), pack (load on the back), mouth (bit or carried item), head_top (hat, crown).

Poses come from pose(gait, phase, speed, t, extra): gaits stand, walk, trot, run (gallop or bound); extra may
set sit, lie, rear, graze, head_pitch, jaw, ear (back/forward), tail (lift), pitch, bob.
"""
import math
import random

import cairo

from rig2d import clamp, hexrgb, lerp

INK = hexrgb("#2B2624")
LW = 0.022          # outline weight in body units (times scale)


def _light(c, k):
    return tuple(v + (1 - v) * k for v in c)


def _dark(c, k):
    return tuple(v * k for v in c)


def _ss(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


GAITS = {
    "walk": dict(duty=0.62, off={"hl": 0.0, "fl": 0.25, "hr": 0.5, "fr": 0.75}, lift=0.12, bounce=0.012,
                 pitch=0.015, period=1.0),
    "trot": dict(duty=0.42, off={"hl": 0.0, "fr": 0.0, "hr": 0.5, "fl": 0.5}, lift=0.18, bounce=0.03,
                 pitch=0.02, period=0.62),
    "run": dict(duty=0.34, off={"hl": 0.0, "hr": 0.08, "fl": 0.45, "fr": 0.55}, lift=0.26, bounce=0.06,
                pitch=0.12, period=0.45),
}

DEFAULT = {
    "size": 1.0,
    "body": {"len": 0.62, "chest_r": 0.21, "hip_r": 0.18, "height": 0.78, "hip_height": 0.76, "belly": 0.03,
             "hump": 0.0, "hump_pos": 0.3},
    "legs": {"fore": [0.26, 0.24, 0.12], "hind": [0.26, 0.26, 0.16], "w": 0.075, "taper": 0.7, "foot": "paw",
             "hind_hock": 1.0},
    "neck": {"len": 0.3, "angle": 42, "w": 0.13},
    "head": {"r": 0.13, "snout_len": 0.15, "snout_r": 0.065, "snout_drop": 0.02, "ears": "pointy", "ear_size": 1.0,
             "horns": "none", "horn_size": 1.0, "trunk": 0.0, "tusks": False, "mane": 0.0, "beard": False,
             "eye": 1.0, "angle": 0},
    "tail": {"type": "thin", "len": 0.4, "lift": 0.3, "w": 0.05},
    "coat": {"base": "#9C7A55", "shade": "#5E4630", "belly": None, "nose": "#2E2624", "hoof": "#3A302A",
             "mane": None, "pattern": "none", "pattern_col": "#4A3626", "socks": None, "ear_in": "#C98E7E",
             "horn": "#E6DCC3"},
    "gait_scale": 1.0,
}


def _merge(a, b):
    out = dict(a)
    for k, v in (b or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _merge(out[k], v)
        else:
            out[k] = v
    return out


def _ik2(top, target, l1, l2, bend):
    """2-bone IK in the (fwd, up) plane; bend = +1 puts the middle joint forward, -1 backward"""
    dx, dy = target[0] - top[0], target[1] - top[1]
    d = math.hypot(dx, dy)
    d = clamp(d, abs(l1 - l2) + 1e-4, l1 + l2 - 1e-4)
    a = math.atan2(dy, dx)
    c = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)
    # pick the side so that the joint sits forward (bend>0) or backward (bend<0) of the line
    k1 = a + math.acos(c)
    k2 = a - math.acos(c)
    j1 = (top[0] + l1 * math.cos(k1), top[1] + l1 * math.sin(k1))
    j2 = (top[0] + l1 * math.cos(k2), top[1] + l1 * math.sin(k2))
    return j1 if (j1[0] - j2[0]) * bend > 0 else j2


class Beast:
    def __init__(self, spec, scale=300.0, seed=0, name=None):
        self.sp = _merge(DEFAULT, spec)
        self.name = name or spec.get("name", "beast")
        self.scale = scale * self.sp.get("size", 1.0)
        self.seed = seed
        rng = random.Random(seed * 13 + 5)
        self.spots = [(rng.uniform(-0.5, 0.5), rng.uniform(-0.9, 0.9), rng.uniform(0.3, 0.7))
                      for _ in range(18)]
        self.blinks = [rng.uniform(0.5, 2) + i * rng.uniform(2.5, 4.5) for i in range(40)]
        c = self.sp["coat"]
        self.c = {k: (hexrgb(v) if isinstance(v, str) else None) for k, v in c.items()
                  if k not in ("pattern", "socks")}
        if self.c.get("belly") is None:
            self.c["belly"] = _light(self.c["base"], 0.3)
        if self.c.get("mane") is None:
            self.c["mane"] = _dark(self.c["base"], 0.6)

    # ------------------------------------------------------------------ pose
    def pose(self, gait="stand", phase=0.0, speed=0.0, t=0.0, extra=None):
        ex = extra or {}
        st = {"legs": {}, "t": t, "speed": speed, "gait": gait}
        if gait == "stand" or gait not in GAITS:
            for k in ("hl", "hr", "fl", "fr"):
                st["legs"][k] = (0.0, 0.0, 0.0)
            st["pitch"], st["bob"] = 0.0, 0.004 * math.sin(t * 2.1)
            st["neck"] = 0.04 * math.sin(t * 1.3)
            st["tail_sw"] = 0.2 * math.sin(t * 2.4)
        else:
            g = GAITS[gait]
            period = g["period"] * self.sp.get("gait_scale", 1.0)
            stride = max(0.05, speed * g["duty"] * period)
            for k, o in g["off"].items():
                p = (phase - o) % 1.0
                if p < g["duty"]:
                    s = p / g["duty"]
                    dx, lift, fold = stride * (0.5 - s), 0.0, 0.0
                else:
                    u = (p - g["duty"]) / (1 - g["duty"])
                    dx = stride * (-0.5 + _ss(u) * 1.02)
                    lift = g["lift"] * math.sin(math.pi * u) ** 1.3 * (1.0 if k[0] == "f" else 0.8)
                    fold = math.sin(math.pi * min(1.0, u * 1.15)) ** 0.8
                st["legs"][k] = (dx, lift, fold)
            ph = 2 * math.pi * phase
            st["bob"] = g["bounce"] * (math.cos(2 * ph) if gait != "run" else math.cos(ph))
            st["pitch"] = g["pitch"] * math.sin(ph)
            st["neck"] = 0.05 * math.sin(2 * ph + 0.8)
            st["tail_sw"] = 0.25 * math.sin(ph * 2) + (0.3 if gait == "run" else 0.0)
        for k in ("sit", "lie", "rear", "graze", "head_pitch", "jaw", "ear", "tail", "pitch", "bob"):
            if k in ex:
                st[k] = ex[k] if k not in ("pitch", "bob") else st.get(k, 0.0) + ex[k]
        return st

    # ------------------------------------------------------------------ skeleton
    def solve(self, st):
        """3D joints (fwd, up, lat) in body units, plus attach points"""
        sp = self.sp
        b, lg, nk, hd = sp["body"], sp["legs"], sp["neck"], sp["head"]
        L = b["len"]
        sit, lie, rear = st.get("sit", 0.0), st.get("lie", 0.0), st.get("rear", 0.0)
        pitch = st.get("pitch", 0.0) + sit * 0.55 + rear * 0.9
        bob = st.get("bob", 0.0)
        hip_c = b["hip_height"] - b["hip_r"]           # heights are the croup and withers; centres sit a radius lower
        chest_c = b["height"] - b["chest_r"]
        hip_h = hip_c - (sit + lie) * hip_c * 0.62
        hip = (-L / 2, hip_h + bob)
        chest = (hip[0] + L * math.cos(pitch), hip[1] + L * math.sin(pitch) + (chest_c - hip_c))
        if lie:
            chest = (chest[0], lerp(chest[1], b["chest_r"] + 0.02, lie))
        J = {"hip": hip, "chest": chest}
        # legs: foot on the ground (or lifted), last segment fixed, the top two by IK
        legw = lg["w"]
        for side in ("l", "r"):
            for fh in ("f", "h"):
                k = fh + side
                top = chest if fh == "f" else hip
                top = (top[0] + (0.03 if fh == "f" else 0.0), top[1] - (b["chest_r"] if fh == "f" else b["hip_r"]) * 0.35)
                s1, s2, s3 = lg["fore"] if fh == "f" else lg["hind"]
                # the species gives segment ratios; scale the top two so the standing leg is slightly bent
                rest_top = (chest_c if fh == "f" else hip_c) - (b["chest_r"] if fh == "f" else b["hip_r"]) * 0.35
                need = max(rest_top - s3 * 0.95, 0.05)
                k12 = need * (1.015 if fh == "f" else 1.05) / (s1 + s2)
                s1, s2 = s1 * k12, s2 * k12
                dx, lift, fold = st["legs"].get(k, (0.0, 0.0, 0.0))
                base_x = (chest[0] + 0.02) if fh == "f" else (hip[0] + 0.02)
                if sit and fh == "h":
                    base_x = hip[0] + 0.18
                if rear and fh == "f":
                    dx, lift, fold = 0.12 * rear, 0.25 * rear, 0.9 * rear
                if lie:
                    base_x += (0.22 if fh == "f" else 0.1) * lie
                foot = (base_x + dx, lift)
                # last segment: fore pastern near vertical, hind metatarsus sloped back, folds in the swing
                if fh == "f":
                    a3 = math.radians(84 + 70 * fold)
                    bend = -1
                else:
                    a3 = math.radians(75 - 10 * lg.get("hind_hock", 1.0) + 40 * fold)
                    bend = 1
                if lie:
                    a3 = math.radians(175 if fh == "f" else 170)
                ankle = (foot[0] - s3 * math.cos(a3), foot[1] + s3 * math.sin(a3))
                knee = _ik2(top, ankle, s1, s2, bend)
                lat = (-1 if side == "l" else 1) * (b["chest_r"] if fh == "f" else b["hip_r"]) * 0.55
                J[k + "_top"] = (top[0], top[1], lat)
                J[k + "_knee"] = (knee[0], knee[1], lat)
                J[k + "_ankle"] = (ankle[0], ankle[1], lat)
                J[k + "_foot"] = (foot[0], foot[1], lat)
        # neck and head
        graze = st.get("graze", 0.0)
        na = math.radians(nk["angle"]) + pitch + st.get("neck", 0.0) - graze * 1.75
        nb = (chest[0] + b["chest_r"] * 0.55, chest[1] + b["chest_r"] * 0.45)
        head = (nb[0] + nk["len"] * math.cos(na), nb[1] + nk["len"] * math.sin(na))
        if graze:
            head = (head[0], max(head[1], hd["r"] * 0.9 + 0.02 * (1 - graze)))
        ha = math.radians(hd.get("angle", 0)) - st.get("head_pitch", 0.0) - graze * 0.7 + pitch * 0.3
        J["neck_base"], J["head"], J["head_ang"] = nb, head, ha
        sn = hd["snout_len"]
        J["snout"] = (head[0] + (hd["r"] * 0.6 + sn) * math.cos(ha) + hd["snout_drop"] * math.sin(ha),
                      head[1] + (hd["r"] * 0.6 + sn) * math.sin(ha) - hd["snout_drop"] * math.cos(ha) - hd["snout_drop"])
        tb = (hip[0] - b["hip_r"] * 0.85, hip[1] + b["hip_r"] * 0.45)
        J["tail_base"] = tb
        # attach points
        J["saddle"] = (lerp(hip[0], chest[0], 0.55), lerp(hip[1], chest[1], 0.55) + max(b["hip_r"], b["chest_r"]) * 0.95)
        J["pack"] = (lerp(hip[0], chest[0], 0.45), lerp(hip[1], chest[1], 0.45) + max(b["hip_r"], b["chest_r"]) * 0.9)
        J["mouth"] = J["snout"]
        J["head_top"] = (head[0], head[1] + hd["r"] * 0.95)
        J["pitch"] = pitch
        return J

    # ------------------------------------------------------------------ drawing
    def draw(self, ctx, x, y, st, yaw=math.pi / 2, shadow=True):
        """draw with the ground point under the body at (x, y); yaw as the biped (pi/2 = facing right)"""
        sc = self.scale
        sp, c = self.sp, self.c
        J = self.solve(st)
        t = st.get("t", 0.0)
        sy_, cy_ = math.sin(yaw), math.cos(yaw)
        facing = 1 if sy_ >= 0 else -1
        lw = LW * sc

        def P(p, lat=0.0):
            f, u = p[0], p[1]
            if len(p) > 2:
                lat = p[2]
            return (x + (f * sy_ + lat * cy_) * sc, y - u * sc)

        def depth(lat, f=0.0):
            return -lat * sy_ * facing + f * cy_

        base, shade, belly = c["base"], c["shade"], c["belly"]

        def soft_fill(path_fn, y0, y1, far=False, col=None):
            path_fn()
            g = cairo.LinearGradient(0, y0, 0, y1)
            b0 = col or base
            b0 = _dark(b0, 0.82) if far else b0
            g.add_color_stop_rgb(0, *_light(b0, 0.12))
            g.add_color_stop_rgb(0.55, *b0)
            g.add_color_stop_rgb(1, *(_dark(shade, 0.85) if far else shade))
            ctx.set_source(g)
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw)
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.stroke()

        if shadow:
            ctx.save()
            ctx.translate(x + (J["hip"][0] + J["chest"][0]) / 2 * sy_ * sc, y + 0.01 * sc)
            ctx.scale(sp["body"]["len"] * 0.9 * sc + 0.1 * sc, 0.06 * sc)
            ctx.arc(0, 0, 1, 0, math.tau)
            ctx.restore()
            ctx.set_source_rgba(0, 0, 0, 0.18)
            ctx.fill()

        layers = []
        # ---- legs
        for k in ("hl", "hr", "fl", "fr"):
            lat = J[k + "_top"][2]
            far = depth(lat) < 0
            layers.append((depth(lat) - (0.3 if far else -0.3), (lambda k=k, far=far: self._leg(ctx, J, k, P, far, lw))))
        # ---- tail
        layers.append((-0.2, lambda: self._tail(ctx, J, P, st, lw, facing)))
        # ---- body
        layers.append((0.0, lambda: self._body(ctx, J, P, soft_fill, lw, yaw)))
        # ---- neck and head
        layers.append((-0.01, lambda: self._neck(ctx, J, P, soft_fill, lw)))
        layers.append((0.1, lambda: self._head(ctx, J, P, st, soft_fill, lw, facing, yaw)))
        for _, fn in sorted(layers, key=lambda z: z[0]):
            fn()
        self.last = {k: (P(v) if isinstance(v, tuple) else v) for k, v in J.items()}
        return self.last

    # ---- parts
    def _leg(self, ctx, J, k, P, far, lw):
        sp, c, sc = self.sp, self.c, self.scale
        lg = sp["legs"]
        pts = [P(J[k + s]) for s in ("_top", "_knee", "_ankle", "_foot")]
        w0 = lg["w"] * sc * (1.9 if k[0] == "h" else 1.6) * 1.25
        w1 = lg["w"] * sc * lg["taper"] * 1.25
        col = _dark(self.c["base"], 0.78) if far else self.c["base"]
        socks = sp["coat"].get("socks")
        sock_col = hexrgb(socks) if isinstance(socks, str) else None
        # tube: thick at the top, thin at the foot
        ws = [w0, lerp(w0, w1, 0.6), w1, w1 * 0.95]

        def tube(p, w):
            ctx.new_path()
            left, right = [], []
            for i in range(len(p)):
                a = p[min(i + 1, len(p) - 1)]
                b_ = p[max(i - 1, 0)]
                ang = math.atan2(a[1] - b_[1], a[0] - b_[0])
                nx, ny = -math.sin(ang), math.cos(ang)
                left.append((p[i][0] + nx * w[i] / 2, p[i][1] + ny * w[i] / 2))
                right.append((p[i][0] - nx * w[i] / 2, p[i][1] - ny * w[i] / 2))
            ctx.move_to(*left[0])
            for q in left[1:]:
                ctx.line_to(*q)
            a = math.atan2(p[-1][1] - p[-2][1], p[-1][0] - p[-2][0])
            ctx.arc(p[-1][0], p[-1][1], w[-1] / 2, a - math.pi / 2, a + math.pi / 2)
            for q in reversed(right):
                ctx.line_to(*q)
            ctx.close_path()

        tube(pts, ws)
        g = cairo.LinearGradient(pts[0][0] - w0, 0, pts[0][0] + w0, 0)
        g.add_color_stop_rgb(0, *_light(col, 0.1))
        g.add_color_stop_rgb(1, *_dark(col, 0.75))
        ctx.set_source(g)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(lw)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()
        if sock_col:
            tube(pts[2:], ws[2:])
            ctx.set_source_rgb(*(_dark(sock_col, 0.85) if far else sock_col))
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.stroke()
        # foot
        ft, an = pts[3], pts[2]
        kind = lg.get("foot", "paw")
        fwd = 1 if (ft[0] - an[0]) * 0 + (P((1, 0))[0] - P((0, 0))[0]) > 0 else -1
        ctx.new_path()
        if kind in ("hoof", "cloven"):
            hw, hh = w1 * 0.62, w1 * 0.6
            ctx.move_to(ft[0] - hw, ft[1] - hh)
            ctx.line_to(ft[0] + hw, ft[1] - hh)
            ctx.line_to(ft[0] + hw * 1.15 + fwd * hw * 0.3, ft[1] + w1 * 0.08)
            ctx.line_to(ft[0] - hw * 1.1, ft[1] + w1 * 0.08)
            ctx.close_path()
            ctx.set_source_rgb(*self.c["hoof"])
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.stroke()
            if kind == "cloven":
                ctx.move_to(ft[0] + fwd * hw * 0.3, ft[1] - hh * 0.6)
                ctx.line_to(ft[0] + fwd * hw * 0.4, ft[1] + w1 * 0.05)
                ctx.set_line_width(lw * 0.6)
                ctx.stroke()
        elif kind == "pad":
            ctx.save()
            ctx.translate(ft[0], ft[1] - w1 * 0.1)
            ctx.scale(w1 * 0.62, w1 * 0.3)
            ctx.arc(0, 0, 1, 0, math.tau)
            ctx.restore()
            ctx.set_source_rgb(*_light(col, 0.15))
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.stroke()
            for i in (-1, 0, 1):
                ctx.arc(ft[0] + fwd * w1 * 0.4 + i * w1 * 0.18, ft[1], w1 * 0.07, 0, math.tau)
                ctx.set_source_rgb(*_light(col, 0.45))
                ctx.fill()
        else:  # paw
            ctx.save()
            ctx.translate(ft[0] + fwd * w1 * 0.25, ft[1] - w1 * 0.22)
            ctx.scale(w1 * 0.75, w1 * 0.42)
            ctx.arc(0, 0, 1, 0, math.tau)
            ctx.restore()
            ctx.set_source_rgb(*(_dark(sock_col, 0.85) if (sock_col and far) else (sock_col or col)))
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.stroke()
            for i in (0.15, 0.5):
                ctx.move_to(ft[0] + fwd * w1 * (0.25 + i), ft[1] - w1 * 0.05)
                ctx.line_to(ft[0] + fwd * w1 * (0.25 + i), ft[1] - w1 * 0.3)
            ctx.set_line_width(lw * 0.5)
            ctx.stroke()

    def _body(self, ctx, J, P, soft_fill, lw, yaw):
        sp, sc = self.sp, self.scale
        b = sp["body"]
        h, ch = P(J["hip"]), P(J["chest"])
        r1, r2 = b["hip_r"] * sc, b["chest_r"] * sc
        d = math.dist(h, ch) + 1e-6
        th = math.atan2(ch[1] - h[1], ch[0] - h[0])
        phi = math.acos(clamp((r1 - r2) / d, -1, 1))
        sag = b.get("belly", 0.0) * sc
        dip = 0.012 * sc
        if math.cos(th) < 0:              # facing left: the first tangent is the underside
            sag, dip = dip, sag

        def path():
            ctx.new_path()
            # outer tangents of the two circles; screen y is down, so "top" is the -normal side
            a_top_h, a_top_c = th - phi, th - phi
            a_bot_h, a_bot_c = th + phi, th + phi
            t1 = (h[0] + r1 * math.cos(a_top_h), h[1] + r1 * math.sin(a_top_h))
            t2 = (ch[0] + r2 * math.cos(a_top_c), ch[1] + r2 * math.sin(a_top_c))
            b2 = (ch[0] + r2 * math.cos(a_bot_c), ch[1] + r2 * math.sin(a_bot_c))
            b1 = (h[0] + r1 * math.cos(a_bot_h), h[1] + r1 * math.sin(a_bot_h))
            ctx.move_to(*t1)
            ctx.curve_to(lerp(t1[0], t2[0], 0.33), lerp(t1[1], t2[1], 0.33) + dip,
                         lerp(t1[0], t2[0], 0.66), lerp(t1[1], t2[1], 0.66) + dip, *t2)
            ctx.arc(ch[0], ch[1], r2, a_top_c, a_bot_c)
            ctx.curve_to(lerp(b2[0], b1[0], 0.33), lerp(b2[1], b1[1], 0.33) + sag,
                         lerp(b2[0], b1[0], 0.66), lerp(b2[1], b1[1], 0.66) + sag, *b1)
            ctx.arc(h[0], h[1], r1, a_bot_h, a_top_h + 2 * math.pi)
            ctx.close_path()

        top = min(h[1] - r1, ch[1] - r2)
        bot = max(h[1] + r1, ch[1] + r2) + sag
        # mirror: when facing left the circles swap sides, the same tangent maths holds
        soft_fill(path, top, bot)
        # belly light and pattern, clipped to the body
        ctx.save()
        path()
        ctx.clip()
        pat = sp["coat"].get("pattern", "none")
        pc = hexrgb(sp["coat"].get("pattern_col", "#4A3626"))
        if self.c.get("belly") and sp["coat"].get("belly"):
            ctx.save()
            ctx.translate((h[0] + ch[0]) / 2, bot)
            ctx.scale(d * 0.75, (bot - top) * 0.45)
            ctx.arc(0, 0, 1, math.pi, 2 * math.pi)
            ctx.restore()
            ctx.set_source_rgba(*self.c["belly"], 0.9)
            ctx.fill()
        if pat in ("spots", "patches"):
            for fx, fy, rr in self.spots:
                px = lerp(h[0], ch[0], fx + 0.5)
                py = lerp(top, bot, (fy + 1) / 2)
                rad = rr * (0.05 if pat == "spots" else 0.13) * sc
                ctx.save()
                ctx.translate(px, py)
                ctx.scale(1.3, 1.0)
                ctx.arc(0, 0, rad, 0, math.tau)
                ctx.restore()
                ctx.set_source_rgba(*pc, 0.9)
                ctx.fill()
        elif pat == "stripes":
            ctx.set_source_rgba(*pc, 0.9)
            ctx.set_line_width(0.03 * sc)
            for i in range(9):
                xx = lerp(h[0] - r1, ch[0] + r2 * 0.4, i / 8)
                ctx.move_to(xx, top)
                ctx.curve_to(xx + 0.03 * sc, lerp(top, bot, 0.3), xx - 0.03 * sc, lerp(top, bot, 0.6), xx, lerp(top, bot, 0.75))
            ctx.stroke()
        elif pat == "wool":
            for i in range(40):
                fx, fy, rr = self.spots[i % len(self.spots)]
                px = lerp(h[0] - r1, ch[0] + r2, (i * 0.618) % 1.0)
                py = lerp(top, bot, ((i * 0.37) % 1.0))
                ctx.arc(px, py, 0.035 * sc, 0, math.tau)
                ctx.set_source_rgba(*_dark(self.c["base"], 0.85), 0.5)
                ctx.set_line_width(lw * 0.5)
                ctx.stroke()
        ctx.restore()
        # hump (camel, bison)
        hump = b.get("hump", 0.0)
        if hump:
            for i, hp_ in enumerate([b.get("hump_pos", 0.3)] if b.get("humps", 1) == 1 else [0.25, 0.62]):
                p0 = (lerp(h[0], ch[0], hp_), lerp(h[1], ch[1], hp_) - lerp(r1, r2, hp_) * 0.75)
                p0 = (p0[0], p0[1] + hump * sc * 0.35)
                rx, ry = hump * sc * 1.2, hump * sc
                ctx.new_path()
                ctx.save()
                ctx.translate(*p0)
                ctx.scale(rx, ry)
                ctx.arc(0, 0, 1, 0, math.tau)
                ctx.restore()
                g = cairo.LinearGradient(0, p0[1] - ry, 0, p0[1] + ry * 0.6)
                g.add_color_stop_rgb(0, *_light(self.c["base"], 0.12))
                g.add_color_stop_rgb(1, *self.c["base"])
                ctx.set_source(g)
                ctx.fill()
                # outline only the part above the back line
                ctx.new_path()
                ctx.save()
                ctx.translate(*p0)
                ctx.scale(rx, ry)
                ctx.arc(0, 0, 1, math.pi + 0.42, 2 * math.pi - 0.42)
                ctx.restore()
                ctx.set_source_rgb(*INK)
                ctx.set_line_width(lw)
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                ctx.stroke()

    def _neck(self, ctx, J, P, soft_fill, lw):
        sp, sc = self.sp, self.scale
        nk, hd = sp["neck"], sp["head"]
        a, b = P(J["neck_base"]), P(J["head"])
        w0, w1 = nk["w"] * sc, hd["r"] * sc * 0.8
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        nx, ny = -math.sin(ang), math.cos(ang)

        def path():
            ctx.new_path()
            ctx.move_to(a[0] + nx * w0, a[1] + ny * w0)
            ctx.curve_to(lerp(a[0], b[0], 0.5) + nx * w0 * 0.8, lerp(a[1], b[1], 0.5) + ny * w0 * 0.8,
                         b[0] + nx * w1, b[1] + ny * w1, b[0] + nx * w1 * 0.7, b[1] + ny * w1 * 0.7)
            ctx.line_to(b[0] - nx * w1 * 0.7, b[1] - ny * w1 * 0.7)
            ctx.curve_to(b[0] - nx * w1, b[1] - ny * w1, lerp(a[0], b[0], 0.5) - nx * w0 * 0.8,
                         lerp(a[1], b[1], 0.5) - ny * w0 * 0.8, a[0] - nx * w0, a[1] - ny * w0)
            ctx.close_path()

        soft_fill(path, min(a[1], b[1]) - w0, max(a[1], b[1]) + w0)
        mane = hd.get("mane_neck", 0.0)
        if mane:
            ctx.new_path()
            for i in range(9):
                f = i / 8
                px, py = lerp(a[0], b[0], f), lerp(a[1], b[1], f)
                ww = lerp(w0, w1, f)
                side = -1 if ny > 0 else 1
                q = (px - nx * ww * 0.9 * -side, py - ny * ww * 0.9 * -side)
                (ctx.move_to if i == 0 else ctx.line_to)(q[0] + (0.03 * sc * mane if i % 2 else 0), q[1] - 0.03 * sc * mane)
            ctx.set_source_rgb(*self.c["mane"])
            ctx.set_line_width(0.04 * sc * mane)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.stroke()

    def _tail(self, ctx, J, P, st, lw, facing):
        sp, sc = self.sp, self.scale
        tl = sp["tail"]
        typ = tl.get("type", "thin")
        if typ == "none":
            return
        b = J["tail_base"]
        lift = tl.get("lift", 0.3) + st.get("tail", 0.0) - (st.get("sit", 0.0) + st.get("lie", 0.0)) * 0.7
        sw = st.get("tail_sw", 0.0)
        L = tl.get("len", 0.4)
        pts = []
        x, y = b
        if typ == "curl":
            L = tl.get("len", 0.12)
            for i in range(14):
                a = math.pi * 0.8 + i / 13 * 4.2
                rr = L * 0.5 * (1 - i / 22)
                pts.append(P((b[0] - L * 0.3 + math.cos(a) * rr, b[1] + math.sin(a) * rr)))
        else:
            # a chain that leaves the rump at `lift` (0 hangs down, 1 sticks up) and curves by sway
            a = math.radians(255 - 135 * clamp(lift, -0.2, 1.2))
            for i in range(9):
                pts.append(P((x, y)))
                a += 0.08 * (1 if lift > 0.4 else 0.4) + sw * 0.12
                x += math.cos(a) * L / 8
                y += math.sin(a) * L / 8
                floor = tl.get("w", 0.05) * 0.8
                if y < floor:       # tail meets the ground: it lies along it and curls forward
                    y = floor
                    a = a * 0.5 + 0.25
        w = tl.get("w", 0.05) * sc
        col = self.c["base"] if typ != "tuft" else self.c["base"]
        ctx.new_path()
        ctx.move_to(*pts[0])
        for q in pts[1:]:
            ctx.line_to(*q)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        wmul = {"bushy": 2.2, "fluffy": 2.8, "thin": 1.0, "tuft": 0.7, "curl": 0.8, "stub": 1.6}.get(typ, 1.0)
        if typ == "stub":
            pts = pts[:3]
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(w * wmul + lw * 2)
        ctx.stroke_preserve()
        ctx.set_source_rgb(*col)
        ctx.set_line_width(w * wmul)
        ctx.stroke()
        if typ in ("bushy", "fluffy"):
            ctx.arc(pts[-1][0], pts[-1][1], w * wmul * 0.5, 0, math.tau)
            ctx.set_source_rgb(*_light(self.c["base"], 0.5))
            ctx.fill()
        if typ == "tuft":
            ctx.save()
            ctx.translate(*pts[-1])
            ctx.scale(w * 1.1, w * 2.0)
            ctx.arc(0, 0, 1, 0, math.tau)
            ctx.restore()
            ctx.set_source_rgb(*self.c["mane"])
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw)
            ctx.stroke()

    def _head(self, ctx, J, P, st, soft_fill, lw, facing, yaw):
        sp, sc, c = self.sp, self.scale, self.c
        hd = sp["head"]
        t = st.get("t", 0.0)
        hc = P(J["head"])
        r = hd["r"] * sc
        ang = J["head_ang"]
        sy_ = math.sin(yaw)
        k3 = abs(sy_)                     # 1 in profile, smaller when turned toward the camera
        ca, sa = math.cos(ang), math.sin(ang)
        fx = 1 if sy_ >= 0 else -1

        def H(u, v):
            """head-local (u forward along the face, v up) to screen"""
            return (hc[0] + fx * (u * ca - v * sa) * k3 * sc, hc[1] - (u * sa + v * ca) * sc)

        sn_len, sn_r, drop = hd["snout_len"], hd["snout_r"], hd["snout_drop"]
        hr = hd["r"]
        # mane (lion) behind the head
        if hd.get("mane"):
            m = hd["mane"]
            ctx.new_path()
            n = 22
            for i in range(n + 1):
                a = i / n * math.tau
                rr = hr * (1.35 + 0.35 * m) * (1.0 if i % 2 else 1.18)
                p = H(-0.02 + math.cos(a) * rr * 0.95, math.sin(a) * rr)
                (ctx.move_to if i == 0 else ctx.line_to)(*p)
            ctx.close_path()
            ctx.set_source_rgb(*c["mane"])
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw)
            ctx.stroke()
        # far ear
        self._ear(ctx, H, hd, lw, far=True, st=st)
        # horns behind (cow, goat): far horn first
        self._horns(ctx, H, hd, lw, far=True)
        # cranium + snout as one soft shape
        def path():
            ctx.new_path()
            n = 40
            pts = []
            for i in range(n):
                a = i / n * math.tau
                pts.append((math.cos(a) * hr, math.sin(a) * hr * 0.92))
            # snout capsule points
            sx0 = hr * 0.35
            sx1 = hr * 0.6 + sn_len
            for i in range(n):
                a = i / n * math.tau
                cx_ = sx1 if math.cos(a) > 0 else sx0
                pts.append((cx_ + math.cos(a) * sn_r, -drop + math.sin(a) * sn_r))
            # convex hull of both
            pts = _hull(pts)
            ctx.move_to(*H(*pts[0]))
            for q in pts[1:]:
                ctx.line_to(*H(*q))
            ctx.close_path()
        face = sp["coat"].get("face")
        soft_fill(path, hc[1] - r, hc[1] + r, col=hexrgb(face) if face else None)
        # muzzle lighter, nose
        nose = H(hr * 0.6 + sn_len + sn_r * 0.55, -drop + sn_r * 0.35)
        if hd.get("muzzle", True):
            ctx.save()
            mz = H(hr * 0.6 + sn_len * 0.55, -drop - sn_r * 0.15)
            ctx.translate(*mz)
            ctx.scale(max(sn_len * 0.75, sn_r) * sc * k3 + 0.01 * sc, sn_r * 0.8 * sc)
            ctx.arc(0, 0, 1, 0, math.tau)
            ctx.restore()
            ctx.set_source_rgba(*_light(c["base"], 0.35), 0.8)
            ctx.fill()
        if hd.get("trunk"):
            self._trunk(ctx, H, hd, lw, st)
        else:
            ctx.save()
            ctx.translate(*nose)
            ns = hd.get("nose_size", 1.0)
            ctx.scale(sn_r * 0.55 * sc * ns, sn_r * 0.42 * sc * ns)
            ctx.arc(0, 0, 1, 0, math.tau)
            ctx.restore()
            ctx.set_source_rgb(*c["nose"])
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw * 0.6)
            ctx.stroke()
            # mouth line, opens with jaw
            jaw = st.get("jaw", 0.0)
            m0 = H(hr * 0.6 + sn_len + sn_r * 0.3, -drop - sn_r * 0.55)
            m1 = H(hr * 0.5, -drop - sn_r * 0.65)
            ctx.new_path()
            ctx.move_to(*m0)
            ctx.curve_to(*H(hr * 0.6 + sn_len * 0.5, -drop - sn_r * (0.75 + jaw)), *m1, *m1)
            if jaw > 0.05:
                ctx.curve_to(*m1, *H(hr * 0.6 + sn_len * 0.5, -drop - sn_r * (0.9 + jaw * 2.2)),
                             *H(hr * 0.6 + sn_len, -drop - sn_r * (0.6 + jaw * 1.4)))
                ctx.close_path()
                ctx.set_source_rgb(*hexrgb("#5A2A2A"))
                ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw * 0.7)
            ctx.stroke()
        if hd.get("tusks"):
            p0 = H(hr * 0.6 + sn_len * 0.4, -drop - sn_r * 0.5)
            ctx.new_path()
            ctx.move_to(*p0)
            ctx.curve_to(*H(hr * 0.6 + sn_len * 0.7, -drop - sn_r * 1.6), *H(hr * 0.6 + sn_len * 1.4, -drop - sn_r * 1.9),
                         *H(hr * 0.6 + sn_len * 1.6, -drop - sn_r * 1.3))
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(0.035 * sc + lw)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.stroke_preserve()
            ctx.set_source_rgb(*c["horn"])
            ctx.set_line_width(0.035 * sc)
            ctx.stroke()
        if hd.get("beard"):
            b0 = H(hr * 0.3, -hr * 0.75)
            ctx.new_path()
            ctx.move_to(*H(hr * 0.1, -hr * 0.6))
            ctx.line_to(*H(hr * 0.15, -hr * 1.35))
            ctx.line_to(*H(hr * 0.5, -hr * 0.65))
            ctx.close_path()
            ctx.set_source_rgb(*c["mane"])
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw * 0.7)
            ctx.stroke()
        # eye: the house eye (white, dot pupil, heavy lid), blinks
        blink = any(0 <= t - b < 0.12 for b in self.blinks)
        es = hd.get("eye", 1.0)
        ex, ey = H(hr * 0.25, hr * 0.25)
        rx, ry = 0.034 * sc * es * (0.75 + 0.25 * k3), 0.04 * sc * es
        ctx.save()
        ctx.translate(ex, ey)
        ctx.scale(rx, ry)
        ctx.arc(0, 0, 1, 0, math.tau)
        ctx.restore()
        if blink:
            ctx.set_source_rgb(*c["base"])
            ctx.fill()
            ctx.move_to(ex - rx, ey)
            ctx.curve_to(ex - rx * 0.4, ey + ry * 0.5, ex + rx * 0.4, ey + ry * 0.5, ex + rx, ey)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw * 0.8)
            ctx.stroke()
        else:
            ctx.set_source_rgb(*hexrgb("#F4F1EA"))
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw * 0.7)
            ctx.stroke()
            ctx.arc(ex + fx * rx * 0.25, ey + ry * 0.05, min(rx, ry) * 0.55, 0, math.tau)
            ctx.set_source_rgb(*INK)
            ctx.fill()
            ctx.arc(ex + fx * rx * 0.05, ey - ry * 0.25, min(rx, ry) * 0.18, 0, math.tau)
            ctx.set_source_rgb(1, 1, 1)
            ctx.fill()
            lid = hd.get("lid", 0.3)
            if lid > 0:
                ctx.save()
                ctx.translate(ex, ey)
                ctx.scale(rx, ry)
                ctx.arc(0, 0, 1.08, math.pi, 2 * math.pi)
                ctx.restore()
                ctx.close_path()
                ctx.save()
                ctx.clip()
                ctx.rectangle(ex - rx * 1.2, ey - ry * 1.2, rx * 2.4, ry * 1.2 * lid * 1.6)
                ctx.set_source_rgb(*_dark(c["base"], 0.85))
                ctx.fill()
                ctx.restore()
                ctx.move_to(ex - rx * 1.05, ey - ry * (1 - lid * 1.6) * 0.9)
                ctx.line_to(ex + rx * 1.05, ey - ry * (1 - lid * 1.6) * 0.9)
                ctx.set_source_rgb(*INK)
                ctx.set_line_width(lw * 0.8)
                ctx.stroke()
        self._horns(ctx, H, hd, lw, far=False)
        self._ear(ctx, H, hd, lw, far=False, st=st)

    def _ear(self, ctx, H, hd, lw, far, st):
        typ = hd.get("ears", "pointy")
        if typ == "none":
            return
        sc, c = self.scale, self.c
        hr = hd["r"]
        s = hd.get("ear_size", 1.0)
        back = st.get("ear", 0.0)          # >0 pinned back, <0 pricked forward
        off = -0.02 if far else 0.0
        col = _dark(c["base"], 0.75) if far else c["base"]
        base = (-hr * 0.15 + off - (0.02 if far else 0), hr * 0.7)
        ctx.new_path()
        if typ in ("pointy", "small"):
            k = 0.6 if typ == "small" else 1.0
            tip = (base[0] - (0.04 + back * 0.08) * s * k, base[1] + 0.17 * s * k)
            ctx.move_to(*H(base[0] - 0.05 * s * k, base[1] - 0.02))
            ctx.curve_to(*H(base[0] - 0.06 * s * k, base[1] + 0.08 * s * k), *H(tip[0] - 0.01, tip[1] - 0.02), *H(*tip))
            ctx.curve_to(*H(tip[0] + 0.03 * s * k, tip[1] - 0.05 * s * k), *H(base[0] + 0.05 * s * k, base[1] + 0.05 * s * k),
                         *H(base[0] + 0.05 * s * k, base[1] - 0.02))
        elif typ == "round":
            cx_, cy_ = H(base[0] - 0.02 * s, base[1] + 0.05 * s)
            ctx.arc(cx_, cy_, 0.055 * s * sc, 0, math.tau)
        elif typ == "floppy":
            ctx.move_to(*H(base[0] - 0.04 * s, base[1]))
            ctx.curve_to(*H(base[0] - 0.1 * s, base[1] + 0.02), *H(base[0] - 0.12 * s, base[1] - 0.12 * s),
                         *H(base[0] - 0.08 * s, base[1] - 0.2 * s))
            ctx.curve_to(*H(base[0] - 0.02 * s, base[1] - 0.18 * s), *H(base[0] + 0.03 * s, base[1] - 0.05 * s),
                         *H(base[0] + 0.04 * s, base[1]))
        elif typ == "long":      # donkey, rabbit
            tip = (base[0] - (0.06 + back * 0.12) * s, base[1] + 0.3 * s)
            ctx.move_to(*H(base[0] - 0.04 * s, base[1]))
            ctx.curve_to(*H(base[0] - 0.09 * s, base[1] + 0.15 * s), *H(tip[0] - 0.03 * s, tip[1]), *H(*tip))
            ctx.curve_to(*H(tip[0] + 0.05 * s, tip[1] - 0.02), *H(base[0] + 0.05 * s, base[1] + 0.12 * s),
                         *H(base[0] + 0.04 * s, base[1]))
        elif typ == "side":      # cow, goat, sheep: ears stick out sideways
            tip = (base[0] - 0.04 * s, base[1] - 0.05 * s)
            ctx.move_to(*H(base[0], base[1] - 0.05 * s))
            ctx.curve_to(*H(base[0] - 0.08 * s, base[1] - 0.0), *H(tip[0] - 0.1 * s, tip[1] - 0.02), *H(tip[0] - 0.12 * s, tip[1] - 0.04 * s))
            ctx.curve_to(*H(tip[0] - 0.08 * s, tip[1] - 0.09 * s), *H(base[0] - 0.02, base[1] - 0.1 * s), *H(base[0] + 0.02, base[1] - 0.08 * s))
        elif typ == "elephant":
            cx_, cy_ = H(base[0] - 0.08 * s, base[1] - 0.25 * s)
            ctx.save()
            ctx.translate(cx_, cy_)
            ctx.scale(0.16 * s * sc, 0.24 * s * sc)
            ctx.arc(0, 0, 1, 0, math.tau)
            ctx.restore()
        ctx.close_path()
        ctx.set_source_rgb(*col)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(lw * 0.85)
        ctx.stroke()
        if not far and typ in ("pointy", "long", "small"):
            ctx.save()
            ctx.translate(*H(base[0] - 0.02 * s, base[1] + 0.06 * s * (1.5 if typ == "long" else 1)))
            ctx.scale(0.015 * s * sc, 0.045 * s * sc * (1.6 if typ == "long" else 1))
            ctx.arc(0, 0, 1, 0, math.tau)
            ctx.restore()
            ctx.set_source_rgba(*c.get("ear_in", c["belly"]), 0.9)
            ctx.fill()

    def _horns(self, ctx, H, hd, lw, far):
        typ = hd.get("horns", "none")
        if typ == "none":
            return
        sc, c = self.scale, self.c
        hr = hd["r"]
        s = hd.get("horn_size", 1.0)
        col = _dark(c["horn"], 0.8) if far else c["horn"]
        off = 0.03 if far else 0.0
        b = (hr * 0.15 - off, hr * 0.8)

        def stroke_horn(pts, w):
            ctx.new_path()
            ctx.move_to(*H(*pts[0]))
            ctx.curve_to(*H(*pts[1]), *H(*pts[2]), *H(*pts[3]))
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(w * sc + lw * 2)
            ctx.stroke_preserve()
            ctx.set_source_rgb(*col)
            ctx.set_line_width(w * sc)
            ctx.stroke()

        if typ == "cow":
            stroke_horn([b, (b[0] - 0.02, b[1] + 0.06 * s), (b[0] + 0.06 * s, b[1] + 0.1 * s), (b[0] + 0.1 * s, b[1] + 0.16 * s)], 0.035)
        elif typ == "ox":
            stroke_horn([b, (b[0] - 0.12 * s, b[1] + 0.02), (b[0] - 0.12 * s, b[1] + 0.16 * s), (b[0] + 0.02, b[1] + 0.22 * s)], 0.04)
        elif typ == "goat":
            stroke_horn([b, (b[0] - 0.04, b[1] + 0.1 * s), (b[0] - 0.12 * s, b[1] + 0.16 * s), (b[0] - 0.2 * s, b[1] + 0.12 * s)], 0.03)
        elif typ == "ram":
            ctx.new_path()
            cx_, cy_ = H(b[0] - 0.06 * s, b[1] - 0.04 * s)
            for i in range(30):
                a = i / 29 * math.tau * 1.1
                rr = 0.09 * s * (1 - i / 45)
                (ctx.move_to if i == 0 else ctx.line_to)(cx_ + math.cos(a) * rr * sc, cy_ + math.sin(a) * rr * sc)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(0.05 * sc + lw * 2)
            ctx.stroke_preserve()
            ctx.set_source_rgb(*col)
            ctx.set_line_width(0.05 * sc)
            ctx.stroke()
        elif typ == "antlers":
            main = [b, (b[0] - 0.06 * s, b[1] + 0.12 * s), (b[0] - 0.02 * s, b[1] + 0.25 * s), (b[0] + 0.06 * s, b[1] + 0.35 * s)]
            stroke_horn(main, 0.022)
            for f, ln in ((0.35, 0.1), (0.6, 0.09), (0.85, 0.07)):
                p = (lerp(main[0][0], main[3][0], f) - 0.04 * s * (1 - f), lerp(main[0][1], main[3][1], f))
                stroke_horn([p, (p[0] + ln * 0.4 * s, p[1] + ln * 0.3 * s), (p[0] + ln * 0.7 * s, p[1] + ln * 0.6 * s), (p[0] + ln * s, p[1] + ln * 0.9 * s)], 0.016)

    def _trunk(self, ctx, H, hd, lw, st):
        sc, c = self.scale, self.c
        hr, sn = hd["r"], hd["snout_len"]
        curl = st.get("trunk_curl", 0.0) + 0.15 * math.sin(st.get("t", 0.0) * 1.5)
        L = hd.get("trunk", 0.5)
        pts = []
        x, y, a = hr * 0.6 + sn * 0.5, -hd["snout_drop"], -1.35
        for i in range(12):
            pts.append((x, y))
            a += curl * 0.18
            x += math.cos(a) * L / 11
            y += math.sin(a) * L / 11
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        n = len(pts)
        for passno in (0, 1):
            for i in range(n - 1):
                w = lerp(0.12, 0.05, i / (n - 2)) * sc
                ctx.new_path()
                ctx.move_to(*H(*pts[i]))
                ctx.line_to(*H(*pts[i + 1]))
                if passno == 0:
                    ctx.set_source_rgb(*INK)
                    ctx.set_line_width(w + lw * 2)
                else:
                    ctx.set_source_rgb(*lerp3(c["base"], c["shade"], i / n * 0.4))
                    ctx.set_line_width(w)
                ctx.stroke()
        ctx.set_source_rgba(*INK, 0.35)
        ctx.set_line_width(lw * 0.5)
        for q in pts[3:-1:2]:
            p = H(*q)
            ctx.move_to(p[0] - 0.03 * sc, p[1])
            ctx.line_to(p[0] + 0.03 * sc, p[1])
        ctx.stroke()


def lerp3(a, b, f):
    return tuple(lerp(x, y, f) for x, y in zip(a, b))


def _hull(pts):
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]
