"""
parts.py: the wardrobe library for the biped skeleton.

Every part is a small drawing function registered under a slot and a name:

    @part("helmet", "spangenhelm")
    def spangenhelm(ch, ctx, hd, opt): ...

A look file picks parts by name, e.g. "parts": {"helmet": "spangenhelm", "facial_hair": ["full_beard"]}.
A part entry may also be a dict with options: {"kind": "riding_boots", "spur": true}.
Colours come from the look's "colors" (ch.col("steel")), so the same part can be any colour.

Slots and when they are drawn (biped.py calls them):
  hair_back     behind the skull (braid, mail curtain)            hd = head frame
  helmet        over the head; may also draw behind it (plume, scarf) via "<name>.back"
  facial_hair   under the face features (beard) or over them (mustache), see FRONT/AFTER below
  coat          texture on the tunic (quilting, split and sash band)   tf = torso frame
  armour        over the chest (scale vest, lamellar)
  waist         belt or sash
  collar        fur collar, high collar
  shoulder      pauldron or cloth wrap on each arm                 ar = arm frame
  bracer        forearm guard
  legwear       trousers and boots (replaces the stick leg)        lg = leg frame
"""
import math

import cairo

import rig2d as R
import rig_stick as RS
import rig_ww1 as W
from rig2d import clamp, hexrgb, lerp

INK = W.INK
REGISTRY = {}
AFTER_FACE = {"bushy_mustache", "curled_mustache", "goatee", "full_beard", "short_beard", "long_beard", "chinstrap"}   # facial hair drawn over the face features


def part(slot, name):
    def deco(fn):
        REGISTRY[(slot, name)] = fn
        return fn
    return deco


def light(c, k):
    return tuple(v + (1 - v) * k for v in c)


def fillink(ctx, col, lw, preserve=False):
    ctx.set_source_rgb(*col)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(lw)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if preserve:
        ctx.stroke_preserve()
    else:
        ctx.stroke()


class Frame(dict):
    """attribute access for the drawing context handed to a part"""
    __getattr__ = dict.__getitem__


# =========================================================================== legs
@part("legwear", "riding_boots")
def riding_boots(ch, ctx, lg, opt):
    hp, kn, an, to, sc, lw = lg.hp, lg.kn, lg.an, lg.to, lg.sc, lg.lw
    pants, pants_sh, boots = ch.col("pants"), ch.col("pants_sh"), ch.col("boots")
    pts = RS._noodle(hp, kn, an)
    n = len(pts) - 1
    wm = opt.get("width", 1.35)
    ch._limb(ctx, pts, ((0.0, 0.5, pants), (0.5, 1.0, boots)), sc, taper=0.9, wmul=wm)
    th = pts[int(0.42 * n)]
    ch._cap_soft(ctx, hp, th, opt.get("thigh", 0.045) * sc, 0.019 * sc, pants, pants_sh, lw)
    # turned-down boot top
    bt, b2 = pts[int(0.5 * n)], pts[int(0.5 * n) + 1]
    a = math.atan2(b2[1] - bt[1], b2[0] - bt[0])
    ch._cap_soft(ctx, (bt[0] - math.cos(a) * 0.004 * sc, bt[1] - math.sin(a) * 0.004 * sc),
                 (bt[0] + math.cos(a) * 0.022 * sc, bt[1] + math.sin(a) * 0.022 * sc),
                 0.024 * sc, 0.022 * sc, light(boots, 0.18), boots, lw * 0.8)
    ang = math.atan2(to[1] - an[1], to[0] - an[0])
    heel = (an[0] - math.cos(ang) * 0.016 * sc, an[1] + 0.002 * sc)
    curl = opt.get("upturned_toe", False)
    tip = (to[0] + math.cos(ang) * (0.02 if curl else 0.014) * sc, to[1] - (0.006 * sc if curl else 0.0))
    ch._cap_soft(ctx, heel, tip, 0.026 * sc, 0.019 * sc, boots, R.shade(boots, 0.55), lw)
    if opt.get("spur"):
        sx, sy = heel[0] - math.cos(ang) * 0.026 * sc, heel[1] - 0.004 * sc
        ctx.new_path()
        ctx.move_to(heel[0], heel[1])
        ctx.line_to(sx, sy)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(0.009 * sc)
        ctx.stroke()
        ctx.arc(sx, sy, 0.009 * sc, 0, 2 * math.pi)
        fillink(ctx, ch.col("steel"), lw * 0.5)
    if curl:
        ctx.move_to(heel[0], heel[1] + 0.012 * sc)
        ctx.curve_to(lerp(heel[0], tip[0], 0.5), heel[1] + 0.02 * sc, tip[0], tip[1] + 0.012 * sc,
                     tip[0] + math.cos(ang) * 0.008 * sc, tip[1] - 0.004 * sc)
        ctx.set_source_rgba(*INK, 0.6)
        ctx.set_line_width(lw * 0.45)
        ctx.stroke()


# =========================================================================== arms
def _arm_pts(ch, ar):
    return RS._noodle(ar.sh, ar.el, ar.wr, push=ch._arm_push(ar.sh, ar.el, ar.wr, ar.side))


@part("bracer", "leather")
@part("bracer", "steel")
def bracer(ch, ctx, ar, opt):
    sc, lw = ar.sc, ar.lw
    pts = _arm_pts(ch, ar)
    n = len(pts) - 1
    a0, a1 = pts[int(0.62 * n)], pts[int(0.92 * n)]
    kind = opt.get("kind", "leather")
    col = ch.col("leather") if kind == "leather" else ch.col("steel")
    sh_ = ch.col("leather_sh") if kind == "leather" else ch.col("steel_sh")
    ch._cap_soft(ctx, a0, a1, 0.021 * sc, 0.018 * sc, col, sh_, lw * 0.9)
    ang = math.atan2(a1[1] - a0[1], a1[0] - a0[0])
    nx, ny = -math.sin(ang), math.cos(ang)
    for f in (0.33, 0.66):
        px, py = lerp(a0[0], a1[0], f), lerp(a0[1], a1[1], f)
        ctx.move_to(px - nx * 0.019 * sc, py - ny * 0.019 * sc)
        ctx.line_to(px + nx * 0.019 * sc, py + ny * 0.019 * sc)
    ctx.set_source_rgba(*INK, 0.5)
    ctx.set_line_width(lw * 0.4)
    ctx.stroke()


