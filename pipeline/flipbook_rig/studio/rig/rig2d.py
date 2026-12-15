"""
rig2d: a code-drawn 2.5D cartoon character rig for yt-studio flipbooks (pycairo).

Every character is a skeleton of bones posed in 3D (forward / sideways / up) and projected to the
screen with a yaw angle, so the same rig shows a front, 3/4 or side view and turns smoothly
between them. Parts are drawn back-to-front by depth, with outlines and simple shading.

Angles are radians. Yaw: 0 = facing the camera, +pi/2 = facing screen right, -pi/2 = facing left.
"""
import math
import random

import cairo

# ------------------------------------------------------------------ small helpers


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def shade(rgb, k):
    """k < 1 darker, k > 1 lighter."""
    if k <= 1:
        return tuple(c * k for c in rgb)
    return tuple(c + (1 - c) * (k - 1) for c in rgb)


INK = (0.09, 0.07, 0.08)

# ------------------------------------------------------------------ pose

# Joint angles. "sw" = swing forward(+)/back(-) from straight down, "ab" = raise sideways (outward +).
NEUTRAL = {
    "lean": 0.0,            # torso pitch forward
    "tilt": 0.0,            # torso roll (screen-ish)
    "head_pitch": 0.0, "head_yaw": 0.0, "head_tilt": 0.0,
    "l_sh_sw": 0.05, "l_sh_ab": 0.12, "l_el": 0.25,
    "r_sh_sw": 0.05, "r_sh_ab": 0.12, "r_el": 0.25,
    # forearm abduction override: forearm_ab = lerp(sh_ab * 0.6, el_ab, el_abw)
    "l_el_ab": 0.0, "l_el_abw": 0.0, "r_el_ab": 0.0, "r_el_abw": 0.0,
    "l_hip_sw": 0.0, "l_hip_ab": 0.03, "l_knee": 0.0,
    "r_hip_sw": 0.0, "r_hip_ab": 0.03, "r_knee": 0.0,
    "bob": 0.0,             # vertical body offset (units of height)
    "brow": 0.0,            # -1 angry .. +1 raised
    "eyes_open": 1.0,
    "pupil_x": 0.0, "pupil_y": 0.0,
}


def blend(a, b, t):
    out = dict(a)
    for k, v in b.items():
        out[k] = lerp(a.get(k, NEUTRAL.get(k, 0.0)), v, t)
    return out


def _noise1(i, seed=0):
    """Deterministic value in [-1, 1] for integer i."""
    return random.Random(i * 7919 + seed * 104729).uniform(-1.0, 1.0)


def smooth_noise(x, seed=0):
    """Smooth 1D value noise in [-1, 1] (cosine-interpolated per unit of x)."""
    i = math.floor(x)
    f = x - i
    u = (1 - math.cos(f * math.pi)) / 2
    return lerp(_noise1(i, seed), _noise1(i + 1, seed), u)


