"""
Toon look for the rig2d skeleton: a blend of the user's reference reel and the yt-studio CARTOON V2 cast.

From the reference reel: oversized round white head, thin ink "rubber-hose" arms and legs, small round white
hands, chunky boots, short rounded tunic with belt and pouch, puffy breeches, half-lidded eyes, freckles,
hair tufts poking out under a wide-brim hat.
From yt-studio (docs/style-bible.md, CastRig.tsx): espresso ink #221B24 outlines (never pure black),
flat cel shading (one darker shape lower-right, one highlight upper-left, no soft gradients on characters),
the locked palette (cobalt coat, cream, sand leather, saffron brass, coral blush), round white eyes with big
pupils and catchlights, big brown mustache, blush cheeks, cross strap of the hussar cast.

Motion, bones, IK and views are the same as rig2d.Character.
"""
import math

import cairo

import rig2d as R
from rig2d import clamp, hexrgb, lerp

INK = hexrgb("#221B24")
WHITE = hexrgb("#FBF8F2")
WHITE_SH = hexrgb("#D9D1C6")
MOUTH = hexrgb("#4A1A22")
CORAL = hexrgb("#F28482")

TOON_PROP = {"thigh": 0.16, "shin": 0.16, "spine": 0.22, "upper": 0.14, "fore": 0.135, "hip_w": 0.045,
             "sh_w": 0.07, "head_r": 0.19, "foot": 0.06, "head_follow": 0.65, "head_lift": 0.86}

HUSSAR = {
    "coat": "#2E5B9A", "coat_sh": "#1E4070", "pants": "#FFF4E4", "pants_sh": "#DECBB1",
    "boots": "#3A2A26", "leather": "#E3C08D", "leather_sh": "#BD9862", "brass": "#F4B942",
    "strap": "#FFF4E4", "hair": "#8A5A32", "mustache": True, "mustache_col": "#7A4B2A",
    "hat": "brim", "hat_col": "#2B2733", "hat_sh": "#1A1720", "band": "#D95D39",
    "lid": 0.28, "freckles": True, "prop": TOON_PROP,
}


def _rgb(lk, k):
    return hexrgb(lk[k])


