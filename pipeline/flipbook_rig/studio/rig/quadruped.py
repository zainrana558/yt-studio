"""
quadruped.py: the four-legged skeleton (first species: horse). A code-drawn side-view cartoon horse for the yt-studio flipbook (pycairo), drawn to sit
with the face-A riders (thick ink outline, soft cel shading, round eye with a heavy lid).

Units are the horse's withers height (1.0); scale = pixels per unit. Local frame: x forward, y up,
origin on the ground under the barrel. facing = +1 faces screen right, -1 faces left.

Gaits are phase-driven with real footfall order:
  walk    4-beat lateral (HL, FL, HR, FR), duty 0.62
  trot    2-beat diagonal pairs, duty 0.42
  gallop  4-beat transverse (HL, HR, FL, FR) then a moment of suspension, duty 0.36
Each leg's hoof slides back during stance at the body's own speed (stride = speed * duty * period),
so planted hooves stay put on the ground. The body rises and falls once per gallop stride, pitches
nose-down while the forelegs take the weight and nose-up as the hinds push; the neck and head bob
against it; mane and tail trail with speed and flutter.
"""
import math

import cairo

from rig2d import clamp, hexrgb, lerp

INK = hexrgb("#2B2624")


def _light(c, k):
    return tuple(v + (1 - v) * k for v in c)


def _dark(c, k):
    return tuple(v * k for v in c)