def walk_pose(phase, run=False, intensity=1.0, asym=1.0, seed=3):
    """Procedural walk/run cycle. phase in cycles (0..1 per full stride).

    asym > 0 adds the small imperfections real people have: the two legs have slightly different reach and
    timing, one arm swings wider and later than the other, and every stride varies a little (smooth noise),
    so no two strides are mirror copies.
    """
    p = phase * 2 * math.pi
    a = asym
    n_amp = 1.0 + 0.07 * a * smooth_noise(phase * 1.3, seed)          # stride length drifts per cycle
    n_lean = 0.04 * a * smooth_noise(phase * 0.9, seed + 1)
    amp = (0.62 if run else 0.36) * intensity * n_amp
    knee_amp = (0.85 if run else 0.62) * intensity
    amp_l, amp_r = amp * (1 + 0.06 * a), amp * (1 - 0.05 * a)          # left leg reaches a touch further
    ph_r = 0.10 * a                                                      # right leg lands a hair late
    arm_l, arm_r = 1.0 + 0.10 * a, 1.0 - 0.14 * a                        # left arm swings wider
    arm_lag_l, arm_lag_r = 0.18 * a, 0.32 * a                             # arms trail the legs (overlap)
    sw_arm = (1.4 if run else 1.0)
    # knee bend peaks as the thigh passes under the hip (not when the leg is behind),
    # so the back foot doesn't flick up past horizontal
    kp = 1.55
    pose = {
        "l_hip_sw": amp_l * math.sin(p),
        "r_hip_sw": -amp_r * math.sin(p + ph_r),
        "l_knee": knee_amp * (1 + 0.05 * a) * max(0.0, math.sin(p + kp)) ** 1.3 + 0.1,
        "r_knee": knee_amp * (1 - 0.06 * a) * max(0.0, math.sin(p + kp + math.pi + ph_r)) ** 1.3 + 0.12 * (1 + a * 0.3),
        "l_sh_sw": -amp * sw_arm * arm_l * math.sin(p - arm_lag_l),
        "r_sh_sw": amp * sw_arm * arm_r * math.sin(p - arm_lag_r) + 0.06 * a,
        "l_sh_ab": 0.14 + 0.03 * a,
        "r_sh_ab": 0.10 + 0.06 * a * abs(math.sin(p)),
        "l_el": (1.45 if run else 0.35) + 0.18 * math.sin(p - 0.5),
        "r_el": (1.62 if run else 0.42) - 0.12 * math.sin(p - 0.7),
        "bob": -(0.018 if run else 0.012) * intensity * abs(math.cos(p + 0.15 * a * math.sin(p))),
        "lean": (0.22 if run else 0.04) * intensity + n_lean,
        "head_pitch": (-0.05 if run else 0.0) + 0.04 * a * math.sin(2 * p - 0.6),   # head lags the bob
        "head_tilt": 0.035 * a * math.sin(p - 0.4) + 0.02 * a,                    # slight roll, off-centre
    }
    return pose


def mouth_track(text, t0, rate=13.0):
    """Turn a line of dialogue into (time, viseme) keys. Cheap, letter based."""
    keys = []
    t = t0
    for ch in text.lower():
        if ch in "aä":
            v = "A"
        elif ch in "ei":
            v = "E"
        elif ch in "ouw":
            v = "O"
        elif ch in "mbp":
            v = "M"
        elif ch in "fv":
            v = "F"
        elif ch in " ,.!?;:-":
            v = "rest" if ch in ".!?," else None
        else:
            v = "small"
        if v is None:
            t += 0.5 / rate
            continue
        keys.append((t, v))
        t += (2.2 if v == "rest" else 1.0) / rate
    keys.append((t, "rest"))
    return keys


# ------------------------------------------------------------------ character


