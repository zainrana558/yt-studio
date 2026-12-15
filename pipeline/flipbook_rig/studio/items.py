"""
items.py: the generic "shape" prop kind. Weapons, tools and hand props are JSON drawings made of a few
primitives in item space, so a new item is a new file, not new code.

Item space: the origin is the grip (where the fist closes), x runs along the item toward its working end
(blade tip, axe head, torch flame), y is across it (+y is the "edge" side, mirrored when the holder faces
left). Units are the body scale (sc): a standing person is about 1.05 tall.

    {"name": "Arming sword", "kind": "shape", "category": "weapon/blade",
     "hold": 90,                         # degrees between forearm and item; 90 = blade up when the fist is forward
     "attach": {"grip": [0, 0], "grip2": [-0.06, 0], "tip": [0.48, 0], "mount": "hip"},
     "colors": {"steel": "#B5BBC0", "wood": "#6B4A2E"},
     "parts": [ {"type": "blade", "x0": 0.04, "x1": 0.48, "w": 0.032, "tip": "point", "fuller": true}, ... ]}

Primitives (all coordinates in item space):
    haft    x0 x1 w [taper]                    a shaft or handle
    blade   x0 x1 w [tip point|round|flat|clip] [curve] [edge both|one] [fuller]
    rect    x y w h [r] [ang]                  centred box (ang in degrees)
    circle  x y r          ellipse  x y rx ry
    poly    pts [[x,y],...] [smooth]           closed shape
    line    pts [[x,y],...] w                  stroke only (strings, chains, ropes)
    bands   x0 x1 n w                          grip wrap or bindings across a haft
    bow     len depth w                        a bow across the item axis; state "draw" pulls the string
    flame   x y r                              animated flame (torches, lanterns)
    cloth   x0 x1 h                            a flag or pennant hanging off the haft, waves with time
Each primitive takes "color" (a key of the item's "colors", a house colour name or a hex string),
optional "shade" (false = flat fill) and "ink" (outline weight multiplier, 0 = none).
"""
import math

import cairo

import rig2d as R
from parts import INK, light
from rig2d import clamp, hexrgb, lerp

HOUSE = {
    "steel": "#B5BBC0", "steel_sh": "#6A7176", "iron": "#7C8186", "wood": "#7A5535", "wood_dark": "#4E3420",
    "leather": "#7A5D42", "brass": "#C9A54E", "gold": "#E0B84A", "bronze": "#B9853F", "cloth": "#8E2B26",
    "cloth2": "#3E5A7A", "canvas": "#6B6A50", "rope": "#C9AE78", "paper": "#EDE3C8", "dark": "#2E2A28", "glass": "#BFD8DA",
    "flame": "#F2A23A", "stone": "#8C877E", "bone": "#E6DCC3", "black": "#2A2624", "white": "#F2EFE8",
    "red": "#B3322B", "green": "#4F6E3A", "straw": "#D9B868",
}


def color_of(spec, key):
    if isinstance(key, (list, tuple)):
        return tuple(key)
    if isinstance(key, str) and key.startswith("#"):
        return hexrgb(key)
    c = spec.get("colors", {}).get(key) or HOUSE.get(key) or HOUSE["steel"]
    return hexrgb(c)


# --------------------------------------------------------------------------- primitive paths
def _blade_path(ctx, p):
    x0, x1, w = p["x0"], p["x1"], p["w"]
    tip, curve, edge = p.get("tip", "point"), p.get("curve", 0.0), p.get("edge", "both")
    n = 16
    top, bot = [], []
    for i in range(n + 1):
        u = i / n
        x = lerp(x0, x1, u)
        c = curve * 4 * u * (1 - u) * (x1 - x0) * 0.25 + curve * u * u * (x1 - x0) * 0.15
        hw = w * 0.5
        if tip == "point":
            k = 1.0 if u < 0.78 else max(0.0, (1 - u) / 0.22)
            ht, hb = hw * k, hw * (k if edge == "both" else max(k, 0.0))
            if edge == "one":
                ht = hw * (1.0 if u < 0.9 else max(0.0, (1 - u) / 0.1) ** 0.5)
                hb = hw * (1.0 if u < 0.7 else max(0.0, (1 - u) / 0.3))
        elif tip == "round":
            k = 1.0 if u < 0.85 else math.sqrt(max(0.0, 1 - ((u - 0.85) / 0.15) ** 2))
            ht = hb = hw * k
        elif tip == "clip":
            ht = hw * (1.0 if u < 0.75 else max(0.0, 1 - (u - 0.75) / 0.25 * 1.6))
            hb = hw * (1.0 if u < 0.85 else max(0.0, (1 - u) / 0.15))
        else:  # flat
            ht = hb = hw
        top.append((x, c - ht))
        bot.append((x, c + hb))
    ctx.new_path()
    ctx.move_to(*top[0])
    for q in top[1:]:
        ctx.line_to(*q)
    for q in reversed(bot):
        ctx.line_to(*q)
    ctx.close_path()
    return top, bot