@part("shoulder", "plate_pauldron")
def plate_pauldron(ch, ctx, ar, opt):
    sc, lw, sh = ar.sc, ar.lw, ar.sh
    pts = _arm_pts(ch, ar)
    s1 = pts[int(0.22 * (len(pts) - 1))]
    a = math.atan2(s1[1] - sh[1], s1[0] - sh[0])
    for k in range(3):
        c = (lerp(sh[0], s1[0], 0.1 + 0.3 * k), lerp(sh[1], s1[1], 0.1 + 0.3 * k))
        rr = (0.036 - 0.004 * k) * sc
        ctx.new_path()
        ctx.save()
        ctx.translate(*c)
        ctx.rotate(a - math.pi / 2)
        ctx.scale(1.0, 0.62)
        ctx.arc(0, 0, rr, math.pi, 2 * math.pi)
        ctx.close_path()
        ctx.restore()
        g = cairo.LinearGradient(c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr)
        g.add_color_stop_rgb(0, *light(ch.col("steel"), 0.35))
        g.add_color_stop_rgb(1, *ch.col("steel_sh"))
        ctx.set_source(g)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(lw * 0.8)
        ctx.stroke()


@part("shoulder", "cloth_wrap")
def cloth_wrap(ch, ctx, ar, opt):
    pts = _arm_pts(ch, ar)
    s1 = pts[int(0.18 * (len(pts) - 1))]
    ch._cap_soft(ctx, ar.sh, s1, 0.02 * ar.sc, 0.018 * ar.sc, ch.col("wrap"), ch.col("wrap_sh"), ar.lw * 0.8)


# =========================================================================== torso
@part("coat", "quilted")
def quilted(ch, ctx, tf, opt):
    ctx.set_source_rgba(*INK, 0.28)
    ctx.set_line_width(tf.lw_in * 0.5)
    for k in range(-6, 7):
        xx = tf.ox + k * 0.016 * tf.sc * tf.kx
        ctx.move_to(*tf.B(xx, -tf.L))
        ctx.line_to(*tf.B(xx * 1.1, tf.skirt))
    ctx.stroke()


@part("coat", "split_hem")
def split_hem(ch, ctx, tf, opt):
    sc = tf.sc
    ctx.set_source_rgb(*ch.col("sash"))
    ctx.rectangle(-tf.wb * 1.5, tf.skirt - 0.012 * sc, tf.wb * 3, 0.014 * sc)
    ctx.fill()
    ctx.move_to(*tf.B(tf.ox, -tf.L * 0.1))
    ctx.line_to(*tf.B(tf.ox + tf.facing * 0.01 * sc, tf.skirt))
    ctx.set_source_rgba(*INK, 0.6)
    ctx.set_line_width(tf.lw_in * 0.8)
    ctx.stroke()


def _lit(xx, tf):
    return 0.5 + 0.5 * math.cos((xx - tf.ox + tf.wt * 0.4) / (tf.wt * 1.4) * 1.6)


@part("armour", "scale_vest")
def scale_vest(ch, ctx, tf, opt):
    sc, L, wt, B = tf.sc, tf.L, tf.wt, tf.B
    top, bot = -L * 0.97, -L * 0.02 + 0.03 * sc
    steel, steel_sh = ch.col("steel"), ch.col("steel_sh")
    ctx.save()
    ctx.rectangle(-wt * 1.6, top, wt * 3.2, bot - top)
    ctx.clip()
    rows = opt.get("rows", 11)
    sw_ = 0.021 * sc * tf.kx
    for i in range(rows):
        yy = lerp(top, bot, i / (rows - 1))
        off = (sw_ * 0.5) if i % 2 else 0.0
        for k in range(-9, 10):
            xx = tf.ox + k * sw_ + off
            cx_, cy_ = B(xx, yy)
            ctx.new_path()
            ctx.move_to(cx_ - sw_ * 0.55, cy_ - 0.004 * sc)
            ctx.line_to(cx_ - sw_ * 0.55, cy_ + 0.01 * sc)
            ctx.curve_to(cx_ - sw_ * 0.55, cy_ + 0.024 * sc, cx_ + sw_ * 0.55, cy_ + 0.024 * sc,
                         cx_ + sw_ * 0.55, cy_ + 0.01 * sc)
            ctx.line_to(cx_ + sw_ * 0.55, cy_ - 0.004 * sc)
            ctx.close_path()
            lit = _lit(xx, tf)
            ctx.set_source_rgb(*[lerp(a, b, lit) for a, b in zip(steel_sh, light(steel, 0.25))])
            ctx.fill_preserve()
            ctx.set_source_rgba(*INK, 0.75)
            ctx.set_line_width(tf.lw_in * 0.45)
            ctx.stroke()
    ctx.restore()
    ctx.new_path()
    ctx.rectangle(-wt * 1.6, bot - 0.002 * sc, wt * 3.2, 0.004 * sc)
    ctx.set_source_rgba(*INK, 0.8)
    ctx.fill()