def _ss(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


BREEDS = {
    # heavy dark bay with white socks behind, a blaze and feathered fetlocks
    "bay": dict(coat="#6E4128", coat_sh="#3F2416", mane="#211714", hoof="#2E2622", sock=("hl", "hr"),
                blaze=True, dapple=False, feather=True, build=1.15, leg_w=1.18, neck_w=1.12,
                dish=0.0, tail_lift=0.0, eye_lid=0.42),
    # light dappled grey with a dished face, fine legs and a high tail
    "grey": dict(coat="#CFCBC2", coat_sh="#8F8A80", mane="#ECEAE4", hoof="#4A4440", sock=(),
                 blaze=False, dapple=True, feather=False, build=0.92, leg_w=0.86, neck_w=0.9,
                 dish=1.0, tail_lift=0.35, eye_lid=0.18),
}

GAITS = {
    "walk": dict(duty=0.62, off={"hl": 0.0, "fl": 0.25, "hr": 0.5, "fr": 0.75}, lift=0.1, bounce=0.012,
                 pitch=0.015, neck=0.06),
    "trot": dict(duty=0.42, off={"hl": 0.0, "fr": 0.0, "hr": 0.5, "fl": 0.5}, lift=0.16, bounce=0.03,
                 pitch=0.02, neck=0.04),
    "gallop": dict(duty=0.36, off={"hl": 0.0, "hr": 0.11, "fl": 0.36, "fr": 0.47}, lift=0.24, bounce=0.055,
                   pitch=0.09, neck=0.16),
}

HIP = (-0.38, 0.8)      # hind leg top (hidden in the haunch)
SHO = (0.37, 0.72)         # fore leg top (hidden in the shoulder)

# proportions of a species, in withers-height units; a new animal on this skeleton starts by changing these
SPECIES_DEFAULT = dict(body_len=0.84, hip=HIP, shoulder=SHO, neck_len=0.64, neck_angle=44.0, head_len=0.6,
                       head_angle=104.0, fore_leg=(0.2, 0.25, 0.2), hind_leg=(0.28, 0.32, 0.23), pastern=0.08,
                       saddle_h=0.985)


class Horse:
    def __init__(self, breed="bay", scale=300.0, seed=0, blanket="#8E2B26", blanket2="#C9A13B", species=None,
                 coat=None):
        """breed: a name in BREEDS, or pass coat= a dict with the same keys (from a library file).
        species: proportions overriding SPECIES_DEFAULT."""
        self.b = dict(BREEDS.get(breed, BREEDS["bay"]))
        if coat:
            self.b.update(coat)
            self.b["sock"] = tuple(self.b.get("sock", ()))
        self.sp = dict(SPECIES_DEFAULT)
        self.sp.update(species or {})
        self.breed = breed
        self.scale = scale
        self.seed = seed
        self.blanket = hexrgb(blanket)
        self.blanket2 = hexrgb(blanket2)
        import random
        rng = random.Random(seed * 7 + 3)
        self.dapples = [(rng.uniform(-0.6, 0.35), rng.uniform(0.6, 0.95), rng.uniform(0.025, 0.05))
                        for _ in range(26)]
        self.blinks = [b for b in (rng.uniform(0.5, 2) + i * rng.uniform(2.2, 4.0) for i in range(40))]

    # ---------------------------------------------------------------- gait -> pose
    def pose(self, gait, phase, speed, t, extra=None):
        """Body state for a gait at a cycle phase. speed in units/s (for stride length and hair drag).
        extra may override: pitch, bob, neck, head, rear (0..1), legs {leg: (dx, lift, fold)}."""
        ex = extra or {}
        out = {"legs": {}, "speed": speed, "t": t}
        if gait == "stand":
            g = GAITS["walk"]
            for k in ("hl", "hr", "fl", "fr"):
                out["legs"][k] = (0.0, 0.0, 0.0)
            out["pitch"], out["bob"] = 0.0, 0.004 * math.sin(t * 2.1)
            out["neck"] = 0.03 * math.sin(t * 1.3)
            out["head"] = 0.04 * math.sin(t * 0.9 + 1)
        else:
            g = GAITS[gait]
            period = {"walk": 1.1, "trot": 0.7, "gallop": 0.5}[gait]
            stride = max(0.05, speed * g["duty"] * period)
            for k, o in g["off"].items():
                p = (phase - o) % 1.0
                if p < g["duty"]:
                    s = p / g["duty"]
                    dx, lift, fold = stride * (0.5 - s), 0.0, 0.0
                else:
                    u = (p - g["duty"]) / (1 - g["duty"])
                    dx = stride * (-0.5 + _ss(u) * 1.02)
                    lift = g["lift"] * math.sin(math.pi * u) ** 1.3 * (1.0 if k[0] == "f" else 0.75)
                    fold = math.sin(math.pi * min(1.0, u * 1.15)) ** 0.8
                out["legs"][k] = (dx, lift, fold)
            ph = 2 * math.pi * phase
            if gait == "gallop":
                # highest in suspension (after the leading foreleg leaves), nose down on the forelegs
                out["bob"] = g["bounce"] * math.cos(ph - 2 * math.pi * 0.9)
                out["pitch"] = -g["pitch"] * math.sin(ph - 2 * math.pi * 0.2)
                out["neck"] = g["neck"] * math.sin(ph - 2 * math.pi * 0.45)
                out["head"] = 0.5 * g["neck"] * math.sin(ph - 2 * math.pi * 0.6)
            else:
                out["bob"] = g["bounce"] * math.cos(2 * ph)
                out["pitch"] = g["pitch"] * math.sin(2 * ph)
                out["neck"] = g["neck"] * math.sin(2 * ph + 0.6)
                out["head"] = 0.5 * g["neck"] * math.sin(2 * ph + 1.2)
        out["rear"] = 0.0
        out["ear"] = 0.0
        out["mouth"] = 0.0
        out["eye"] = 1.0
        out.update({k: v for k, v in ex.items() if k != "legs"})
        for k, v in ex.get("legs", {}).items():
            out["legs"][k] = v
        return out

    # ---------------------------------------------------------------- geometry
    def _xf(self, st):
        """local body point -> horse-space point, applying bob and pitch about the barrel centre;
        rear lifts the front about the hind hooves."""
        pitch = st.get("pitch", 0.0) + st.get("rear", 0.0) * 0.85
        bob = st.get("bob", 0.0)
        piv = (-0.4, 0.05) if st.get("rear", 0) > 0 else (0.0, 0.75)
        c, s = math.cos(pitch), math.sin(pitch)

        def f(p):
            x, y = p[0] - piv[0], p[1] - piv[1]
            return (piv[0] + x * c - y * s, piv[1] + x * s + y * c + bob)
        return f

    def _leg(self, top, hoof, fold, fore, lw):
        """joints from the leg top to the hoof: returns [top, mid, knee/hock, fetlock, hoof]."""
        hx, hy = hoof
        # pastern: from the hoof up and back toward the fetlock
        pa = self.sp["pastern"]
        fet = (hx - 0.03, hy + pa)
        # cannon: from the fetlock up to the knee (fore) / hock (hind); folds in swing
        l1, l2, cl = self.sp["fore_leg"] if fore else self.sp["hind_leg"]
        th = (1.6 * fold) if fore else (-0.2 - 1.0 * fold)
        kn = (fet[0] + cl * math.sin(th), fet[1] + cl * math.cos(th))
        # upper leg: two-bone IK from the top to the knee/hock
        dx, dy = kn[0] - top[0], kn[1] - top[1]
        d = clamp(math.hypot(dx, dy), 1e-3, (l1 + l2) * 0.999)
        base = math.atan2(dy, dx)
        cosA = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)
        bend = -1 if fore else 1       # fore: elbow bends back, hind: stifle bends forward
        a = base + bend * math.acos(cosA)
        mid = (top[0] + l1 * math.cos(a), top[1] + l1 * math.sin(a))
        kn = (top[0] + d * math.cos(base), top[1] + d * math.sin(base)) if d < math.hypot(dx, dy) - 1e-6 else kn
        return [top, mid, kn, fet, hoof]

    def solve(self, st):
        f = self._xf(st)
        legs = {}
        for k, (dx, lift, fold) in st["legs"].items():
            fore = k[0] == "f"
            topl = tuple(self.sp["shoulder"] if fore else self.sp["hip"])
            far = k[1] == ("l")    # left legs are the far side when facing right
            off = (0.03 if far else -0.0)
            top = f((topl[0] + off, topl[1]))
            if st.get("rear", 0) > 0.05 and fore:
                # forelegs paw the air while rearing
                hoof = (top[0] + 0.15 + dx, top[1] - 0.42 + lift)
            else:
                base_x = topl[0] + (-0.04 if fore else -0.03) + off
                hoof = (base_x + dx, max(0.0, lift))
            legs[k] = self._leg(top, hoof, fold, fore, 0)
        neck_base_top = f((0.3, 0.99))
        neck_base_bot = f((0.58, 0.8))
        na = math.radians(self.sp["neck_angle"]) + st.get("neck", 0.0) + st.get("rear", 0) * -0.3
        pitch = st.get("pitch", 0.0) + st.get("rear", 0.0) * 0.85
        a = na + pitch
        nl = self.sp["neck_len"]
        poll = (neck_base_top[0] + 0.12 + nl * math.cos(a), neck_base_top[1] + nl * math.sin(a))
        ha = a - math.radians(self.sp["head_angle"]) + st.get("head", 0.0)
        hl = self.sp["head_len"]
        muzzle = (poll[0] + hl * math.cos(ha), poll[1] + hl * math.sin(ha))
        return dict(f=f, legs=legs, nbt=neck_base_top, nbb=neck_base_bot, poll=poll, muzzle=muzzle,
                    ha=ha, na=a, pitch=pitch, saddle=f((0.0, self.sp["saddle_h"])), stir=f((0.04, 0.5)),
                    tail=f((-0.55, 0.93)))

    # ---------------------------------------------------------------- drawing
    def draw(self, ctx, x, y, facing, st, rein=None, shadow=True):
        """Draw with the ground point at (x, y). rein: rider hand position in screen space.
        Returns screen points: saddle, stir, bit, poll, eye, muzzle, chest, head, pitch."""
        b = self.b
        sc = self.scale
        G = self.solve(st)
        coat, coat_sh, mane = hexrgb(b["coat"]), hexrgb(b["coat_sh"]), hexrgb(b["mane"])
        white = hexrgb("#EEE9DF")
        leather = hexrgb("#4A2E1E")
        leather_l = hexrgb("#7A4E30")
        iron = hexrgb("#9EA1A3")
        t = st["t"]
        sp = st.get("speed", 0.0)
        drag = clamp(sp / 3.5)
        f = G["f"]
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(facing * sc, -sc)       # local units, y up, mirrored when facing left
        LW = 0.019                        # outline
        LI = 0.009                        # inner line

        def ink(w=LW, a=1.0):
            ctx.set_source_rgba(*INK, a)
            ctx.set_line_width(w)
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.stroke()

        def vgrad(y0, y1, base, shadow_, far=False):
            k = 0.7 if far else 1.0
            g = cairo.LinearGradient(0, y1, 0, y0)
            g.add_color_stop_rgb(0, *_dark(_light(base, 0.14), k))
            g.add_color_stop_rgb(0.5, *_dark(base, k))
            g.add_color_stop_rgb(1, *_dark(shadow_, k))
            return g

        # ---- soft ground shadow
        if shadow:
            ctx.save()
            ctx.translate(0.0, 0.0)
            ctx.scale(1.0, 0.07)
            g = cairo.RadialGradient(-0.02, 0, 0.1, -0.02, 0, 0.85)
            g.add_color_stop_rgba(0, 0, 0, 0, 0.32)
            g.add_color_stop_rgba(1, 0, 0, 0, 0.0)
            ctx.arc(-0.02, 0, 0.85, 0, 2 * math.pi)
            ctx.set_source(g)
            ctx.fill()
            ctx.restore()

        bw = b["build"]
        # ---------------------------------------------------------- body barrel
        def P(x_, y_):
            return f((x_ * self.sp["body_len"] + 0.03, 0.76 + (y_ - 0.76) * bw))

        def body_path(close_only=False):
            if not close_only:
                ctx.new_path()
            ctx.move_to(*P(0.32, 1.0))                                           # withers
            ctx.curve_to(*P(0.18, 0.97), *P(0.0, 0.93), *P(-0.18, 0.95))         # back, dips at the saddle
            ctx.curve_to(*P(-0.32, 0.98), *P(-0.5, 1.03), *P(-0.62, 0.97))       # loin to croup
            ctx.curve_to(*P(-0.72, 0.9), *P(-0.74, 0.74), *P(-0.66, 0.64))       # point of buttock
            ctx.curve_to(*P(-0.6, 0.56), *P(-0.5, 0.5), *P(-0.36, 0.53))         # gaskin / stifle
            ctx.curve_to(*P(-0.24, 0.55), *P(-0.12, 0.53), *P(0.05, 0.53))       # belly (tucks up to the flank)
            ctx.curve_to(*P(0.2, 0.53), *P(0.3, 0.52), *P(0.38, 0.55))           # girth
            ctx.curve_to(*P(0.46, 0.57), *P(0.56, 0.6), *P(0.6, 0.68))           # elbow to chest
            ctx.curve_to(*P(0.64, 0.74), *P(0.63, 0.8), *P(0.6, 0.84))           # point of shoulder
            ctx.curve_to(*P(0.52, 0.92), *P(0.42, 0.99), *P(0.32, 1.0))
            ctx.close_path()
        # ---------------------------------------------------------- legs
        def leg_draw(k, far):
            # draw the leg on its own layer, then erase whatever pokes out of the body near the leg top
            top = G["legs"][k][0]
            r = 0.26 if k[0] == "h" else 0.17
            ctx.push_group()
            leg_draw_(k, far)
            ctx.save()
            ctx.new_path()
            ctx.arc(top[0], top[1], r, 0, 2 * math.pi)
            ctx.clip()
            ctx.new_path()
            ctx.arc(top[0], top[1], r, 0, 2 * math.pi)
            body_path(close_only=True)
            ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
            ctx.clip()
            ctx.set_operator(cairo.OPERATOR_CLEAR)
            ctx.paint()
            ctx.restore()
            if not far:
                # fade the top of a near leg into the body so its shading does not show as a patch
                p1 = G["legs"][k][1]
                dl = math.hypot(p1[0] - top[0], p1[1] - top[1]) or 1
                fl_ = 0.75 * dl
                e_ = (top[0] + (p1[0] - top[0]) / dl * fl_, top[1] + (p1[1] - top[1]) / dl * fl_)
                g_ = cairo.LinearGradient(top[0], top[1], e_[0], e_[1])
                g_.add_color_stop_rgba(0, 0, 0, 0, 0.0)
                g_.add_color_stop_rgba(0.35, 0, 0, 0, 0.0)
                g_.add_color_stop_rgba(1, 0, 0, 0, 1.0)
                ctx.save()
                ctx.set_operator(cairo.OPERATOR_DEST_IN)
                ctx.set_source(g_)
                ctx.paint()
                ctx.restore()
            ctx.pop_group_to_source()
            ctx.paint()

        def leg_draw_(k, far):
            pts = G["legs"][k]
            fore = k[0] == "f"
            wk = b["leg_w"]
            if fore:
                widths = [0.095, 0.08, 0.055, 0.048, 0.04]
            else:
                widths = [0.16, 0.125, 0.058, 0.048, 0.04]
            widths = [w_ * wk for w_ in widths]
            base = _dark(coat, 0.68) if far else coat
            bsh = _dark(coat_sh, 0.68) if far else coat_sh
            sock = k in b["sock"]
            # smooth outline through offset points
            L, R = [], []
            for i, p in enumerate(pts):
                a = pts[max(0, i - 1)]
                c = pts[min(len(pts) - 1, i + 1)]
                d = (c[0] - a[0], c[1] - a[1])
                n = math.hypot(*d) or 1
                nx, ny = -d[1] / n, d[0] / n
                w = widths[i]
                # hock / knee point: push the back edge out a little at the joint
                bump = 0.0
                if i == 2:
                    bump = 0.02 if not fore else 0.008
                L.append((p[0] + nx * w, p[1] + ny * w))
                R.append((p[0] - nx * (w + bump), p[1] - ny * (w + bump)))

            def cr(seq, first=True):
                # Catmull-Rom curve through the points
                if first:
                    ctx.move_to(*seq[0])
                for i in range(len(seq) - 1):
                    p0 = seq[max(0, i - 1)]
                    p1, p2 = seq[i], seq[i + 1]
                    p3 = seq[min(len(seq) - 1, i + 2)]
                    ctx.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6,
                                 p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2)

            def path():
                ctx.new_path()
                cr(L)
                ctx.line_to(*R[-1])
                cr(R[::-1], first=False)
                ctx.close_path()
            path()
            if far:
                g = vgrad(0.0, 1.0, base, bsh)
            else:
                g = cairo.LinearGradient(0, pts[0][1] + 0.12, 0, 0.0)
                g.add_color_stop_rgb(0, *_light(coat, 0.1))
                g.add_color_stop_rgb(0.35, *coat)
                g.add_color_stop_rgb(0.62, *coat_sh)
                g.add_color_stop_rgb(1, *_dark(coat_sh, 0.85))
            ctx.set_source(g)
            ctx.fill_preserve()
            ctx.save()
            ctx.clip()
            gx0 = pts[2][0]
            g = cairo.LinearGradient(gx0 - 0.07, 0, gx0 + 0.07, 0)
            g.add_color_stop_rgba(0, 0, 0, 0, 0.3)
            g.add_color_stop_rgba(0.5, 0, 0, 0, 0.0)
            g.add_color_stop_rgba(1, 1, 1, 1, 0.08)
            ctx.set_source(g)
            ctx.paint()
            if sock:
                ctx.rectangle(-5, -1, 10, pts[3][1] + 1 + 0.09)
                ctx.set_source_rgb(*(_dark(white, 0.72) if far else white))
                ctx.fill()
            # tendon shadow down the back of the cannon
            ctx.move_to(R[2][0], R[2][1])
            ctx.line_to(R[3][0], R[3][1])
            ctx.set_source_rgba(0, 0, 0, 0.18)
            ctx.set_line_width(0.03)
            ctx.stroke()
            ctx.restore()
            if far:
                path()
                ink(LI * 1.7)
            else:
                # near legs sit over the body: the top blends into the shoulder/haunch
                ctx.new_path()
                cr(L[1:])
                ctx.line_to(*R[-1])
                cr(R[::-1][:-1], first=False)
                ink(LI * 1.7)
                ctx.new_path()
                ctx.move_to(*L[0])
                cr(L[:2], first=False)
                ctx.move_to(*R[0])
                cr([R[0], R[1]], first=False)
                ink(LI * 1.0, 0.4)
            # knee / hock and fetlock detail lines
            kx, ky = pts[2]
            ctx.new_path()
            if fore:
                ctx.arc(kx, ky, widths[2] * 0.9, -0.5, 0.9)
            else:
                ctx.arc(kx, ky, widths[2] * 1.2, 2.4, 3.9)
            ink(LI * 0.9, 0.55)
            fx, fy = pts[3]
            ctx.new_path()
            ctx.arc(fx, fy, widths[3] * 0.9, 2.6, 4.0)
            ink(LI * 0.8, 0.45)
            # chestnut (small dark callus on the inside of the forearm) on near forelegs
            if fore and not far:
                mx_, my_ = lerp(pts[1][0], pts[2][0], 0.45), lerp(pts[1][1], pts[2][1], 0.45)
                ctx.new_path()
                ctx.arc(mx_ - 0.025, my_, 0.012, 0, 2 * math.pi)
                ctx.set_source_rgba(*_dark(coat_sh, 0.6), 0.6)
                ctx.fill()
            # feathering: a soft rounded tuft over the back of the fetlock and coronet (heavy horse)
            if b["feather"]:
                fc = white if sock else _dark(coat_sh, 0.8)
                fc = _dark(fc, 0.72) if far else fc
                hx_, hy_ = pts[4]
                ctx.new_path()
                ctx.move_to(fx - 0.035, fy + 0.06)
                ctx.curve_to(fx - 0.1, fy + 0.0, hx_ - 0.1, hy_ + 0.05, hx_ - 0.075, hy_ + 0.005)
                ctx.curve_to(hx_ - 0.05, hy_ + 0.03, hx_ - 0.03, hy_ - 0.005, hx_ - 0.01, hy_ + 0.02)
                ctx.curve_to(hx_ + 0.01, hy_ - 0.0, hx_ + 0.04, hy_ + 0.01, hx_ + 0.05, hy_ + 0.025)
                ctx.curve_to(fx + 0.04, fy - 0.01, fx + 0.03, fy + 0.03, fx + 0.01, fy + 0.05)
                ctx.close_path()
                ctx.set_source_rgb(*fc)
                ctx.fill_preserve()
                ink(LI * 1.1)
                for j in range(3):
                    ctx.move_to(fx - 0.04 + 0.02 * j, fy + 0.0)
                    ctx.curve_to(fx - 0.05 + 0.02 * j, fy - 0.03, hx_ - 0.06 + 0.025 * j, hy_ + 0.05,
                                 hx_ - 0.06 + 0.03 * j, hy_ + 0.03)
                ink(LI * 0.5, 0.35)
            # hoof: wall with a darker band and a sole edge
            hx, hy = pts[4]
            ang = 0.4 * (math.atan2(pts[4][1] - pts[3][1], pts[4][0] - pts[3][0]) + math.pi / 2)
            ctx.save()
            ctx.translate(hx, hy)
            ctx.rotate(ang)
            hw = 0.048 * wk
            hcol = hexrgb(b["hoof"])
            hcol = _dark(hcol, 0.75) if far else hcol
            ctx.new_path()
            ctx.move_to(-hw * 0.85, 0.045)                 # coronet, back
            ctx.curve_to(-hw * 0.2, 0.055, hw * 0.4, 0.055, hw * 0.8, 0.045)   # coronet, front
            ctx.line_to(hw * 1.35, -0.04)                  # toe
            ctx.curve_to(hw * 0.5, -0.05, -hw * 0.6, -0.05, -hw * 1.05, -0.04)  # ground
            ctx.close_path()
            ctx.set_source_rgb(*hcol)
            ctx.fill_preserve()
            ink(LI * 1.4)
            ctx.move_to(-hw * 0.7, 0.03)
            ctx.curve_to(-hw * 0.1, 0.036, hw * 0.4, 0.036, hw * 0.8, 0.028)
            ctx.set_source_rgba(*_light(hcol, 0.35), 0.8)
            ctx.set_line_width(0.01)
            ctx.stroke()
            ctx.restore()

        leg_draw("hl", True)
        leg_draw("fl", True)

        # ---------------------------------------------------------- tail (behind the haunch)
        tr = G["tail"]
        lift = clamp(b["tail_lift"] + drag * 0.6 - st.get("rear", 0) * 0.4, 0, 0.95)
        wave = math.sin(t * 8.0) * (0.12 + 0.25 * drag)
        a0 = math.pi + 0.25 - 0.4 * lift                     # dock leaves backward, slightly up
        tl = (0.6 if b["tail_lift"] == 0 else 0.64) * (1 - 0.3 * drag)
        dock = (tr[0] + 0.14 * math.cos(a0), tr[1] + 0.14 * math.sin(a0) + 0.02)
        a1 = a0 + 1.3 * (1 - lift) + wave * 0.5               # hair falls down when slow, streams when fast
        mid = (dock[0] + tl * 0.45 * math.cos(a1), dock[1] + tl * 0.45 * math.sin(a1))
        a2 = a1 + 0.35 * (1 - lift) + wave
        end = (mid[0] + tl * 0.45 * math.cos(a2), mid[1] + tl * 0.45 * math.sin(a2))
        n1 = (-math.sin(a1), math.cos(a1))
        tw = 0.09

        q1 = (lerp(mid[0], end[0], 0.55), lerp(mid[1], end[1], 0.55))
        cl = [(tr[0] + 0.02, tr[1] - 0.0), dock, mid, q1, end]
        tws = [0.05, 0.065 - 0.012 * drag, 0.085 - 0.02 * drag, 0.075 - 0.02 * drag, 0.04]
        TL, TR = [], []
        for i, p in enumerate(cl):
            a_ = cl[max(0, i - 1)]
            c_ = cl[min(len(cl) - 1, i + 1)]
            dd = (c_[0] - a_[0], c_[1] - a_[1])
            nn = math.hypot(*dd) or 1
            nx_, ny_ = -dd[1] / nn, dd[0] / nn
            TL.append((p[0] + nx_ * tws[i], p[1] + ny_ * tws[i]))
            TR.append((p[0] - nx_ * tws[i], p[1] - ny_ * tws[i]))

        def crv(seq, first=True):
            if first:
                ctx.move_to(*seq[0])
            for i in range(len(seq) - 1):
                p0 = seq[max(0, i - 1)]
                p1, p2 = seq[i], seq[i + 1]
                p3 = seq[min(len(seq) - 1, i + 2)]
                ctx.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6,
                             p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2)

        def tail_path():
            ctx.new_path()
            crv(TL)
            # ragged split tip
            ex_, ey_ = end
            dx_, dy_ = math.cos(a2), math.sin(a2)
            for j in range(5):
                u = (j + 0.5) / 5.0
                px = lerp(TL[-1][0], TR[-1][0], u) + dx_ * (0.07 if j % 2 == 0 else 0.0)
                py = lerp(TL[-1][1], TR[-1][1], u) + dy_ * (0.07 if j % 2 == 0 else 0.0)
                ctx.line_to(px, py)
            ctx.line_to(*TR[-1])
            crv(TR[::-1], first=False)
            ctx.close_path()
        tail_path()
        g = cairo.LinearGradient(tr[0], tr[1], end[0], end[1])
        g.add_color_stop_rgb(0, *_dark(mane, 0.85))
        g.add_color_stop_rgb(1, *_light(mane, 0.15))
        ctx.set_source(g)
        ctx.fill_preserve()
        ink(LI * 1.5)
        ctx.save()
        tail_path()
        ctx.clip()
        for j in range(4):
            o = (j - 1.5) * 0.03
            ctx.move_to(dock[0] + n1[0] * o, dock[1] + n1[1] * o)
            ctx.curve_to(mid[0] + n1[0] * o * 1.5, mid[1] + n1[1] * o * 1.5,
                         mid[0] + n1[0] * o * 1.5, mid[1] + n1[1] * o * 1.5,
                         end[0] - n1[0] * (0.02 - o), end[1] - n1[1] * (0.02 - o))
        ink(LI * 0.6, 0.45)
        ctx.restore()


        # ---------------------------------------------------------- neck (drawn under the body's chest)
        nbt, nbb, poll = G["nbt"], G["nbb"], G["poll"]
        na = G["na"]
        ha = G["ha"]
        hl = self.sp["head_len"]
        ux, uy = math.cos(ha), math.sin(ha)            # poll -> muzzle
        vx, vy = -uy, ux                                # toward the face's front edge
        if vx < 0:
            vx, vy = -vx, -vy
        dish = b["dish"]

        def H(u, v):
            return (poll[0] + ux * u * hl + vx * v, poll[1] + uy * u * hl + vy * v)
        throat = H(0.12, -0.17)
        nw = 0.12 * b["neck_w"]
        crest_mid = (lerp(nbt[0], poll[0], 0.5) - nw * math.sin(na), lerp(nbt[1], poll[1], 0.5) + nw * math.cos(na))

        def neck_path():
            ctx.new_path()
            ctx.move_to(nbt[0] - 0.1, nbt[1] - 0.03)
            ctx.curve_to(nbt[0] + 0.02, nbt[1] + 0.06, crest_mid[0] - 0.08, crest_mid[1] - 0.02, *crest_mid)
            ctx.curve_to(crest_mid[0] + 0.08, crest_mid[1] + 0.03, poll[0] - 0.08, poll[1] + 0.02,
                         poll[0] + 0.02, poll[1] + 0.02)
            ctx.line_to(*throat)
            jug = (lerp(throat[0], nbb[0], 0.5) + 0.03 * math.sin(na), lerp(throat[1], nbb[1], 0.5) - 0.02)
            ctx.curve_to(throat[0] + 0.01, throat[1] - 0.08, jug[0] + 0.02, jug[1] + 0.04, *jug)
            ctx.curve_to(jug[0] - 0.02, jug[1] - 0.06, nbb[0] + 0.06, nbb[1] + 0.06, nbb[0] + 0.02, nbb[1] - 0.06)
            ctx.close_path()
        neck_path()
        ctx.set_source(vgrad(nbb[1] - 0.1, poll[1] + 0.1, coat, coat_sh))
        ctx.fill_preserve()
        ink()
        # neck muscle / jugular groove
        ctx.move_to(*H(0.05, -0.15))
        ctx.curve_to(lerp(throat[0], nbb[0], 0.4) - 0.02, lerp(throat[1], nbb[1], 0.4) + 0.02,
                     lerp(throat[0], nbb[0], 0.7), lerp(throat[1], nbb[1], 0.7) + 0.05,
                     nbb[0] - 0.08, nbb[1] + 0.04)
        ink(LI * 0.8, 0.35)

        body_path()
        ctx.set_source(vgrad(f((0, 0.5))[1], f((0, 1.02))[1], coat, coat_sh))
        ctx.fill_preserve()
        ctx.save()
        ctx.clip()
        if b["dapple"]:
            for (dx, dy, rr) in self.dapples:
                px, py = f((dx, dy))
                g = cairo.RadialGradient(px, py, rr * 0.3, px, py, rr)
                g.add_color_stop_rgba(0, *_dark(coat, 0.8), 0.0)
                g.add_color_stop_rgba(0.7, *_dark(coat, 0.8), 0.45)
                g.add_color_stop_rgba(1, *_dark(coat, 0.8), 0.0)
                ctx.set_source(g)
                ctx.arc(px, py, rr, 0, 2 * math.pi)
                ctx.fill()
        # rim light along the back, haunch highlight, belly and shoulder shadows
        for (cx_, cy_, rr, col, al) in ((-0.48, 0.86, 0.2, (1, 1, 1), 0.16), (0.42, 0.82, 0.16, (1, 1, 1), 0.1)):
            px, py = f((cx_, cy_))
            g = cairo.RadialGradient(px, py, 0, px, py, rr)
            g.add_color_stop_rgba(0, *col, al)
            g.add_color_stop_rgba(1, *col, 0.0)
            ctx.set_source(g)
            ctx.arc(px, py, rr, 0, 2 * math.pi)
            ctx.fill()
        g = cairo.LinearGradient(0, f((0, 0.5))[1], 0, f((0, 0.68))[1])
        g.add_color_stop_rgba(0, 0, 0, 0, 0.28)
        g.add_color_stop_rgba(1, 0, 0, 0, 0.0)
        ctx.set_source(g)
        ctx.paint()
        ctx.restore()
        body_path()
        ink()
        # anatomy lines: shoulder blade, elbow, ribs, flank fold, stifle, haunch
        lines = [
            ((0.34, 0.96), (0.45, 0.86), (0.5, 0.74), (0.46, 0.62)),     # shoulder blade front edge
            ((0.34, 0.6), (0.36, 0.66), (0.4, 0.68), (0.45, 0.66)),      # elbow
            ((-0.36, 0.56), (-0.33, 0.66), (-0.38, 0.76), (-0.48, 0.8)),  # stifle / flank fold
            ((-0.56, 0.96), (-0.48, 0.9), (-0.46, 0.8), (-0.5, 0.7)),    # haunch
        ]
        for (a, b1, c1, d1) in lines:
            ctx.move_to(*P(*a))
            ctx.curve_to(*P(*b1), *P(*c1), *P(*d1))
        ink(LI * 0.9, 0.4)
        for k in range(3):
            xx = 0.12 - k * 0.09
            ctx.move_to(*P(xx, 0.6))
            ctx.curve_to(*P(xx - 0.01, 0.64), *P(xx - 0.015, 0.67), *P(xx - 0.02, 0.69))
        ink(LI * 0.7, 0.18)

        # near legs over the body, their tops blend into the shoulder and haunch
        leg_draw("hr", False)
        leg_draw("fr", False)

        # ---------------------------------------------------------- breastplate strap
        ctx.move_to(*P(0.2, 0.92))
        ctx.curve_to(*P(0.4, 0.83), *P(0.55, 0.76), *P(0.6, 0.72))
        ctx.set_source_rgb(*leather)
        ctx.set_line_width(0.03)
        ctx.stroke()
        cp_ = P(0.6, 0.72)
        ctx.new_path()
        ctx.arc(cp_[0], cp_[1], 0.03, 0, 2 * math.pi)
        ctx.set_source_rgb(*self.blanket2)
        ctx.fill_preserve()
        ink(LI)

        # ---------------------------------------------------------- saddle cloth, girth, saddle
        sx, sy = G["saddle"]
        pc, ps = math.cos(G["pitch"]), math.sin(G["pitch"])

        def S(px, py):
            return (sx + px * pc - py * ps, sy + px * ps + py * pc)
        # cloth
        ctx.new_path()
        ctx.move_to(*S(-0.27, -0.0))
        ctx.curve_to(*S(-0.05, 0.02), *S(0.12, 0.02), *S(0.25, 0.01))
        ctx.curve_to(*S(0.28, -0.1), *S(0.28, -0.22), *S(0.24, -0.3))
        ctx.line_to(*S(-0.24, -0.31))
        ctx.curve_to(*S(-0.3, -0.22), *S(-0.3, -0.1), *S(-0.27, -0.0))
        ctx.close_path()
        ctx.set_source(vgrad(S(0, -0.31)[1], S(0, 0.02)[1], self.blanket, _dark(self.blanket, 0.6)))
        ctx.fill_preserve()
        ink(LI * 1.4)
        # trim band, corner device and tassels
        ctx.move_to(*S(-0.25, -0.26))
        ctx.line_to(*S(0.235, -0.255))
        ctx.set_source_rgb(*self.blanket2)
        ctx.set_line_width(0.026)
        ctx.stroke()
        for j in range(7):
            px, py = S(-0.22 + j * 0.073, -0.31)
            ctx.move_to(px, py)
            ctx.line_to(px - 0.005, py - 0.045 - 0.008 * math.sin(t * 9 + j))
        ctx.set_source_rgb(*_dark(self.blanket2, 0.85))
        ctx.set_line_width(0.012)
        ctx.stroke()
        cx_, cy_ = S(-0.17, -0.17)
        ctx.new_path()
        ctx.arc(cx_, cy_, 0.045, 0, 2 * math.pi)
        ctx.set_source_rgb(*self.blanket2)
        ctx.fill_preserve()
        ink(LI)
        ctx.new_path()
        ctx.arc(cx_, cy_, 0.02, 0, 2 * math.pi)
        ctx.set_source_rgb(*_dark(self.blanket, 0.8))
        ctx.fill()
        # girth with buckle
        g1, g2 = S(0.1, -0.05), P(0.2, 0.53)
        ctx.move_to(*g1)
        ctx.line_to(*g2)
        ctx.set_source_rgb(*leather)
        ctx.set_line_width(0.04)
        ctx.stroke()
        bx_, by_ = lerp(g1[0], g2[0], 0.55), lerp(g1[1], g2[1], 0.55)
        ctx.rectangle(bx_ - 0.025, by_ - 0.02, 0.05, 0.04)
        ctx.set_source_rgb(*iron)
        ctx.fill_preserve()
        ink(LI * 0.8)
        # saddle: skirt flap, seat with cantle and pommel, stitching
        ctx.new_path()
        ctx.move_to(*S(-0.12, -0.02))
        ctx.line_to(*S(0.14, -0.02))
        ctx.curve_to(*S(0.15, -0.1), *S(0.13, -0.18), *S(0.08, -0.2))
        ctx.line_to(*S(-0.08, -0.2))
        ctx.curve_to(*S(-0.13, -0.17), *S(-0.14, -0.08), *S(-0.12, -0.02))
        ctx.close_path()
        ctx.set_source_rgb(*_dark(leather_l, 0.9))
        ctx.fill_preserve()
        ink(LI * 1.2)
        ctx.new_path()
        ctx.move_to(*S(-0.21, 0.0))
        ctx.curve_to(*S(-0.24, 0.09), *S(-0.2, 0.13), *S(-0.15, 0.11))      # cantle
        ctx.curve_to(*S(-0.06, 0.03), *S(0.06, 0.03), *S(0.14, 0.07))       # seat
        ctx.curve_to(*S(0.17, 0.13), *S(0.22, 0.13), *S(0.21, 0.04))        # pommel
        ctx.curve_to(*S(0.2, -0.02), *S(0.1, -0.04), *S(0.0, -0.04))
        ctx.curve_to(*S(-0.1, -0.04), *S(-0.2, -0.03), *S(-0.21, 0.0))
        ctx.close_path()
        ctx.set_source(vgrad(S(0, -0.04)[1], S(0, 0.13)[1], leather_l, leather))
        ctx.fill_preserve()
        ink(LI * 1.3)
        ctx.move_to(*S(-0.15, 0.06))
        ctx.curve_to(*S(-0.06, 0.0), *S(0.06, 0.0), *S(0.15, 0.04))
        ctx.set_dash([0.012, 0.012])
        ink(LI * 0.6, 0.6)
        ctx.set_dash([])

        # ---------------------------------------------------------- head
        er = st.get("ear", 0.0)

        def ear(far):
            e0 = H(-0.02, 0.06 if far else 0.1)
            ang = na + 0.15 - er * 1.0 + (0.18 if far else 0.0)
            tip = (e0[0] + 0.17 * math.cos(ang), e0[1] + 0.17 * math.sin(ang))
            nx_, ny_ = -math.sin(ang), math.cos(ang)
            ctx.new_path()
            ctx.move_to(e0[0] + nx_ * 0.045, e0[1] + ny_ * 0.045)
            ctx.curve_to(e0[0] + nx_ * 0.06 + 0.1 * math.cos(ang), e0[1] + ny_ * 0.06 + 0.1 * math.sin(ang),
                         tip[0] + nx_ * 0.01, tip[1] + ny_ * 0.01, *tip)
            ctx.curve_to(tip[0] - nx_ * 0.02, tip[1] - ny_ * 0.02,
                         e0[0] - nx_ * 0.05 + 0.08 * math.cos(ang), e0[1] - ny_ * 0.05 + 0.08 * math.sin(ang),
                         e0[0] - nx_ * 0.04, e0[1] - ny_ * 0.04)
            ctx.close_path()
            ctx.set_source_rgb(*(_dark(coat, 0.65) if far else coat))
            ctx.fill_preserve()
            ink(LI * 1.3)
            if not far:
                ctx.move_to(e0[0] + 0.02 * math.cos(ang), e0[1] + 0.02 * math.sin(ang))
                ctx.line_to(tip[0] - 0.035 * math.cos(ang), tip[1] - 0.035 * math.sin(ang))
                ink(LI * 1.6, 0.35)

        def head_path():
            ctx.new_path()
            ctx.move_to(*H(-0.06, -0.12))                                            # throatlatch
            ctx.curve_to(*H(-0.12, 0.02), *H(-0.04, 0.13), *H(0.1, 0.135))           # poll to forehead
            ctx.curve_to(*H(0.32, 0.135 - 0.025 * dish), *H(0.55, 0.11 - 0.035 * dish), *H(0.8, 0.095))   # face
            ctx.curve_to(*H(0.95, 0.09), *H(1.04, 0.05), *H(1.04, -0.01))           # nose
            ctx.curve_to(*H(1.04, -0.07), *H(0.98, -0.1), *H(0.92, -0.1))           # upper lip
            ctx.curve_to(*H(0.9, -0.12), *H(0.84, -0.13), *H(0.8, -0.11))           # chin
            ctx.curve_to(*H(0.68, -0.1), *H(0.5, -0.15), *H(0.32, -0.21))           # jaw line
            ctx.curve_to(*H(0.18, -0.25), *H(0.02, -0.2), *H(-0.06, -0.12))         # round cheek
            ctx.close_path()
        ear(True)
        head_path()
        ctx.set_source(vgrad(H(0.5, -0.2)[1], H(0.2, 0.15)[1], coat, coat_sh))
        ctx.fill_preserve()
        ctx.save()
        ctx.clip()
        if b["blaze"]:
            ctx.new_path()
            ctx.move_to(*H(0.1, 0.11))
            ctx.curve_to(*H(0.3, 0.16), *H(0.7, 0.14), *H(1.06, 0.06))
            ctx.line_to(*H(1.06, -0.03))
            ctx.curve_to(*H(0.8, 0.07), *H(0.45, 0.075), *H(0.16, 0.06))
            ctx.close_path()
            ctx.set_source_rgb(*white)
            ctx.fill()
        g = cairo.RadialGradient(*H(0.98, -0.03), 0.01, *H(0.98, -0.03), 0.17)
        g.add_color_stop_rgba(0, *_dark(coat_sh, 0.55), 0.75)
        g.add_color_stop_rgba(1, *_dark(coat_sh, 0.55), 0.0)
        ctx.set_source(g)
        ctx.paint()
        g = cairo.RadialGradient(*H(0.18, -0.1), 0.01, *H(0.18, -0.1), 0.14)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.14)
        g.add_color_stop_rgba(1, 1, 1, 1, 0.0)
        ctx.set_source(g)
        ctx.paint()
        ctx.restore()
        head_path()
        ink()
        # cheek (jowl) line, eye bone, nostril, mouth
        ctx.move_to(*H(0.42, -0.19))
        ctx.curve_to(*H(0.3, -0.12), *H(0.18, -0.08), *H(0.08, -0.12))
        ink(LI * 0.9, 0.45)
        ctx.move_to(*H(0.12, 0.12))
        ctx.curve_to(*H(0.2, 0.15), *H(0.3, 0.13), *H(0.36, 0.1))
        ink(LI * 0.8, 0.35)
        flare = clamp(sp / 4.0) * 0.4 + st.get("mouth", 0.0) * 0.3
        nx_, ny_ = H(0.92, 0.035)
        ctx.new_path()
        ctx.move_to(*H(0.86, 0.05))
        ctx.curve_to(*H(0.9, 0.08 + 0.02 * flare), *H(0.97, 0.07), *H(0.96, 0.02))
        ctx.curve_to(*H(0.95, -0.0), *H(0.9, 0.0), *H(0.88, 0.02))
        ctx.set_source_rgb(*_dark(coat_sh, 0.35))
        ctx.fill_preserve()
        ink(LI * 0.9)
        mo = st.get("mouth", 0.0)
        ctx.move_to(*H(1.0, -0.075))
        ctx.curve_to(*H(0.93, -0.08 - 0.06 * mo), *H(0.86, -0.08 - 0.05 * mo), *H(0.8, -0.065))
        ink(LI * 1.1)
        # eye: round white eye, dot pupil, heavy lid (face-A family), lashes
        ex, ey = H(0.27, 0.01)
        er_ = 0.044
        ctx.new_path()
        ctx.arc(ex, ey, er_ * 1.3, 0, 2 * math.pi)
        ctx.set_source_rgba(*_dark(coat_sh, 0.6), 0.12)
        ctx.fill()
        ctx.new_path()
        ctx.arc(ex, ey, er_, 0, 2 * math.pi)
        ctx.set_source_rgb(0.97, 0.95, 0.92)
        ctx.fill_preserve()
        ctx.save()
        ctx.clip()
        look = st.get("look", 0.0)
        ctx.new_path()
        px_, py_ = ex + 0.014 * ux * (1 - look) - 0.02 * look * ux, ey + 0.014 * uy - 0.004
        ctx.arc(px_, py_, er_ * 0.55, 0, 2 * math.pi)
        ctx.set_source_rgb(*hexrgb("#2E2016"))
        ctx.fill()
        ctx.new_path()
        ctx.arc(px_, py_, er_ * 0.32, 0, 2 * math.pi)
        ctx.set_source_rgb(*INK)
        ctx.fill()
        ctx.new_path()
        ctx.arc(px_ - 0.012, py_ + 0.012, er_ * 0.15, 0, 2 * math.pi)
        ctx.set_source_rgb(1, 1, 1)
        ctx.fill()
        blink = 0.0
        for bt in self.blinks:
            d = t - bt
            if 0 <= d < 0.16:
                blink = 1 - abs(d - 0.08) / 0.08
        wide = clamp(st.get("eye", 1.0) - 1.0, 0, 1)
        lid = clamp(b["eye_lid"] * (1 - wide) + blink + st.get("squint", 0.0), 0, 1)
        top = (ex + vx * er_, ey + vy * er_)
        lyp = (ex + vx * er_ * (1 - 2 * lid), ey + vy * er_ * (1 - 2 * lid))
        if lid > 0.02:
            ctx.new_path()
            ctx.move_to(lyp[0] - ux * 0.1, lyp[1] - uy * 0.1)
            ctx.line_to(lyp[0] + ux * 0.1, lyp[1] + uy * 0.1)
            ctx.line_to(top[0] + ux * 0.1 + vx * 0.05, top[1] + uy * 0.1 + vy * 0.05)
            ctx.line_to(top[0] - ux * 0.1 + vx * 0.05, top[1] - uy * 0.1 + vy * 0.05)
            ctx.close_path()
            ctx.set_source_rgb(*_dark(coat, 0.95))
            ctx.fill()
        ctx.restore()
        ctx.new_path()
        ctx.arc(ex, ey, er_, 0, 2 * math.pi)
        ink(LI * 1.3)
        ctx.move_to(lyp[0] - ux * 0.055, lyp[1] - uy * 0.055)
        ctx.curve_to(lyp[0] - ux * 0.02 + vx * 0.008, lyp[1] - uy * 0.02 + vy * 0.008,
                     lyp[0] + ux * 0.02 + vx * 0.008, lyp[1] + uy * 0.02 + vy * 0.008,
                     lyp[0] + ux * 0.06, lyp[1] + uy * 0.06)
        ink(LI * 2.2)
        for j in range(3):
            bx0 = lyp[0] - ux * (0.04 - 0.02 * j)
            by0 = lyp[1] - uy * (0.04 - 0.02 * j)
            ctx.move_to(bx0, by0)
            ctx.line_to(bx0 - ux * 0.012 + vx * 0.022, by0 - uy * 0.012 + vy * 0.022)
        ink(LI * 0.9)

        # bridle: crownpiece, browband, cheekpiece, noseband, throatlatch, bit
        def strap(a, c, w=0.024, col=leather):
            ctx.move_to(*a)
            ctx.line_to(*c)
            ctx.set_source_rgb(*col)
            ctx.set_line_width(w)
            ctx.stroke()
        strap(H(0.0, 0.12), H(0.02, -0.16))                 # crownpiece/throatlatch
        strap(H(0.03, 0.13), H(0.11, 0.12), 0.026, self.blanket)   # browband in the rider's colour
        strap(H(0.06, 0.12), H(0.86, -0.06))                # cheekpiece
        strap(H(0.66, 0.1), H(0.7, -0.12), 0.03)            # noseband
        for (a, c) in ((H(0.0, 0.12), H(0.02, -0.16)), (H(0.06, 0.12), H(0.86, -0.06)), (H(0.66, 0.1), H(0.7, -0.12))):
            pass
        for k in (0.3, 0.55):
            px, py = lerp(H(0.06, 0.12)[0], H(0.86, -0.06)[0], k), lerp(H(0.06, 0.12)[1], H(0.86, -0.06)[1], k)
            ctx.new_path()
            ctx.arc(px, py, 0.009, 0, 2 * math.pi)
            ctx.set_source_rgb(*iron)
            ctx.fill()
        bit = H(0.88, -0.065)
        ctx.new_path()
        ctx.arc(bit[0], bit[1], 0.03, 0, 2 * math.pi)
        ctx.set_source_rgb(*iron)
        ctx.set_line_width(0.012)
        ctx.stroke()

        # ---------------------------------------------------------- mane: one flowing mass along the crest
        n = 10
        crest = []
        for j in range(n + 1):
            u = j / n
            a_ = (1 - u) ** 2
            px = (1 - u) ** 2 * (nbt[0] - 0.06) + 2 * u * (1 - u) * crest_mid[0] + u * u * (poll[0] - 0.01)
            py = (1 - u) ** 2 * (nbt[1] + 0.0) + 2 * u * (1 - u) * (crest_mid[1] + 0.03) + u * u * (poll[1] + 0.035)
            crest.append((px, py))
        tips = []
        for j, (px, py) in enumerate(crest):
            u = j / n
            back = math.radians(lerp(262, 178, drag)) + 0.25 * (1 - u)  # hangs down the neck side, streams back with speed
            fl = 0.12 * math.sin(t * 12 + j * 1.1) * (0.25 + drag)
            ln = (0.085 + 0.03 * math.sin(j * 2.3) + 0.07 * drag) * (0.8 + 0.4 * math.sin(math.pi * u))
            tips.append((px + ln * math.cos(back + fl), py + ln * math.sin(back + fl)))
        ctx.new_path()
        ctx.move_to(*crest[0])
        for p_ in crest[1:]:
            ctx.line_to(*p_)
        for j in range(n, -1, -1):
            tx_, ty_ = tips[j]
            if j < n:
                mx_ = (tips[j][0] + tips[j + 1][0]) / 2 + 0.02 * math.cos(na)
                my_ = (tips[j][1] + tips[j + 1][1]) / 2 + 0.02 * math.sin(na)
                ctx.line_to(mx_, my_)
            ctx.line_to(tx_, ty_)
        ctx.close_path()
        g = cairo.LinearGradient(crest[n // 2][0], crest[n // 2][1], tips[n // 2][0], tips[n // 2][1])
        g.add_color_stop_rgb(0, *_light(mane, 0.15))
        g.add_color_stop_rgb(1, *_dark(mane, 0.8))
        ctx.set_source(g)
        ctx.fill_preserve()
        ink(LI * 1.3)
        for j in range(1, n, 2):
            ctx.move_to(*crest[j])
            ctx.line_to(lerp(crest[j][0], tips[j][0], 0.85), lerp(crest[j][1], tips[j][1], 0.85))
        ink(LI * 0.6, 0.4)
        # forelock over the browband
        fl0 = H(0.02, 0.13)
        ctx.new_path()
        ctx.move_to(fl0[0] - 0.04, fl0[1] + 0.02)
        ctx.curve_to(*H(0.12, 0.22), *H(0.24, 0.2), *H(0.3, 0.12 + 0.03 * math.sin(t * 10) * drag))
        ctx.curve_to(*H(0.22, 0.13), *H(0.16, 0.12), *H(0.18, 0.06))
        ctx.curve_to(*H(0.1, 0.1), *H(0.06, 0.08), fl0[0] + 0.03, fl0[1] - 0.03)
        ctx.close_path()
        ctx.set_source_rgb(*mane)
        ctx.fill_preserve()
        ink(LI)
        ear(False)

        # ---------------------------------------------------------- stirrup leather (iron drawn by the rider pass)
        st_top = S(0.02, -0.04)
        stir = G["stir"]
        ctx.move_to(*st_top)
        ctx.line_to(stir[0], stir[1] + 0.06)
        ctx.set_source_rgb(*leather)
        ctx.set_line_width(0.024)
        ctx.stroke()
        ctx.restore()

        def to_screen(p):
            return (x + facing * p[0] * sc, y - p[1] * sc)
        bit_s = to_screen(bit)
        if rein is not None:
            ctx.save()
            ctx.move_to(*bit_s)
            mx_ = (bit_s[0] + rein[0]) / 2
            my_ = max(bit_s[1], rein[1]) + 0.04 * sc
            ctx.curve_to(mx_, my_, mx_, my_, rein[0], rein[1])
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(0.019 * sc)
            ctx.stroke_preserve()
            ctx.set_source_rgb(*leather_l)
            ctx.set_line_width(0.01 * sc)
            ctx.stroke()
            ctx.restore()
        return {"saddle": to_screen(G["saddle"]), "stir": to_screen(G["stir"]), "bit": bit_s,
                "poll": to_screen(poll), "eye": to_screen((ex, ey)), "muzzle": to_screen(G["muzzle"]),
                "chest": to_screen(f((0.6, 0.75))), "pitch": G["pitch"] * facing,
                "head": to_screen(H(0.5, 0.0)), "stir_top": to_screen(st_top)}

    def draw_stirrup(self, ctx, pt, facing):
        """the stirrup iron, drawn over the rider's foot"""
        sc = self.scale
        x, y = pt
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(sc, sc)
        ctx.new_path()
        ctx.move_to(-0.05, 0.0)
        ctx.curve_to(-0.055, -0.06, 0.055, -0.06, 0.05, 0.0)
        ctx.line_to(0.055, 0.015)
        ctx.line_to(-0.055, 0.015)
        ctx.close_path()
        ctx.set_source_rgba(*INK, 1)
        ctx.set_line_width(0.03)
        ctx.stroke_preserve()
        ctx.set_source_rgb(*hexrgb("#A6A9AB"))
        ctx.set_line_width(0.014)
        ctx.stroke()
        ctx.restore()

Quadruped = Horse