def _rr(ctx, x, y, w, h, r, ang=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(ang))
    r = min(r, w / 2, h / 2)
    ctx.new_path()
    if r <= 1e-6:
        ctx.rectangle(-w / 2, -h / 2, w, h)
    else:
        ctx.move_to(-w / 2 + r, -h / 2)
        ctx.arc(w / 2 - r, -h / 2 + r, r, -math.pi / 2, 0)
        ctx.arc(w / 2 - r, h / 2 - r, r, 0, math.pi / 2)
        ctx.arc(-w / 2 + r, h / 2 - r, r, math.pi / 2, math.pi)
        ctx.arc(-w / 2 + r, -h / 2 + r, r, math.pi, 1.5 * math.pi)
        ctx.close_path()
    ctx.restore()


def _smooth_poly(ctx, pts):
    n = len(pts)
    ctx.new_path()
    mids = [((pts[i][0] + pts[(i + 1) % n][0]) / 2, (pts[i][1] + pts[(i + 1) % n][1]) / 2) for i in range(n)]
    ctx.move_to(*mids[-1])
    for i in range(n):
        ctx.curve_to(*lerp2(mids[i - 1], pts[i], 0.66), *lerp2(mids[i], pts[i], 0.66), *mids[i])
    ctx.close_path()


def lerp2(a, b, f):
    return (lerp(a[0], b[0], f), lerp(a[1], b[1], f))


def _fill(ctx, col, p, lw, ext):
    """shaded fill across the item (light on the -y side) then ink"""
    a = p.get("alpha", 1.0)             # see-through parts (a cockpit's glass over the pilot)
    if p.get("shade", True):
        g = cairo.LinearGradient(0, -ext, 0, ext)
        g.add_color_stop_rgba(0, *light(col, 0.35), a)
        g.add_color_stop_rgba(0.5, *col, a)
        g.add_color_stop_rgba(1, *R.shade(col, 0.6), a)
        ctx.set_source(g)
    else:
        ctx.set_source_rgba(*col, a)
    ctx.fill_preserve()
    k = p.get("ink", 1.0)
    if k > 0:
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(lw * k)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()
    else:
        ctx.new_path()