@part("armour", "plate_carrier")
def plate_carrier(ch, ctx, tf, opt):
    """modern body armour: a padded vest with a row of magazine pouches and shoulder straps"""
    sc, L, wt, B = tf.sc, tf.L, tf.wt, tf.B
    top, bot = -L * 0.9, -L * 0.08
    col = ch.col(opt.get("col", "steel"))
    sh = ch.col("steel_sh") if "steel_sh" in ch.look else R.shade(col, 0.6)

    def quad(x0, y0, x1, y1, rad=0.01):
        pts = [B(x0, y0), B(x1, y0), B(x1, y1), B(x0, y1)]
        ctx.new_path()
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.close_path()

    ctx.save()
    ctx.rectangle(-wt * 1.6, top, wt * 3.2, bot - top)
    ctx.clip()
    # the vest panel, lit across the chest
    for k in range(12):
        x0 = tf.ox - wt * 1.5 + k * wt * 0.25
        quad(x0, top, x0 + wt * 0.26, bot)
        lit = _lit(x0 + wt * 0.12, tf)
        ctx.set_source_rgb(*[lerp(a, b, lit) for a, b in zip(sh, light(col, 0.15))])
        ctx.fill()
    # pouches across the belly
    pw = wt * 0.42
    for k in (-1, 0, 1):
        xx = tf.ox + k * pw * 1.08 - pw / 2
        quad(xx, -L * 0.42, xx + pw, -L * 0.12)
        lit = _lit(xx + pw / 2, tf)
        ctx.set_source_rgb(*[lerp(a, b, lit) for a, b in zip(R.shade(sh, 0.9), col)])
        ctx.fill_preserve()
        ctx.set_source_rgba(*INK, 0.8)
        ctx.set_line_width(tf.lw_in * 0.5)
        ctx.stroke()
        quad(xx, -L * 0.42, xx + pw, -L * 0.34)
        ctx.set_source_rgba(*INK, 0.25)
        ctx.fill()
    ctx.restore()
    # outline of the vest and the shoulder straps
    ctx.new_path()
    ctx.rectangle(-wt * 1.6, top - 0.002 * sc, wt * 3.2, 0.004 * sc)
    ctx.rectangle(-wt * 1.6, bot - 0.002 * sc, wt * 3.2, 0.004 * sc)
    ctx.set_source_rgba(*INK, 0.8)
    ctx.fill()
    for k in (-1, 1):
        xx = tf.ox + k * wt * 0.55
        a, b = B(xx, -L * 1.0), B(xx, top)
        ctx.new_path()
        ctx.move_to(*a)
        ctx.line_to(*b)
        ctx.set_source_rgb(*sh)
        ctx.set_line_width(0.022 * sc)
        ctx.stroke()


@part("armour", "lamellar")
def lamellar(ch, ctx, tf, opt):
    sc, L, wt, B = tf.sc, tf.L, tf.wt, tf.B
    top, bot = -L * 0.97, -L * 0.02 + 0.05 * sc
    steel, steel_sh = ch.col("steel"), ch.col("steel_sh")
    ctx.save()
    ctx.rectangle(-wt * 1.6, top + 0.012 * sc, wt * 3.2, bot - top - 0.01 * sc)
    ctx.clip()
    rows = opt.get("rows", 8)
    pw = 0.012 * sc * tf.kx
    ph = (bot - top) / rows
    for i in range(rows):
        yy = top + 0.012 * sc + i * ph
        for k in range(-12, 13):
            xx = tf.ox + k * pw + (pw * 0.5 if i % 2 else 0)
            cx_, cy_ = B(xx, yy)
            ctx.new_path()
            ctx.rectangle(cx_ - pw * 0.45, cy_, pw * 0.9, ph * 0.92)
            lit = _lit(xx, tf)
            ctx.set_source_rgb(*[lerp(a, b, lit) for a, b in zip(steel_sh, light(steel, 0.3))])
            ctx.fill_preserve()
            ctx.set_source_rgba(*INK, 0.6)
            ctx.set_line_width(tf.lw_in * 0.35)
            ctx.stroke()
        ctx.move_to(-wt * 1.6, yy + ph * 0.5)
        ctx.line_to(wt * 1.6, yy + ph * 0.5)
        ctx.set_source_rgba(*ch.col("lacing"), 0.9)
        ctx.set_line_width(0.004 * sc)
        ctx.stroke()
    ctx.restore()
    ctx.move_to(*B(tf.ox - 0.03 * sc * tf.kx, top))
    ctx.line_to(*B(tf.ox, -L * 0.6))
    ctx.line_to(*B(tf.ox + 0.03 * sc * tf.kx, top))
    ctx.set_source_rgb(*ch.col("shirt"))
    ctx.set_line_width(0.012 * sc)
    ctx.stroke()


@part("waist", "belt_buckle")
def belt_buckle(ch, ctx, tf, opt):
    sc, L, ww = tf.sc, tf.L, tf.ww
    bh = 0.034 * sc
    ctx.new_path()
    ctx.rectangle(-ww * 1.5, -L * 0.05, ww * 3.0, bh)
    fillink(ctx, ch.col("leather"), tf.lw_in)
    if tf.front:
        ctx.new_path()
        ctx.rectangle(tf.ox - 0.02 * sc, -L * 0.05 - 0.004 * sc, 0.04 * sc, bh + 0.008 * sc)
        fillink(ctx, ch.col("brass"), tf.lw_in * 0.8)
        ctx.new_path()
        ctx.rectangle(tf.ox - 0.01 * sc, -L * 0.05 + 0.006 * sc, 0.02 * sc, bh - 0.012 * sc)
        ctx.set_source_rgb(*ch.col("leather_sh"))
        ctx.fill()


@part("waist", "sash_knot")
def sash_knot(ch, ctx, tf, opt):
    sc, L, ww, facing = tf.sc, tf.L, tf.ww, tf.facing
    bh = 0.034 * sc
    sash = ch.col("sash")
    ctx.new_path()
    ctx.move_to(-ww * 1.5, -L * 0.07)
    ctx.curve_to(-ww * 0.5, -L * 0.04, ww * 0.5, -L * 0.04, ww * 1.5, -L * 0.07)
    ctx.line_to(ww * 1.5, -L * 0.07 + bh * 1.1)
    ctx.curve_to(ww * 0.5, -L * 0.04 + bh * 1.2, -ww * 0.5, -L * 0.04 + bh * 1.2, -ww * 1.5, -L * 0.07 + bh * 1.1)
    ctx.close_path()
    fillink(ctx, sash, tf.lw_in)
    kx_ = -facing * ww * 0.9
    drag = ch.drag()
    for j, ln in enumerate((0.09, 0.075)):
        ctx.new_path()
        x0, y0 = kx_, -L * 0.04 + bh * 0.4
        sway = math.sin(tf.t * 9 + j) * 0.01 * sc
        tx = x0 - facing * (0.02 + 0.06 * drag) * sc + sway
        ty = y0 + ln * sc * (1 - 0.5 * drag)
        ctx.move_to(x0 - 0.008 * sc, y0)
        ctx.curve_to(x0 - 0.01 * sc, y0 + 0.03 * sc, tx - 0.01 * sc, ty - 0.02 * sc, tx - 0.008 * sc, ty)
        ctx.line_to(tx + 0.01 * sc, ty + 0.004 * sc)
        ctx.curve_to(tx + 0.008 * sc, ty - 0.02 * sc, x0 + 0.012 * sc, y0 + 0.03 * sc, x0 + 0.01 * sc, y0)
        ctx.close_path()
        fillink(ctx, R.shade(sash, 0.9 - 0.08 * j), tf.lw_in * 0.8)
    ctx.new_path()
    ctx.arc(kx_, -L * 0.04 + bh * 0.4, 0.012 * sc, 0, 2 * math.pi)
    fillink(ctx, sash, tf.lw_in * 0.8)


