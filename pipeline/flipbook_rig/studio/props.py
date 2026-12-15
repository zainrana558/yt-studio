"""
props.py: hand-held and saddle props, described by library/props/*.json and drawn here by kind.

A prop file says what it is and how it is held:
    {"name": "...", "kind": "spear", "attach": "hand", "grip": 0.4, "length": 1.85, ...}
    {"name": "...", "kind": "shield", "attach": "hand", "shape": "round", "radius": 0.15, ...}
Per frame the scene sets the prop's state: a spear's screen angle "ang" (radians, 0 = pointing right,
-pi/2 = straight up) and "grip" (0..1 from the butt); a shield's "ang" (tilt) and "k" (0 edge-on .. 1 facing
the camera). New kinds: add a draw_<kind> function and list it in KINDS.
"""
import math

import cairo

import rig2d as R
from rig2d import clamp, hexrgb, lerp
from parts import INK, fillink, light as _light

STEEL = {"steel": "#A2A8AC", "steel_sh": "#5E6468"}


def col(pr, k):
    return hexrgb(pr.get(k, STEEL[k]))


def spear_points(pr, st, wrist, sc):
    sp = pr
    a = st["ang"]
    L = sp["length"] * sc * 0.5           # spear length (rider is about 0.5 scale tall to the shoulders)
    g = st.get("grip", 0.35)
    ca, sa = math.cos(a), math.sin(a)
    butt = (wrist[0] - ca * L * g, wrist[1] - sa * L * g)
    head = (wrist[0] + ca * L * (1 - g), wrist[1] + sa * L * (1 - g))
    return butt, head