class Character:
    """One cartoon person. `look` controls colors and props; scale is pixels per unit height."""

    def __init__(self, name, look=None, scale=600.0, seed=0):
        self.name = name
        lk = {
            "coat": "#2B3E5E", "trim": "#E8E2D0", "pants": "#E8E2D0", "boots": "#1E1A1C",
            "skin": "#F2C9A0", "hair": "#5A3A22", "hat": "shako", "hat_col": "#1E1A1C",
            "plume": "#C9A13B", "mustache": False, "glasses": False, "strap": "#F4F0E6",
            "height": 1.0, "head": 1.0, "belly": 0.0,
        }
        lk.update(look or {})
        self.look = lk
        self.scale = scale
        self.rng = random.Random(seed)
        # blink schedule
        self.blinks = []
        t = self.rng.uniform(0.3, 1.5)
        while t < 120:
            self.blinks.append(t)
            t += self.rng.uniform(1.8, 4.2)

    # ---------------------------------------------------------- state helpers

    def blink_amount(self, t):
        for b in self.blinks:
            d = t - b
            if 0 <= d < 0.16:
                return 1.0 - abs(d - 0.08) / 0.08  # 0 -> 1 -> 0
            if b > t:
                break
        return 0.0

    # ---------------------------------------------------------- projection

    @staticmethod
    def project(v, yaw):
        """3D (lateral, forward, up) -> screen (x, y_up) and depth toward camera."""
        lat, fwd, up = v
        c, s = math.cos(yaw), math.sin(yaw)
        x = lat * c + fwd * s
        depth = -lat * s + fwd * c
        return x, up, depth

    # ---------------------------------------------------------- skeleton

    def solve(self, pose, yaw):
        """Return screen-space joints (units, y up, origin at feet center) and depths."""
        lk = self.look
        H = lk["height"]
        P = dict(NEUTRAL)
        P.update(pose)
        pr = lk.get("prop", {})
        thigh, shin = pr.get("thigh", 0.235) * H, pr.get("shin", 0.225) * H
        spine = pr.get("spine", 0.30) * H
        upper, fore = pr.get("upper", 0.17) * H, pr.get("fore", 0.16) * H
        hip_w, sh_w = pr.get("hip_w", 0.065), pr.get("sh_w", 0.115) + 0.02 * lk["belly"]
        hip_h = thigh + shin + 0.03 + P["bob"]

        def vec(sw, ab, length, side):
            # side +1 = character's left, -1 = right; ab is outward
            lat = math.sin(ab) * side
            fwd = math.cos(ab) * math.sin(sw)
            up = -math.cos(ab) * math.cos(sw)
            return (lat * length, fwd * length, up * length)

        J = {}
        hip = (0.0, 0.0, hip_h)
        lean = P["lean"]
        neck = (0.0, math.sin(lean) * spine, hip_h + math.cos(lean) * spine)
        J["hip"], J["neck"] = hip, neck
        for side, pre in ((1, "l"), (-1, "r")):
            hp = (side * hip_w, 0.0, hip_h)
            d1 = vec(P[f"{pre}_hip_sw"], P[f"{pre}_hip_ab"], thigh, side)
            knee = tuple(a + b for a, b in zip(hp, d1))
            d2 = vec(P[f"{pre}_hip_sw"] - P[f"{pre}_knee"], P[f"{pre}_hip_ab"], shin, side)
            ankle = tuple(a + b for a, b in zip(knee, d2))
            toe = (ankle[0], ankle[1] + pr.get("foot", 0.085) * H, ankle[2] - 0.01)
            J[f"{pre}_hip"], J[f"{pre}_knee"], J[f"{pre}_ankle"], J[f"{pre}_toe"] = hp, knee, ankle, toe
            sh = (side * sh_w, neck[1] - 0.01, neck[2] - 0.035)
            a1 = vec(P[f"{pre}_sh_sw"] + lean, P[f"{pre}_sh_ab"], upper, side)
            elbow = tuple(a + b for a, b in zip(sh, a1))
            fab = lerp(P[f"{pre}_sh_ab"] * 0.6, P.get(f"{pre}_el_ab", 0.0), P.get(f"{pre}_el_abw", 0.0))
            a2 = vec(P[f"{pre}_sh_sw"] + lean + P[f"{pre}_el"], fab, fore, side)
            wrist = tuple(a + b for a, b in zip(elbow, a2))
            J[f"{pre}_sh"], J[f"{pre}_elbow"], J[f"{pre}_wrist"] = sh, elbow, wrist
        head_r = pr.get("head_r", 0.155) * lk["head"] * H
        hl = lean * pr.get("head_follow", 0.0)
        hoff = head_r * pr.get("head_lift", 0.92)
        head_c = (neck[0], neck[1] + 0.02 + math.sin(hl) * hoff, neck[2] + math.cos(hl) * hoff)
        J["head"] = head_c
        # chest twist (yaw of the shoulders against the hips) and side bend (roll), about the hip.
        # Upper-body joints turn together, so a punch can rotate the chest into it.
        tw, tl = P.get("twist", 0.0), P.get("tilt", 0.0)
        if tw or tl:
            ct, st_ = math.cos(tw), math.sin(tw)
            cl, sl = math.cos(tl), math.sin(tl)
            for k in list(J):
                if k == "neck" or k == "head" or k.endswith(("_sh", "_elbow", "_wrist")):
                    lat, fwd, up = J[k]
                    lat, fwd = lat * ct - fwd * st_, lat * st_ + fwd * ct      # turn about the vertical
                    up0 = up - hip_h
                    lat, up0 = lat * cl - up0 * sl, lat * sl + up0 * cl       # roll about the forward axis
                    J[k] = (lat, fwd, up0 + hip_h)
        S = {}
        for k, v in J.items():
            x, y, d = self.project(v, yaw)
            S[k] = (x, y, d)
        return S, P, head_r

    # ---------------------------------------------------------- drawing primitives

    def _limb(self, ctx, a, b, w0, w1, col, lw):
        ax, ay = a
        bx, by = b
        ang = math.atan2(by - ay, bx - ax)
        nx, ny = -math.sin(ang), math.cos(ang)
        ctx.new_path()
        ctx.move_to(ax - nx * w0, ay - ny * w0)
        ctx.line_to(bx - nx * w1, by - ny * w1)
        ctx.arc(bx, by, w1, ang - math.pi / 2, ang + math.pi / 2)
        ctx.line_to(ax + nx * w0, ay + ny * w0)
        ctx.arc(ax, ay, w0, ang + math.pi / 2, ang + 3 * math.pi / 2)
        ctx.close_path()
        ctx.set_source_rgb(*col)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(lw)
        ctx.stroke()

    def _ellipse(self, ctx, cx, cy, rx, ry, col=None, lw=0.0, rot=0.0):
        ctx.save()
        ctx.translate(cx, cy)
        ctx.rotate(rot)
        ctx.scale(max(rx, 1e-4), max(ry, 1e-4))
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        if col is not None:
            ctx.set_source_rgb(*col)
            if lw:
                ctx.fill_preserve()
            else:
                ctx.fill()
        if lw:
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw)
            ctx.stroke()

    # ---------------------------------------------------------- full draw

    def draw(self, ctx, x, y, t, pose, yaw, viseme="rest", fog=0.0, ik=None, rot=0.0, squash=1.0, ground=True):
        """Draw with the feet at (x, y) in the current cairo space.

        pose: joint dict. ik: {'l'|'r': (tx, ty)} hand targets in the same space (only exact when rot == 0).
        rot: whole-body rotation about the feet (falls). squash: >1 squashes down and widens (landings).
        ground: shift the body so the lowest foot touches y (crouches and knee bends keep feet planted).
        Returns the screen positions of the joints (for props held in a hand).
        """
        lk = self.look
        S, P, head_r = self.solve(pose, yaw)
        sc = self.scale
        if ground:
            low = min(S[k][1] for k in ("l_ankle", "r_ankle", "l_toe", "r_toe"))
            S = {k: (v[0], v[1] - low + 0.035, v[2]) for k, v in S.items()}
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(rot)
        if squash != 1.0:
            ctx.scale(1.0 / math.sqrt(squash), 1.0 / squash)
        ctx.translate(-x, -y)
        if ik:
            # IK targets are given in the outer space; bring them into the body's rotated space
            ca, sa = math.cos(-rot), math.sin(-rot)
            ik = {s_: (x + (v[0] - x) * ca - (v[1] - y) * sa, y + (v[0] - x) * sa + (v[1] - y) * ca) + tuple(v[2:])
                  for s_, v in ik.items()}
        out = self._draw_body(ctx, x, y, t, S, P, head_r, yaw, viseme, fog, ik)
        ctx.restore()
        # report joints in the outer space
        ca, sa = math.cos(rot), math.sin(rot)
        rep = {}
        for k, (px, py) in out.items():
            dx, dy = px - x, (py - y) / (squash if squash != 1.0 else 1.0)
            dx /= math.sqrt(squash) if squash != 1.0 else 1.0
            rep[k] = (x + dx * ca - dy * sa, y + dx * sa + dy * ca)
        return rep

    def _draw_body(self, ctx, x, y, t, S, P, head_r, yaw, viseme, fog, ik):
        lk = self.look
        sc = self.scale

        def scr(k):
            sx, sy, _ = S[k]
            return (x + sx * sc, y - sy * sc)

        pts = {k: scr(k) for k in S}
        # 2-bone IK override for hands (screen space)
        for side, target in (ik or {}).items():
            sh, el = pts[f"{side}_sh"], pts[f"{side}_elbow"]
            if len(target) == 3:  # (x, y, weight): blend from the animated hand toward the target
                w = clamp(target[2])
                if w <= 0:
                    continue
                fw = pts[f"{side}_wrist"]
                target = (lerp(fw[0], target[0], w), lerp(fw[1], target[1], w))
            l1 = math.dist(sh, el)
            l2 = math.dist(el, pts[f"{side}_wrist"])
            dx, dy = target[0] - sh[0], target[1] - sh[1]
            d = clamp(math.hypot(dx, dy), 1e-3, (l1 + l2) * 0.999)
            base = math.atan2(dy, dx)
            cosA = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)
            bend = 1 if dx >= 0 else -1  # elbow down
            a = base + bend * math.acos(cosA)
            elbow = (sh[0] + l1 * math.cos(a), sh[1] + l1 * math.sin(a))
            wrist = (sh[0] + d * math.cos(base), sh[1] + d * math.sin(base))
            pts[f"{side}_elbow"], pts[f"{side}_wrist"] = elbow, wrist

        def mix(rgb):
            if fog <= 0:
                return rgb
            f = (0.16, 0.2, 0.32)
            return tuple(lerp(c, fc, fog) for c, fc in zip(rgb, f))

        coat = mix(hexrgb(lk["coat"]))
        pants = mix(hexrgb(lk["pants"]))
        boots = mix(hexrgb(lk["boots"]))
        skin = mix(hexrgb(lk["skin"]))
        hair = mix(hexrgb(lk["hair"]))
        strap = mix(hexrgb(lk["strap"]))
        lw = max(1.2, 0.012 * sc)
        cy, sy = math.cos(yaw), math.sin(yaw)

        # ground shadow
        ctx.save()
        ctx.set_source_rgba(0, 0, 0, 0.28 * (1 - fog))
        self._ellipse(ctx, x, y + 0.004 * sc, 0.2 * sc * (0.6 + 0.4 * abs(sy)), 0.03 * sc)
        ctx.fill()
        ctx.restore()

        parts = []  # (depth, callable)
        limb_w = 0.042 * sc

        for side in ("l", "r"):
            dl = (S[f"{side}_hip"][2] + S[f"{side}_ankle"][2]) / 2
            def leg(side=side):
                self._limb(ctx, pts[f"{side}_hip"], pts[f"{side}_knee"], limb_w * 1.15, limb_w, pants, lw)
                self._limb(ctx, pts[f"{side}_knee"], pts[f"{side}_ankle"], limb_w * 1.05, limb_w * 0.95, boots, lw)
                self._limb(ctx, pts[f"{side}_ankle"], pts[f"{side}_toe"], limb_w * 0.85, limb_w * 0.62, boots, lw)
            parts.append((dl - 0.001, leg))
            da = (S[f"{side}_sh"][2] + S[f"{side}_wrist"][2]) / 2
            def arm(side=side):
                self._limb(ctx, pts[f"{side}_sh"], pts[f"{side}_elbow"], limb_w * 1.05, limb_w * 0.95, coat, lw)
                self._limb(ctx, pts[f"{side}_elbow"], pts[f"{side}_wrist"], limb_w * 0.95, limb_w * 0.85, coat, lw)
                wx, wy = pts[f"{side}_wrist"]
                ex, ey = pts[f"{side}_elbow"]
                ang = math.atan2(wy - ey, wx - ex)
                self._ellipse(ctx, wx + math.cos(ang) * limb_w * 0.9, wy + math.sin(ang) * limb_w * 0.9,
                              limb_w * 1.0, limb_w * 0.85, skin, lw, ang)
            parts.append((da + 0.002, arm))

        def torso():
            hx_, hy_ = pts["hip"]
            nx_, ny_ = pts["neck"]
            wt = (0.125 + 0.03 * lk["belly"]) * sc * abs(cy) + 0.085 * sc * abs(sy)
            wb = (0.11 + 0.05 * lk["belly"]) * sc * abs(cy) + (0.095 + 0.04 * lk["belly"]) * sc * abs(sy)
            ang = math.atan2(nx_ - hx_, -(ny_ - hy_))
            ctx.save()
            ctx.translate(hx_, hy_)
            ctx.rotate(ang)
            L = math.dist((hx_, hy_), (nx_, ny_))
            # coat with skirt below the hip
            ctx.new_path()
            ctx.move_to(-wt, -L)
            ctx.curve_to(-wt * 1.08, -L * 0.5, -wb * 1.05, -L * 0.1, -wb * 1.12, L * 0.28)
            ctx.line_to(wb * 1.12, L * 0.28)
            ctx.curve_to(wb * 1.05, -L * 0.1, wt * 1.08, -L * 0.5, wt, -L)
            ctx.curve_to(wt * 0.4, -L * 1.08, -wt * 0.4, -L * 1.08, -wt, -L)
            ctx.close_path()
            g = cairo.LinearGradient(-wt, 0, wt, 0)
            g.add_color_stop_rgb(0, *shade(coat, 1.12))
            g.add_color_stop_rgb(1, *shade(coat, 0.72))
            ctx.set_source(g)
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw)
            ctx.stroke()
            # cross strap, shown on the visible front
            if cy > -0.2:
                ctx.set_source_rgb(*strap)
                ctx.set_line_width(0.03 * sc)
                ox = sy * wt * 0.4
                ctx.move_to(-wt * 0.8 * cy + ox, -L * 0.95)
                ctx.line_to(wb * 0.85 * cy + ox, -L * 0.05)
                ctx.stroke()
            # belt
            ctx.set_source_rgb(*shade(boots, 1.1))
            ctx.rectangle(-wb * 1.06, -L * 0.06, wb * 2.12, 0.035 * sc)
            ctx.fill()
            if abs(cy) > 0.3:
                ctx.set_source_rgb(0.85, 0.68, 0.22)
                bx = sy * wb * 0.6
                ctx.rectangle(bx - 0.02 * sc, -L * 0.06 - 0.004 * sc, 0.04 * sc, 0.043 * sc)
                ctx.fill()
            # buttons
            ctx.set_source_rgb(0.85, 0.68, 0.22)
            for i in range(4):
                bx = sy * wt * 0.55
                if cy > -0.1:
                    self._ellipse(ctx, bx + 0.012 * sc * cy, -L * (0.2 + 0.18 * i), 0.009 * sc, 0.009 * sc)
                    ctx.fill()
            ctx.restore()
        parts.append((0.0, torso))

        def head():
            self._draw_head(ctx, pts["head"], head_r * sc, yaw + P["head_yaw"], P, t, viseme, skin, hair, lw, mix)
        parts.append((0.012, head))

        for _, fn in sorted(parts, key=lambda p: p[0]):
            fn()
        return pts

    # ---------------------------------------------------------- head and face

    def _draw_head(self, ctx, c, r, yaw, P, t, viseme, skin, hair, lw, mix):
        lk = self.look
        cx, cy_ = c
        cyaw, syaw = math.cos(yaw), math.sin(yaw)
        tilt = P["head_tilt"]
        pitch = P["head_pitch"]

        def sph(lon, lat):
            """Point on head sphere: lon 0 = nose direction, +lon = character's left."""
            lat += pitch
            lat_v = math.sin(lon) * math.cos(lat)
            fwd = math.cos(lon) * math.cos(lat)
            up = math.sin(lat)
            x = lat_v * cyaw + fwd * syaw
            d = -lat_v * syaw + fwd * cyaw
            return x * r, -up * r, d

        ctx.save()
        ctx.translate(cx, cy_)
        ctx.rotate(tilt)

        # ears (behind the head when facing away)
        for lon in (math.pi / 2, -math.pi / 2):
            ex, ey, ed = sph(lon, 0.0)
            if ed < 0.35:
                self._ellipse(ctx, ex * 1.02, ey + 0.05 * r, 0.2 * r * (0.4 + 0.6 * abs(ed)) + 0.06 * r, 0.26 * r,
                              shade(skin, 0.92), lw)
        # head shape: slightly taller than wide, jaw forward a bit
        self._ellipse(ctx, 0, 0, r * 1.0, r * 1.06, None)
        g = cairo.RadialGradient(-0.3 * r, -0.35 * r, 0.1 * r, 0, 0, 1.15 * r)
        g.add_color_stop_rgb(0, *shade(skin, 1.08))
        g.add_color_stop_rgb(1, *shade(skin, 0.82))
        ctx.set_source(g)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(lw)
        ctx.stroke()
        # hair at the back / sides
        ctx.save()
        self._ellipse(ctx, 0, 0, r, r * 1.06)
        ctx.clip()
        hx, hy, hd = sph(math.pi, 0.35)
        self._ellipse(ctx, hx, hy - 0.25 * r, r * (0.55 + 0.45 * (1 - max(0, -hd))), r * 0.75, hair)
        ctx.restore()

        # face features (only the parts turned toward the camera)
        def visible(d):
            return d > 0.05

        # eyes
        blink = self.blink_amount(t)
        open_ = clamp(P["eyes_open"] * (1 - blink), 0.0, 1.3)
        for lon in (0.38, -0.38):
            ex, ey, ed = sph(lon, 0.12)
            if not visible(ed):
                continue
            k = clamp(ed, 0.15, 1.0)
            rx, ry = 0.16 * r * k, 0.2 * r
            self._ellipse(ctx, ex, ey, rx, ry * max(open_, 0.06), (1, 1, 1), lw * 0.8)
            if open_ > 0.25:
                px = ex + (P["pupil_x"] * 0.35 + syaw * 0.25) * rx * 1.4
                py = ey + P["pupil_y"] * 0.4 * ry
                self._ellipse(ctx, px, py, 0.085 * r * k, 0.1 * r * min(1, open_), INK)
                self._ellipse(ctx, px - 0.03 * r * k, py - 0.035 * r, 0.025 * r * k, 0.025 * r, (1, 1, 1))
            # brow
            b = P["brow"]
            inner = -lon / abs(lon)  # direction toward nose in lon terms
            bx0, by0, _ = sph(lon + inner * 0.15, 0.4 + 0.06 * b - (0.08 if b < 0 else 0) * 0.0)
            bx1, by1, _ = sph(lon - inner * 0.18, 0.42 + 0.05 * b)
            by0 += (-0.12 * b if b > 0 else -0.16 * b) * r * 0.5
            ctx.set_source_rgb(*shade(hair, 0.7))
            ctx.set_line_width(0.07 * r)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(bx0, by0 + (0.1 * r if b < 0 else 0))
            ctx.line_to(bx1, by1)
            ctx.stroke()
            if lk["glasses"]:
                ctx.set_source_rgb(0.82, 0.64, 0.2)
                ctx.set_line_width(0.04 * r)
                self._ellipse(ctx, ex, ey, rx * 1.35 + 0.02 * r, 0.25 * r)
                ctx.stroke()
        if lk["glasses"]:
            a = sph(0.2, 0.12)
            b2 = sph(-0.2, 0.12)
            if visible(a[2]) and visible(b2[2]):
                ctx.move_to(a[0], a[1])
                ctx.line_to(b2[0], b2[1])
                ctx.stroke()

        # nose
        nx, ny, nd = sph(0.0, -0.08)
        if nd > -0.3:
            self._ellipse(ctx, nx + syaw * 0.08 * r, ny, 0.11 * r, 0.12 * r, shade(skin, 0.95), lw * 0.8)
            ctx.set_source_rgba(1, 0.55, 0.5, 0.25)
            for lon in (0.55, -0.55):
                cx2, cy2, cd = sph(lon, -0.15)
                if visible(cd):
                    self._ellipse(ctx, cx2, cy2, 0.1 * r * cd, 0.07 * r)
                    ctx.set_source_rgba(1, 0.55, 0.5, 0.25)
                    ctx.fill()

        # mouth
        mx, my, md = sph(0.0, -0.4)
        if md > -0.2:
            k = clamp(md + 0.3, 0.3, 1.0)
            shapes = {
                "rest": (0.17, 0.02), "M": (0.15, 0.0), "small": (0.12, 0.06), "E": (0.2, 0.06),
                "A": (0.17, 0.16), "O": (0.1, 0.13), "F": (0.15, 0.03),
            }
            w, h = shapes.get(viseme, shapes["rest"])
            w *= r * k
            h *= r
            if h < 0.01 * r:
                ctx.set_source_rgb(*INK)
                ctx.set_line_width(lw * 0.9)
                ctx.move_to(mx - w, my)
                ctx.curve_to(mx - w * 0.3, my + 0.04 * r, mx + w * 0.3, my + 0.04 * r, mx + w, my)
                ctx.stroke()
            else:
                self._ellipse(ctx, mx, my + h * 0.3, w, h, (0.35, 0.08, 0.1), lw * 0.8)
                ctx.save()
                self._ellipse(ctx, mx, my + h * 0.3, w, h)
                ctx.clip()
                self._ellipse(ctx, mx, my + h * 1.1, w * 0.6, h * 0.5, (0.85, 0.35, 0.38))
                if viseme in ("E", "F", "A"):
                    ctx.set_source_rgb(1, 1, 1)
                    ctx.rectangle(mx - w, my + h * 0.3 - h, 2 * w, h * 0.45)
                    ctx.fill()
                ctx.restore()
        # mustache
        if lk["mustache"]:
            mx2, my2, md2 = sph(0.0, -0.25)
            if md2 > -0.25:
                k = clamp(md2 + 0.3, 0.3, 1.0)
                ctx.set_source_rgb(*shade(hair, 0.8))
                for s in (1, -1):
                    ctx.save()
                    ctx.translate(mx2 + syaw * 0.05 * r, my2)
                    ctx.scale(k * s, 1)
                    ctx.move_to(0, -0.02 * r)
                    ctx.curve_to(0.18 * r, -0.1 * r, 0.32 * r, 0.02 * r, 0.42 * r, -0.12 * r)
                    ctx.curve_to(0.36 * r, 0.1 * r, 0.12 * r, 0.12 * r, 0, 0.06 * r)
                    ctx.close_path()
                    ctx.restore()
                    ctx.fill_preserve()
                    ctx.set_source_rgb(*INK)
                    ctx.set_line_width(lw * 0.6)
                    ctx.stroke()
                    ctx.set_source_rgb(*shade(hair, 0.8))

        # hat
        hat = lk["hat"]
        hc = mix(hexrgb(lk["hat_col"]))
        if hat == "shako":
            top_w, bot_w, hh = 0.82 * r, 0.95 * r, 0.95 * r
            base = -0.62 * r
            ctx.new_path()
            ctx.move_to(-bot_w, base)
            ctx.line_to(-top_w, base - hh)
            ctx.curve_to(-top_w * 0.5, base - hh * 1.08, top_w * 0.5, base - hh * 1.08, top_w, base - hh)
            ctx.line_to(bot_w, base)
            ctx.curve_to(bot_w * 0.5, base + 0.12 * r, -bot_w * 0.5, base + 0.12 * r, -bot_w, base)
            ctx.close_path()
            g = cairo.LinearGradient(-bot_w, 0, bot_w, 0)
            g.add_color_stop_rgb(0, *shade(hc, 1.6))
            g.add_color_stop_rgb(1, *shade(hc, 0.9))
            ctx.set_source(g)
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw)
            ctx.stroke()
            # visor points where the face points
            vx = syaw * 0.55 * r
            if cyaw > -0.5:
                self._ellipse(ctx, vx, base + 0.02 * r, 0.55 * r * (0.5 + 0.5 * abs(syaw)) + 0.3 * r * cyaw,
                              0.09 * r, INK)
            # plume
            pc = mix(hexrgb(lk["plume"]))
            self._ellipse(ctx, -syaw * 0.15 * r, base - hh - 0.2 * r, 0.14 * r, 0.24 * r, pc, lw * 0.8)
            # badge
            bx, by, bd = sph(0.0, 0.7)
            if bd > 0.1:
                self._ellipse(ctx, bx, base - hh * 0.45, 0.13 * r * bd, 0.14 * r, (0.85, 0.68, 0.22), lw * 0.6)
        elif hat == "tricorn":
            base = -0.6 * r
            ctx.new_path()
            ctx.move_to(-1.2 * r, base)
            ctx.curve_to(-0.9 * r, base - 0.75 * r, 0.9 * r, base - 0.75 * r, 1.2 * r, base)
            ctx.curve_to(0.6 * r, base - 0.22 * r, -0.6 * r, base - 0.22 * r, -1.2 * r, base)
            ctx.close_path()
            ctx.set_source_rgb(*shade(hc, 1.35))
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw)
            ctx.stroke()
            ctx.set_source_rgb(*mix(hexrgb(lk["trim"])))
            ctx.set_line_width(0.05 * r)
            ctx.move_to(-1.1 * r, base - 0.03 * r)
            ctx.curve_to(-0.6 * r, base - 0.2 * r, 0.6 * r, base - 0.2 * r, 1.1 * r, base - 0.03 * r)
            ctx.stroke()
        elif hat == "turban":
            for i, (ry_, yoff) in enumerate(((0.45, -0.55), (0.4, -0.8), (0.33, -1.02))):
                self._ellipse(ctx, 0, yoff * r, (1.05 - 0.12 * i) * r, ry_ * r, shade(hc, 1.0 - 0.06 * i), lw)
        ctx.restore()