@part("collar", "fur")
def fur_collar(ch, ctx, tf, opt):
    sc, L = tf.sc, tf.L
    for k in range(-4, 5):
        cx_, cy_ = tf.B(tf.ox + k * 0.016 * sc * tf.kx, -L * 1.0)
        ctx.new_path()
        ctx.arc(cx_, cy_, 0.016 * sc, 0, 2 * math.pi)
        ctx.set_source_rgb(*ch.col("fur"))
        ctx.fill()
    ctx.set_source_rgba(*INK, 0.85)
    ctx.set_line_width(tf.lw_in * 0.7)
    for k in (-4, 4):
        cx_, cy_ = tf.B(tf.ox + k * 0.016 * sc * tf.kx, -L * 1.0)
        ctx.arc(cx_, cy_, 0.016 * sc, 0, 2 * math.pi)
        ctx.stroke()


@part("collar", "high_collar")
def high_collar(ch, ctx, tf, opt):
    L, wt = tf.L, tf.wt
    ctx.new_path()
    ctx.move_to(-wt * 0.5, -L * 0.97)
    ctx.line_to(-wt * 0.42, -L * 1.1)
    ctx.line_to(wt * 0.42, -L * 1.1)
    ctx.line_to(wt * 0.5, -L * 0.97)
    ctx.close_path()
    fillink(ctx, ch.col("shirt"), tf.lw_in)


# =========================================================================== head
@part("hair_back", "mail_aventail")
def mail_aventail(ch, ctx, hd, opt):
    r, back, drag = hd.r, hd.back, ch.drag()
    x0 = back * 0.55 * r
    ctx.new_path()
    ctx.move_to(back * 0.95 * r, -0.4 * r)
    ctx.curve_to(back * 1.2 * r, 0.1 * r, back * (1.15 + 0.15 * drag) * r, 0.7 * r, back * (1.0 + 0.2 * drag) * r,
                 1.05 * r)
    ctx.line_to(x0 - back * 0.2 * r, 1.1 * r)
    ctx.curve_to(x0, 0.6 * r, x0, 0.0, back * 0.6 * r, -0.4 * r)
    ctx.close_path()
    steel, steel_sh = ch.col("steel"), ch.col("steel_sh")
    ctx.set_source_rgb(*R.shade(steel, 0.8))
    ctx.fill_preserve()
    ctx.save()
    ctx.clip_preserve()
    ctx.set_source_rgba(*steel_sh, 0.9)
    ctx.set_line_width(hd.lw_in * 0.5)
    for i in range(18):
        for j in range(8):
            ctx.new_sub_path()
            ctx.arc(back * (0.4 + j * 0.1) * r + (0.05 * r if i % 2 else 0), -0.4 * r + i * 0.085 * r, 0.035 * r, 0,
                    2 * math.pi)
    ctx.stroke()
    ctx.restore()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(hd.lw)
    ctx.stroke()


@part("hair_back", "braid")
def braid(ch, ctx, hd, opt):
    r, back, drag, t = hd.r, hd.back, ch.drag(), hd.t
    hair, hair_sh = ch.col("hair"), ch.col("hair_sh")
    sway = math.sin(t * 7.0) * 0.08 * r
    p = [(back * 0.8 * r, -0.1 * r)]
    for i in range(1, 7):
        u = i / 6
        p.append((back * (0.85 + u * (0.25 + 0.9 * drag)) * r + sway * u, (-0.1 + u * (1.4 - 0.9 * drag)) * r))
    for i, (px, py) in enumerate(p):
        rr = (0.16 - 0.015 * i) * r
        ctx.new_path()
        ctx.arc(px, py, rr, 0, 2 * math.pi)
        g = cairo.RadialGradient(px - rr * 0.3, py - rr * 0.3, 0, px, py, rr)
        g.add_color_stop_rgb(0, *light(hair, 0.25))
        g.add_color_stop_rgb(1, *hair_sh)
        ctx.set_source(g)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(hd.lw_in)
        ctx.stroke()
    ex_, ey_ = p[-1]
    ctx.new_path()
    ctx.arc(ex_, ey_ + 0.12 * r, 0.06 * r, 0, 2 * math.pi)
    fillink(ctx, ch.col(opt.get("tie", "wrap")), hd.lw_in)