def draw_spear(pr, st, ch, ctx, wrist, elbow, sc, t, lw):
    sp = pr
    a = st["ang"]
    butt, head = spear_points(pr, st, wrist, sc)
    ca, sa = math.cos(a), math.sin(a)
    nx, ny = -sa, ca
    w = sp["shaft_w"] * sc
    bl = sp["blade_len"] * sc * 0.5
    shaft_end = (head[0] - ca * bl * 0.95, head[1] - sa * bl * 0.95)
    # shaft
    ctx.new_path()
    ctx.move_to(butt[0] + nx * w * 0.5, butt[1] + ny * w * 0.5)
    ctx.line_to(shaft_end[0] + nx * w * 0.42, shaft_end[1] + ny * w * 0.42)
    ctx.line_to(shaft_end[0] - nx * w * 0.42, shaft_end[1] - ny * w * 0.42)
    ctx.line_to(butt[0] - nx * w * 0.5, butt[1] - ny * w * 0.5)
    ctx.close_path()
    shaft = hexrgb(sp["shaft"])
    g = cairo.LinearGradient(butt[0] + nx * w, butt[1] + ny * w, butt[0] - nx * w, butt[1] - ny * w)
    g.add_color_stop_rgb(0, *_light(shaft, 0.3))
    g.add_color_stop_rgb(1, *R.shade(shaft, 0.6))
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(lw * 0.8)
    ctx.stroke()
    # wood grain and grip wrap
    ctx.set_source_rgba(*R.shade(shaft, 0.55), 0.7)
    ctx.set_line_width(lw * 0.3)
    Lsh = math.dist(butt, shaft_end)
    for f in (0.1, 0.45, 0.8):
        px, py = butt[0] + ca * Lsh * f, butt[1] + sa * Lsh * f
        ctx.move_to(px, py)
        ctx.line_to(px + ca * Lsh * 0.12, py + sa * Lsh * 0.12)
    ctx.stroke()
    gr = st.get("grip", 0.35)
    for k in range(-2, 3):
        px, py = butt[0] + ca * Lsh * (gr + 0.12) + ca * k * 0.012 * sc, butt[1] + sa * Lsh * (gr + 0.12) + sa * k * 0.012 * sc
        ctx.move_to(px + nx * w * 0.6, py + ny * w * 0.6)
        ctx.line_to(px - nx * w * 0.6 + ca * 0.008 * sc, py - ny * w * 0.6 + sa * 0.008 * sc)
    ctx.set_source_rgba(*INK, 0.6)
    ctx.set_line_width(lw * 0.35)
    ctx.stroke()
    # butt spike
    ctx.new_path()
    ctx.move_to(butt[0] + nx * w * 0.55, butt[1] + ny * w * 0.55)
    ctx.line_to(butt[0] - ca * 0.03 * sc, butt[1] - sa * 0.03 * sc)
    ctx.line_to(butt[0] - nx * w * 0.55, butt[1] - ny * w * 0.55)
    ctx.close_path()
    fillink(ctx, col(pr, "steel_sh"), lw * 0.6)
    # socket
    s0 = (shaft_end[0] - ca * 0.03 * sc, shaft_end[1] - sa * 0.03 * sc)
    ctx.new_path()
    ctx.move_to(s0[0] + nx * w * 0.55, s0[1] + ny * w * 0.55)
    ctx.line_to(shaft_end[0] + nx * w * 0.5, shaft_end[1] + ny * w * 0.5)
    ctx.line_to(shaft_end[0] - nx * w * 0.5, shaft_end[1] - ny * w * 0.5)
    ctx.line_to(s0[0] - nx * w * 0.55, s0[1] - ny * w * 0.55)
    ctx.close_path()
    fillink(ctx, col(pr, "steel"), lw * 0.6)
    # blade
    steel = col(pr, "steel")
    bw = (0.034 if sp["blade"] == "leaf" else 0.018) * sc
    base = shaft_end
    ctx.new_path()
    ctx.move_to(*base)
    if sp["blade"] == "leaf":
        ctx.curve_to(base[0] + ca * bl * 0.25 + nx * bw * 1.1, base[1] + sa * bl * 0.25 + ny * bw * 1.1,
                     base[0] + ca * bl * 0.7 + nx * bw * 0.6, base[1] + sa * bl * 0.7 + ny * bw * 0.6,
                     head[0], head[1])
        ctx.curve_to(base[0] + ca * bl * 0.7 - nx * bw * 0.6, base[1] + sa * bl * 0.7 - ny * bw * 0.6,
                     base[0] + ca * bl * 0.25 - nx * bw * 1.1, base[1] + sa * bl * 0.25 - ny * bw * 1.1,
                     *base)
    else:
        ctx.line_to(base[0] + nx * bw, base[1] + ny * bw)
        ctx.line_to(head[0], head[1])
        ctx.line_to(base[0] - nx * bw, base[1] - ny * bw)
    ctx.close_path()
    g = cairo.LinearGradient(base[0] + nx * bw, base[1] + ny * bw, base[0] - nx * bw, base[1] - ny * bw)
    g.add_color_stop_rgb(0, *_light(steel, 0.5))
    g.add_color_stop_rgb(0.5, *steel)
    g.add_color_stop_rgb(1, *col(pr, "steel_sh"))
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(lw * 0.8)
    ctx.stroke()
    # midrib
    ctx.move_to(*base)
    ctx.line_to(head[0] - ca * bl * 0.1, head[1] - sa * bl * 0.1)
    ctx.set_source_rgba(*INK, 0.5)
    ctx.set_line_width(lw * 0.35)
    ctx.stroke()
    # pennant (heavy) / tassel (quick) just behind the blade
    drag = ch.drag()
    at = (s0[0] - ca * 0.02 * sc, s0[1] - sa * 0.02 * sc)
    trail = -ch.facing_dir
    if "pennant" in sp:
        pl = 0.09 * sc
        wv = math.sin(t * 12) * 0.02 * sc
        p1 = (at[0] + trail * pl * (0.5 + 0.5 * drag), at[1] + pl * (0.45 - 0.35 * drag) + wv)
        ctx.new_path()
        ctx.move_to(*at)
        ctx.curve_to(at[0] + trail * pl * 0.4, at[1] - 0.01 * sc + wv, p1[0], p1[1] - 0.02 * sc, *p1)
        ctx.line_to(p1[0] - trail * pl * 0.25, p1[1] + 0.015 * sc)
        mid = (at[0] - ca * 0.05 * sc, at[1] - sa * 0.05 * sc)
        ctx.curve_to(p1[0] - trail * pl * 0.3, p1[1] + 0.03 * sc, mid[0] + trail * pl * 0.3,
                     mid[1] + 0.02 * sc, *mid)
        ctx.close_path()
        fillink(ctx, hexrgb(sp["pennant"][0]), lw * 0.6)
        ctx.move_to(at[0] + trail * pl * 0.1, at[1] + 0.012 * sc)
        ctx.line_to(p1[0] - trail * pl * 0.2, p1[1] + 0.006 * sc)
        ctx.set_source_rgb(*hexrgb(sp["pennant"][1]))
        ctx.set_line_width(0.006 * sc)
        ctx.stroke()
    else:
        tl = 0.06 * sc
        ctx.new_path()
        ctx.arc(at[0], at[1], 0.009 * sc, 0, 2 * math.pi)
        fillink(ctx, hexrgb(sp["tassel"]), lw * 0.5)
        for j in range(5):
            sw = math.sin(t * 10 + j) * 0.006 * sc
            ctx.move_to(at[0] + (j - 2) * 0.004 * sc, at[1])
            ctx.line_to(at[0] + (j - 2) * 0.005 * sc + trail * tl * drag * 0.8 + sw,
                        at[1] + tl * (1 - 0.6 * drag))
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(0.007 * sc)
        ctx.stroke_preserve()
        ctx.set_source_rgb(*hexrgb(sp["tassel"]))
        ctx.set_line_width(0.004 * sc)
        ctx.stroke()