def draw_parts(ctx, spec, st, lw, t=0.0, unit=1.0):
    """draw an item whose space has already been set up on ctx (origin at grip, x along the item, unit=1).
    lw is in the same item units."""
    for p in spec.get("parts", []):
        typ = p.get("type")
        col = color_of(spec, p.get("color", "steel"))
        if typ == "haft":
            x0, x1, w = p["x0"], p["x1"], p["w"]
            tp = p.get("taper", 1.0)
            ctx.new_path()
            ctx.move_to(x0, -w / 2)
            ctx.line_to(x1, -w / 2 * tp)
            ctx.line_to(x1, w / 2 * tp)
            ctx.line_to(x0, w / 2)
            ctx.close_path()
            _fill(ctx, col, p, lw * 0.8, w / 2)
        elif typ == "blade":
            top, bot = _blade_path(ctx, p)
            _fill(ctx, col, p, lw * 0.8, p["w"] / 2)
            if p.get("fuller"):
                ctx.new_path()
                a = int(len(top) * 0.08)
                b = int(len(top) * 0.7)
                ctx.move_to(top[a][0], (top[a][1] + bot[a][1]) / 2)
                for i in range(a + 1, b):
                    ctx.line_to(top[i][0], (top[i][1] + bot[i][1]) / 2)
                ctx.set_source_rgba(*R.shade(col, 0.55), 0.8)
                ctx.set_line_width(p["w"] * 0.18)
                ctx.stroke()
            # edge shine
            ctx.new_path()
            ctx.move_to(*bot[1])
            for q in bot[2:-2]:
                ctx.line_to(q[0], q[1] - p["w"] * 0.12)
            ctx.set_source_rgba(1, 1, 1, 0.35)
            ctx.set_line_width(p["w"] * 0.08)
            ctx.stroke()
        elif typ == "rect":
            _rr(ctx, p["x"], p.get("y", 0.0), p["w"], p["h"], p.get("r", 0.0), p.get("ang", 0.0))
            _fill(ctx, col, p, lw * 0.8, p["h"] / 2 + abs(p.get("y", 0.0)))
        elif typ == "circle":
            ctx.new_path()
            ctx.arc(p["x"], p.get("y", 0.0), p["r"], 0, math.tau)
            _fill(ctx, col, p, lw * 0.8, p["r"])
        elif typ == "ellipse":
            ctx.new_path()
            ctx.save()
            ctx.translate(p["x"], p.get("y", 0.0))
            ctx.scale(p["rx"], p["ry"])
            ctx.arc(0, 0, 1, 0, math.tau)
            ctx.restore()
            _fill(ctx, col, p, lw * 0.8, p["ry"])
        elif typ == "poly":
            pts = [tuple(q) for q in p["pts"]]
            if p.get("smooth"):
                _smooth_poly(ctx, pts)
            else:
                ctx.new_path()
                ctx.move_to(*pts[0])
                for q in pts[1:]:
                    ctx.line_to(*q)
                ctx.close_path()
            ys = [q[1] for q in pts]
            _fill(ctx, col, p, lw * 0.8, max(abs(min(ys)), abs(max(ys)), 1e-3))
        elif typ == "line":
            pts = [tuple(q) for q in p["pts"]]
            ctx.new_path()
            ctx.move_to(*pts[0])
            for q in pts[1:]:
                ctx.line_to(*q)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            if p.get("ink", 1.0) > 0:
                ctx.set_source_rgb(*INK)
                ctx.set_line_width(p.get("w", 0.006) + lw * 0.8)
                ctx.stroke_preserve()
            ctx.set_source_rgb(*col)
            ctx.set_line_width(p.get("w", 0.006))
            ctx.stroke()
        elif typ == "bands":
            x0, x1, n, w = p["x0"], p["x1"], p.get("n", 4), p["w"]
            ctx.set_source_rgba(*R.shade(col, 0.7), 0.95)
            ctx.set_line_width(lw * 0.6)
            for i in range(n):
                x = lerp(x0, x1, (i + 0.5) / n)
                ctx.move_to(x - w * 0.15, -w / 2)
                ctx.line_to(x + w * 0.15, w / 2)
            ctx.stroke()
        elif typ == "bow":
            L, dep, w = p["len"], p["depth"], p.get("w", 0.012)
            pull = st.get("draw", 0.0) * p.get("pull", 0.22)
            tips = [(-dep * 0.2, -L / 2), (-dep * 0.2, L / 2)]
            ctx.new_path()
            ctx.move_to(*tips[0])
            ctx.curve_to(dep * 1.2, -L * 0.3, dep * 1.2, L * 0.3, *tips[1])
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(w + lw * 1.4)
            ctx.stroke_preserve()
            ctx.set_source_rgb(*col)
            ctx.set_line_width(w)
            ctx.stroke()
            ctx.new_path()
            ctx.move_to(*tips[0])
            ctx.line_to(-dep * 0.2 - pull, 0)
            ctx.line_to(*tips[1])
            ctx.set_source_rgb(*color_of(spec, p.get("string", "white")))
            ctx.set_line_width(lw * 0.5)
            ctx.stroke()
            if st.get("arrow", p.get("arrow", False)):
                ax = -dep * 0.2 - pull
                ctx.move_to(ax, 0)
                ctx.line_to(ax + p.get("arrow_len", 0.32), 0)
                ctx.set_source_rgb(*INK)
                ctx.set_line_width(lw * 0.9)
                ctx.stroke()
                hx = ax + p.get("arrow_len", 0.32)
                ctx.move_to(hx + 0.03, 0)
                ctx.line_to(hx, -0.01)
                ctx.line_to(hx, 0.01)
                ctx.close_path()
                ctx.set_source_rgb(*color_of(spec, "steel"))
                ctx.fill()
        elif typ == "flame":
            x, y, r = p["x"], p.get("y", 0.0), p["r"]
            fl = 1 + 0.12 * math.sin(t * 23.0) + 0.07 * math.sin(t * 37.0 + 1)
            sw = 0.25 * math.sin(t * 17.0)
            for k, (cc, s) in enumerate(((color_of(spec, "flame"), 1.0), ((1.0, 0.86, 0.45), 0.55))):
                ctx.new_path()
                ctx.move_to(x - r * s, y)
                ctx.curve_to(x - r * s, y - r * s * 0.9, x + r * 1.6 * s * fl, y - r * s * 0.7 + sw * r * s,
                             x + r * 2.6 * s * fl, y + sw * r * s)
                ctx.curve_to(x + r * 1.6 * s * fl, y + r * s * 0.7 + sw * r * s, x - r * s, y + r * s * 0.9,
                             x - r * s, y)
                ctx.close_path()
                ctx.set_source_rgb(*cc)
                if k == 0:
                    ctx.fill_preserve()
                    ctx.set_source_rgba(*INK, 0.7)
                    ctx.set_line_width(lw * 0.6)
                    ctx.stroke()
                else:
                    ctx.fill()
        elif typ == "cloth":
            x0, x1, h = p["x0"], p["x1"], p["h"]
            ctx.new_path()
            n = 10
            # a flag hangs from the haft toward +y (down the pole is -x); it waves along its length
            L = p.get("len", 0.3)
            ctx.move_to(x1, 0)
            for i in range(1, n + 1):
                u = i / n
                wv = math.sin(t * 6.0 - u * 4.0) * 0.035 * u
                ctx.line_to(x1 + wv, u * L)
            for i in range(n, -1, -1):
                u = i / n
                wv = math.sin(t * 6.0 - u * 4.0 + 0.6) * 0.035 * u
                ctx.line_to(x1 - h + wv, u * L)
            ctx.close_path()
            _fill(ctx, col, p, lw * 0.8, L)