@part("facial_hair", "full_beard")
def full_beard(ch, ctx, hd, opt):
    r, sph, syaw, t = hd.r, hd.sph, hd.syaw, hd.t
    hair, hair_sh = ch.col("hair"), ch.col("hair_sh")
    fy = math.asin(clamp(syaw, -1, 1))
    lo, hi = -math.pi / 2 - fy + 0.02, math.pi / 2 - fy - 0.02
    hwk = ch.look.get("head_w", 1.0)
    length = opt.get("length", 1.0)

    def q(lon, lat, drop=0.0, fwd=0.0):
        lon = clamp(lon, lo, hi)
        x, y, _ = sph(lon, lat)
        return (x * hwk + fwd * syaw * r, y + drop * r * length)
    upper = [(-1.3, -0.3), (-1.2, -0.38), (-1.0, -0.5), (-0.7, -0.6), (-0.42, -0.62), (-0.26, -0.68),
             (-0.14, -0.84), (0.0, -0.87), (0.14, -0.84), (0.26, -0.68), (0.42, -0.62), (0.7, -0.6),
             (1.0, -0.5), (1.2, -0.38), (1.3, -0.3)]
    lower = [(1.3, -0.45, 0.03, 0), (1.15, -0.75, 0.08, 0), (0.8, -0.95, 0.16, 0.02), (0.4, -1.05, 0.26, 0.05),
             (0.0, -1.1, 0.34, 0.08), (-0.4, -1.05, 0.26, 0.05), (-0.8, -0.95, 0.16, 0.02),
             (-1.15, -0.75, 0.08, 0), (-1.3, -0.45, 0.03, 0)]
    U = [q(*p) for p in upper]
    Lw = [q(*p) for p in lower]
    sway = math.sin(t * 6.0) * 0.015 * r

    def beard():
        ctx.new_path()
        ctx.move_to(*U[0])
        for i in range(1, len(U)):
            ctx.line_to(*U[i])
        for i, p in enumerate(Lw):
            k = 0.035 * r if i % 2 else -0.01 * r
            ctx.line_to(p[0] + sway * (i / len(Lw)), p[1] + k)
        ctx.close_path()
    xs = [p[0] for p in U + Lw]
    ys = [p[1] for p in U + Lw]
    ch._soft(ctx, beard, light(hair, 0.1), hair_sh, hd.lw * 0.9, (min(xs), min(ys), max(xs), max(ys)))
    ctx.save()
    beard()
    ctx.clip()
    ctx.set_source_rgba(*light(hair, 0.35), 0.6)
    ctx.set_line_width(hd.lw_in * 0.6)
    for i in range(1, len(Lw) - 1):
        j = int(i / (len(Lw) - 1) * (len(U) - 1))
        a_, b_ = U[j], Lw[i]
        ctx.move_to(lerp(a_[0], b_[0], 0.25), lerp(a_[1], b_[1], 0.25))
        ctx.curve_to(lerp(a_[0], b_[0], 0.5) + 0.03 * r, lerp(a_[1], b_[1], 0.5), lerp(a_[0], b_[0], 0.75),
                     lerp(a_[1], b_[1], 0.75), lerp(a_[0], b_[0], 0.92), lerp(a_[1], b_[1], 0.92))
    ctx.stroke()
    ctx.restore()


def _mouth_pt(hd):
    mx, my, md = hd.sph(0.0, -0.5)
    return mx, my, md, clamp(md + 0.3, 0.35, 1.0)


@part("facial_hair", "bushy_mustache")
def bushy_mustache(ch, ctx, hd, opt):
    mx, my, md, k = _mouth_pt(hd)
    if md < -0.15:
        return
    r = hd.r
    for s in (1, -1):
        ctx.new_path()
        ctx.move_to(mx, my - 0.02 * r)
        ctx.curve_to(mx + s * 0.12 * r * k, my - 0.08 * r, mx + s * 0.3 * r * k, my - 0.02 * r,
                     mx + s * 0.34 * r * k, my + 0.1 * r)
        ctx.curve_to(mx + s * 0.22 * r * k, my + 0.06 * r, mx + s * 0.1 * r * k, my + 0.08 * r, mx, my + 0.04 * r)
        ctx.close_path()
        fillink(ctx, light(ch.col("hair"), 0.08), hd.lw_in)


@part("facial_hair", "curled_mustache")
def curled_mustache(ch, ctx, hd, opt):
    mx, my, md, k = _mouth_pt(hd)
    if md < -0.15:
        return
    r = hd.r
    for s in (1, -1):
        ctx.new_path()
        ctx.move_to(mx + s * 0.03 * r * k, my - 0.02 * r)
        ctx.curve_to(mx + s * 0.16 * r * k, my - 0.06 * r, mx + s * 0.28 * r * k, my + 0.04 * r,
                     mx + s * 0.36 * r * k, my - 0.04 * r)
        ctx.curve_to(mx + s * 0.4 * r * k, my - 0.08 * r, mx + s * 0.38 * r * k, my - 0.13 * r,
                     mx + s * 0.33 * r * k, my - 0.12 * r)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(0.06 * r)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke_preserve()
        ctx.set_source_rgb(*ch.col("hair"))
        ctx.set_line_width(0.034 * r)
        ctx.stroke()


@part("facial_hair", "goatee")
def goatee(ch, ctx, hd, opt):
    r = hd.r
    gx, gy, gd = hd.sph(0.04 * hd.syaw, -0.86)
    if gd <= -0.1:
        return
    k = clamp(gd + 0.3, 0.35, 1.0)
    ctx.new_path()
    ctx.move_to(gx - 0.06 * r * k, gy - 0.03 * r)
    ctx.line_to(gx + 0.06 * r * k, gy - 0.03 * r)
    ctx.line_to(gx + 0.01 * r, gy + 0.16 * r)
    ctx.close_path()
    fillink(ctx, ch.col("hair"), hd.lw_in * 0.8)


# ---------------------------------------------------------------- helmets
def _streamer(ctx, pts_t, pts_b, col, lw_in, notch=0.0):
    ctx.new_path()
    ctx.move_to(*pts_t[0])
    for q in pts_t[1:]:
        ctx.line_to(*q)
    if notch:
        ctx.line_to(pts_t[-1][0] + notch, (pts_t[-1][1] + pts_b[-1][1]) / 2)
    for q in reversed(pts_b):
        ctx.line_to(*q)
    ctx.close_path()
    y0 = min(p[1] for p in pts_t)
    y1 = max(p[1] for p in pts_b)
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *light(col, 0.18))
    g.add_color_stop_rgb(1, *R.shade(col, 0.6))
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(lw_in * 1.1)
    ctx.stroke()


@part("helmet", "spiked_wrap.back")
def spiked_wrap_back(ch, ctx, hd, opt):
    """the long end of the cloth wrap, streaming behind the head"""
    r, back, drag, t = hd.r, hd.back, ch.drag(), hd.t
    n = 12
    ln = (1.5 + 0.8 * drag) * r
    top_, bot_ = [], []
    for i in range(n + 1):
        u = i / n
        wv = math.sin(t * 10.0 - u * 5.0) * (0.06 + 0.14 * drag) * r * u
        cx_ = back * (0.75 * r + u * ln * (0.35 + 0.6 * drag))
        cy_ = -0.55 * r + u * ln * (0.85 - 0.75 * drag) + wv
        w = (0.14 - 0.06 * u) * r
        top_.append((cx_, cy_ - w))
        bot_.append((cx_, cy_ + w))
    _streamer(ctx, top_, bot_, ch.col("wrap"), hd.lw_in, notch=back * 0.08 * r)