def draw_shield(pr, st, ch, ctx, wrist, elbow, sc, t, lw):
    lk = pr
    k = clamp(st.get("k", 0.5), 0.15, 1.0)    # how much the face points at the camera
    rr = lk["radius"] * sc
    c = (lerp(elbow[0], wrist[0], 0.55), lerp(elbow[1], wrist[1], 0.55))
    rot = st.get("ang", 0.0)
    A, Bc = hexrgb(lk["face"][0]), hexrgb(lk["face"][1])
    steel, steel_sh = col(pr, "steel"), col(pr, "steel_sh")
    ctx.save()
    ctx.translate(*c)
    ctx.rotate(rot)
    # rim thickness seen at an angle
    ctx.save()
    ctx.scale(k, 1.0)
    ctx.new_path()
    ctx.arc(-0.06 * rr / max(k, 0.2) * (1 - k), 0, rr, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(*R.shade(A if lk["shape"] == "round" else steel, 0.5))
    ctx.fill()
    ctx.save()
    ctx.scale(k, 1.0)
    ctx.new_path()
    ctx.arc(0, 0, rr, 0, 2 * math.pi)
    ctx.restore()
    if lk["shape"] == "round":
        ctx.set_source_rgb(*A)
        ctx.fill_preserve()
        ctx.save()
        ctx.clip()
        # painted quarters and plank lines
        ctx.set_source_rgb(*Bc)
        ctx.save()
        ctx.scale(k, 1.0)
        ctx.move_to(0, 0)
        ctx.arc(0, 0, rr, -math.pi / 2, 0)
        ctx.close_path()
        ctx.move_to(0, 0)
        ctx.arc(0, 0, rr, math.pi / 2, math.pi)
        ctx.close_path()
        ctx.restore()
        ctx.fill()
        ctx.set_source_rgba(*INK, 0.3)
        ctx.set_line_width(0.003 * sc)
        for j in range(-3, 4):
            ctx.move_to(j * rr * 0.28 * k, -rr)
            ctx.line_to(j * rr * 0.28 * k, rr)
        ctx.stroke()
        g = cairo.RadialGradient(-rr * 0.4 * k, -rr * 0.4, 0, 0, 0, rr * 1.1)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.18)
        g.add_color_stop_rgba(1, 0, 0, 0, 0.25)
        ctx.set_source(g)
        ctx.paint()
        ctx.restore()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(lw_ := 0.01 * sc)
        ctx.stroke()
        # iron rim
        ctx.save()
        ctx.scale(k, 1.0)
        ctx.new_path()
        ctx.arc(0, 0, rr * 0.95, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgb(*steel_sh)
        ctx.set_line_width(0.009 * sc)
        ctx.stroke()
        for j in range(8):
            a = j / 8 * 2 * math.pi
            ctx.new_path()
            ctx.arc(math.cos(a) * rr * 0.95 * k, math.sin(a) * rr * 0.95, 0.006 * sc, 0, 2 * math.pi)
            ctx.set_source_rgb(*_light(steel, 0.3))
            ctx.fill()
        boss_r = rr * 0.3
    else:
        g = cairo.RadialGradient(-rr * 0.4 * k, -rr * 0.4, 0, 0, 0, rr * 1.1)
        g.add_color_stop_rgb(0, *_light(steel, 0.5))
        g.add_color_stop_rgb(1, *steel_sh)
        ctx.set_source(g)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(0.01 * sc)
        ctx.stroke()
        ctx.save()
        ctx.scale(k, 1.0)
        ctx.new_path()
        ctx.arc(0, 0, rr * 0.72, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgb(*Bc)
        ctx.set_line_width(0.012 * sc)
        ctx.stroke()
        boss_r = rr * 0.38
    # boss
    ctx.save()
    ctx.scale(k, 1.0)
    ctx.new_path()
    ctx.arc(0.08 * rr * (1 - k), 0, boss_r, 0, 2 * math.pi)
    ctx.restore()
    g = cairo.RadialGradient(-boss_r * 0.4 * k, -boss_r * 0.4, 0, 0, 0, boss_r)
    g.add_color_stop_rgb(0, *_light(steel, 0.6))
    g.add_color_stop_rgb(1, *steel_sh)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(0.008 * sc)
    ctx.stroke()
    ctx.restore()


import items as IT  # noqa: E402

def draw_sabre(pr, st, ch, ctx, wrist, elbow, sc, t, lw):
    """Curved cavalry sabre with brass D-guard, tapered blade, fuller, and pommel tassel."""
    a = st["ang"]
    butt, head = spear_points(pr, st, wrist, sc)
    ca, sa = math.cos(a), math.sin(a)
    nx, ny = -sa, ca
    curve_dir = pr.get("curve", 1.0) * ch.facing_dir
    L = math.dist(butt, head)
    guard = (wrist[0] + ca * 0.045 * sc, wrist[1] + sa * 0.045 * sc)
    pommel = (wrist[0] - ca * 0.075 * sc, wrist[1] - sa * 0.075 * sc)

    # Leather grip
    gw = 0.015 * sc
    ctx.new_path()
    ctx.move_to(pommel[0] + nx * gw, pommel[1] + ny * gw)
    ctx.line_to(guard[0] + nx * gw, guard[1] + ny * gw)
    ctx.line_to(guard[0] - nx * gw, guard[1] - ny * gw)
    ctx.line_to(pommel[0] - nx * gw, pommel[1] - ny * gw)
    ctx.close_path()
    fillink(ctx, hexrgb(pr.get("grip_col", "#4A2E1B")), lw * 0.7)

    # Brass pommel + D-guard bow
    brass = hexrgb(pr.get("brass", "#D6A83A"))
    ctx.new_path()
    ctx.arc(pommel[0], pommel[1], 0.018 * sc, 0, 2 * math.pi)
    fillink(ctx, brass, lw * 0.65)
    ctx.new_path()
    ctx.move_to(guard[0] + nx * 0.055 * sc * curve_dir, guard[1] + ny * 0.055 * sc * curve_dir)
    ctx.line_to(guard[0] - nx * 0.045 * sc * curve_dir, guard[1] - ny * 0.045 * sc * curve_dir)
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(lw * 1.45)
    ctx.stroke_preserve()
    ctx.set_source_rgb(*brass)
    ctx.set_line_width(lw * 0.85)
    ctx.stroke()

    # Curved steel blade
    steel, steel_sh = col(pr, "steel"), col(pr, "steel_sh")
    bw = pr.get("blade_w", 0.032) * sc
    bend = pr.get("bend", 0.09) * L * curve_dir
    mid_x = lerp(guard[0], head[0], 0.55) + nx * bend
    mid_y = lerp(guard[1], head[1], 0.55) + ny * bend
    ctx.new_path()
    ctx.move_to(guard[0] + nx * bw * 0.55, guard[1] + ny * bw * 0.55)
    ctx.curve_to(mid_x + nx * bw * 0.65, mid_y + ny * bw * 0.65,
                 lerp(mid_x, head[0], 0.7) + nx * bw * 0.45, lerp(mid_y, head[1], 0.7) + ny * bw * 0.45,
                 head[0], head[1])
    ctx.curve_to(lerp(mid_x, head[0], 0.65) - nx * bw * 0.35, lerp(mid_y, head[1], 0.65) - ny * bw * 0.35,
                 mid_x - nx * bw * 0.45, mid_y - ny * bw * 0.45,
                 guard[0] - nx * bw * 0.45, guard[1] - ny * bw * 0.45)
    ctx.close_path()
    g = cairo.LinearGradient(mid_x + nx * bw, mid_y + ny * bw, mid_x - nx * bw, mid_y - ny * bw)
    g.add_color_stop_rgb(0, *_light(steel, 0.55))
    g.add_color_stop_rgb(0.55, *steel)
    g.add_color_stop_rgb(1, *steel_sh)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(lw * 0.8)
    ctx.stroke()

    # Fuller groove
    ctx.new_path()
    ctx.move_to(guard[0] + ca * 0.04 * sc, guard[1] + sa * 0.04 * sc)
    ctx.curve_to(mid_x, mid_y, lerp(mid_x, head[0], 0.55), lerp(mid_y, head[1], 0.55),
                 lerp(guard[0], head[0], 0.78) + nx * bend * 0.55, lerp(guard[1], head[1], 0.78) + ny * bend * 0.55)
    ctx.set_source_rgba(*INK, 0.45)
    ctx.set_line_width(lw * 0.35)
    ctx.stroke()

KINDS = {"spear": draw_spear, "shield": draw_shield, "sabre": draw_sabre, "shape": IT.draw_shape}


class Prop:
    def __init__(self, spec):
        self.spec = dict(spec)
        self.kind = spec["kind"]
        self.state = {"ang": None if self.kind == "shape" else 0.0, "grip": spec.get("grip", 0.35), "k": 0.55}

    def draw(self, ch, ctx, wrist, elbow, sc, t, lw):
        if self.state.get("hidden"):
            return
        KINDS[self.kind](self.spec, self.state, ch, ctx, wrist, elbow, sc, t, lw)

    def tip(self, wrist, sc, elbow=None, facing=1):
        """spear: (butt, head) in screen space for the given grip point; shape items: the tip point"""
        if self.kind == "shape":
            return IT.tip_point(self.spec, self.state, wrist, elbow or wrist, sc, facing)
        return spear_points(self.spec, self.state, wrist, sc)

    def draw_worn(self, ch, ctx, bk, where):
        """an item hung on the body (sword at the hip, rifle on the back); only shape items can be worn"""
        if self.kind == "shape" and not self.state.get("hidden"):
            IT.draw_worn(self.spec, ch, ctx, bk, where)
