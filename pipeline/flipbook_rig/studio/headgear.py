"""
headgear.py: hair, beards and hats for the biped, registered into parts.py's REGISTRY.

The head is drawn as a sphere seen from the side angle `yaw`. Hair and beards are regions on that sphere
(a "shell"): a boundary drawn in longitude/latitude, projected, with the part that turns away from the camera
cut off and the cut closed along the head's outline. That keeps a beard hugging the jaw in profile instead of
collapsing to a wedge, and lets one hair function make crops, bobs, curls and afros from a few numbers.

Slots used here (see parts.py for the rest):
  hair          on top of the skull, after the face (new slot; biped.py draws it before the helmet)
  hair_back     behind the skull (long hair, ponytail, bun)
  facial_hair   beards (drawn under the face features) and stubble
  helmet        any headwear: caps, hats, hoods, turbans, crowns, helmets ("<name>.back" draws behind the head)

Units: r = head radius in pixels. lon 0 = straight ahead, +pi/2 = the character's left, lat +pi/2 = top.
"""
import math

import cairo

import parts as PT
import rig2d as R
from parts import INK, fillink, light, part
from rig2d import clamp, lerp

TAU = 2 * math.pi


# ============================================================================ sphere shells
def _hk(ch):
    lk = ch.look
    return lk.get("head_w", 1.0), lk.get("head_h", 1.0) * 1.05


def shell_points(ch, hd, loop, rad=1.05, via="top", drop=None):
    """Project a closed (lon, lat) loop on a sphere of radius `rad` (head radii) and return screen points of
    its visible part. Where the loop goes round the back, it is closed along the head outline: over the top
    (via="top"), under the chin (via="bottom") or with a straight cut (via="chord").
    `drop(i)` may add a screen-space downward offset per loop point (beards that hang)."""
    hw, hh = _hk(ch)
    r = hd.r
    n = len(loop)

    def P(lon, lat, dy=0.0):
        x, y, d = hd.sph(lon, lat)
        return (x * rad * hw, y * rad * hh + dy), d

    proj = []
    for i, (lon, lat) in enumerate(loop):
        dy = drop(i) if drop else 0.0
        p, d = P(lon, lat, dy)
        proj.append((p, d, dy))
    vis = [d >= 0.0 for _, d, _ in proj]
    if not any(vis):
        return []
    start = vis.index(True)
    out = []
    exit_pt = None

    def theta(p):
        return math.atan2(-p[1] / (rad * r * hh * 1.04), p[0] / (rad * r * hw))

    def rimpt(a):
        return (rad * r * hw * math.cos(a), -rad * r * hh * 1.04 * math.sin(a))

    def rim(p0, p1):
        a0, a1 = theta(p0), theta(p1)
        if via == "chord":
            return []
        if via == "jaw":
            # shortest way round the outline, carrying the gap between the loop points and the outline
            # (hanging drop) smoothly from one end to the other, so a beard keeps its jaw on the far side
            sweep = (a1 - a0 + math.pi) % TAU - math.pi
            k = max(2, int(abs(sweep) / 0.1))
            q0, q1 = rimpt(a0), rimpt(a1)
            o0 = (p0[0] - q0[0], p0[1] - q0[1])
            o1 = (p1[0] - q1[0], p1[1] - q1[1])
            res = []
            for j in range(1, k):
                f = j / k
                q = rimpt(a0 + sweep * f)
                res.append((q[0] + lerp(o0[0], o1[0], f), q[1] + lerp(o0[1], o1[1], f)))
            return res
        target = math.pi / 2 if via == "top" else -math.pi / 2
        dccw = (a1 - a0) % TAU
        through = ((target - a0) % TAU) <= dccw
        sweep = dccw if through else -(TAU - dccw)
        k = max(2, int(abs(sweep) / 0.12))
        return [(rad * r * hw * math.cos(a0 + sweep * j / k), -rad * r * hh * 1.04 * math.sin(a0 + sweep * j / k))
                for j in range(1, k)]

    for s in range(n):
        i = (start + s) % n
        j = (i + 1) % n
        (pa, da, ya), (pb, db, yb) = proj[i], proj[j]
        if vis[i]:
            out.append(pa)
        if vis[i] != vis[j]:
            f = da / (da - db)
            (la, ta), (lb, tb) = loop[i], loop[j]
            if abs(lb - la) > math.pi:            # the loop wraps at +-pi
                lb += TAU if la > lb else -TAU
            c, _ = P(lerp(la, lb, f), lerp(ta, tb, f), lerp(ya, yb, f))
            if vis[i]:
                out.append(c)
                exit_pt = c
            else:
                if exit_pt is not None:
                    out.extend(rim(exit_pt, c))
                out.append(c)
    return out


def hairline(front, side, back, ear=0.0, scallop=0.0, k=9, power=1.2, phase=0.0, side_lon=1.35):
    """latitude of a hair edge as a function of longitude (front at lon 0, back at +-pi).
    The edge stays at the front value across the forehead and only drops to the side value near the ear
    (side_lon), so long hair frames the face instead of covering the cheeks."""
    def f(lon):
        a = abs(lon)
        if a <= side_lon:
            u = (a / side_lon) ** 2
            u = u * u * (3 - 2 * u)
            lat = front + (side - front) * u
        else:
            u = (a - side_lon) / (math.pi - side_lon)
            u = u * u * (3 - 2 * u)
            lat = side + (back - side) * u
        if ear:
            lat += ear * math.exp(-((abs(lon) - 1.62) / 0.28) ** 2)      # lift over the ears
        if scallop:
            lat += scallop * math.sin(k * lon + phase)
        return lat
    return f