class ToonCharacter(R.Character):
    def __init__(self, name, look=None, scale=430.0, seed=0):
        lk = dict(HUSSAR)
        lk.update(look or {})
        super().__init__(name, lk, scale=scale, seed=seed)

    # ------------------------------------------------------------------ primitives

    def _path_ellipse(self, ctx, cx, cy, rx, ry, rot=0.0):
        ctx.save()
        ctx.translate(cx, cy)
        ctx.rotate(rot)
        ctx.scale(max(rx, 1e-4), max(ry, 1e-4))
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()

    def _fill_stroke(self, ctx, col, lw):
        ctx.set_source_rgb(*col)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(lw)
        ctx.stroke()

    def _cel(self, ctx, path_fn, base, shadow, lw, dx, dy, hl=True):
        """Flat cel shading: shadow colour, lit shape shifted up-left on top, then outline."""
        ctx.save()
        path_fn()
        ctx.clip()
        path_fn()
        ctx.set_source_rgb(*shadow)
        ctx.fill()
        ctx.translate(-dx, -dy)
        path_fn()
        ctx.set_source_rgb(*base)
        ctx.fill()
        ctx.restore()
        path_fn()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(lw)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()

    def _capsule_path(self, ctx, a, b, w0, w1):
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

    def _hose(self, ctx, pts, w):
        """Ink rubber-hose limb through joints."""
        ctx.new_path()
        ctx.move_to(*pts[0])
        if len(pts) == 3:
            # soft bend: a curve through the elbow/knee
            (x0, y0), (x1, y1), (x2, y2) = pts
            ctx.curve_to(lerp(x0, x1, 0.75), lerp(y0, y1, 0.75), lerp(x2, x1, 0.75), lerp(y2, y1, 0.75), x2, y2)
        else:
            for p in pts[1:]:
                ctx.line_to(*p)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(w)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()

    # ------------------------------------------------------------------ body

    def _draw_body(self, ctx, x, y, t, S, P, head_r, yaw, viseme, fog, ik):
        lk = self.look
        sc = self.scale

        def scr(k):
            sx, sy, _ = S[k]
            return (x + sx * sc, y - sy * sc)

        pts = {k: scr(k) for k in S}
        for side, target in (ik or {}).items():
            sh, el = pts[f"{side}_sh"], pts[f"{side}_elbow"]
            if len(target) == 3:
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
            bend = 1 if dx >= 0 else -1
            a = base + bend * math.acos(cosA)
            pts[f"{side}_elbow"] = (sh[0] + l1 * math.cos(a), sh[1] + l1 * math.sin(a))
            pts[f"{side}_wrist"] = (sh[0] + d * math.cos(base), sh[1] + d * math.sin(base))

        lw = 0.0125 * sc            # hero outline (style bible: 6 px at hero framing)
        lw_in = 0.0075 * sc         # interior details
        hose = 0.024 * sc
        cy, sy = math.cos(yaw), math.sin(yaw)
        coat, coat_sh = _rgb(lk, "coat"), _rgb(lk, "coat_sh")
        pants, pants_sh = _rgb(lk, "pants"), _rgb(lk, "pants_sh")
        boots = _rgb(lk, "boots")
        leather, leather_sh = _rgb(lk, "leather"), _rgb(lk, "leather_sh")
        brass = _rgb(lk, "brass")
        facing = 1 if sy >= 0 else -1
        parts = []

        for side in ("l", "r"):
            dl = (S[f"{side}_hip"][2] + S[f"{side}_ankle"][2]) / 2

            def leg(side=side):
                hp, kn, an, to = (pts[f"{side}_{j}"] for j in ("hip", "knee", "ankle", "toe"))
                self._hose(ctx, [hp, kn, an], hose)
                # puffy breeches over the top of the thigh
                b_end = (lerp(hp[0], kn[0], 0.5), lerp(hp[1], kn[1], 0.5))
                self._cel(ctx, lambda: self._capsule_path(ctx, hp, b_end, 0.048 * sc, 0.036 * sc), pants, pants_sh,
                          lw, 0.012 * sc, 0.01 * sc)
                # chunky boot: heel at the ankle, toe forward
                ang = math.atan2(to[1] - an[1], to[0] - an[0])
                heel = (an[0] - math.cos(ang) * 0.012 * sc, an[1] - 0.004 * sc)
                tip = (to[0], to[1])
                self._cel(ctx, lambda: self._capsule_path(ctx, heel, tip, 0.036 * sc, 0.03 * sc), boots,
                          R.shade(boots, 0.7), lw, 0.006 * sc, 0.008 * sc)
                # boot shaft up the shin
                sh_top = (lerp(an[0], kn[0], 0.35), lerp(an[1], kn[1], 0.35))
                self._cel(ctx, lambda: self._capsule_path(ctx, sh_top, an, 0.026 * sc, 0.03 * sc), boots,
                          R.shade(boots, 0.7), lw, 0.006 * sc, 0.006 * sc)
            parts.append((dl - 0.001, leg))

            da = (S[f"{side}_sh"][2] + S[f"{side}_wrist"][2]) / 2

            def arm(side=side):
                sh, el, wr = pts[f"{side}_sh"], pts[f"{side}_elbow"], pts[f"{side}_wrist"]
                self._hose(ctx, [sh, el, wr], hose * 0.92)
                # short puffed sleeve cap in coat colour
                cap = (lerp(sh[0], el[0], 0.36), lerp(sh[1], el[1], 0.36))
                self._cel(ctx, lambda: self._capsule_path(ctx, sh, cap, 0.034 * sc, 0.027 * sc), coat, coat_sh, lw,
                          0.01 * sc, 0.008 * sc)
                # round white hand
                ang = math.atan2(wr[1] - el[1], wr[0] - el[0])
                hx, hy = wr[0] + math.cos(ang) * 0.016 * sc, wr[1] + math.sin(ang) * 0.016 * sc
                self._cel(ctx, lambda: self._path_ellipse(ctx, hx, hy, 0.036 * sc, 0.033 * sc, ang), WHITE, WHITE_SH,
                          lw, 0.008 * sc, 0.008 * sc)
            parts.append((da + 0.002, arm))

        def torso():
            hx_, hy_ = pts["hip"]
            nx_, ny_ = pts["neck"]
            L = math.dist((hx_, hy_), (nx_, ny_))
            ang = math.atan2(nx_ - hx_, -(ny_ - hy_))
            wt = sc * (0.085 * abs(cy) + 0.07 * abs(sy))
            wb = sc * (0.1 * abs(cy) + 0.085 * abs(sy))
            ctx.save()
            ctx.translate(hx_, hy_)
            ctx.rotate(ang)
            skirt = 0.075 * sc

            def tunic():
                ctx.new_path()
                ctx.move_to(-wt, -L * 0.92)
                ctx.curve_to(-wt * 1.25, -L * 0.45, -wb * 1.15, -L * 0.05, -wb, skirt)
                ctx.curve_to(-wb * 0.4, skirt + 0.025 * sc, wb * 0.4, skirt + 0.025 * sc, wb, skirt)
                ctx.curve_to(wb * 1.15, -L * 0.05, wt * 1.25, -L * 0.45, wt, -L * 0.92)
                ctx.curve_to(wt * 0.5, -L * 1.1, -wt * 0.5, -L * 1.1, -wt, -L * 0.92)
                ctx.close_path()
            self._cel(ctx, tunic, coat, coat_sh, lw, 0.03 * sc, 0.012 * sc)
            # details live on the front; slide them with the yaw so the body reads as turned
            front = cy > -0.25
            ox = facing * abs(sy) * wt * 0.45
            ctx.save()
            tunic()
            ctx.clip()
            if front:
                # cross strap (hussar cast)
                ctx.set_source_rgb(*_rgb(lk, "strap"))
                ctx.set_line_width(0.026 * sc)
                ctx.move_to(-wt * 0.9 * max(cy, 0.25) + ox, -L * 0.95)
                ctx.line_to(wb * 0.9 * max(cy, 0.25) + ox, -L * 0.02)
                ctx.stroke()
                ctx.set_source_rgb(*INK)
                ctx.set_line_width(lw_in * 0.6)
                ctx.move_to(-wt * 0.9 * max(cy, 0.25) + ox - 0.013 * sc, -L * 0.95)
                ctx.line_to(wb * 0.9 * max(cy, 0.25) + ox - 0.013 * sc, -L * 0.02)
                ctx.move_to(-wt * 0.9 * max(cy, 0.25) + ox + 0.013 * sc, -L * 0.95)
                ctx.line_to(wb * 0.9 * max(cy, 0.25) + ox + 0.013 * sc, -L * 0.02)
                ctx.stroke()
                # brass buttons
                for i in range(3):
                    bx = ox + 0.018 * sc * cy
                    self._path_ellipse(ctx, bx, -L * (0.22 + 0.22 * i), 0.011 * sc, 0.011 * sc)
                    self._fill_stroke(ctx, brass, lw_in * 0.5)
            # belt
            ctx.rectangle(-wb * 1.3, -L * 0.02, wb * 2.6, 0.034 * sc)
            self._fill_stroke(ctx, leather, lw_in)
            if front:
                ctx.rectangle(ox - 0.02 * sc, -L * 0.02 - 0.004 * sc, 0.04 * sc, 0.042 * sc)
                self._fill_stroke(ctx, brass, lw_in * 0.7)
            ctx.restore()
            # pouch on the near hip (reference reel)
            px = -facing * wb * 0.55 if abs(sy) > 0.3 else wb * 0.6
            ctx.rectangle(px - 0.03 * sc, 0.0, 0.06 * sc, 0.05 * sc)
            self._cel(ctx, lambda: (ctx.new_path(), ctx.rectangle(px - 0.03 * sc, 0.0, 0.06 * sc, 0.05 * sc)),
                      leather, leather_sh, lw_in, 0.008 * sc, 0.006 * sc)
            # collar
            ctx.new_path()
            ctx.move_to(-wt * 0.75, -L * 0.98)
            ctx.curve_to(-wt * 0.3, -L * 0.86, wt * 0.3, -L * 0.86, wt * 0.75, -L * 0.98)
            ctx.set_source_rgb(*coat_sh)
            ctx.set_line_width(0.02 * sc)
            ctx.stroke()
            ctx.restore()
        parts.append((0.0, torso))

        def head():
            self._draw_head(ctx, pts["head"], head_r * sc, yaw + P["head_yaw"], P, t, viseme, None, None, lw, None)
        parts.append((0.012, head))

        for _, fn in sorted(parts, key=lambda p: p[0]):
            fn()
        return pts

    # ------------------------------------------------------------------ head

    def _draw_head(self, ctx, c, r, yaw, P, t, viseme, skin, hair, lw, mix):
        lk = self.look
        cx, cy_ = c
        # cartoon cheat: the face never turns past ~60 degrees, so a side-on body still shows a 3/4 face
        fy = max(-1.05, min(1.05, yaw))
        cyaw, syaw = math.cos(fy), math.sin(fy)
        pitch = P["head_pitch"]
        hair = _rgb(lk, "hair")

        def sph(lon, lat):
            lat += pitch
            lat_v = math.sin(lon) * math.cos(lat)
            fwd = math.cos(lon) * math.cos(lat)
            up = math.sin(lat)
            return (lat_v * cyaw + fwd * syaw) * r, -up * r * 1.06, -lat_v * syaw + fwd * cyaw

        ctx.save()
        ctx.translate(cx, cy_)
        ctx.rotate(P["head_tilt"])
        lw_in = lw * 0.62

        def skull():
            self._path_ellipse(ctx, 0, 0, r, r * 1.06)
        self._cel(ctx, skull, WHITE, WHITE_SH, lw, 0.16 * r, 0.12 * r)
        # highlight stripe upper-left
        ctx.set_source_rgba(1, 1, 1, 0.75)
        ctx.set_line_width(0.07 * r)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.arc(0, 0, r * 0.8, math.pi * 1.08, math.pi * 1.32)
        ctx.stroke()

        vis = lambda d: d > 0.08  # noqa: E731

        # hair tufts under the brim: a few curled flicks on each side (reference reel)
        for side_lon in (1.0, -1.0):
            hx, hy, hd = sph(side_lon * 1.25, 0.5)
            if hd < -0.6:
                continue
            out = 1 if hx >= 0 else -1
            for j, (dx, dy, ln) in enumerate(((0.0, 0.0, 0.2), (0.07, 0.06, 0.16), (-0.06, 0.07, 0.14))):
                bx0, by0 = hx + dx * r * out, hy + dy * r
                ctx.new_path()
                ctx.move_to(bx0 - 0.05 * r * out, by0 - 0.04 * r)
                ctx.curve_to(bx0 + 0.05 * r * out, by0 - 0.02 * r, bx0 + (0.1 + ln) * r * out, by0 + 0.02 * r,
                             bx0 + (0.04 + ln) * r * out, by0 + (0.14 + 0.03 * j) * r)
                ctx.curve_to(bx0 + 0.02 * r * out, by0 + 0.06 * r, bx0 - 0.03 * r * out, by0 + 0.06 * r,
                             bx0 - 0.05 * r * out, by0 - 0.04 * r)
                ctx.close_path()
                self._fill_stroke(ctx, hair, lw_in)

        # eyes: round white sclera, big pupils + catchlight, heavy upper lid (reference), blink
        blink = self.blink_amount(t)
        eo = P["eyes_open"]
        lid = clamp(lk["lid"] * clamp(1 - (eo - 1) * 4) + max(0.0, 1 - eo) + blink, 0, 1)
        for i, lon in enumerate((0.4, -0.4)):
            ex, ey, ed = sph(lon, 0.1)
            if not vis(ed):
                continue
            k = clamp(ed, 0.2, 1.0)
            rx, ry = 0.235 * r * k, 0.26 * r
            # asymmetric: one eye a touch bigger (reference faces are never perfectly symmetric)
            if i == 1:
                rx *= 0.94
                ry *= 0.95
            self._path_ellipse(ctx, ex, ey, rx, ry)
            ctx.set_source_rgb(1, 1, 1)
            ctx.fill_preserve()
            ctx.save()
            ctx.clip()
            px = ex + (P["pupil_x"] * 0.35 + syaw * 0.3) * rx
            py = ey + P["pupil_y"] * 0.4 * ry + 0.04 * r
            self._path_ellipse(ctx, px, py, 0.125 * r * k, 0.135 * r)
            ctx.set_source_rgb(*INK)
            ctx.fill()
            self._path_ellipse(ctx, px - 0.035 * r * k, py - 0.04 * r, 0.03 * r * k, 0.03 * r)
            ctx.set_source_rgb(1, 1, 1)
            ctx.fill()
            self._path_ellipse(ctx, px + 0.03 * r * k, py + 0.03 * r, 0.014 * r * k, 0.014 * r)
            ctx.fill()
            # lid: skin-coloured cover from the top with an ink edge
            if lid > 0.02:
                ly = ey - ry + 2 * ry * lid
                ctx.rectangle(ex - rx * 1.2, ey - ry * 1.3, rx * 2.4, ly - (ey - ry * 1.3))
                ctx.set_source_rgb(*WHITE)
                ctx.fill()
                ctx.restore()
                ctx.save()
                self._path_ellipse(ctx, ex, ey, rx * 1.15, ry * 1.15)
                ctx.clip()
                ctx.move_to(ex - rx * 1.1, ly + 0.02 * r)
                ctx.curve_to(ex - rx * 0.4, ly - 0.03 * r, ex + rx * 0.4, ly - 0.03 * r, ex + rx * 1.1, ly + 0.02 * r)
                ctx.set_source_rgb(*INK)
                ctx.set_line_width(lw_in * 1.4)
                ctx.stroke()
            ctx.restore()
            self._path_ellipse(ctx, ex, ey, rx, ry * max(1 - lid, 0.0) if False else ry)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw_in)
            if lid < 0.97:
                ctx.stroke()
            else:
                ctx.new_path()
                ctx.move_to(ex - rx, ey + ry * 0.3)
                ctx.curve_to(ex - rx * 0.3, ey + ry * 0.55, ex + rx * 0.3, ey + ry * 0.55, ex + rx, ey + ry * 0.3)
                ctx.set_line_width(lw_in * 1.3)
                ctx.stroke()
            # brow: thick short ink stroke
            b = P["brow"] + (0.12 if i == 0 else -0.05)   # one brow sits a little higher
            inner = -1 if lon > 0 else 1
            bx0, by0, _ = sph(lon + inner * 0.14, 0.45)
            bx1, by1, _ = sph(lon - inner * 0.22, 0.47)
            by0 += -0.09 * b * r - (0.05 * r if b < 0 else 0) * -1
            by1 += -0.05 * b * r
            ctx.move_to(bx0, by0)
            ctx.line_to(bx1, by1)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(0.065 * r)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.stroke()

        # cheeks: coral blush + freckles
        for lon in (0.58, -0.58):
            fx, fy, fd = sph(lon * 1.12, -0.22)
            if not vis(fd):
                continue
            k = clamp(fd, 0.3, 1)
            self._path_ellipse(ctx, fx, fy, 0.13 * r * k, 0.075 * r)
            ctx.set_source_rgba(*CORAL, 0.5)
            ctx.fill()
            if lk.get("freckles"):
                ctx.set_source_rgb(*hexrgb("#B97A50"))
                for dx, dy in ((-0.05, -0.02), (0.03, -0.035), (0.0, 0.03)):
                    self._path_ellipse(ctx, fx + dx * r * k, fy + dy * r, 0.018 * r, 0.018 * r)
                    ctx.fill()

        # nose: small ink hook
        nx, ny, nd = sph(0.0, -0.13)
        if nd > -0.2:
            ctx.move_to(nx - 0.03 * r, ny - 0.04 * r)
            ctx.curve_to(nx + 0.06 * r * syaw + 0.05 * r, ny - 0.01 * r, nx + 0.06 * r * syaw + 0.04 * r,
                         ny + 0.06 * r, nx - 0.02 * r, ny + 0.05 * r)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw_in)
            ctx.stroke()

        # mouth
        mx, my, md = sph(0.04 * syaw, -0.5)
        if md > -0.15:
            k = clamp(md + 0.3, 0.35, 1.0)
            shapes = {"rest": (0.15, 0.0), "M": (0.12, 0.0), "small": (0.1, 0.07), "E": (0.17, 0.08),
                      "A": (0.15, 0.17), "O": (0.09, 0.13), "F": (0.13, 0.04)}
            w, h = shapes.get(viseme, shapes["rest"])
            w *= r * k
            h *= r
            if h < 0.01 * r:
                ctx.move_to(mx - w, my - 0.01 * r)
                ctx.curve_to(mx - w * 0.2, my + 0.05 * r, mx + w * 0.4, my + 0.03 * r, mx + w, my - 0.04 * r)
                ctx.set_source_rgb(*INK)
                ctx.set_line_width(lw_in * 1.2)
                ctx.stroke()
            else:
                def mpath():
                    ctx.new_path()
                    ctx.move_to(mx - w, my - h * 0.3)
                    ctx.curve_to(mx - w * 0.5, my - h * 0.45, mx + w * 0.5, my - h * 0.45, mx + w, my - h * 0.35)
                    ctx.curve_to(mx + w * 0.9, my + h * 1.1, mx - w * 0.9, my + h * 1.1, mx - w, my - h * 0.3)
                    ctx.close_path()
                mpath()
                ctx.set_source_rgb(*MOUTH)
                ctx.fill()
                ctx.save()
                mpath()
                ctx.clip()
                self._path_ellipse(ctx, mx + 0.1 * w, my + h * 0.85, w * 0.6, h * 0.45)
                ctx.set_source_rgb(*CORAL)
                ctx.fill()
                if viseme in ("E", "A", "F"):
                    # top teeth with the reference's little gap
                    ctx.set_source_rgb(1, 1, 1)
                    ctx.rectangle(mx - w, my - h * 0.6, w * 0.92, h * 0.55)
                    ctx.rectangle(mx + w * 0.02 - w * 0.0 + 0.02 * r, my - h * 0.6, w, h * 0.55)
                    ctx.fill()
                ctx.restore()
                mpath()
                ctx.set_source_rgb(*INK)
                ctx.set_line_width(lw_in)
                ctx.stroke()

        # mustache (studio cast hussar)
        if lk["mustache"]:
            mx2, my2, md2 = sph(0.0, -0.3)
            if md2 > -0.25:
                k = clamp(md2 + 0.3, 0.3, 1.0)
                mc = _rgb(lk, "mustache_col")
                for s in (1, -1):
                    ctx.save()
                    ctx.translate(mx2 + syaw * 0.06 * r, my2)
                    ctx.scale(k * s * (1.0 if s > 0 else 0.93), 1)
                    ctx.new_path()
                    ctx.move_to(0, -0.03 * r)
                    ctx.curve_to(0.2 * r, -0.13 * r, 0.36 * r, -0.02 * r, 0.47 * r, -0.13 * r)
                    ctx.curve_to(0.42 * r, 0.1 * r, 0.14 * r, 0.12 * r, 0, 0.06 * r)
                    ctx.close_path()
                    ctx.restore()
                    self._fill_stroke(ctx, mc, lw_in)

        # wide-brim hat (reference helmet silhouette, studio cast colours)
        hc, hsh = _rgb(lk, "hat_col"), _rgb(lk, "hat_sh")
        bx, by, _ = sph(0.0, 0.62)
        by = -0.8 * r
        brim_cx = bx * 0.25
        tilt_v = 0.24 + 0.12 * math.sin(-pitch)

        def brim():
            self._path_ellipse(ctx, brim_cx, by, 1.32 * r, tilt_v * r)
        self._cel(ctx, brim, hc, hsh, lw, 0.08 * r, -0.05 * r)

        def crown():
            ctx.new_path()
            w0, w1, hh = 0.86 * r, 0.7 * r, 0.62 * r
            ox = brim_cx * 0.6
            ctx.move_to(ox - w0, by)
            ctx.curve_to(ox - w0, by - hh * 0.6, ox - w1, by - hh, ox, by - hh)
            ctx.curve_to(ox + w1, by - hh, ox + w0, by - hh * 0.6, ox + w0, by)
            ctx.curve_to(ox + w0 * 0.5, by + 0.12 * r, ox - w0 * 0.5, by + 0.12 * r, ox - w0, by)
            ctx.close_path()
        self._cel(ctx, crown, hc, hsh, lw, 0.14 * r, 0.04 * r)
        # hat band
        ctx.save()
        crown()
        ctx.clip()
        ctx.new_path()
        ctx.move_to(-r, by - 0.08 * r)
        ctx.curve_to(-0.4 * r, by + 0.02 * r, 0.4 * r, by + 0.02 * r, r, by - 0.08 * r)
        ctx.set_source_rgb(*_rgb(lk, "band"))
        ctx.set_line_width(0.13 * r)
        ctx.stroke()
        ctx.restore()
        # crown highlight
        ctx.set_source_rgba(1, 1, 1, 0.22)
        ctx.set_line_width(0.06 * r)
        ctx.arc(brim_cx * 0.6, by - 0.05 * r, 0.6 * r, math.pi * 1.15, math.pi * 1.4)
        ctx.stroke()
        ctx.restore()