@part("helmet", "spangenhelm")
def spangenhelm(ch, ctx, hd, opt):
    r, sph, syaw, t = hd.r, hd.sph, hd.syaw, hd.t
    steel, steel_sh = ch.col("steel"), ch.col("steel_sh")
    hwk = ch.look.get("head_w", 1.0)
    back, drag = hd.back, ch.drag()
    ox = hd.brim_cx * 0.5
    by = -0.3 * r
    w0, hh = 1.04 * r * hwk, 1.22 * r
    tip = (ox + syaw * 0.05 * r, by - hh)

    def dome():
        ctx.new_path()
        ctx.move_to(ox - w0, by)
        ctx.curve_to(ox - w0, by - hh * 0.55, tip[0] - w0 * 0.35, by - hh * 0.92, *tip)
        ctx.curve_to(tip[0] + w0 * 0.35, by - hh * 0.92, ox + w0, by - hh * 0.55, ox + w0, by)
        ctx.curve_to(ox + w0 * 0.5, by + 0.08 * r, ox - w0 * 0.5, by + 0.08 * r, ox - w0, by)
        ctx.close_path()
    if opt.get("plume", True):
        n, ln = 10, 1.4 * r
        pt, pb = [], []
        for i in range(n + 1):
            u = i / n
            wv = math.sin(t * 11.0 - u * 4.0) * (0.04 + 0.1 * drag) * r * u
            cx_ = tip[0] + back * u * ln * (0.55 + 0.4 * drag)
            cy_ = tip[1] - 0.12 * r + u * ln * (0.75 - 0.6 * drag) * u + wv
            w = (0.07 + 0.12 * math.sin(math.pi * min(1, u * 1.3))) * r
            pt.append((cx_, cy_ - w))
            pb.append((cx_, cy_ + w))
        _streamer(ctx, pt, pb, ch.col("plume"), hd.lw_in)
    ch._soft(ctx, dome, steel, steel_sh, hd.lw, (ox - w0, by - hh, ox + w0, by))
    ctx.save()
    dome()
    ctx.clip()
    for lon in (-1.0, -0.5, 0.0, 0.5, 1.0):
        bx, _, bd = sph(lon, 0.3)
        if bd < 0.05:
            continue
        bx *= hwk
        ctx.new_path()
        ctx.move_to(bx - 0.06 * r, by)
        ctx.curve_to(bx - 0.05 * r, by - hh * 0.5, lerp(bx, tip[0], 0.7), by - hh * 0.9, tip[0], tip[1])
        ctx.curve_to(lerp(bx, tip[0], 0.7), by - hh * 0.9, bx + 0.05 * r, by - hh * 0.5, bx + 0.06 * r, by)
        ctx.close_path()
        ctx.set_source_rgb(*R.shade(steel, 0.82))
        ctx.fill_preserve()
        ctx.set_source_rgba(*INK, 0.7)
        ctx.set_line_width(hd.lw_in * 0.6)
        ctx.stroke()
        for f in (0.2, 0.5):
            ctx.new_path()
            ctx.arc(bx + (tip[0] - bx) * f * 0.5, by - hh * f * 0.9, 0.025 * r, 0, 2 * math.pi)
            ctx.set_source_rgb(*INK)
            ctx.fill()
    ctx.restore()
    ctx.new_path()
    ctx.move_to(ox - w0 * 1.02, by - 0.1 * r)
    ctx.curve_to(ox - w0 * 0.5, by - 0.02 * r, ox + w0 * 0.5, by - 0.02 * r, ox + w0 * 1.02, by - 0.1 * r)
    ctx.line_to(ox + w0 * 1.02, by + 0.06 * r)
    ctx.curve_to(ox + w0 * 0.5, by + 0.14 * r, ox - w0 * 0.5, by + 0.14 * r, ox - w0 * 1.02, by + 0.06 * r)
    ctx.close_path()
    fillink(ctx, R.shade(steel, 0.75), hd.lw_in)
    for lon in (-1.1, -0.7, -0.35, 0.35, 0.7, 1.1):
        bx, _, bd = sph(lon, 0.3)
        if bd < 0.1:
            continue
        ctx.new_path()
        ctx.arc(bx * hwk, by + 0.035 * r, 0.025 * r, 0, 2 * math.pi)
        ctx.set_source_rgb(*light(steel, 0.4))
        ctx.fill()
    if opt.get("nasal", True):
        nx_, _, nd = sph(0.0, 0.3)
        if nd > 0.15:
            ny0, ny1 = by + 0.08 * r, sph(0.0, -0.36)[1]
            ctx.new_path()
            ctx.move_to(nx_ - 0.06 * r, ny0)
            ctx.line_to(nx_ + 0.06 * r, ny0)
            ctx.line_to(nx_ + 0.045 * r, ny1)
            ctx.curve_to(nx_ + 0.03 * r, ny1 + 0.05 * r, nx_ - 0.03 * r, ny1 + 0.05 * r, nx_ - 0.045 * r, ny1)
            ctx.close_path()
            g = cairo.LinearGradient(nx_ - 0.06 * r, 0, nx_ + 0.06 * r, 0)
            g.add_color_stop_rgb(0, *light(steel, 0.4))
            g.add_color_stop_rgb(1, *steel_sh)
            ctx.set_source(g)
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(hd.lw_in)
            ctx.stroke()
    return ox - 0.35 * r, by - 0.55 * r


