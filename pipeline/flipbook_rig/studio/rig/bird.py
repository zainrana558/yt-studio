"""
bird.py: the "bird" skeleton, one rig for every bird. A species is a JSON file of proportions, parts and
colours (library/species/<name>.json with "skeleton": "bird"), so a new bird is a new file.

Side view (facing +1 right, -1 left), drawn in the same outline weight and colour grade as the characters.
Units: body units, pixels = units * scale. The ground is y = 0 under the feet.

Fixed joint names (motions and attach points use these):
    body, neck, head, beak_tip, tail_base, tail_tip, wing_root, wing_wrist, wing_tip,
    l_hip l_knee l_foot   r_hip r_knee r_foot
Attach points: talons (carried item), beak (held item, worm, letter), perch (where the feet grip).

Poses come from pose(action, phase, t, extra): actions stand, walk, hop, peck, fly, glide, perch, flap.
extra may set tilt, head_pitch, beak_open, wing_open, tail_up, lift (height above ground).
"""
import math

import cairo

from rig2d import clamp, hexrgb, lerp

INK = hexrgb("#2B2624")
LW = 0.022

ACTIONS = ("stand", "walk", "hop", "peck", "fly", "glide", "perch", "flap")


def _light(c, k):
    return tuple(v + (1 - v) * k for v in c)


def _dark(c, k):
    return tuple(v * k for v in c)


def _rot(x, y, a):
    ca, sa = math.cos(a), math.sin(a)
    return (x * ca - y * sa, x * sa + y * ca)


DEFAULT = {
    "size": 0.15,
    "body": {"len": 0.5, "r": 0.22, "upright": 0.25},
    "head": {"r": 0.13, "beak": 0.1, "beak_w": 0.05, "beak_curve": 0.0, "eye": 1.0},
    "legs": {"len": 0.25, "w": 0.03},
    "tail": {"type": "fan", "len": 0.3},
    "wing": {"len": 0.7, "w": 0.3},
    "coat": {"base": "#8A6A48"},
}


def merged(spec):
    out = {}
    for k, v in DEFAULT.items():
        if isinstance(v, dict):
            out[k] = dict(v)
            out[k].update(spec.get(k, {}) or {})
        else:
            out[k] = spec.get(k, v)
    for k, v in spec.items():
        out.setdefault(k, v)
    return out


