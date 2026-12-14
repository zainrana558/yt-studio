"""Stick-limb variant of the WW1 soldier (v4 of the stick limbs).

Keeps the full v5 soldier (head, face, helmet or hat, tunic, belt, pouches, patch, straps) from
rig_ww1.WW1Character and draws only the arms and legs in a stick style, built to sit with the body:

- limbs are bendy "noodle" curves through the elbow and knee, so a bend reads as a soft arc and
  never as a pin or a kink;
- the limb line has the same ink edge as the body outline, and is thick enough to belong to it;
- arms come out of a short flared sleeve with a cuff that moves with the arm;
- legs come out of flared WW1 breeches that narrow into the stick, then puttees, then real boots;
- hands are the soldier's mitten hands with a thumb, not plain balls.
Same rig, same motion.
"""
import math

import cairo

import rig2d as R
import rig_ww1 as W
from rig2d import lerp

INK = W.INK
LIMB_O = 0.038   # ink width of a stick limb (x scale)
LIMB_I = 0.024  # coloured core width


def _bez(p0, p1, p2, p3, t):
    u = 1 - t
    return (u * u * u * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0],
            u * u * u * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1])


def _noodle(a, j, b, n=20, push=(0.0, 0.0)):
    """Points along a soft curve from a to b that bends through the joint j.
    push shifts both handles sideways (rubber-hose bow and drag)."""
    c1 = (lerp(a[0], j[0], 0.88) + push[0] * 0.8, lerp(a[1], j[1], 0.88) + push[1] * 0.8)
    c2 = (lerp(b[0], j[0], 0.88) + push[0] * 1.2, lerp(b[1], j[1], 0.88) + push[1] * 1.2)
    return [_bez(a, c1, c2, b, i / n) for i in range(n + 1)]


def _tube(ctx, pts, w0, w1):
    """Fill a tapered tube along pts, width w0 at the start to w1 at the end, with round ends."""
    n = len(pts) - 1
    left, right = [], []
    for i, p in enumerate(pts):
        q0, q1 = pts[max(i - 1, 0)], pts[min(i + 1, n)]
        a = math.atan2(q1[1] - q0[1], q1[0] - q0[0])
        nx, ny = -math.sin(a), math.cos(a)
        w = lerp(w0, w1, i / n) * 0.5
        left.append((p[0] + nx * w, p[1] + ny * w))
        right.append((p[0] - nx * w, p[1] - ny * w))
    ctx.new_path()
    ctx.move_to(*left[0])
    for p in left[1:]:
        ctx.line_to(*p)
    for p in reversed(right):
        ctx.line_to(*p)
    ctx.close_path()
    ctx.new_sub_path()
    ctx.arc(pts[0][0], pts[0][1], w0 * 0.5, 0, 2 * math.pi)
    ctx.new_sub_path()
    ctx.arc(pts[-1][0], pts[-1][1], w1 * 0.5, 0, 2 * math.pi)
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    ctx.fill()