@part("helmet", "spiked_wrap")
def spiked_wrap(ch, ctx, hd, opt):
    r, sph, syaw = hd.r, hd.sph, hd.syaw
    steel, steel_sh = ch.col("steel"), ch.col("steel_sh")
    hwk = ch.look.get("head_w", 1.0)
    ox = hd.brim_cx * 0.5
    by = -0.32 * r
    w0, hh = 0.98 * r * hwk, 0.95 * r
    sp_top = (ox + syaw * 0.04 * r, by - hh - 0.5 * r)

    def dome():
        ctx.new_path()
        ctx.move_to(ox - w0, by)
        ctx.curve_to(ox - w0 * 1.02, by - hh * 0.7, ox - w0 * 0.55, by - hh, ox, by - hh)
        ctx.curve_to(ox + w0 * 0.55, by - hh, ox + w0 * 1.02, by - hh * 0.7, ox + w0, by)
        ctx.close_path()
    ctx.new_path()
    ctx.move_to(ox - 0.07 * r, by - hh + 0.04 * r)
    ctx.line_to(*sp_top)
    ctx.line_to(ox + 0.07 * r, by - hh + 0.04 * r)
    ctx.close_path()
    fillink(ctx, steel, hd.lw_in)
    ctx.new_path()
    ctx.arc(ox, by - hh - 0.05 * r, 0.09 * r, 0, 2 * math.pi)
    fillink(ctx, ch.col("brass"), hd.lw_in)
    ch._soft(ctx, dome, steel, steel_sh, hd.lw, (ox - w0, by - hh, ox + w0, by))
    ctx.save()
    dome()
    ctx.clip()
    for lon in (-1.2, -0.8, -0.4, 0.0, 0.4, 0.8, 1.2):
        bx, _, bd = sph(lon, 0.3)
        if bd < 0.05:
            continue
        bx *= hwk
        ctx.move_to(bx, by)
        ctx.curve_to(bx * 0.95, by - hh * 0.5, lerp(bx, ox, 0.6), by - hh * 0.92, ox, by - hh)
    ctx.set_source_rgba(*INK, 0.45)
    ctx.set_line_width(hd.lw_in * 0.6)
    ctx.stroke()
    ctx.restore()
    wrap, wrap_sh = ch.col("wrap"), ch.col("wrap_sh")

    def band():
        ctx.new_path()
        ctx.move_to(ox - w0 * 1.08, by - 0.16 * r)
        ctx.curve_to(ox - w0 * 0.5, by - 0.06 * r, ox + w0 * 0.5, by - 0.06 * r, ox + w0 * 1.08, by - 0.16 * r)
        ctx.line_to(ox + w0 * 1.06, by + 0.12 * r)
        ctx.curve_to(ox + w0 * 0.5, by + 0.22 * r, ox - w0 * 0.5, by + 0.22 * r, ox - w0 * 1.06, by + 0.12 * r)
        ctx.close_path()
    ch._soft(ctx, band, wrap, wrap_sh, hd.lw, (ox - w0, by - 0.16 * r, ox + w0, by + 0.2 * r))
    ctx.save()
    band()
    ctx.clip()
    ctx.set_source_rgba(*INK, 0.45)
    ctx.set_line_width(hd.lw_in * 0.6)
    for k in range(-6, 7):
        xx = ox + k * 0.17 * r
        ctx.move_to(xx - 0.08 * r, by - 0.14 * r)
        ctx.curve_to(xx, by - 0.02 * r, xx + 0.02 * r, by + 0.08 * r, xx + 0.1 * r, by + 0.2 * r)
    ctx.stroke()
    ctx.restore()
    return ox - 0.3 * r, by - 0.6 * r


STRICT = False      # check.py and tests set this; renders skip an unknown part with one warning
_WARNED = set()


def known(slot):
    return sorted(n for s, n in REGISTRY if s == slot)


def get(slot, name):
    fn = REGISTRY.get((slot, name))
    if fn is None:
        msg = f"no part '{name}' in slot '{slot}'. Known: " + ", ".join(known(slot))
        if STRICT:
            raise KeyError(msg)
        if (slot, name) not in _WARNED:
            _WARNED.add((slot, name))
            print("warning:", msg, "(skipped)")
        return lambda *a, **k: None
    return fn

@part("hair_back", "flowing_cape")
def flowing_cape(ch, ctx, hd, opt):
    """Dynamic velocity-trailed rider's scarf/cloak billowing behind the neck."""
    r, back, drag, t = hd.r, hd.back, ch.drag(), hd.t
    col_key = opt.get("color", "plume")
    base = ch.col(col_key)
    sh = R.shade(base, 0.72)
    ln = (1.9 + 1.15 * drag) * r * opt.get("length", 1.0)
    pt, pb = [], []
    for i in range(9):
        u = i / 8
        wv = math.sin(t * 11.0 - u * 4.5) * (0.08 + 0.16 * u) * r
        cx_ = back * (0.55 + u * ln / r * (0.65 + 0.35 * drag)) * r
        cy_ = (0.35 + u * ln / r * (0.62 - 0.42 * drag)) * r + wv
        w = (0.14 + 0.24 * math.sin(math.pi * min(1.0, u * 0.92))) * r
        pt.append((cx_, cy_ - w))
        pb.append((cx_, cy_ + w))
    _streamer(ctx, pt, pb, base, hd.lw)
    # inner fold shadow stripe
    ctx.new_path()
    ctx.move_to(pt[1][0], lerp(pt[1][1], pb[1][1], 0.55))
    for k in range(2, len(pt) - 1):
        ctx.line_to(pt[k][0], lerp(pt[k][1], pb[k][1], 0.58))
    ctx.set_source_rgba(*sh, 0.75)
    ctx.set_line_width(hd.lw_in * 1.1)
    ctx.stroke()