class Bird:
    def __init__(self, spec, scale=100.0, seed=0, name=None):
        self.sp = merged(spec)
        self.name = name or spec.get("name", "bird")
        self.scale = scale
        self.seed = seed
        co = self.sp["coat"]
        base = hexrgb(co.get("base", "#8A6A48"))
        g = lambda k, d: hexrgb(co[k]) if co.get(k) else d
        self.c = {
            "base": base,
            "shade": g("shade", _dark(base, 0.6)),
            "belly": g("belly", _light(base, 0.25)),
            "beak": g("beak", hexrgb("#E0B24A")),
            "legs": g("legs", hexrgb("#E0B24A")),
            "head": g("head", base),
            "neck": g("neck", None),
            "comb": g("comb", hexrgb("#C8322A")),
            "tail": g("tail", _dark(base, 0.8)),
            "ruff": g("ruff", hexrgb("#E8E0D2")),
            "bars": hexrgb(self.sp["wing"]["bars"]) if self.sp["wing"].get("bars") else None,
        }
        self.blink_at = [1.3 + i * (2.7 + (seed % 5) * 0.3) for i in range(60)]

    # ------------------------------------------------------------------ pose
    def pose(self, action="stand", phase=0.0, t=0.0, extra=None):
        ex = extra or {}
        up = self.sp["body"].get("upright", 0.25)
        st = {"action": action, "t": t, "tilt": math.radians(6 + up * 70), "lift": 0.0, "head_dx": 0.0,
              "head_dy": 0.0, "head_pitch": 0.0, "beak_open": 0.0, "wing_open": 0.0, "flap": 0.0,
              "tail_up": 0.0, "legs": {"l": (0.0, 0.0), "r": (0.0, 0.0)}, "tuck": 0.0, "crouch": 0.0}
        ph = 2 * math.pi * phase
        L = self.sp["legs"]["len"]
        if action == "stand":
            st["head_dy"] = 0.006 * math.sin(t * 1.7)
            st["tail_up"] = 0.05 * math.sin(t * 2.3)
        elif action == "walk":
            stride = L * 0.6
            for side, off in (("l", 0.0), ("r", 0.5)):
                p = (phase + off) % 1.0
                if p < 0.5:
                    st["legs"][side] = (stride * (0.5 - 2 * p), 0.0)
                else:
                    u = (p - 0.5) * 2
                    st["legs"][side] = (stride * (-0.5 + u), L * 0.25 * math.sin(math.pi * u))
            # the head holds still, then jerks forward (pigeon bob)
            k = (phase * 2) % 1.0
            st["head_dx"] = 0.06 * (k if k < 0.75 else (1 - k) * 3) - 0.03
            st["lift"] = 0.008 * abs(math.sin(ph))
        elif action == "hop":
            h = max(0.0, math.sin(ph))
            st["lift"] = L * 0.6 * h
            st["crouch"] = max(0.0, -math.sin(ph)) * 0.5
            st["wing_open"] = 0.15 * h
            st["tail_up"] = 0.2 * h
            for s in ("l", "r"):
                st["legs"][s] = (-L * 0.15 * h, 0.0)
        elif action == "peck":
            d = max(0.0, math.sin(ph)) ** 0.6
            st["tilt"] -= 0.6 * d
            st["head_dy"] = -(L + self.sp["body"]["r"]) * 0.75 * d
            st["head_dx"] = 0.1 * d
            st["head_pitch"] = 0.9 * d
            st["tail_up"] = 0.3 * d
            st["crouch"] = 0.15 * d
        elif action in ("fly", "flap", "glide"):
            st["tuck"] = 1.0 if action != "flap" else 0.0
            st["tilt"] = math.radians(-4 if action != "flap" else 40)
            st["wing_open"] = 1.0
            if action == "glide":
                st["flap"] = 0.15 + 0.04 * math.sin(ph)
                st["lift"] = 0.6
            else:
                st["flap"] = math.sin(ph) * 0.95
                st["lift"] = 0.6 - 0.04 * math.sin(ph) if action == "fly" else 0.05 + 0.08 * max(0, math.sin(ph))
            st["tail_up"] = 0.1 if action != "flap" else -0.2
        elif action == "perch":
            st["crouch"] = 0.45
            st["head_dy"] = 0.006 * math.sin(t * 1.7)
        for k, v in ex.items():
            if k in st and k != "legs":
                st[k] = v
        if "tilt_deg" in ex:
            st["tilt"] = math.radians(ex["tilt_deg"])
        return st

    # ------------------------------------------------------------------ skeleton
    def solve(self, st):
        sp = self.sp
        b, hd, lg = sp["body"], sp["head"], sp["legs"]
        L, r = b["len"], b["r"]
        tilt = st["tilt"]
        leg_h = lg["len"] * (1 - 0.5 * st["crouch"]) * (1 - 0.65 * st["tuck"])
        body = (0.0, leg_h + r * 0.75 + st["lift"])
        ax = (math.cos(tilt), math.sin(tilt))          # body axis toward the head
        J = {"body": body, "tilt": tilt}
        front = (body[0] + ax[0] * L * 0.42, body[1] + ax[1] * L * 0.42)
        neck = (front[0] - ax[1] * r * 0.25, front[1] + ax[0] * r * 0.25 + r * 0.15)
        J["neck"] = neck
        head = (neck[0] + hd["r"] * 0.35 + st["head_dx"], neck[1] + hd["r"] * 0.95 + st["head_dy"])
        if b.get("upright", 0) > 0.8:      # owls: head sits on the body, no neck
            head = (body[0] + ax[0] * L * 0.42 + st["head_dx"], body[1] + ax[1] * L * 0.42 + hd["r"] * 0.55 + st["head_dy"])
        J["head"] = head
        hp = -st["head_pitch"]
        J["head_ang"] = hp
        bx, by = _rot(hd["r"] * 0.9 + hd["beak"], 0, hp)
        J["beak_tip"] = (head[0] + bx, head[1] + by - hd["r"] * 0.05)
        J["beak"] = J["beak_tip"]
        back = (body[0] - ax[0] * L * 0.45, body[1] - ax[1] * L * 0.45)
        J["tail_base"] = back
        ta = tilt * 0.7 + math.pi + 0.12 - st["tail_up"] * 1.2
        if sp["tail"].get("type") == "up":
            ta = tilt + math.pi - 0.9 - st["tail_up"]
        tl = sp["tail"].get("len", 0.3)
        J["tail_tip"] = (back[0] + math.cos(ta) * tl, back[1] + math.sin(ta) * tl)
        J["tail_ang"] = ta
        J["wing_root"] = (body[0] + ax[0] * L * 0.18 - ax[1] * r * 0.1, body[1] + ax[1] * L * 0.18 + r * 0.35)
        # legs: hip under the body, knee (the backward-bending ankle) behind, foot on the ground
        for s, lat in (("l", 1), ("r", -1)):
            dx, lift = st["legs"][s]
            hip = (body[0] + 0.02 * lat, body[1] - r * 0.6)
            if st["tuck"] > 0.5:
                foot = (hip[0] - lg["len"] * 0.55, hip[1] - lg["len"] * 0.12)
                knee = (hip[0] - lg["len"] * 0.25, hip[1] - lg["len"] * 0.15)
            else:
                foot = (hip[0] + dx, max(0.0, st["lift"] * (1 if st["action"] == "hop" else 0)) + lift)
                if st["lift"] and st["action"] not in ("hop",):
                    foot = (foot[0], body[1] - r * 0.6 - leg_h)
                mx, my = (hip[0] + foot[0]) / 2, (hip[1] + foot[1]) / 2
                d = math.hypot(foot[0] - hip[0], foot[1] - hip[1])
                bend = max(0.0, lg["len"] * 1.02 - d) * 0.9 + 0.02
                knee = (mx - bend - 0.02, my + 0.01)
            J[s + "_hip"], J[s + "_knee"], J[s + "_foot"] = hip, knee, foot
        J["talons"] = ((J["l_foot"][0] + J["r_foot"][0]) / 2 + 0.04, (J["l_foot"][1] + J["r_foot"][1]) / 2)
        J["perch"] = J["talons"]
        return J

    # ------------------------------------------------------------------ draw
    def draw(self, ctx, x, y, st, facing=1, shadow=True):
        sp, sc, c = self.sp, self.scale, self.c
        J = self.solve(st)
        lw = LW * sc * 1.2
        P = lambda p: (x + facing * p[0] * sc, y - p[1] * sc)
        self._facing = facing
        if shadow:
            k = clamp(1 - st["lift"] * 1.2, 0.25, 1)
            ctx.save()
            ctx.translate(x, y)
            ctx.scale(sp["body"]["len"] * 0.55 * sc * k, 0.05 * sc * k)
            ctx.arc(0, 0, 1, 0, math.tau)
            ctx.restore()
            ctx.set_source_rgba(0, 0, 0, 0.18)
            ctx.fill()
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        open_ = st["wing_open"] > 0.5
        if open_:
            self._wing_open(ctx, J, P, st, lw, far=True)
        self._legs(ctx, J, P, lw, "r")
        self._tail(ctx, J, P, st, lw)
        self._body(ctx, J, P, lw)
        self._legs(ctx, J, P, lw, "l")
        self._head(ctx, J, P, st, lw)
        if open_:
            self._wing_open(ctx, J, P, st, lw, far=False)
        else:
            self._wing_folded(ctx, J, P, st, lw)
        return J

    def _ink(self, ctx, col, lw):
        ctx.set_source_rgb(*col)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(lw)
        ctx.stroke()

    def _body(self, ctx, J, P, lw):
        sp, sc, c = self.sp, self.scale, self.c
        b = sp["body"]
        cx, cy = P(J["body"])
        ctx.save()
        ctx.translate(cx, cy)
        ctx.rotate(-J["tilt"] * self._facing)
        ctx.scale(self._facing, 1)
        L, r = b["len"] * sc, b["r"] * sc
        ctx.new_path()
        ctx.move_to(L * 0.5, -r * 0.2)
        ctx.curve_to(L * 0.52, r * 0.7, -L * 0.1, r * 1.05, -L * 0.5, r * 0.15)
        ctx.curve_to(-L * 0.58, -r * 0.2, -L * 0.2, -r * 1.02, L * 0.2, -r * 0.95)
        ctx.curve_to(L * 0.42, -r * 0.88, L * 0.5, -r * 0.6, L * 0.5, -r * 0.2)
        ctx.close_path()
        g = cairo.LinearGradient(0, -r, 0, r)
        g.add_color_stop_rgb(0, *_light(c["base"], 0.08))
        g.add_color_stop_rgb(0.55, *c["base"])
        g.add_color_stop_rgb(1, *c["belly"])
        ctx.set_source(g)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(lw)
        ctx.stroke()
        ctx.restore()
        if c["neck"]:       # collar / neck colour band
            nx, ny = P(J["neck"])
            ctx.new_path()
            ctx.arc(nx, ny, sp["head"]["r"] * sc * 0.75, 0, math.tau)
            self._ink(ctx, c["neck"], lw * 0.8)
        if sp["head"].get("ruff"):
            nx, ny = P(J["neck"])
            ctx.new_path()
            for i in range(12):
                a = i / 12 * math.tau
                rr = sp["head"]["r"] * sc * (0.95 if i % 2 else 0.72)
                (ctx.line_to if i else ctx.move_to)(nx + math.cos(a) * rr, ny + math.sin(a) * rr * 0.8)
            ctx.close_path()
            self._ink(ctx, c["ruff"], lw * 0.8)

    def _head(self, ctx, J, P, st, lw):
        sp, sc, c = self.sp, self.scale, self.c
        hd = sp["head"]
        f = self._facing
        hx, hy = P(J["head"])
        r = hd["r"] * sc
        # neck joint between body and head
        nx, ny = P(J["neck"])
        if sp["body"].get("upright", 0) <= 0.8:
            ctx.new_path()
            ctx.move_to(nx, ny)
            ctx.line_to(hx, hy)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(r * 1.25 + lw * 2)
            ctx.stroke()
            ctx.new_path()
            ctx.move_to(nx, ny)
            ctx.line_to(hx, hy)
            ctx.set_source_rgb(*(c["neck"] or c["head"]))
            ctx.set_line_width(r * 1.25)
            ctx.stroke()
        ang = J["head_ang"]
        # comb behind the head outline top
        if hd.get("comb"):
            n = 3 if hd["comb"] == "small" else 5
            big = 1.0 if hd["comb"] == "small" else 1.6
            ctx.new_path()
            for i in range(n):
                u = (i - (n - 1) / 2) / max(1, n - 1)
                px, py = _rot(u * r * 1.1, r * 0.95, ang)
                ctx.new_sub_path()
                ctx.arc(hx + f * px, hy - py, r * 0.26 * big * (1 - abs(u) * 0.5), 0, math.tau)
            self._ink(ctx, c["comb"], lw * 0.8)
        if hd.get("tufts"):
            for u in (-0.5, 0.55):
                px, py = _rot(u * r, r * 0.8, ang)
                bx, by = hx + f * px, hy - py
                ctx.new_path()
                ctx.move_to(bx - f * r * 0.25, by + r * 0.1)
                ctx.line_to(bx + f * r * 0.05, by - r * 0.55)
                ctx.line_to(bx + f * r * 0.2, by + r * 0.15)
                ctx.close_path()
                self._ink(ctx, c["shade"], lw * 0.8)
        # beak (behind the head circle edge so it grows out of it); owls get a hooked beak on the face instead
        if not hd.get("disc"):
            self._beak(ctx, J, P, st, lw)
        ctx.new_path()
        ctx.arc(hx, hy, r, 0, math.tau)
        g = cairo.RadialGradient(hx - f * r * 0.3, hy - r * 0.4, r * 0.1, hx, hy, r * 1.1)
        g.add_color_stop_rgb(0, *_light(c["head"], 0.12))
        g.add_color_stop_rgb(1, *c["head"])
        ctx.set_source(g)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(lw)
        ctx.stroke()
        if hd.get("disc"):
            ex, ey = _rot(r * 0.35, r * 0.05, ang)
            ctx.new_path()
            ctx.save()
            ctx.translate(hx + f * ex, hy - ey)
            ctx.scale(r * 0.62, r * 0.75)
            ctx.arc(0, 0, 1, 0, math.tau)
            ctx.restore()
            ctx.set_source_rgb(*_light(c["base"], 0.45))
            ctx.fill_preserve()
            ctx.set_source_rgba(*INK, 0.6)
            ctx.set_line_width(lw * 0.6)
            ctx.stroke()
        if hd.get("wattle"):
            wx, wy = _rot(r * 0.75, -r * 0.75, ang)
            ctx.new_path()
            ctx.save()
            ctx.translate(hx + f * wx, hy - wy)
            ctx.scale(r * 0.2, r * 0.32)
            ctx.arc(0, 0, 1, 0, math.tau)
            ctx.restore()
            self._ink(ctx, c["comb"], lw * 0.7)
        # eye: the house eye (white, dark pupil, highlight) with a blink
        ek = hd.get("eye", 1.0)
        ex, ey = _rot(r * 0.42, r * 0.18, ang)
        exx, eyy = hx + f * ex, hy - ey
        er = r * 0.24 * ek
        blink = any(0 <= st["t"] - b0 < 0.12 for b0 in self.blink_at)
        if blink:
            ctx.new_path()
            ctx.move_to(exx - er, eyy)
            ctx.line_to(exx + er, eyy)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw * 0.9)
            ctx.stroke()
        else:
            ctx.new_path()
            ctx.arc(exx, eyy, er, 0, math.tau)
            ctx.set_source_rgb(*(hexrgb("#F4C43A") if hd.get("disc") or hd.get("brow") else hexrgb("#F6F2EA")))
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw * 0.6)
            ctx.stroke()
            ctx.new_path()
            ctx.arc(exx + f * er * 0.25, eyy, er * 0.58, 0, math.tau)
            ctx.set_source_rgb(*hexrgb("#1A1614"))
            ctx.fill()
            ctx.new_path()
            ctx.arc(exx + f * er * 0.05, eyy - er * 0.25, er * 0.2, 0, math.tau)
            ctx.set_source_rgb(1, 1, 1)
            ctx.fill()
        if hd.get("disc"):
            self._face_beak(ctx, hx, hy, r, ang, st, lw)
        if hd.get("brow"):
            ctx.new_path()
            ctx.move_to(exx - f * er * 1.3, eyy - er * 1.5)
            ctx.line_to(exx + f * er * 1.4, eyy - er * 0.9)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw * 1.4)
            ctx.stroke()

    def _face_beak(self, ctx, hx, hy, r, ang, st, lw):
        """owl beak: a short hook pointing down, set on the facial disc below and in front of the eye"""
        f, c = self._facing, self.c
        op = st.get("beak_open", 0.0)

        def pt(u, v):
            px, py = _rot(u * r, v * r, ang)
            return hx + f * px, hy - py
        # lower mandible shows when the beak opens
        if op > 0.05:
            ctx.new_path()
            ctx.move_to(*pt(0.62, -0.3))
            ctx.line_to(*pt(0.86 + 0.05 * op, -0.42 - 0.22 * op))
            ctx.line_to(*pt(0.7, -0.5 - 0.1 * op))
            ctx.close_path()
            self._ink(ctx, _dark(c["beak"], 0.8), lw * 0.6)
        ctx.new_path()
        ctx.move_to(*pt(0.6, -0.08))
        ctx.curve_to(*pt(0.82, -0.06), *pt(1.0, -0.2), *pt(0.96, -0.5))
        ctx.curve_to(*pt(0.88, -0.42), *pt(0.8, -0.38), *pt(0.66, -0.36))
        ctx.close_path()
        self._ink(ctx, c["beak"], lw * 0.7)

    def _beak(self, ctx, J, P, st, lw):
        sp, sc, c = self.sp, self.scale, self.c
        hd = sp["head"]
        f = self._facing
        hx, hy = P(J["head"])
        r = hd["r"] * sc
        ang = J["head_ang"]
        bl, bw, cu = hd["beak"] * sc, hd["beak_w"] * sc, hd.get("beak_curve", 0.0)
        op = st.get("beak_open", 0.0)

        def pt(u, v):
            px, py = _rot(u, v, ang)
            return hx + f * px, hy - py
        base_x = r * 0.75
        tip = (base_x + bl, -cu * bl * 0.55 - bw * 0.1)
        if hd.get("flat_beak"):
            ctx.new_path()
            ctx.move_to(*pt(base_x, bw * 0.55))
            ctx.curve_to(*pt(base_x + bl * 0.6, bw * 0.4), *pt(base_x + bl * 1.05, bw * 0.45), *pt(base_x + bl, -bw * 0.1))
            ctx.curve_to(*pt(base_x + bl * 0.95, -bw * 0.5), *pt(base_x + bl * 0.4, -bw * 0.45), *pt(base_x, -bw * 0.5))
            ctx.close_path()
            self._ink(ctx, c["beak"], lw * 0.8)
            return
        # lower mandible (opens), then upper with a downward hook set by beak_curve
        ctx.new_path()
        ctx.move_to(*pt(base_x, -bw * 0.05))
        lo = (base_x + bl * (0.85 - cu * 0.25), -bw * 0.25 - op * bl * 0.45)
        ctx.line_to(*pt(*lo))
        ctx.line_to(*pt(base_x, -bw * 0.5))
        ctx.close_path()
        self._ink(ctx, _dark(c["beak"], 0.85), lw * 0.7)
        ctx.new_path()
        ctx.move_to(*pt(base_x, bw * 0.55))
        ctx.curve_to(*pt(base_x + bl * 0.55, bw * 0.45 + cu * bw * 0.4), *pt(tip[0] + cu * bw * 0.3, tip[1] + bw * 0.4 + cu * bw * 0.2), *pt(*tip))
        ctx.curve_to(*pt(tip[0] - bl * 0.25, tip[1] + bw * 0.05), *pt(base_x + bl * 0.35, -bw * 0.05), *pt(base_x, -bw * 0.1))
        ctx.close_path()
        self._ink(ctx, c["beak"], lw * 0.8)

    def _tail(self, ctx, J, P, st, lw):
        sp, sc, c = self.sp, self.scale, self.c
        tl = sp["tail"]
        typ = tl.get("type", "fan")
        bx, by = P(J["tail_base"])
        tx, ty = P(J["tail_tip"])
        f = self._facing
        ln = tl.get("len", 0.3) * sc
        dx, dy = (tx - bx) / max(1e-6, ln), (ty - by) / max(1e-6, ln)
        nx, ny = -dy, dx
        w = sp["body"]["r"] * sc * (0.55 if typ != "long" else 0.3)
        col = c["tail"]
        if typ == "sickle":
            for i, k in enumerate((1.0, 0.85, 0.7, 0.55)):
                ctx.new_path()
                ctx.move_to(bx, by)
                ex = bx + dx * ln * k - nx * ln * 0.1 * i
                ey = by - ln * 0.65 * k
                ctx.curve_to(bx - f * ln * 0.1, by - ln * 0.8 * k, ex - f * ln * 0.25, ey - ln * 0.25, ex, ey + ln * 0.35 * k)
                ctx.set_source_rgb(*INK)
                ctx.set_line_width(sc * 0.06 + lw * 2)
                ctx.stroke_preserve()
                ctx.set_source_rgb(*_light(col, 0.08 * i))
                ctx.set_line_width(sc * 0.06)
                ctx.stroke()
            return
        ctx.new_path()
        if typ == "long":
            ctx.move_to(bx + nx * w, by + ny * w)
            ctx.line_to(tx + nx * w * 0.25, ty + ny * w * 0.25)
            ctx.line_to(tx - nx * w * 0.25, ty - ny * w * 0.25)
            ctx.line_to(bx - nx * w, by - ny * w)
        elif typ == "up":
            ctx.move_to(bx + nx * w, by + ny * w)
            ctx.curve_to(tx + nx * w * 0.6, ty + ny * w * 0.6, tx, ty, tx, ty)
            ctx.line_to(bx - nx * w, by - ny * w)
        else:       # fan: widens toward the end, notched feathers
            spread = 1.0 + 0.6 * st.get("wing_open", 0.0)
            ctx.move_to(bx + nx * w * 0.6, by + ny * w * 0.6)
            ctx.line_to(tx + nx * w * spread, ty + ny * w * spread)
            for i in range(1, 4):
                u = 1 - i / 3 * 2
                ctx.line_to(tx + dx * w * 0.15 * (i % 2) + nx * w * spread * u, ty + dy * w * 0.15 * (i % 2) + ny * w * spread * u)
            ctx.line_to(bx - nx * w * 0.6, by - ny * w * 0.6)
        ctx.close_path()
        self._ink(ctx, col, lw * 0.9)

    def _legs(self, ctx, J, P, lw, s):
        sp, sc, c = self.sp, self.scale, self.c
        lg = sp["legs"]
        col = c["legs"] if s == "l" else _dark(c["legs"], 0.8)
        h, k, ft = P(J[s + "_hip"]), P(J[s + "_knee"]), P(J[s + "_foot"])
        w = lg["w"] * sc
        f = self._facing
        for pas in (0, 1):
            ctx.new_path()
            ctx.move_to(*h)
            ctx.line_to(*k)
            ctx.line_to(*ft)
            ctx.set_source_rgb(*(INK if pas == 0 else col))
            ctx.set_line_width(w + (lw * 1.6 if pas == 0 else 0))
            ctx.stroke()
        toe = lg["len"] * 0.38 * sc
        if lg.get("webbed"):
            ctx.new_path()
            ctx.move_to(*ft)
            ctx.line_to(ft[0] + f * toe * 1.1, ft[1] + 0.5)
            ctx.line_to(ft[0] + f * toe * 0.4, ft[1] + 0.5)
            ctx.close_path()
            self._ink(ctx, col, lw * 0.6)
            return
        tucked = J[s + "_foot"][1] > 0.02 and J[s + "_foot"][1] < J[s + "_hip"][1] - 0.05 and J["body"][1] > 0.5
        for a, kk in ((0.0, 1.0), (0.35, 0.8), (math.pi - 0.2, 0.5)):
            if tucked:
                a += 1.1
            ex, ey = ft[0] + f * math.cos(a) * toe * kk, ft[1] + math.sin(a) * toe * kk * (0.3 if not tucked else 1)
            for pas in (0, 1):
                ctx.new_path()
                ctx.move_to(*ft)
                ctx.line_to(ex, ey)
                ctx.set_source_rgb(*(INK if pas == 0 else col))
                ctx.set_line_width(w * 0.7 + (lw * 1.4 if pas == 0 else 0))
                ctx.stroke()

    def _wing_shape(self, ctx, root, f, sc, st, far):
        """open wing seen from the side: the flap angle swings it above or below the back"""
        wg = self.sp["wing"]
        ln, wd = wg["len"] * sc, wg["w"] * sc
        fl = st["flap"] + (0.12 if far else 0.0)
        # flap > 0 = up. Foreshortening: the wing is seen edge-on mid-stroke, so its visible height varies
        vis = 0.4 + 0.6 * abs(math.sin(fl * 1.2 + (0.3 if far else 0)))
        dirx, diry = math.cos(fl * 1.25) * 0.35, -math.sin(fl * 1.25)
        sgn = 1 if diry <= 0 else -1
        wrist = (root[0] - f * ln * 0.12, root[1] + diry * ln * 0.45 * vis)
        tip = (root[0] - f * ln * 0.45 + f * dirx * ln * 0.3, root[1] + diry * ln * vis)
        rear = (root[0] - f * wd * 1.1, root[1] + sgn * wd * 0.12)
        ctx.new_path()
        ctx.move_to(root[0] + f * wd * 0.25, root[1])
        # leading edge bows forward, then sweeps back to the tip
        ctx.curve_to(root[0] + f * wd * 0.35, lerp(root[1], wrist[1], 0.5), wrist[0] + f * wd * 0.35, wrist[1], *wrist)
        ctx.curve_to(lerp(wrist[0], tip[0], 0.5) + f * wd * 0.1, lerp(wrist[1], tip[1], 0.5), tip[0], tip[1], *tip)
        n = 5 if wg.get("fingers") else 4
        prev = tip
        for i in range(n):
            u = (i + 1) / n
            px = lerp(tip[0], rear[0], u) - f * wd * 0.12 * math.sin(math.pi * u)
            py = lerp(tip[1], rear[1], u) + sgn * wd * 0.25 * math.sin(math.pi * u)
            # each trailing feather is a small scallop
            mx, my = (prev[0] + px) / 2 - f * wd * (0.18 if wg.get("fingers") and i < 3 else 0.09), (prev[1] + py) / 2 + sgn * wd * 0.12
            ctx.curve_to(mx, my, mx, my, px, py)
            prev = (px, py)
        ctx.close_path()
        return wrist, tip

    def _wing_open(self, ctx, J, P, st, lw, far):
        sc, c = self.scale, self.c
        f = self._facing
        root = P(J["wing_root"])
        if far:
            root = (root[0] + f * 0.02 * sc, root[1] - 0.02 * sc)
        wrist, tip = self._wing_shape(ctx, root, f, sc, st, far)
        col = _dark(c["base"], 0.78) if far else c["base"]
        ctx.set_source_rgb(*col)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(lw)
        ctx.stroke()
        if c["bars"] and not far:
            ctx.new_path()
            ctx.move_to(lerp(root[0], wrist[0], 0.3) - f * 0.06 * sc, lerp(root[1], wrist[1], 0.3))
            ctx.line_to(lerp(root[0], tip[0], 0.55) - f * 0.06 * sc, lerp(root[1], tip[1], 0.55))
            ctx.set_source_rgb(*c["bars"])
            ctx.set_line_width(0.04 * sc)
            ctx.stroke()

    def _wing_folded(self, ctx, J, P, st, lw):
        sp, sc, c = self.sp, self.scale, self.c
        wg = sp["wing"]
        f = self._facing
        rx, ry = P(J["wing_root"])
        tilt = J["tilt"]
        ln = sp["body"]["len"] * sc * (0.95 + 0.25 * min(1.0, wg["len"] / 0.7 - 0.6))
        wd = sp["body"]["r"] * sc * 0.95
        if sp["body"].get("upright", 0) > 0.8:     # owls: wing lies flat on the flank, inside the body outline
            ln, wd = ln * 0.74, wd * 0.78
            rx += f * sp["body"]["r"] * sc * 0.05
            ry += sp["body"]["r"] * sc * 0.3
        op = st.get("wing_open", 0.0)
        ctx.save()
        ctx.translate(rx, ry)
        ctx.rotate(-f * (tilt + 0.12 + op * 0.6))
        ctx.scale(f, 1)
        ctx.new_path()
        ctx.move_to(wd * 0.15, -wd * 0.3)
        ctx.curve_to(wd * 0.25, wd * 0.6, -ln * 0.45, wd * 0.65, -ln * 0.95, wd * 0.08)
        ctx.curve_to(-ln * 0.55, -wd * 0.25, -ln * 0.2, -wd * 0.45, wd * 0.15, -wd * 0.3)
        ctx.close_path()
        g = cairo.LinearGradient(0, -wd * 0.4, 0, wd * 0.6)
        g.add_color_stop_rgb(0, *_light(c["base"], 0.05))
        g.add_color_stop_rgb(1, *c["shade"])
        ctx.set_source(g)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(lw)
        ctx.stroke()
        if c["bars"]:
            ctx.new_path()
            ctx.move_to(-ln * 0.15, wd * 0.15)
            ctx.curve_to(-ln * 0.35, wd * 0.3, -ln * 0.55, wd * 0.25, -ln * 0.7, wd * 0.12)
            ctx.set_source_rgb(*c["bars"])
            ctx.set_line_width(0.035 * sc)
            ctx.stroke()
        # feather tips at the end of the folded wing
        ctx.new_path()
        for i in range(3):
            u = 0.55 + i * 0.12
            ctx.move_to(-ln * u, wd * (0.42 - i * 0.08))
            ctx.line_to(-ln * (u + 0.13), wd * (0.28 - i * 0.07))
        ctx.set_source_rgba(*INK, 0.55)
        ctx.set_line_width(lw * 0.5)
        ctx.stroke()
        ctx.restore()