# --------------------------------------------------------------------------- held and worn
def held_angle(spec, st, wrist, elbow, facing):
    if st.get("ang") is not None:
        return st["ang"]
    af = math.atan2(wrist[1] - elbow[1], wrist[0] - elbow[0])
    hold = math.radians(st.get("hold", spec.get("hold", 90.0)))
    return af - facing * hold


def draw_at(ctx, spec, st, origin, ang, sc, lw, t=0.0, mirror=1):
    """draw an item with its grip at screen point `origin`, pointing along `ang` (screen radians)"""
    ctx.save()
    ctx.translate(*origin)
    ctx.rotate(ang)
    ctx.scale(sc, sc * mirror)
    draw_parts(ctx, spec, st, lw / sc, t)
    ctx.restore()


def draw_shape(pr, st, ch, ctx, wrist, elbow, sc, t, lw):
    facing = getattr(ch, "facing_dir", 1)
    if hasattr(ch, "_facing"):
        facing = ch._facing
    d = math.dist(wrist, elbow) + 1e-6
    fist = (wrist[0] + (wrist[0] - elbow[0]) / d * 0.026 * sc, wrist[1] + (wrist[1] - elbow[1]) / d * 0.026 * sc)
    ang = held_angle(pr, st, wrist, elbow, facing)
    mirror = facing if st.get("mirror") is None else st["mirror"]
    draw_at(ctx, pr, st, fist, ang, sc, lw, t, mirror)
    # the fist closes over the grip: redraw a small knuckle cap so the item sits in the hand
    if pr.get("over_hand", True):
        import rig_ww1 as W
        ctx.new_path()
        ctx.arc(fist[0], fist[1], 0.016 * sc, 0, math.tau)
        ctx.set_source_rgb(*W.SKIN)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(lw * 0.7)
        ctx.stroke()


def tip_point(pr, st, wrist, elbow, sc, facing):
    ang = held_angle(pr, st, wrist, elbow, facing)
    tx, ty = pr.get("attach", {}).get("tip", [0.3, 0.0])
    ty *= facing
    c, s = math.cos(ang), math.sin(ang)
    return (wrist[0] + (c * tx - s * ty) * sc, wrist[1] + (s * tx + c * ty) * sc)


MOUNTS = {
    # where on the body a worn item hangs, and at what angle (radians, for a character facing right)
    "hip": dict(joint="hip", off=(0.035, 0.02), ang=math.radians(112)),
    "hip_l": dict(joint="hip", off=(0.035, 0.02), ang=math.radians(112)),
    "hip_r": dict(joint="hip", off=(-0.02, 0.02), ang=math.radians(105)),
    "back": dict(joint="neck", off=(-0.05, -0.02), ang=math.radians(70)),
    "belt": dict(joint="hip", off=(0.02, -0.01), ang=math.radians(100)),
}


def draw_worn(pr, ch, ctx, bk, where):
    m = MOUNTS.get(where) or MOUNTS["hip"]
    pts, sc = bk.pts, bk.sc
    j = pts.get(m["joint"]) or pts["hip"]
    f = bk.facing
    k = bk.side            # 0 front .. 1 profile
    ox = m["off"][0] * f * sc * k
    origin = (j[0] + ox, j[1] + m["off"][1] * sc)
    ang = m["ang"]
    if f < 0:
        ang = math.pi - ang
    ang = lerp(math.pi / 2, ang, max(k, 0.25))      # seen from the front, things hang straight down
    st = {"sheathed": True}
    spec = dict(pr)
    if pr.get("sheath"):
        spec = dict(pr, parts=[p for p in pr["parts"] if p.get("hilt")] + pr["sheath"])
    draw_at(ctx, spec, st, origin, ang, sc, bk.lw, bk.t, f)