@part("helmet", "kettle_hat")
def kettle_hat(ch, ctx, hd, opt):
    """Wide-brimmed steel kettle hat for scouts and couriers."""
    r, sph, syaw = hd.r, hd.sph, hd.syaw
    steel, steel_sh = ch.col("steel"), ch.col("steel_sh")
    hwk = ch.look.get("head_w", 1.0)
    brim = opt.get("brim", 1.48)
    ox = hd.brim_cx * 0.55
    by = -0.30 * r
    w0, hh = 0.98 * r * hwk, 0.88 * r
    bw = w0 * brim

    # Under-brim shadow
    ctx.new_path()
    ctx.move_to(ox - bw, by + 0.16 * r)
    ctx.curve_to(ox - bw * 0.5, by + 0.28 * r, ox + bw * 0.5, by + 0.28 * r, ox + bw, by + 0.16 * r)
    ctx.line_to(ox + w0, by - 0.04 * r)
    ctx.line_to(ox - w0, by - 0.04 * r)
    ctx.close_path()
    fillink(ctx, steel_sh, hd.lw_in)

    # Crown dome
    def dome():
        ctx.new_path()
        ctx.move_to(ox - w0, by)
        ctx.curve_to(ox - w0 * 1.02, by - hh * 0.72, ox - w0 * 0.52, by - hh, ox, by - hh)
        ctx.curve_to(ox + w0 * 0.52, by - hh, ox + w0 * 1.02, by - hh * 0.72, ox + w0, by)
        ctx.close_path()

    ch._soft(ctx, dome, steel, steel_sh, hd.lw, (ox - w0, by - hh, ox + w0, by))

    # Top brim flange
    def brim_path():
        ctx.new_path()
        ctx.move_to(ox - bw, by + 0.14 * r)
        ctx.curve_to(ox - bw * 0.65, by - 0.08 * r, ox - w0 * 0.85, by - 0.12 * r, ox, by - 0.10 * r)
        ctx.curve_to(ox + w0 * 0.85, by - 0.12 * r, ox + bw * 0.65, by - 0.08 * r, ox + bw, by + 0.14 * r)
        ctx.curve_to(ox + bw * 0.52, by + 0.02 * r, ox - bw * 0.52, by + 0.02 * r, ox - bw, by + 0.14 * r)
        ctx.close_path()

    ch._soft(ctx, brim_path, light(steel, 0.12), steel_sh, hd.lw, (ox - bw, by - 0.12 * r, ox + bw, by + 0.16 * r))

    # Brass hatband & rivets
    ctx.new_path()
    ctx.move_to(ox - w0 * 1.01, by - 0.14 * r)
    ctx.curve_to(ox - w0 * 0.5, by - 0.07 * r, ox + w0 * 0.5, by - 0.07 * r, ox + w0 * 1.01, by - 0.14 * r)
    ctx.set_source_rgb(*ch.col("brass"))
    ctx.set_line_width(hd.lw_in * 1.4)
    ctx.stroke()
    return ox - 0.3 * r, by - 0.5 * r


@part("helmet", "winged_helm")
def winged_helm(ch, ctx, hd, opt):
    """Imposing commander's iron helm with swept brass-trimmed wing crests and nasal."""
    r, sph, syaw = hd.r, hd.sph, hd.syaw
    steel, steel_sh = ch.col("steel"), ch.col("steel_sh")
    brass = ch.col("brass")
    plume = ch.col("plume")
    hwk = ch.look.get("head_w", 1.0)
    ox = hd.brim_cx * 0.5
    by = -0.32 * r
    w0, hh = 1.04 * r * hwk, 1.02 * r

    # Swept wing crests on the sides of the helm
    for side_s in (-1, 1):
        wx0 = ox + side_s * w0 * 0.72
        wy0 = by - hh * 0.42
        tip_x = ox + side_s * (w0 * 1.48) + hd.back * 0.32 * r
        tip_y = by - hh * 1.38
        ctx.new_path()
        ctx.move_to(wx0, wy0 + 0.12 * r)
        ctx.curve_to(wx0 + side_s * 0.45 * r, wy0 - 0.15 * r, tip_x + side_s * 0.1 * r, tip_y + 0.35 * r, tip_x, tip_y)
        ctx.curve_to(tip_x - side_s * 0.25 * r, tip_y + 0.32 * r, wx0 + side_s * 0.12 * r, wy0 - 0.35 * r,
                     wx0 - side_s * 0.05 * r, wy0 - 0.16 * r)
        ctx.close_path()
        fillink(ctx, plume, hd.lw_in)
        # brass leading edge on wing
        ctx.new_path()
        ctx.move_to(wx0, wy0 + 0.08 * r)
        ctx.curve_to(wx0 + side_s * 0.4 * r, wy0 - 0.18 * r, tip_x + side_s * 0.06 * r, tip_y + 0.35 * r, tip_x, tip_y)
        ctx.set_source_rgb(*brass)
        ctx.set_line_width(hd.lw_in * 1.1)
        ctx.stroke()

    # Main dome
    def dome():
        ctx.new_path()
        ctx.move_to(ox - w0, by)
        ctx.curve_to(ox - w0 * 1.05, by - hh * 0.75, ox - w0 * 0.48, by - hh, ox, by - hh * 1.06)
        ctx.curve_to(ox + w0 * 0.48, by - hh, ox + w0 * 1.05, by - hh * 0.75, ox + w0, by)
        ctx.close_path()

    ch._soft(ctx, dome, steel, steel_sh, hd.lw, (ox - w0, by - hh, ox + w0, by))

    # Heavy brass brow band
    ctx.new_path()
    ctx.move_to(ox - w0 * 1.04, by - 0.1 * r)
    ctx.curve_to(ox - w0 * 0.5, by + 0.02 * r, ox + w0 * 0.5, by + 0.02 * r, ox + w0 * 1.04, by - 0.1 * r)
    ctx.line_to(ox + w0 * 1.04, by + 0.08 * r)
    ctx.curve_to(ox + w0 * 0.5, by + 0.2 * r, ox - w0 * 0.5, by + 0.2 * r, ox - w0 * 1.04, by + 0.08 * r)
    ctx.close_path()
    fillink(ctx, brass, hd.lw_in)

    # Nasal guard
    nx_, _, nd = sph(0.0, 0.3)
    if nd > 0.15:
        ny0, ny1 = by + 0.08 * r, sph(0.0, -0.38)[1]
        ctx.new_path()
        ctx.move_to(nx_ - 0.065 * r, ny0)
        ctx.line_to(nx_ + 0.065 * r, ny0)
        ctx.line_to(nx_ + 0.045 * r, ny1)
        ctx.line_to(nx_ - 0.045 * r, ny1)
        ctx.close_path()
        fillink(ctx, steel, hd.lw_in)
    return ox - 0.32 * r, by - 0.55 * r


def get(slot, name):
    fn = REGISTRY.get((slot, name))
    if fn is None:
        raise KeyError(f"no part '{name}' in slot '{slot}'. Known: "
                       + ", ".join(n for s, n in REGISTRY if s == slot))
    return fn