def _path(ctx, pts):
    ctx.new_path()
    if not pts:
        return
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _bbox(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def _fill_soft(ch, ctx, pts, base, shadow, lw):
    if len(pts) < 3:
        return
    ch._soft(ctx, lambda: _path(ctx, pts), base, shadow, lw, _bbox(pts))


def _strands(ctx, hd, ch, pts, col, n=7, curl=0.0):
    """a few lighter strand strokes inside a hair shape"""
    if len(pts) < 3:
        return
    x0, y0, x1, y1 = _bbox(pts)
    ctx.save()
    _path(ctx, pts)
    ctx.clip()
    ctx.set_source_rgba(*light(col, 0.4), 0.55)
    ctx.set_line_width(hd.lw_in * 0.55)
    for i in range(n):
        u = (i + 0.5) / n
        x = lerp(x0, x1, u)
        ctx.move_to(x, y0 + (y1 - y0) * 0.08)
        ctx.curve_to(x + (curl + 0.06) * hd.r, lerp(y0, y1, 0.35), x - 0.04 * hd.r, lerp(y0, y1, 0.6),
                     x + 0.02 * hd.r, lerp(y0, y1, 0.85))
    ctx.stroke()
    ctx.restore()


def _loop_from(fn, n=72):
    return [(-math.pi + TAU * i / n, fn(-math.pi + TAU * i / n)) for i in range(n)]


def _cap_loop(fn, n=72):
    """hair region = everything above the edge fn(lon): walk the edge once round"""
    return _loop_from(fn, n)


# ============================================================================ hair (on the skull)
HAIR = {
    #           front  side  back   ear   scallop  rad   strands
    "crop":     (0.62, 0.30, -0.15, 0.10, 0.00, 1.035, 6),
    "short":    (0.50, 0.10, -0.40, 0.18, 0.00, 1.05, 7),
    "fringe":   (0.30, 0.05, -0.45, 0.20, 0.025, 1.06, 9),
    "swept":    (0.48, 0.05, -0.45, 0.18, 0.00, 1.07, 8),
    "curly":    (0.48, 0.05, -0.40, 0.15, 0.05, 1.10, 0),
    "bob":      (0.32, -0.55, -0.65, 0.00, 0.02, 1.10, 9),
    "long":     (0.45, -0.75, -0.95, 0.00, 0.02, 1.08, 9),
    "afro":     (0.45, -0.20, -0.60, 0.00, 0.07, 1.42, 0),
    "balding":  (2.00, 0.05, -0.35, 0.10, 0.00, 1.04, 4),
    "shaved":   (0.55, 0.10, -0.30, 0.15, 0.00, 1.012, 0),
}


def _hair(style):
    front, side, back, ear, scal, rad, nstr = HAIR[style]

    def draw(ch, ctx, hd, opt):
        hair, hair_sh = ch.col("hair"), ch.col("hair_sh")
        if style == "shaved":
            hair = R.shade(light(hair, 0.0), 1.0)
        f = hairline(opt.get("front", front), opt.get("side", side), opt.get("back", back), ear=ear,
                     scallop=scal, k=opt.get("k", 11 if style != "afro" else 13))
        if style == "balding":
            # a fringe of hair round the sides and back only: a band between two edges
            top = hairline(1.0, 0.42, 0.35, ear=0.0)
            loop_top = [(lon, top(lon)) for lon, _ in _loop_from(f)]
            pts = shell_points(ch, hd, _band(f, top), rad=rad, via="chord")
        else:
            pts = shell_points(ch, hd, _cap_loop(f), rad=opt.get("rad", rad), via="top")
        if style == "shaved":
            ctx.save()
            _path(ctx, pts)
            ctx.set_source_rgba(*hair, 0.35)
            ctx.fill()
            ctx.restore()
            return
        _fill_soft(ch, ctx, pts, light(hair, 0.08), hair_sh, hd.lw)
        if nstr:
            _strands(ctx, hd, ch, pts, hair, nstr, curl=0.03 if style == "swept" else 0.0)
        if style in ("curly", "afro"):
            _curls(ctx, hd, pts, hair)
        if style == "swept" and hd.sph(0, 0.5)[2] > 0:
            # a swoop of fringe over the brow toward the character's right
            x0, y0, _ = hd.sph(-0.5, 0.48)
            x1, y1, _ = hd.sph(0.55, 0.62)
            hw, hh = _hk(ch)
            ctx.new_path()
            ctx.move_to(x0 * hw, y0 * hh)
            ctx.curve_to(lerp(x0, x1, 0.3) * hw, y0 * hh + 0.12 * hd.r, lerp(x0, x1, 0.8) * hw, y1 * hh + 0.06 * hd.r,
                         x1 * hw * 1.05, y1 * hh - 0.05 * hd.r)
            ctx.curve_to(lerp(x0, x1, 0.6) * hw, y1 * hh - 0.1 * hd.r, x0 * hw, y0 * hh - 0.18 * hd.r,
                         x0 * hw, y0 * hh)
            fillink(ctx, light(hair, 0.06), hd.lw_in)
    return draw


def _band(lower, upper, n=64):
    lo = [(-math.pi + TAU * i / n, lower(-math.pi + TAU * i / n)) for i in range(n + 1)]
    up = [(math.pi - TAU * i / n, upper(math.pi - TAU * i / n)) for i in range(n + 1)]
    return lo + up


def _curls(ctx, hd, pts, hair):
    x0, y0, x1, y1 = _bbox(pts)
    ctx.save()
    _path(ctx, pts)
    ctx.clip()
    ctx.set_source_rgba(*R.shade(hair, 0.55), 0.7)
    ctx.set_line_width(hd.lw_in * 0.6)
    step = 0.17 * hd.r
    yy, row = y0 + step * 0.6, 0
    while yy < y1:
        xx = x0 + (step * 0.5 if row % 2 else 0)
        while xx < x1:
            ctx.new_sub_path()
            ctx.arc(xx, yy, step * 0.32, 0.4, 3.6)
            xx += step
        yy += step * 0.8
        row += 1
    ctx.stroke()
    ctx.restore()


for _name in HAIR:
    part("hair", _name)(_hair(_name))


@part("hair", "topknot")
def topknot(ch, ctx, hd, opt):
    _hair("short")(ch, ctx, hd, dict(opt, front=0.55))
    x, y, _ = hd.sph(0.0, 1.2)
    hw, hh = _hk(ch)
    ctx.new_path()
    ctx.arc(x * hw, y * hh - 0.2 * hd.r, 0.22 * hd.r, 0, TAU)
    ch._soft(ctx, lambda: (ctx.new_path(), ctx.arc(x * hw, y * hh - 0.2 * hd.r, 0.22 * hd.r, 0, TAU)),
             ch.col("hair"), ch.col("hair_sh"), hd.lw_in * 1.3,
             (x - 0.25 * hd.r, y - 0.45 * hd.r, x + 0.25 * hd.r, y))


@part("hair", "spiky")
def spiky(ch, ctx, hd, opt):
    hair, hair_sh = ch.col("hair"), ch.col("hair_sh")
    f = hairline(0.45, 0.1, -0.35, ear=0.15)
    pts = shell_points(ch, hd, _cap_loop(f), rad=1.05, via="top")
    if not pts:
        return
    x0, y0, x1, y1 = _bbox(pts)
    spikes = []
    n = 7
    for i in range(n + 1):
        a = math.pi * (0.05 + 0.9 * i / n)
        bx, by = (x0 + x1) / 2 + math.cos(a) * (x1 - x0) * 0.5, y0 + (1 - math.sin(a)) * (y1 - y0) * 0.35
        spikes.append((bx, by))
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.new_sub_path()
    for i in range(len(spikes) - 1):
        a, b = spikes[i], spikes[i + 1]
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        nx, ny = mx - (x0 + x1) / 2, my - (y0 + y1) / 2 - 0.25 * hd.r
        d = math.hypot(nx, ny) + 1e-6
        ctx.move_to(a[0], a[1] + 0.12 * hd.r)
        ctx.line_to(mx + nx / d * 0.28 * hd.r, my + ny / d * 0.28 * hd.r)
        ctx.line_to(b[0], b[1] + 0.12 * hd.r)
        ctx.close_path()
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    ctx.set_source_rgb(*light(hair, 0.06))
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(hd.lw)
    ctx.stroke()
    _fill_soft(ch, ctx, pts, light(hair, 0.06), hair_sh, 0.0)


# ============================================================================ hair behind the head
@part("hair_back", "long_back")
def long_back(ch, ctx, hd, opt):
    r, back, drag, t = hd.r, hd.back, ch.drag(), hd.t
    hair, hair_sh = ch.col("hair"), ch.col("hair_sh")
    ln = opt.get("length", 1.0)
    hw, hh = _hk(ch)
    sway = math.sin(t * 5.0) * 0.05 * r
    side = abs(hd.syaw)
    # a curtain whose width follows the view: full width from the front/back, narrow at the nape in profile
    w = lerp(1.05, 0.75, side) * r * hw
    cx = back * side * 0.35 * r
    bottom = (0.45 + 0.5 * ln) * r
    trail = back * side * drag * 0.7 * r
    pts = [(cx - w, -0.2 * r), (cx - w * 1.05 + trail * 0.4, bottom * 0.6), (cx - w * 0.9 + trail + sway, bottom),
           (cx + w * 0.9 + trail + sway, bottom), (cx + w * 1.05 + trail * 0.4, bottom * 0.6), (cx + w, -0.2 * r)]
    ctx.new_path()
    ctx.move_to(*pts[0])
    ctx.curve_to(pts[0][0], pts[1][1] * 0.4, pts[1][0], pts[1][1] * 0.7, pts[2][0], pts[2][1])
    for k in range(6):            # wavy tips
        u = (k + 1) / 6
        ctx.line_to(lerp(pts[2][0], pts[3][0], u - 1 / 12), bottom + 0.07 * r)
        ctx.line_to(lerp(pts[2][0], pts[3][0], u), bottom - (0.02 * r if k < 5 else 0))
    ctx.curve_to(pts[4][0], pts[4][1] * 0.7, pts[5][0], pts[4][1] * 0.4, pts[5][0], pts[5][1])
    ctx.close_path()
    g = cairo.LinearGradient(0, -0.2 * r, 0, bottom)
    g.add_color_stop_rgb(0, *hair_sh)
    g.add_color_stop_rgb(1, *R.shade(hair, 0.85))
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(hd.lw)
    ctx.stroke()


@part("hair_back", "ponytail")
def ponytail(ch, ctx, hd, opt):
    r, back, drag, t = hd.r, hd.back, ch.drag(), hd.t
    hair, hair_sh = ch.col("hair"), ch.col("hair_sh")
    side = abs(hd.syaw)
    sway = math.sin(t * 6.5) * 0.1 * r
    root = (back * (0.75 * side + 0.0) * r, -0.35 * r)
    ln = opt.get("length", 1.2) * r
    tip = (root[0] + back * (0.25 + 1.0 * drag) * ln + sway, root[1] + (1.0 - 0.8 * drag) * ln)
    mid = (lerp(root[0], tip[0], 0.5) + back * 0.25 * r, lerp(root[1], tip[1], 0.45))
    nx, ny = 0.16 * r, 0.0
    ctx.new_path()
    ctx.move_to(root[0] - nx, root[1])
    ctx.curve_to(mid[0] - nx * 1.4, mid[1], tip[0] - 0.05 * r, tip[1] - 0.2 * r, tip[0], tip[1])
    ctx.curve_to(tip[0] + 0.05 * r, tip[1] - 0.2 * r, mid[0] + nx * 1.4, mid[1], root[0] + nx, root[1])
    ctx.close_path()
    fillink(ctx, light(hair, 0.05), hd.lw * 0.9)
    ctx.new_path()
    ctx.arc(root[0], root[1] + 0.05 * r, 0.07 * r, 0, TAU)
    fillink(ctx, ch.col(opt.get("tie", "sash")) if "sash" in ch.look else hair_sh, hd.lw_in)


@part("hair_back", "bun")
def bun(ch, ctx, hd, opt):
    r, back = hd.r, hd.back
    side = abs(hd.syaw)
    hw, hh = _hk(ch)
    x, y = back * (0.85 * side) * r * hw, (-0.55 + 0.25 * side) * r
    ch._soft(ctx, lambda: (ctx.new_path(), ctx.arc(x, y, 0.32 * r, 0, TAU)), light(ch.col("hair"), 0.06),
             ch.col("hair_sh"), hd.lw, (x - 0.32 * r, y - 0.32 * r, x + 0.32 * r, y + 0.32 * r))


# ============================================================================ beards
def _beard_region(lat_top_c, lat_top_s, lat_bot, width=1.35, length=1.0, n=24, cheek_lat=-0.42, back_lat=-0.5):
    """loop: upper edge across the cheeks (ear to ear), then the lower edge back (with a drop per point)"""
    up, lo, drops = [], [], []
    for i in range(n + 1):
        u = -1 + 2 * i / n
        lon = u * width
        # cheek line: fairly level from the sideburn to the corner of the mouth, then a dip under the mouth
        a = abs(lon)
        cheek = lerp(lat_top_s, cheek_lat, clamp((width - a) / (width - 0.55), 0, 1) ** 0.7)
        m = clamp(1 - a / 0.6, 0, 1)
        m = m * m * (3 - 2 * m)
        lat = lerp(cheek, lat_top_c, m)
        up.append((lon, lat))
        drops.append(0.0)
    for i in range(n + 1):
        u = 1 - 2 * i / n
        lon = u * width
        lat = lerp(lat_bot, back_lat, abs(u) ** 2.4)
        lo.append((lon, lat))
        drops.append(length * (1 - abs(u) ** 1.6))
    return up + lo, drops


def _beard(lat_top_c=-0.84, lat_top_s=0.42, lat_bot=-1.38, width=1.95, length=0.3, rad=1.03, jag=True, cheek=-0.42):
    def draw(ch, ctx, hd, opt):
        r, t = hd.r, hd.t
        hair, hair_sh = ch.col(opt.get("color", "hair")), ch.col(opt.get("shadow", "hair_sh"))
        ln = opt.get("length", length)
        loop, drops = _beard_region(lat_top_c, lat_top_s, lat_bot, width, 1.0, cheek_lat=opt.get("cheek", cheek))
        sway = math.sin(t * 6.0) * 0.015 * r
        n = len(loop) // 2

        def drop(i):
            d = drops[i] * ln * r
            if jag and i >= n and d > 0.02 * r:
                d += (0.035 if i % 2 else -0.01) * r
            return d
        pts = shell_points(ch, hd, loop, rad=rad, via="jaw", drop=drop)
        if len(pts) < 3:
            return
        # the chin juts a little toward the facing side, and the tip sways
        pts = [(p[0] + hd.syaw * 0.06 * r * clamp((p[1] - 0.6 * r) / r, 0, 1) + sway * clamp(p[1] / r - 0.6, 0, 1),
                p[1]) for p in pts]
        _fill_soft(ch, ctx, pts, light(hair, 0.1), hair_sh, hd.lw * 0.9)
        _strands(ctx, hd, ch, pts, hair, 6)
    return draw


part("facial_hair", "full_beard")(_beard(cheek=-0.52))
part("facial_hair", "short_beard")(_beard(lat_top_c=-0.9, lat_top_s=0.4, lat_bot=-1.3, length=0.1, jag=False))
part("facial_hair", "long_beard")(_beard(lat_top_c=-0.82, lat_top_s=0.3, length=0.95, cheek=-0.56))
part("facial_hair", "chinstrap")(_beard(lat_top_c=-1.05, lat_top_s=0.4, lat_bot=-1.3, width=1.9, length=0.05,
                                        jag=False))


@part("facial_hair", "stubble")
def stubble(ch, ctx, hd, opt):
    # a light shadow along the jaw and chin only (a big region read as a pale bandage on light skin)
    loop, _ = _beard_region(-1.0, -0.62, -1.15, 1.45, 0.0, cheek_lat=-0.8, back_lat=-0.8)
    pts = shell_points(ch, hd, loop, rad=1.0, via="jaw")
    if len(pts) < 3:
        return
    h = ch.col("hair")
    sk = ch.col("skin") if "skin" in ch.look else h
    mixc = tuple(0.55 * a + 0.45 * b * 0.6 for a, b in zip(h, sk))   # darker than the skin, never lighter
    ctx.save()
    _path(ctx, pts)
    ctx.set_source_rgba(*mixc, 0.3)
    ctx.fill()
    ctx.restore()


# ============================================================================ hats and helmets
def _ell(ctx, cx, cy, rx, ry):
    ctx.new_path()
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(max(rx, 1e-3), max(ry, 1e-3))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _crown(ctx, ox, by, w0, w1, hh, round_top=0.35, bulge=0.0):
    """a hat crown: base width w0 at y=by, top width w1 at by-hh, rounded top"""
    ctx.new_path()
    ctx.move_to(ox - w0, by)
    ctx.curve_to(ox - w0 - bulge, by - hh * 0.5, ox - w1, by - hh * (1 - round_top * 0.5), ox - w1 * 0.7, by - hh)
    ctx.curve_to(ox - w1 * 0.3, by - hh * (1 + round_top * 0.25), ox + w1 * 0.3, by - hh * (1 + round_top * 0.25),
                 ox + w1 * 0.7, by - hh)
    ctx.curve_to(ox + w1, by - hh * (1 - round_top * 0.5), ox + w0 + bulge, by - hh * 0.5, ox + w0, by)
    ctx.curve_to(ox + w0 * 0.5, by + 0.08 * w0, ox - w0 * 0.5, by + 0.08 * w0, ox - w0, by)
    ctx.close_path()


def _hatcol(ch, opt, k="hat_col"):
    return ch.col(opt.get("col", k)), ch.col(opt.get("col_sh", "hat_sh" if k == "hat_col" else k + "_sh"))


def _band_strip(ctx, ch, ox, by, w, h, col, lw):
    ctx.new_path()
    ctx.move_to(ox - w, by - h)
    ctx.curve_to(ox - w * 0.5, by - h + 0.05 * w, ox + w * 0.5, by - h + 0.05 * w, ox + w, by - h)
    ctx.line_to(ox + w, by)
    ctx.curve_to(ox + w * 0.5, by + 0.07 * w, ox - w * 0.5, by + 0.07 * w, ox - w, by)
    ctx.close_path()
    fillink(ctx, col, lw)


def brimmed(ch, ctx, hd, opt, brim_w, brim_t, w0, w1, hh, by=-0.42, round_top=0.35, band=None, bulge=0.0,
            brim_up=0.0, dent=False):
    r = hd.r
    hw = ch.look.get("head_w", 1.0)
    col, sh = _hatcol(ch, opt)
    ox = hd.brim_cx * 0.5
    byy = by * r
    bx = hd.brim_cx
    W0, W1, H = w0 * r * hw, w1 * r * hw, hh * r
    box = (ox - brim_w * r, byy - H, ox + brim_w * r, byy + 0.2 * r)
    if brim_w:
        def brim():
            ctx.new_path()
            bw, bt = brim_w * r * hw, brim_t * r
            ctx.move_to(bx - bw, byy - brim_up * r)
            ctx.curve_to(bx - bw, byy + bt * 1.4, bx + bw, byy + bt * 1.4, bx + bw, byy - brim_up * r)
            ctx.curve_to(bx + bw * 0.6, byy - bt * 0.9, bx - bw * 0.6, byy - bt * 0.9, bx - bw, byy - brim_up * r)
            ctx.close_path()
        ch._soft(ctx, brim, col, sh, hd.lw, box)
    ch._soft(ctx, lambda: _crown(ctx, ox, byy, W0, W1, H, round_top, bulge * r), col, sh, hd.lw, box)
    if dent:
        ctx.new_path()
        ctx.move_to(ox - W1 * 0.5, byy - H * 0.98)
        ctx.curve_to(ox - W1 * 0.2, byy - H * 0.75, ox + W1 * 0.2, byy - H * 0.75, ox + W1 * 0.5, byy - H * 0.98)
        ctx.set_source_rgba(*INK, 0.6)
        ctx.set_line_width(hd.lw_in)
        ctx.stroke()
    if band:
        _band_strip(ctx, ch, ox, byy - 0.01 * r, W0 * 1.01, 0.16 * r, ch.col(band), hd.lw_in)
    return ox - 0.3 * r, byy - H


@part("helmet", "bowler")
def bowler(ch, ctx, hd, opt):
    return brimmed(ch, ctx, hd, opt, 1.22, 0.16, 0.92, 0.85, 0.78, round_top=0.9, band=opt.get("band"), brim_up=0.08)


@part("helmet", "top_hat")
def top_hat(ch, ctx, hd, opt):
    return brimmed(ch, ctx, hd, opt, 1.25, 0.15, 0.82, 0.9, 1.5, round_top=0.05, band=opt.get("band", "sash"),
                   brim_up=0.06)


@part("helmet", "wide_brim")
def wide_brim(ch, ctx, hd, opt):
    """cowboy / slouch / pilgrim hat; opt flat=True for a pilgrim's flat crown"""
    flat = opt.get("flat", False)
    return brimmed(ch, ctx, hd, opt, 1.75, 0.22, 0.88, 0.7 if not flat else 0.82, 0.95 if not flat else 1.05,
                   round_top=0.25 if not flat else 0.0, band=opt.get("band"), brim_up=0.18 if not flat else 0.0,
                   dent=not flat)


@part("helmet", "straw_hat")
def straw_hat(ch, ctx, hd, opt):
    r = hd.r
    out = brimmed(ch, ctx, hd, dict(opt, col=opt.get("col", "straw"), col_sh=opt.get("col_sh", "straw_sh")),
                  1.9, 0.18, 0.85, 0.6, 0.7, round_top=0.5, band=opt.get("band", "sash"))
    # weave
    ctx.set_source_rgba(*INK, 0.25)
    ctx.set_line_width(hd.lw_in * 0.4)
    bx, by = hd.brim_cx, -0.42 * r
    for k in range(1, 4):
        _ell(ctx, bx, by + 0.03 * r, (0.85 + k * 0.28) * r, (0.08 + k * 0.03) * r)
        ctx.stroke()
    return out


@part("helmet", "coolie_hat")
def coolie_hat(ch, ctx, hd, opt):
    """conical straw hat"""
    r = hd.r
    col, sh = ch.col(opt.get("col", "straw")), ch.col(opt.get("col_sh", "straw_sh"))
    bx, by = hd.brim_cx, -0.4 * r
    tip = (bx * 0.4, by - 1.05 * r)

    def cone():
        ctx.new_path()
        ctx.move_to(bx - 2.0 * r, by + 0.12 * r)
        ctx.line_to(*tip)
        ctx.line_to(bx + 2.0 * r, by + 0.12 * r)
        ctx.curve_to(bx + 1.0 * r, by + 0.32 * r, bx - 1.0 * r, by + 0.32 * r, bx - 2.0 * r, by + 0.12 * r)
        ctx.close_path()
    ch._soft(ctx, cone, col, sh, hd.lw, (bx - 2 * r, tip[1], bx + 2 * r, by + 0.3 * r))
    ctx.set_source_rgba(*INK, 0.3)
    ctx.set_line_width(hd.lw_in * 0.5)
    for k in range(-4, 5):
        ctx.move_to(*tip)
        ctx.line_to(bx + k * 0.45 * r, by + 0.2 * r + (0.1 - abs(k) * 0.02) * r)
    ctx.stroke()
    return tip[0], tip[1]


@part("helmet", "kepi")
def kepi(ch, ctx, hd, opt):
    r = hd.r
    col, sh = _hatcol(ch, opt)
    ox, by = hd.brim_cx * 0.5, -0.38 * r
    # peak (visor) toward the facing side
    vx = hd.brim_cx * 2.2 + hd.syaw * 0.3 * r
    ctx.new_path()
    ctx.move_to(ox - 0.7 * r, by + 0.02 * r)
    ctx.curve_to(vx - 0.4 * r, by + 0.3 * r, vx + 0.4 * r * abs(hd.syaw) + 0.1 * r, by + 0.18 * r,
                 vx + 0.55 * r * hd.syaw, by + 0.05 * r)
    ctx.line_to(ox + 0.7 * r, by)
    ctx.close_path()
    fillink(ctx, R.shade(ch.col("leather"), 0.6), hd.lw)
    tilt = opt.get("tilt", 0.18)
    ch._soft(ctx, lambda: _crown(ctx, ox - tilt * r * hd.back * 0.3, by, 0.95 * r, 0.82 * r, 0.8 * r, 0.05),
             col, sh, hd.lw, (ox - r, by - 0.9 * r, ox + r, by))
    _band_strip(ctx, ch, ox, by - 0.01 * r, 0.96 * r, 0.18 * r, ch.col(opt.get("band", "brass")), hd.lw_in)
    return ox, by - 0.8 * r


@part("helmet", "flat_cap")
def flat_cap(ch, ctx, hd, opt):
    r = hd.r
    col, sh = _hatcol(ch, opt)
    ox, by = hd.brim_cx * 0.5, -0.4 * r
    vx = hd.brim_cx * 2.0 + hd.syaw * 0.35 * r
    ctx.new_path()
    ctx.move_to(ox - 0.6 * r, by)
    ctx.curve_to(vx - 0.3 * r, by + 0.22 * r, vx + 0.3 * r, by + 0.2 * r, vx + 0.6 * r * hd.syaw, by + 0.02 * r)
    ctx.line_to(ox + 0.6 * r, by - 0.02 * r)
    ctx.close_path()
    fillink(ctx, R.shade(col, 0.8), hd.lw)
    ch._soft(ctx, lambda: _crown(ctx, ox + hd.syaw * 0.18 * r, by, 1.02 * r, 1.05 * r, 0.55 * r, 0.6, 0.08 * r),
             col, sh, hd.lw, (ox - 1.1 * r, by - 0.65 * r, ox + 1.1 * r, by))
    return ox, by - 0.55 * r


@part("helmet", "beanie")
def beanie(ch, ctx, hd, opt):
    f = hairline(0.42, 0.25, 0.0)
    pts = shell_points(ch, hd, _cap_loop(f), rad=1.1, via="top")
    col, sh = _hatcol(ch, opt)
    _fill_soft(ch, ctx, pts, col, sh, hd.lw)
    if pts:
        x0, y0, x1, y1 = _bbox(pts)
        ctx.save()
        _path(ctx, pts)
        ctx.clip()
        ctx.rectangle(x0, y1 - 0.26 * hd.r, x1 - x0, 0.3 * hd.r)
        ctx.set_source_rgb(*R.shade(col, 0.82))
        ctx.fill()
        ctx.restore()
        if opt.get("bobble", True):
            cx = (x0 + x1) / 2
            ctx.new_path()
            ctx.arc(cx, y0 - 0.1 * hd.r, 0.17 * hd.r, 0, TAU)
            fillink(ctx, light(col, 0.3), hd.lw_in)
        return (x0 + x1) / 2, y0
    return 0, -hd.r


@part("helmet", "fez")
def fez(ch, ctx, hd, opt):
    r = hd.r
    col, sh = _hatcol(ch, opt)
    out = brimmed(ch, ctx, hd, opt, 0, 0, 0.7, 0.55, 0.85, by=-0.62, round_top=0.0)
    ox, top = out[0] + 0.3 * r, out[1]
    t = hd.t
    sw = math.sin(t * 5) * 0.06 * r + hd.back * ch.drag() * 0.3 * r
    ctx.new_path()
    ctx.move_to(ox, top)
    ctx.curve_to(ox + hd.back * 0.2 * r, top + 0.05 * r, ox + hd.back * 0.45 * r + sw, top + 0.25 * r,
                 ox + hd.back * 0.5 * r + sw, top + 0.55 * r)
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(hd.lw_in * 1.6)
    ctx.stroke()
    return out


@part("helmet", "turban")
def turban(ch, ctx, hd, opt):
    r = hd.r
    col, sh = _hatcol(ch, opt, "wrap") if "wrap" in ch.look else _hatcol(ch, opt)
    ox, by = hd.brim_cx * 0.5, -0.12 * r
    hw = ch.look.get("head_w", 1.0)
    W, H = 1.18 * r * hw, 1.22 * r

    def body():
        ctx.new_path()
        ctx.move_to(ox - W, by)
        ctx.curve_to(ox - W * 1.12, by - H * 0.6, ox - W * 0.6, by - H, ox, by - H * 1.02)
        ctx.curve_to(ox + W * 0.6, by - H, ox + W * 1.12, by - H * 0.6, ox + W, by)
        ctx.curve_to(ox + W * 0.4, by - 0.2 * r, ox - W * 0.4, by - 0.2 * r, ox - W, by)
        ctx.close_path()
    ch._soft(ctx, body, col, sh, hd.lw, (ox - W, by - H, ox + W, by))
    ctx.save()
    body()
    ctx.clip()
    ctx.set_source_rgba(*INK, 0.45)
    ctx.set_line_width(hd.lw_in * 0.7)
    for k in range(5):
        yy = by - H * (0.12 + k * 0.17)
        s_ = 1 if k % 2 else -1
        ctx.move_to(ox - W * 1.1, yy + s_ * 0.12 * r)
        ctx.curve_to(ox - W * 0.3, yy - s_ * 0.18 * r, ox + W * 0.3, yy + s_ * 0.18 * r, ox + W * 1.1,
                     yy - s_ * 0.12 * r)
    ctx.stroke()
    ctx.restore()
    if opt.get("jewel", False) and hd.syaw < 0.9 and hd.syaw > -0.9:
        jx = ox + hd.syaw * 0.6 * r
        ctx.new_path()
        ctx.arc(jx, by - H * 0.45, 0.12 * r, 0, TAU)
        fillink(ctx, ch.col(opt.get("jewel_col", "brass")), hd.lw_in)
    return ox, by - H


@part("helmet", "hood.back")
def hood_back(ch, ctx, hd, opt):
    r = hd.r
    col, sh = _hatcol(ch, opt, "cloak") if "cloak" in ch.look else _hatcol(ch, opt)
    hw = ch.look.get("head_w", 1.0)
    W = 1.3 * r * hw
    cx = hd.back * abs(hd.syaw) * 0.25 * r
    ctx.new_path()
    ctx.move_to(cx - W, 0.9 * r)
    ctx.curve_to(cx - W * 1.12, -0.3 * r, cx - W * 0.8, -1.35 * r, cx + hd.back * 0.3 * r, -1.45 * r)
    ctx.curve_to(cx + W * 0.8, -1.35 * r, cx + W * 1.12, -0.3 * r, cx + W, 0.9 * r)
    ctx.close_path()
    fillink(ctx, R.shade(col, 0.7), hd.lw)


@part("helmet", "hood")
def hood(ch, ctx, hd, opt):
    """front rim of a hood framing the face (the back part is hood.back)"""
    r = hd.r
    col, sh = _hatcol(ch, opt, "cloak") if "cloak" in ch.look else _hatcol(ch, opt)
    f = hairline(0.62, -0.2, -1.2, ear=0.0)
    pts = shell_points(ch, hd, _cap_loop(f), rad=1.16, via="top")
    _fill_soft(ch, ctx, pts, col, sh, hd.lw)
    return (0, -1.1 * r)


@part("helmet", "headscarf")
def headscarf(ch, ctx, hd, opt):
    f = hairline(0.5, -0.35, -0.9, ear=0.0)
    col, sh = _hatcol(ch, opt, "wrap") if "wrap" in ch.look else _hatcol(ch, opt)
    pts = shell_points(ch, hd, _cap_loop(f), rad=1.1, via="top")
    _fill_soft(ch, ctx, pts, col, sh, hd.lw)
    return (0, -1.1 * hd.r)


@part("helmet", "crown")
def crown(ch, ctx, hd, opt):
    r = hd.r
    gold, gold_sh = ch.col(opt.get("col", "brass")), R.shade(ch.col(opt.get("col", "brass")), 0.6)
    ox, by = hd.brim_cx * 0.5, -0.55 * r
    W, H = 0.82 * r * ch.look.get("head_w", 1.0), 0.5 * r

    def shape():
        ctx.new_path()
        ctx.move_to(ox - W, by)
        n = 5
        for k in range(n + 1):
            x = ox - W + 2 * W * k / n
            ctx.line_to(x, by - H - (0.1 * r if k % 2 == 0 else -0.15 * r))
            if k < n:
                ctx.line_to(x + W / n, by - H * 0.55)
        ctx.line_to(ox + W, by)
        ctx.curve_to(ox + W * 0.5, by + 0.1 * r, ox - W * 0.5, by + 0.1 * r, ox - W, by)
        ctx.close_path()
    ch._soft(ctx, shape, gold, gold_sh, hd.lw, (ox - W, by - H, ox + W, by))
    for k in (-1, 0, 1):
        ctx.new_path()
        ctx.arc(ox + k * W * 0.55, by - 0.15 * r, 0.07 * r, 0, TAU)
        fillink(ctx, ch.col(opt.get("jewel_col", "plume")) if "plume" in ch.look else (0.7, 0.1, 0.1), hd.lw_in * 0.6)
    return ox, by - H


@part("helmet", "pot_helm")
def pot_helm(ch, ctx, hd, opt):
    """kettle / brodie-style steel hat with a wide brim"""
    out = brimmed(ch, ctx, hd, dict(opt, col=opt.get("col", "steel"), col_sh=opt.get("col_sh", "steel_sh")),
                  1.45, 0.2, 0.95, 0.8, 0.68, by=-0.36, round_top=0.7)
    return out


@part("helmet", "galea")
def galea(ch, ctx, hd, opt):
    """Roman-style helmet: bowl, neck guard, cheek guard and a crest"""
    r = hd.r
    steel, steel_sh = ch.col(opt.get("col", "brass")), R.shade(ch.col(opt.get("col", "brass")), 0.55)
    hw = ch.look.get("head_w", 1.0)
    ox, by = hd.brim_cx * 0.5, -0.25 * r
    W, H = 1.04 * r * hw, 1.0 * r
    t = hd.t
    # crest (front to back across the top; in front view a narrow tall fan)
    crest = ch.col(opt.get("crest", "plume")) if "plume" in ch.look else (0.7, 0.15, 0.12)
    side = abs(hd.syaw)
    cw = lerp(0.2, 1.0, side) * r
    ctx.new_path()
    ctx.move_to(ox - cw, by - H * 0.85)
    ctx.curve_to(ox - cw, by - H * 1.55, ox + cw, by - H * 1.55, ox + cw, by - H * 0.85)
    ctx.close_path()
    fillink(ctx, crest, hd.lw)
    ctx.set_source_rgba(*INK, 0.35)
    ctx.set_line_width(hd.lw_in * 0.5)
    for k in range(-6, 7):
        ctx.move_to(ox + k * cw / 7, by - H * 0.9)
        ctx.line_to(ox + k * cw / 6, by - H * 1.42 + abs(k) * 0.03 * r)
    ctx.stroke()
    # neck guard toward the back
    ctx.new_path()
    nx = ox + hd.back * side * W * 0.85
    ctx.move_to(nx - 0.3 * r, by)
    ctx.line_to(nx + hd.back * 0.45 * r * side, by + 0.3 * r)
    ctx.line_to(nx + hd.back * 0.2 * r, by + 0.4 * r)
    ctx.line_to(nx + 0.3 * r * (1 - side), by + 0.05 * r)
    ctx.close_path()
    fillink(ctx, R.shade(steel, 0.85), hd.lw_in)
    ch._soft(ctx, lambda: _crown(ctx, ox, by, W, W * 0.75, H, 0.8), steel, steel_sh, hd.lw,
             (ox - W, by - H, ox + W, by))
    # cheek guards
    for s in (-1, 1):
        x, _, d = hd.sph(s * 1.1, -0.2)
        if d < -0.05:
            continue
        x *= hw
        ctx.new_path()
        ctx.move_to(x - 0.18 * r, by)
        ctx.line_to(x + 0.18 * r, by)
        ctx.curve_to(x + 0.2 * r, by + 0.4 * r, x + 0.05 * r, by + 0.65 * r, x - 0.05 * r, by + 0.7 * r)
        ctx.curve_to(x - 0.15 * r, by + 0.55 * r, x - 0.2 * r, by + 0.3 * r, x - 0.18 * r, by)
        ctx.close_path()
        fillink(ctx, R.shade(steel, 0.9), hd.lw_in)
    return ox, by - H * 1.4


@part("helmet", "pith_helmet")
def pith_helmet(ch, ctx, hd, opt):
    return brimmed(ch, ctx, hd, opt, 1.45, 0.2, 0.95, 0.65, 0.95, round_top=1.0, band=opt.get("band"))


@part("helmet", "tricorne")
def tricorne(ch, ctx, hd, opt):
    """three-cornered hat: a low crown inside a brim turned up on three sides. The walls are built in 3D
    (front corner over the nose, two corners out at the back sides) and drawn back to front, so the hat
    reads as a flat triangle from any side instead of two horns."""
    r = hd.r
    col, sh = _hatcol(ch, opt)
    hw = ch.look.get("head_w", 1.0)
    ox, by = hd.brim_cx * 0.5, -0.42 * r
    syaw, cyaw = hd.syaw, hd.cyaw
    tilt = 0.24                       # we look a little down on the hat

    def P(ang, rad, h):
        lat_v, fwd = math.sin(ang) * rad * r * hw, math.cos(ang) * rad * r
        d = -lat_v * syaw + fwd * cyaw
        return (ox + lat_v * cyaw + fwd * syaw, by - h * r + d * tilt), d

    corners = [0.0, 2.15, -2.15]
    walls = []
    for i in range(3):
        a0, a1 = corners[i], corners[(i + 1) % 3]
        sweep = (a1 - a0) % TAU
        top, bot, dsum = [], [], 0.0
        k = 14
        for j in range(k + 1):
            f = j / k
            ang = a0 + sweep * f
            bump = math.sin(math.pi * f)
            # top edge: corners stick out level, the wall between them sags in toward the crown
            p, d = P(ang, lerp(1.42, 0.98, bump ** 0.6), lerp(0.24, 0.42, bump))
            top.append(p)
            dsum += d
            q, _ = P(ang, 0.9, -0.02)
            bot.append(q)
        walls.append((dsum / (k + 1), top, bot))
    walls.sort(key=lambda w: w[0])

    def wall(w, shade_k):
        _, top, bot = w
        ctx.new_path()
        ctx.move_to(*top[0])
        for p in top[1:]:
            ctx.line_to(*p)
        for p in reversed(bot):
            ctx.line_to(*p)
        ctx.close_path()
        fillink(ctx, R.shade(col, shade_k), hd.lw)
        if opt.get("trim", "brass"):
            ctx.new_path()
            ctx.move_to(*top[0])
            for p in top[1:]:
                ctx.line_to(*p)
            ctx.set_source_rgb(*ch.col(opt.get("trim", "brass")))
            ctx.set_line_width(hd.lw_in * 1.3)
            ctx.stroke()

    back = [w for w in walls if w[0] < -0.05 * r]
    front = [w for w in walls if w[0] >= -0.05 * r]
    for w in back:
        wall(w, 0.72)
    ch._soft(ctx, lambda: _crown(ctx, ox, by, 0.86 * r * hw, 0.7 * r * hw, 0.62 * r, 0.6), col, sh, hd.lw,
             (ox - r, by - 0.7 * r, ox + r, by))
    for w in front:
        wall(w, 0.92)
    return ox, by - 0.65 * r


@part("helmet", "kabuto")
def kabuto(ch, ctx, hd, opt):
    """Japanese-style helmet: bowl, flared neck guard (shikoro) and a crest"""
    r = hd.r
    steel, steel_sh = ch.col(opt.get("col", "lacquer")), ch.col(opt.get("col_sh", "lacquer_sh"))
    ox, by = hd.brim_cx * 0.5, -0.3 * r
    hw = ch.look.get("head_w", 1.0)
    # neck guard: stepped plates flaring down and out
    for k in range(3, -1, -1):
        w = (1.1 + 0.16 * k) * r * hw
        y = by + k * 0.16 * r
        ctx.new_path()
        ctx.move_to(ox - w, y + 0.22 * r)
        ctx.curve_to(ox - w * 0.6, y - 0.05 * r, ox + w * 0.6, y - 0.05 * r, ox + w, y + 0.22 * r)
        ctx.line_to(ox + w * 0.95, y + 0.06 * r)
        ctx.curve_to(ox + w * 0.6, y - 0.2 * r, ox - w * 0.6, y - 0.2 * r, ox - w * 0.95, y + 0.06 * r)
        ctx.close_path()
        fillink(ctx, R.shade(steel, 0.75 + 0.06 * k), hd.lw_in)
        ctx.new_path()
        ctx.move_to(ox - w * 0.9, y + 0.13 * r)
        ctx.curve_to(ox - w * 0.5, y + 0.0, ox + w * 0.5, y + 0.0, ox + w * 0.9, y + 0.13 * r)
        ctx.set_source_rgb(*ch.col(opt.get("lace", "lacing")) if "lacing" in ch.look else (0.6, 0.2, 0.2))
        ctx.set_line_width(hd.lw_in * 0.8)
        ctx.stroke()
    ch._soft(ctx, lambda: _crown(ctx, ox, by, 1.0 * r * hw, 0.8 * r * hw, 0.95 * r, 0.8), steel, steel_sh, hd.lw,
             (ox - r, by - r, ox + r, by))
    # crest (maedate): a gold crescent
    if abs(hd.syaw) < 0.97:
        cx = ox + hd.syaw * 0.75 * r
        ctx.new_path()
        ctx.arc(cx, by - 0.7 * r, 0.55 * r, math.pi * 1.1, math.pi * 1.9)
        ctx.arc_negative(cx, by - 0.55 * r, 0.42 * r, math.pi * 1.9, math.pi * 1.1)
        ctx.close_path()
        fillink(ctx, ch.col("brass"), hd.lw_in)
    return ox, by - r


@part("helmet", "bandana")
def bandana(ch, ctx, hd, opt):
    f = hairline(0.5, 0.25, -0.1)
    col, sh = _hatcol(ch, opt, "wrap") if "wrap" in ch.look else _hatcol(ch, opt)
    pts = shell_points(ch, hd, _cap_loop(f), rad=1.07, via="top")
    _fill_soft(ch, ctx, pts, col, sh, hd.lw)
    # knot tails behind
    r, back = hd.r, hd.back
    if abs(hd.syaw) > 0.2:
        kx, ky = back * 1.0 * r, -0.35 * r
        for a in (0.4, 0.9):
            ctx.new_path()
            ctx.move_to(kx, ky)
            ctx.line_to(kx + back * 0.45 * r, ky + a * 0.45 * r)
            ctx.line_to(kx + back * 0.3 * r, ky + a * 0.6 * r)
            ctx.close_path()
            fillink(ctx, col, hd.lw_in)
    return 0, -1.05 * r


@part("helmet", "wreath")
def wreath(ch, ctx, hd, opt):
    r = hd.r
    col = ch.col(opt.get("col", "leaf")) if "leaf" in ch.look else (0.35, 0.5, 0.25)
    for k in range(-5, 6):
        lon = k * 0.28
        x, y, d = hd.sph(lon, 0.35)
        if d < 0.05:
            continue
        x *= ch.look.get("head_w", 1.0)
        ctx.save()
        ctx.translate(x, y * 1.05)
        ctx.rotate(-0.6 * (1 if k < 0 else -1))
        _ell(ctx, 0, 0, 0.16 * r, 0.07 * r)
        fillink(ctx, col, hd.lw_in * 0.6)
        ctx.restore()
    return 0, -1.05 * r


# ============================================================================ batch 2 headwear
def _lappets(ch, ctx, hd, col, sh, length=1.25, width=0.42, stripes=None, front=True):
    """two cloth flaps hanging from the sides of the head to the shoulders (nemes, keffiyeh)"""
    r = hd.r
    hw = ch.look.get("head_w", 1.0)
    for s in (-1, 1):
        lon = s * (1.25 if front else 1.9)
        x, y, d = hd.sph(lon, -0.25)
        if d < -0.25:
            continue
        x *= hw
        y *= 1.05
        out = s * hd.syaw * 0.0
        w = width * r
        back = hd.back * abs(hd.syaw) * 0.25 * r
        pts = [(x - w * 0.5 + back * 0.3, y - 0.1 * r), (x + w * 0.5 + back * 0.3, y - 0.1 * r),
               (x + w * 0.62 + back + out, y + length * r), (x - w * 0.62 + back + out, y + length * r)]
        _fill_soft(ch, ctx, pts, col, sh, hd.lw)
        if stripes:
            ctx.save()
            _path(ctx, pts)
            ctx.clip()
            ctx.set_source_rgb(*stripes)
            ctx.set_line_width(r * 0.07)
            for k in range(1, 9):
                yy = y - 0.1 * r + (length + 0.1) * r * k / 9
                ctx.move_to(x - w, yy)
                ctx.line_to(x + w + back, yy)
            ctx.stroke()
            ctx.restore()


def _shell_stripes(ctx, hd, pts, col, n=7, horizontal=False):
    if len(pts) < 3:
        return
    x0, y0, x1, y1 = _bbox(pts)
    ctx.save()
    _path(ctx, pts)
    ctx.clip()
    ctx.set_source_rgb(*col)
    ctx.set_line_width(hd.r * 0.07)
    for i in range(1, n * 2):
        u = i / (n * 2)
        if horizontal:
            ctx.move_to(x0, lerp(y0, y1, u))
            ctx.line_to(x1, lerp(y0, y1, u))
        else:
            ctx.move_to(lerp(x0, x1, u), y0)
            ctx.line_to(lerp(x0, x1, u) + (x1 - x0) * 0.05, y1)
    ctx.stroke()
    ctx.restore()


@part("helmet", "nemes")
def nemes(ch, ctx, hd, opt):
    """Egyptian striped royal headcloth with side lappets (pharaoh); "plain": true for a plain khat"""
    col, sh = _hatcol(ch, opt)
    stripe = None if opt.get("plain") else ch.col(opt.get("stripe", "trim")) if "trim" in ch.look else (0.2, 0.3, 0.55)
    _lappets(ch, ctx, hd, col, sh, 1.3, 0.5, stripes=stripe)
    f = hairline(0.55, -0.55, -1.0, ear=0.0)
    pts = shell_points(ch, hd, _cap_loop(f), rad=1.1, via="top")
    _fill_soft(ch, ctx, pts, col, sh, hd.lw)
    if stripe:
        _shell_stripes(ctx, hd, pts, stripe, 6, horizontal=False)
    return (0, -1.1 * hd.r)


@part("helmet", "keffiyeh")
def keffiyeh(ch, ctx, hd, opt):
    """Arab head cloth held by a black cord ring (agal), hanging to the shoulders"""
    col, sh = _hatcol(ch, opt, "wrap") if "wrap" in ch.look else _hatcol(ch, opt)
    _lappets(ch, ctx, hd, col, sh, 1.5, 0.6, stripes=None, front=False)
    f = hairline(0.5, -0.5, -1.2, ear=0.0)
    pts = shell_points(ch, hd, _cap_loop(f), rad=1.1, via="top")
    _fill_soft(ch, ctx, pts, col, sh, hd.lw)
    if opt.get("check", True):
        _shell_stripes(ctx, hd, pts, R.shade(col, 0.8), 5)
    # the agal: a dark cord round the crown
    cord = _loop_from(lambda lon: 0.62)
    cp = shell_points(ch, hd, [(lon, lat) for lon, lat in cord], rad=1.13, via="chord")
    if len(cp) > 2:
        ctx.new_path()
        xs = [p[0] for p in cp]
        ys = [p[1] for p in cp]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        ctx.save()
        ctx.translate(cx, cy)
        ctx.scale(max(1e-3, (max(xs) - min(xs)) / 2), max(hd.r * 0.12, (max(ys) - min(ys)) / 2))
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(hd.r * 0.16)
        ctx.stroke()
    return (0, -1.1 * hd.r)


@part("helmet", "corinthian")
def corinthian(ch, ctx, hd, opt):
    """Greek bronze helmet covering the face, with eye openings and a horsehair crest"""
    r = hd.r
    steel = ch.col(opt.get("col", "brass"))
    steel_sh = R.shade(steel, 0.55)
    # crest
    crest = ch.col(opt.get("crest", "plume")) if "plume" in ch.look else (0.7, 0.15, 0.12)
    side = abs(hd.syaw)
    ox = hd.brim_cx * 0.5
    cw = lerp(0.22, 1.15, side) * r
    ctx.new_path()
    ctx.move_to(ox - cw, -0.85 * r)
    ctx.curve_to(ox - cw * 1.05, -1.75 * r, ox + cw * 1.05, -1.75 * r, ox + cw, -0.85 * r)
    ctx.close_path()
    fillink(ctx, crest, hd.lw)
    f = hairline(-1.05, -0.95, -0.95, ear=0.0)
    pts = shell_points(ch, hd, _cap_loop(f), rad=1.09, via="top")
    _fill_soft(ch, ctx, pts, steel, steel_sh, hd.lw)
    ch._face_hidden = True     # the rig skips brows and face extras drawn after the hat
    # eye openings and the mouth slot (dark), only where the face is seen
    for loop in ([(lon, lat) for lon, lat in _rect_loop(-0.85, -0.14, -0.22, 0.04)],
                 [(lon, lat) for lon, lat in _rect_loop(0.14, 0.85, -0.22, 0.04)],
                 [(lon, lat) for lon, lat in _rect_loop(-0.11, 0.11, -1.0, -0.42)]):
        q = []
        ok = True
        for lon, lat in loop:
            x, y, d = hd.sph(lon, lat)
            if d < 0.05:
                ok = False
                break
            q.append((x * 1.09 * ch.look.get("head_w", 1.0), y * 1.09 * 1.05))
        if ok and len(q) > 2:
            _path(ctx, q)
            ctx.set_source_rgb(*R.shade(steel, 0.25))
            ctx.fill()
    return (ox, -1.6 * r)


def _rect_loop(lon0, lon1, lat0, lat1, n=8):
    out = [(lerp(lon0, lon1, i / n), lat1) for i in range(n + 1)]
    out += [(lerp(lon1, lon0, i / n), lat0) for i in range(n + 1)]
    return out


@part("helmet", "beret")
def beret(ch, ctx, hd, opt):
    """soft flat cap pulled to one side (soldiers, painters)"""
    r = hd.r
    col, sh = _hatcol(ch, opt)
    ox, by = hd.brim_cx * 0.5, -0.5 * r
    lean = -hd.back * 0.35 * r
    ch._soft(ctx, lambda: _crown(ctx, ox + lean * 0.4, by, 0.98 * r, 1.12 * r, 0.42 * r, 0.9, lean * 0.6),
             col, sh, hd.lw, (ox - 1.2 * r, by - 0.6 * r, ox + 1.2 * r, by))
    _band_strip(ctx, ch, ox, by + 0.02 * r, 0.96 * r, 0.1 * r, R.shade(col, 0.7), hd.lw_in)
    bx = ox + hd.syaw * 0.45 * r
    ctx.new_path()
    ctx.arc(bx, by - 0.16 * r, 0.1 * r, 0, TAU)
    fillink(ctx, ch.col(opt.get("badge", "brass")), hd.lw_in * 0.6)
    return ox, by - 0.45 * r


@part("helmet", "combat_helmet")
def combat_helmet(ch, ctx, hd, opt):
    """modern or WW2 steel/kevlar helmet, close to the head with a short rim; "flare": true for a flared skirt"""
    o = dict(opt, col=opt.get("col", "steel"), col_sh=opt.get("col_sh", "steel_sh"))
    if opt.get("flare"):
        out = brimmed(ch, ctx, hd, o, 1.18, 0.22, 1.04, 0.86, 0.82, by=-0.22, round_top=0.85)
    else:
        out = brimmed(ch, ctx, hd, o, 1.08, 0.1, 1.02, 0.86, 0.8, by=-0.3, round_top=0.9)
    if opt.get("strap", False):
        hw, hh = _hk(ch)
        ctx.set_source_rgb(*R.shade(ch.col("leather") if "leather" in ch.look else (0.3, 0.25, 0.2), 0.7))
        ctx.set_line_width(hd.r * 0.07)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for sgn in (1, -1):
            x0, y0, d0 = hd.sph(sgn * 1.45, -0.2)
            x1, y1, d1 = hd.sph(sgn * 1.25, -1.2)
            if d0 < 0.12 or d1 < -0.2:
                continue
            ctx.new_path()
            ctx.move_to(x0 * 1.04 * hw, y0 * 1.04 * hh)
            ctx.line_to(x1 * 1.02 * hw, y1 * 1.02 * hh)
            ctx.stroke()
    return out


@part("helmet", "peaked_cap")
def peaked_cap(ch, ctx, hd, opt):
    """service / police / officer cap: a wide flat top over a band and a shiny peak"""
    r = hd.r
    col, sh = _hatcol(ch, opt)
    ox, by = hd.brim_cx * 0.5, -0.42 * r
    vx = hd.brim_cx * 2.2 + hd.syaw * 0.3 * r
    ctx.new_path()
    ctx.move_to(ox - 0.7 * r, by + 0.02 * r)
    ctx.curve_to(vx - 0.4 * r, by + 0.3 * r, vx + 0.4 * r * abs(hd.syaw) + 0.1 * r, by + 0.2 * r,
                 vx + 0.6 * r * hd.syaw, by + 0.06 * r)
    ctx.line_to(ox + 0.7 * r, by)
    ctx.close_path()
    fillink(ctx, (0.12, 0.11, 0.1), hd.lw)
    ch._soft(ctx, lambda: _crown(ctx, ox - hd.back * 0.08 * r, by, 0.95 * r, 1.25 * r, 0.62 * r, 0.12),
             col, sh, hd.lw, (ox - 1.3 * r, by - 0.7 * r, ox + 1.3 * r, by))
    _band_strip(ctx, ch, ox, by - 0.01 * r, 0.97 * r, 0.22 * r, ch.col(opt.get("band", "dark")) if "dark" in ch.look
                else R.shade(col, 0.5), hd.lw_in)
    bx = ox + hd.syaw * 0.55 * r
    ctx.new_path()
    ctx.arc(bx, by - 0.2 * r, 0.12 * r, 0, TAU)
    fillink(ctx, ch.col(opt.get("badge", "brass")) if "brass" in ch.look else (0.86, 0.72, 0.3), hd.lw_in * 0.6)
    return ox, by - 0.62 * r


# ============================================================================ batch 3 headgear
@part("helmet", "hard_hat")
def hard_hat(ch, ctx, hd, opt):
    """builder's safety helmet: a smooth dome with a ridge and a short peak (colour from hat_col)"""
    r = hd.r
    out = brimmed(ch, ctx, hd, opt, 1.12, 0.1, 1.02, 0.84, 0.82, by=-0.32, round_top=0.95)
    col, sh = _hatcol(ch, opt)
    ctx.new_path()
    ox = hd.brim_cx * 0.5
    ctx.move_to(ox - 0.75 * r * hd.syaw, -0.32 * r - 0.62 * r)
    ctx.curve_to(ox - 0.3 * r * hd.syaw, -1.2 * r, ox + 0.3 * r * hd.syaw, -1.2 * r, ox + 0.75 * r * hd.syaw,
                 -0.32 * r - 0.62 * r)
    ctx.set_source_rgba(*R.shade(col, 0.8), 0.9)
    ctx.set_line_width(0.1 * r)
    ctx.stroke()
    return out


@part("helmet", "fire_helmet")
def fire_helmet(ch, ctx, hd, opt):
    """firefighter's helmet: a high comb, a long back brim and a badge on the front"""
    r = hd.r
    out = brimmed(ch, ctx, hd, opt, 1.32, 0.2, 1.02, 0.8, 0.86, by=-0.26, round_top=0.8)
    col, sh = _hatcol(ch, opt)
    ox = hd.brim_cx * 0.5
    # comb along the top, front to back
    ctx.new_path()
    ctx.move_to(ox + 0.62 * r * hd.syaw, -1.0 * r)
    ctx.curve_to(ox + 0.25 * r * hd.syaw, -1.28 * r, ox - 0.35 * r * hd.syaw, -1.28 * r, ox - 0.72 * r * hd.syaw,
                 -0.95 * r)
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(0.15 * r + hd.lw_in)
    ctx.stroke_preserve()
    ctx.set_source_rgb(*R.shade(col, 0.85))
    ctx.set_line_width(0.15 * r)
    ctx.stroke()
    if hd.syaw > -0.2:                       # front shield
        bx = ox + hd.syaw * 0.62 * r
        ctx.new_path()
        ctx.move_to(bx - 0.18 * r, -0.62 * r)
        ctx.line_to(bx + 0.18 * r, -0.62 * r)
        ctx.line_to(bx + 0.14 * r, -0.36 * r)
        ctx.line_to(bx, -0.28 * r)
        ctx.line_to(bx - 0.14 * r, -0.36 * r)
        ctx.close_path()
        fillink(ctx, (0.9, 0.86, 0.72), hd.lw_in * 0.7)
    return out


@part("helmet", "futou")
def futou(ch, ctx, hd, opt):
    """Chinese official's black cap with two long stiff wings out to the sides"""
    r = hd.r
    col = _hatcol(ch, opt)[0]
    wings = []
    for sgn in (1, -1):
        a = hd.sph(sgn * math.pi / 2, 0.55)
        wings.append((a[2], sgn, a))
    for d, sgn, a in sorted(wings):
        if d > 0.05:
            continue                                  # the near wing goes on after the cap
        _futou_wing(ctx, a, r, hd)
    out = brimmed(ch, ctx, hd, opt, 0, 0, 0.88, 0.8, 0.75, by=-0.42,
                  round_top=0.35)
    # a raised back lobe
    ox = hd.brim_cx * 0.5
    bx = ox - hd.syaw * 0.35 * r
    ctx.new_path()
    ctx.arc(bx, -1.05 * r, 0.38 * r, math.pi, TAU)
    ctx.close_path()
    fillink(ctx, col, hd.lw_in)
    for d, sgn, a in sorted(wings):
        if d > 0.05:
            _futou_wing(ctx, a, r, hd)
    return out


def _futou_wing(ctx, a, r, hd):
    x, y = a[0], a[1]
    L = 1.5 + abs(x) / max(r, 1e-3) * 0.0
    tip = (x * (1 + L), y * (1 + L * 0.15) - 0.05 * r)
    if abs(tip[0] - x) < 0.25 * r:                    # seen from the front the wing still shows a little
        tip = (x + (0.25 * r if x >= 0 else -0.25 * r), tip[1])
    ctx.new_path()
    ctx.move_to(x, y)
    ctx.line_to(*tip)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(0.13 * r)
    ctx.stroke_preserve()
    ctx.set_source_rgb(0.2, 0.19, 0.19)
    ctx.set_line_width(0.07 * r)
    ctx.stroke()


@part("helmet", "feather_crown")
def feather_crown(ch, ctx, hd, opt):
    """Aztec / Mesoamerican feather headdress: a beaded band with a fan of long feathers behind it"""
    r = hd.r
    hw = ch.look.get("head_w", 1.0)
    ox, by = hd.brim_cx * 0.5, -0.5 * r
    cols = [(0.18, 0.55, 0.34), (0.75, 0.2, 0.16), (0.2, 0.42, 0.7), (0.9, 0.7, 0.2)]
    n = 9
    cx_, cy_ = ox - hd.syaw * 0.25 * r, by - 0.3 * r
    for k in range(n):
        f = k / (n - 1)
        ang = math.radians(lerp(-150, -30, f))       # a fan above the head, leaning back with the turn
        ang -= hd.syaw * 0.25
        L = (1.25 + 0.25 * math.sin(f * math.pi)) * r
        tx, ty = cx_ + math.cos(ang) * L, cy_ + math.sin(ang) * L
        ctx.save()
        ctx.translate((cx_ + tx) / 2, (cy_ + ty) / 2)
        ctx.rotate(ang)
        ctx.new_path()
        ctx.save()
        ctx.scale(L / 2, 0.13 * r)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        fillink(ctx, cols[k % len(cols)], hd.lw_in * 0.7)
        ctx.new_path()
        ctx.arc(L * 0.32, 0, 0.06 * r, 0, TAU)
        fillink(ctx, (0.95, 0.85, 0.4), hd.lw_in * 0.4)
        ctx.restore()
    # the band
    W = 0.98 * r * hw
    _band_strip(ctx, ch, ox, by + 0.12 * r, W, 0.22 * r, (0.85, 0.66, 0.24), hd.lw_in)
    for k in (-0.5, 0.0, 0.5):
        ctx.new_path()
        ctx.arc(ox + k * W * hd.cyaw * 0.9 + hd.syaw * 0.3 * r, by + 0.02 * r, 0.06 * r, 0, TAU)
        fillink(ctx, (0.2, 0.55, 0.5), hd.lw_in * 0.4)
    return ox, by - 1.4 * r


@part("helmet", "tall_crown")
def tall_crown(ch, ctx, hd, opt):
    """Persian / Assyrian tall flared crown (kidaris): a gold drum with a crenellated rim"""
    r = hd.r
    hw = ch.look.get("head_w", 1.0)
    gold = ch.col(opt.get("col", "brass")) if opt.get("col", "brass") in ch.look else (0.86, 0.68, 0.3)
    sh = R.shade(gold, 0.6)
    ox, by = hd.brim_cx * 0.5, -0.5 * r
    W0, W1, H = 0.82 * r * hw, 0.95 * r * hw, 1.05 * r

    def shape():
        ctx.new_path()
        ctx.move_to(ox - W0, by)
        ctx.line_to(ox - W1, by - H)
        n = 6
        for k in range(n):
            x0 = ox - W1 + 2 * W1 * k / n
            x1 = ox - W1 + 2 * W1 * (k + 0.5) / n
            x2 = ox - W1 + 2 * W1 * (k + 1) / n
            ctx.line_to(x0, by - H - 0.16 * r)
            ctx.line_to(x1, by - H - 0.16 * r)
            ctx.line_to(x1, by - H)
            ctx.line_to(x2, by - H)
        ctx.line_to(ox + W0, by)
        ctx.curve_to(ox + W0 * 0.5, by + 0.1 * r, ox - W0 * 0.5, by + 0.1 * r, ox - W0, by)
        ctx.close_path()
    ch._soft(ctx, shape, gold, sh, hd.lw, (ox - W1, by - H, ox + W1, by))
    for yy in (0.2, 0.55):
        ctx.new_path()
        ctx.move_to(ox - lerp(W0, W1, yy), by - H * yy)
        ctx.line_to(ox + lerp(W0, W1, yy), by - H * yy)
        ctx.set_source_rgba(*sh, 0.9)
        ctx.set_line_width(0.05 * r)
        ctx.stroke()
    return ox, by - H