class StickWW1Character(W.WW1Character):
    stick_limbs = True
    neck_w = 0.036

    def _poly(self, ctx, pts, col, wdt):
        ctx.new_path()
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_source_rgb(*col)
        ctx.set_line_width(wdt)
        ctx.stroke()

    def _limb(self, ctx, pts, segs, sc, taper=0.75, wmul=1.0):
        """Tapered limb: ink tube along the whole limb, then coloured cores, so colour changes have no seams."""
        sc = sc * wmul
        edge = (LIMB_O - LIMB_I) * sc
        ctx.set_source_rgb(*INK)
        _tube(ctx, pts, LIMB_O * sc, LIMB_I * sc * taper + edge)
        n = len(pts) - 1
        for t0, t1, col in segs:
            i0, i1 = int(round(t0 * n)), int(round(t1 * n))
            ctx.set_source_rgb(*col)
            _tube(ctx, pts[i0:i1 + 1], lerp(LIMB_I, LIMB_I * taper, t0) * sc, lerp(LIMB_I, LIMB_I * taper, t1) * sc)

    def _draw_body(self, ctx, x, y, t, S, P, head_r, yaw, viseme, fog, ik):
        # remember what the limb drawers need: pose (for drag), facing and the body centre line
        self._P = P
        self._facing = 1 if math.sin(yaw) >= 0 else -1
        self._front = abs(math.sin(yaw)) < 0.5
        self._cx = x + S["hip"][0] * self.scale
        return super()._draw_body(ctx, x, y, t, S, P, head_r, yaw, viseme, fog, ik)

    def _arm_push(self, sh, el, wr, side):
        """Rubber-hose bow: follow the elbow's bend when there is one, otherwise bow gently away from
        the body; then add drag (the forearm trails the swing) from the pose's whip value."""
        L = math.dist(sh, wr) + 1e-6
        dx, dy = (wr[0] - sh[0]) / L, (wr[1] - sh[1]) / L
        px, py = -dy, dx
        dev = (el[0] - sh[0]) * px + (el[1] - sh[1]) * py      # elbow offset off the straight line
        if abs(dev) > 0.06 * L:
            sgn = 1 if dev > 0 else -1
        else:
            mx = (sh[0] + wr[0]) * 0.5
            if self._front and abs(mx - self._cx) > 0.02 * self.scale:
                out = 1 if mx > self._cx else -1
            else:
                out = -self._facing                              # elbow sits a little behind
            sgn = 1 if px * out > 0 else -1
            if abs(px) < 0.2:
                sgn = 1
        bow = (0.05 if abs(dev) > 0.06 * L else 0.14) * L * sgn
        whip = getattr(self, "_P", {}).get(f"{side}_whip", 0.0)
        bow += whip * L * (self._facing or 1)
        return (px * bow, py * bow)

    def _cuff(self, ctx, c, ang, rad, col, sc, lw):
        nx, ny = -math.sin(ang), math.cos(ang)
        ctx.new_path()
        ctx.move_to(c[0] - nx * rad, c[1] - ny * rad)
        ctx.line_to(c[0] + nx * rad, c[1] + ny * rad)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(0.017 * sc)
        ctx.stroke_preserve()
        ctx.set_source_rgb(*col)
        ctx.set_line_width(0.009 * sc)
        ctx.stroke()

    # ------------------------------------------------------------------ legs
    def _stick_leg(self, ctx, hp, kn, an, to, sc, lw):
        lk = self.look
        pants, pants_sh = W._rgb(lk, "pants"), W._rgb(lk, "pants_sh")
        puttee, boots = W._rgb(lk, "puttee"), W._rgb(lk, "boots")
        pts = _noodle(hp, kn, an)
        self._limb(ctx, pts, ((0.0, 0.56, pants), (0.56, 1.0, puttee)), sc, taper=0.82, wmul=1.32)
        # puttee wraps: a few faint diagonal ticks on the lower leg
        ctx.set_source_rgba(*INK, 0.35)
        ctx.set_line_width(0.0035 * sc)
        n = len(pts) - 1
        for f in (0.66, 0.75, 0.84, 0.92):
            i = int(f * n)
            p, q = pts[i], pts[min(i + 1, n)]
            a = math.atan2(q[1] - p[1], q[0] - p[0])
            nx, ny = -math.sin(a), math.cos(a)
            w_ = LIMB_I * 0.55 * sc
            ctx.move_to(p[0] - nx * w_, p[1] - ny * w_ + 0.004 * sc)
            ctx.line_to(p[0] + nx * w_, p[1] + ny * w_ - 0.004 * sc)
        ctx.stroke()
        # flared WW1 breeches at the thigh, narrowing into the stick
        th = pts[int(0.4 * n)]
        self._cap_soft(ctx, hp, th, 0.046 * sc, 0.016 * sc, pants, pants_sh, lw)
        # boot, sized to the body (same as the full soldier's)
        ang = math.atan2(to[1] - an[1], to[0] - an[0])
        heel = (an[0] - math.cos(ang) * 0.016 * sc, an[1] + 0.002 * sc)
        tip = (to[0] + math.cos(ang) * 0.012 * sc, to[1])
        self._cap_soft(ctx, heel, tip, 0.027 * sc, 0.023 * sc, boots, R.shade(boots, 0.55), lw)
        ctx.move_to(heel[0] - 0.02 * sc, heel[1] + 0.025 * sc)
        ctx.line_to(tip[0] + 0.022 * sc, tip[1] + 0.023 * sc)
        ctx.set_source_rgba(*INK, 0.6)
        ctx.set_line_width(lw * 0.5)
        ctx.stroke()

    # ------------------------------------------------------------------ arms
    def _stick_arm(self, ctx, sh, el, wr, sc, lw, chevrons, side="l"):
        lk = self.look
        shirt, shirt_sh = W._rgb(lk, "shirt"), W._rgb(lk, "shirt_sh")
        pts = _noodle(sh, el, wr, push=self._arm_push(sh, el, wr, side))
        n = len(pts) - 1
        ang_end = math.atan2(pts[n][1] - pts[n - 1][1], pts[n][0] - pts[n - 1][0])
        # mitten hand with a thumb, drawn first so the wrist line overlaps it
        hx, hy = wr[0] + math.cos(ang_end) * 0.027 * sc, wr[1] + math.sin(ang_end) * 0.027 * sc
        cs = math.cos(ang_end)
        tside = -1 if cs >= 0 else 1
        ta = ang_end + tside * 1.15
        tx, ty = wr[0] + math.cos(ta) * 0.024 * sc + math.cos(ang_end) * 0.016 * sc, \
            wr[1] + math.sin(ta) * 0.024 * sc + math.sin(ang_end) * 0.016 * sc
        box = (hx - 0.04 * sc, hy - 0.04 * sc, hx + 0.04 * sc, hy + 0.04 * sc)
        self._soft(ctx, lambda: self._path_ellipse(ctx, tx, ty, 0.016 * sc, 0.011 * sc, ta), W.SKIN, W.SKIN_SH,
                   lw * 0.75, box)
        self._soft(ctx, lambda: self._path_ellipse(ctx, hx, hy, 0.033 * sc, 0.026 * sc, ang_end), W.SKIN,
                   W.SKIN_SH, lw, box)
        # knuckle crease so the mitten reads as a fist, not a ball
        ka = ang_end - tside * 0.0
        kx0 = hx + math.cos(ang_end) * 0.012 * sc
        ky0 = hy + math.sin(ang_end) * 0.012 * sc
        nx_, ny_ = -math.sin(ang_end), math.cos(ang_end)
        ctx.new_path()
        ctx.move_to(kx0 - nx_ * 0.016 * sc, ky0 - ny_ * 0.016 * sc)
        ctx.curve_to(kx0 - nx_ * 0.004 * sc + math.cos(ang_end) * 0.005 * sc,
                     ky0 - ny_ * 0.004 * sc + math.sin(ang_end) * 0.005 * sc,
                     kx0 + nx_ * 0.004 * sc + math.cos(ang_end) * 0.005 * sc,
                     ky0 + ny_ * 0.004 * sc + math.sin(ang_end) * 0.005 * sc,
                     kx0 + nx_ * 0.016 * sc, ky0 + ny_ * 0.016 * sc)
        ctx.set_source_rgba(*INK, 0.45)
        ctx.set_line_width(lw * 0.45)
        ctx.stroke()
        self._limb(ctx, pts, ((0.0, 1.0, shirt),), sc, taper=0.72)
        # flared sleeve that follows the upper arm, ending in a darker cuff
        se = pts[int(0.3 * n)]
        s0 = pts[1]
        a_up = math.atan2(se[1] - s0[1], se[0] - s0[0])
        self._cap_soft(ctx, s0, se, 0.022 * sc, 0.0215 * sc, shirt, shirt_sh, lw)
        self._cuff(ctx, se, a_up, 0.0205 * sc, R.shade(shirt, 0.8), sc, lw)
        if chevrons:
            mx_, my_ = lerp(sh[0], se[0], 0.5), lerp(sh[1], se[1], 0.5)
            ctx.save()
            ctx.translate(mx_, my_)
            ctx.rotate(a_up - math.pi / 2)
            ctx.set_source_rgb(*R.hexrgb("#C8B47E"))
            ctx.set_line_width(0.005 * sc)
            for k in range(3):
                o = (k - 1) * 0.008 * sc
                ctx.move_to(-0.016 * sc, o - 0.006 * sc)
                ctx.line_to(0, o + 0.004 * sc)
                ctx.line_to(0.016 * sc, o - 0.006 * sc)
            ctx.stroke()
            ctx.restore()
