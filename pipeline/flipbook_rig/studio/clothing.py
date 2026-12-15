"""
clothing.py: era clothing for the biped, registered into parts.REGISTRY like every other part.

Slots and the frame each part gets (see biped.py):
    coat / armour  (tf)  torso-local: x across, y from -L (shoulders) to 0 (belt) to tf.skirt (hem).
                         Drawn clipped to the tunic, so a part only paints panels, trims and patterns.
    legwear        (lg)  hp, kn, an, to: hip, knee, ankle and toe screen points.
    bracer         (ar)  sh, el, wr: shoulder, elbow, wrist screen points of one arm.
    back           (bk)  pts: every joint's screen point; drawn behind the body (in front in back view).

Colours are look keys (see library.DEFAULT_COLORS), so one part serves every era and palette.
"""
import math

import cairo

import parts as PT
import rig2d as R
import rig_stick as RS
from parts import INK, fillink, light, part
from rig2d import clamp, lerp


def _col(ch, opt, key, default):
    return ch.col(opt.get(key, default))


# =========================================================================== torso panels
def _panel(ctx, tf, x0, x1, y0, y1):
    """a rectangle in torso space that follows the spine bend"""
    B = tf.B
    ctx.new_path()
    ctx.move_to(*B(x0, y0))
    for k in range(1, 9):
        ctx.line_to(*B(x0, lerp(y0, y1, k / 8)))
    ctx.line_to(*B(x1, y1))
    for k in range(7, -1, -1):
        ctx.line_to(*B(x1, lerp(y0, y1, k / 8)))
    ctx.close_path()


def _shade_fill(ctx, tf, base, shadow, x0, x1):
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgb(0, *light(base, 0.12))
    g.add_color_stop_rgb(1, *[lerp(a, b, 0.6) for a, b in zip(base, shadow)])
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgba(*INK, 0.85)
    ctx.set_line_width(tf.lw_in * 0.8)
    ctx.stroke()


@part("coat", "plain")
def coat_plain(ch, ctx, tf, opt):
    return


@part("coat", "buttons")
def coat_buttons(ch, ctx, tf, opt):
    """a placket down the front with buttons, optional lapels"""
    if not tf.front:
        return
    sc, L, B = tf.sc, tf.L, tf.B
    ctx.set_source_rgba(*INK, 0.55)
    ctx.set_line_width(tf.lw_in * 0.7)
    for k in range(13):
        (ctx.move_to if k == 0 else ctx.line_to)(*B(tf.ox, lerp(-L * 0.9, tf.skirt, k / 12)))
    ctx.stroke()
    n = opt.get("n", 4)
    for i in range(n):
        x, y = B(tf.ox + 0.01 * sc * tf.kx, lerp(-L * 0.8, -L * 0.1, i / max(n - 1, 1)))
        ctx.arc(x, y, 0.0065 * sc, 0, math.tau)
        fillink(ctx, ch.col(opt.get("button", "brass")), tf.lw_in * 0.5)
    if opt.get("lapels", False):
        for s in (-1, 1):
            ctx.new_path()
            ctx.move_to(*B(tf.ox + s * 0.004 * sc, -L * 1.0))
            ctx.line_to(*B(tf.ox + s * 0.04 * sc * tf.kx, -L * 0.95))
            ctx.line_to(*B(tf.ox + s * 0.004 * sc, -L * 0.55))
            ctx.close_path()
            _shade_fill(ctx, tf, _col(ch, opt, "lapel", "shirt_sh"), ch.col("shirt_sh"), -0.04 * sc, 0.04 * sc)


@part("coat", "vest")
def coat_vest(ch, ctx, tf, opt):
    """an open waistcoat or jerkin: two side panels in a second colour, shirt showing down the middle"""
    sc, L, wt = tf.sc, tf.L, tf.wt
    base, sh = _col(ch, opt, "color", "cloth2"), _col(ch, opt, "shadow", "cloth2_sh")
    gap = opt.get("gap", 0.022) * sc * tf.kx if tf.front else 0.0
    bot = opt.get("length", 0.25) * tf.skirt if tf.skirt > 0 else 0.0
    for s in (-1, 1):
        x0, x1 = tf.ox + s * gap, s * wt * 1.6
        if not tf.front and s == 1:
            continue
        _panel(ctx, tf, min(x0, x1), max(x0, x1), -L * 1.05, bot if tf.front else bot)
        _shade_fill(ctx, tf, base, sh, -wt, wt)
        if not tf.front:
            break
    if tf.front and opt.get("buttons", True):
        for i in range(4):
            x, y = tf.B(tf.ox - gap - 0.006 * sc, lerp(-L * 0.7, -L * 0.1, i / 3))
            ctx.arc(x, y, 0.005 * sc, 0, math.tau)
            fillink(ctx, ch.col("brass"), tf.lw_in * 0.4)


@part("coat", "apron")
def coat_apron(ch, ctx, tf, opt):
    """a work apron: bib on the chest, skirt to the hem (front view only)"""
    if not tf.front:
        return
    sc, L = tf.sc, tf.L
    base, sh = _col(ch, opt, "color", "apron"), _col(ch, opt, "shadow", "apron_sh")
    w = 0.06 * sc * tf.kx
    ctx.new_path()
    ctx.move_to(*tf.B(tf.ox - w * 0.6, -L * 0.7))
    ctx.line_to(*tf.B(tf.ox + w * 0.6, -L * 0.7))
    ctx.line_to(*tf.B(tf.ox + w * 1.05, -L * 0.1))
    ctx.line_to(*tf.B(tf.ox + w * 1.25, tf.skirt + 0.02 * sc))
    ctx.line_to(*tf.B(tf.ox - w * 1.25, tf.skirt + 0.02 * sc))
    ctx.line_to(*tf.B(tf.ox - w * 1.05, -L * 0.1))
    ctx.close_path()
    _shade_fill(ctx, tf, base, sh, -w, w)
    ctx.set_source_rgba(*INK, 0.7)
    ctx.set_line_width(tf.lw_in * 1.3)
    ctx.move_to(*tf.B(-tf.wt * 1.5, -L * 0.08))
    ctx.line_to(*tf.B(tf.wt * 1.5, -L * 0.08))
    ctx.stroke()


@part("coat", "tabard")
def coat_tabard(ch, ctx, tf, opt):
    """a tabard or surcoat: a long centre panel with a trim edge and an optional cross or band"""
    sc, L = tf.sc, tf.L
    base, sh = _col(ch, opt, "color", "cloth2"), _col(ch, opt, "shadow", "cloth2_sh")
    w = (0.06 * tf.kx + 0.02) * sc
    _panel(ctx, tf, tf.ox - w, tf.ox + w, -L * 1.05, tf.skirt + 0.03 * sc)
    _shade_fill(ctx, tf, base, sh, -w, w)
    ctx.set_source_rgb(*ch.col(opt.get("trim", "trim")))
    ctx.set_line_width(0.006 * sc)
    _panel(ctx, tf, tf.ox - w * 0.88, tf.ox + w * 0.88, -L * 0.98, tf.skirt + 0.01 * sc)
    ctx.stroke()
    emblem = opt.get("emblem", "cross")
    if tf.front and emblem:
        ctx.set_source_rgb(*ch.col(opt.get("emblem_color", "trim")))
        cx, cy = tf.B(tf.ox, -L * 0.55)
        if emblem == "cross":
            ctx.rectangle(cx - 0.008 * sc, cy - 0.05 * sc, 0.016 * sc, 0.1 * sc)
            ctx.rectangle(cx - 0.035 * sc * tf.kx, cy - 0.022 * sc, 0.07 * sc * tf.kx, 0.016 * sc)
        elif emblem == "disc":
            ctx.arc(cx, cy, 0.03 * sc, 0, math.tau)
        else:  # band
            ctx.rectangle(cx - w, cy - 0.012 * sc, 2 * w, 0.024 * sc)
        ctx.fill()


@part("coat", "robe_trim")
def coat_robe_trim(ch, ctx, tf, opt):
    """a robe or kaftan: trim down the front opening and round the hem"""
    sc, L = tf.sc, tf.L
    trim = ch.col(opt.get("trim", "trim"))
    ctx.set_source_rgb(*trim)
    ctx.set_line_width(opt.get("width", 0.012) * sc)
    ctx.new_path()
    ctx.move_to(*tf.B(-tf.wb * 1.5, tf.skirt - 0.008 * sc))
    ctx.line_to(*tf.B(tf.wb * 1.5, tf.skirt - 0.008 * sc))
    ctx.stroke()
    if tf.front:
        side = opt.get("wrap", 1)       # 1: wraps across to one side, 0: straight down the middle
        ctx.new_path()
        ctx.move_to(*tf.B(tf.ox - side * 0.03 * sc * tf.kx, -L * 1.0))
        ctx.curve_to(*tf.B(tf.ox + side * 0.01 * sc, -L * 0.6), *tf.B(tf.ox + side * 0.03 * sc * tf.kx, -L * 0.3),
                     *tf.B(tf.ox + side * 0.03 * sc * tf.kx, tf.skirt))
        ctx.stroke()


@part("coat", "stripes")
def coat_stripes(ch, ctx, tf, opt):
    sc, L = tf.sc, tf.L
    ctx.set_source_rgba(*ch.col(opt.get("color", "cloth2")), opt.get("alpha", 0.9))
    n = opt.get("n", 5)
    span = L + max(tf.skirt, 0)
    for i in range(n):
        y = -L + span * (i + 0.5) / n
        ctx.rectangle(-tf.wt * 1.6, y - 0.008 * sc, tf.wt * 3.2, 0.016 * sc)
    ctx.fill()


@part("coat", "sash_diag")
@part("armour", "cross_belt")
def coat_sash(ch, ctx, tf, opt):
    """a diagonal sash or bandolier from one shoulder to the other hip"""
    sc, L = tf.sc, tf.L
    col = ch.col(opt.get("color", "web" if opt.get("kind") == "cross_belt" else "sash"))
    w = opt.get("width", 0.02) * sc
    s = opt.get("side", 1)
    a = tf.B(tf.ox - s * tf.wt * 0.8, -L * 0.98)
    b = tf.B(tf.ox + s * tf.wt * 0.9, -L * 0.02)
    ctx.new_path()
    ctx.move_to(a[0] - w, a[1])
    ctx.line_to(a[0] + w, a[1])
    ctx.line_to(b[0] + w, b[1])
    ctx.line_to(b[0] - w, b[1])
    ctx.close_path()
    _shade_fill(ctx, tf, col, R.shade(col, 0.6), -w, w)
    if opt.get("pouches"):
        for f in (0.3, 0.5, 0.7):
            x, y = lerp(a[0], b[0], f), lerp(a[1], b[1], f)
            ctx.rectangle(x - 0.009 * sc, y - 0.008 * sc, 0.018 * sc, 0.016 * sc)
            fillink(ctx, R.shade(col, 0.8), tf.lw_in * 0.5)


@part("armour", "breastplate")
def breastplate(ch, ctx, tf, opt):
    """a shaped steel (or bronze, or leather) cuirass over the chest and belly"""
    sc, L, wt, ww = tf.sc, tf.L, tf.wt, tf.ww
    base = _col(ch, opt, "color", "steel")
    sh = _col(ch, opt, "shadow", "steel_sh")
    ctx.new_path()
    ctx.move_to(*tf.B(-wt * 0.98, -L * 0.95))
    ctx.curve_to(*tf.B(-wt * 0.4, -L * 1.0), *tf.B(wt * 0.4, -L * 1.0), *tf.B(wt * 0.98, -L * 0.95))
    ctx.line_to(*tf.B(ww * 1.05, -L * 0.02 + 0.02 * sc))
    ctx.curve_to(*tf.B(ww * 0.4, 0.03 * sc), *tf.B(-ww * 0.4, 0.03 * sc), *tf.B(-ww * 1.05, -L * 0.02 + 0.02 * sc))
    ctx.close_path()
    g = cairo.LinearGradient(tf.ox - wt, 0, tf.ox + wt, 0)
    g.add_color_stop_rgb(0, *sh)
    g.add_color_stop_rgb(0.45, *light(base, 0.45))
    g.add_color_stop_rgb(0.6, *base)
    g.add_color_stop_rgb(1, *sh)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(tf.lw_in * 1.0)
    ctx.stroke()
    if tf.front:
        ctx.set_source_rgba(*INK, 0.45)
        ctx.set_line_width(tf.lw_in * 0.6)
        ctx.move_to(*tf.B(tf.ox, -L * 0.95))
        ctx.line_to(*tf.B(tf.ox, -L * 0.05))
        ctx.stroke()
    if opt.get("muscle"):
        ctx.set_source_rgba(*INK, 0.35)
        ctx.set_line_width(tf.lw_in * 0.6)
        for s in (-1, 1):
            ctx.move_to(*tf.B(tf.ox + s * 0.006 * sc, -L * 0.62))
            ctx.curve_to(*tf.B(tf.ox + s * 0.03 * sc * tf.kx, -L * 0.52), *tf.B(tf.ox + s * 0.05 * sc * tf.kx, -L * 0.6),
                         *tf.B(tf.ox + s * 0.06 * sc * tf.kx, -L * 0.75))
        ctx.stroke()
    # rivets at the edge
    for s in (-1, 1):
        for f in (0.2, 0.5, 0.8):
            x, y = tf.B(s * lerp(wt * 0.85, ww * 0.9, f), lerp(-L * 0.9, -L * 0.1, f))
            ctx.arc(x, y, 0.004 * sc, 0, math.tau)
            ctx.set_source_rgba(*INK, 0.6)
            ctx.fill()


@part("armour", "mail")
def mail_shirt(ch, ctx, tf, opt):
    """a mail shirt: rows of small rings, down to the hem"""
    sc, L = tf.sc, tf.L
    steel, steel_sh = ch.col("steel"), ch.col("steel_sh")
    bot = tf.skirt + 0.01 * sc if opt.get("long", True) else 0.0
    _panel(ctx, tf, -tf.wt * 1.6, tf.wt * 1.6, -L * 1.05, bot)
    ctx.set_source_rgb(*R.shade(steel, 0.8))
    ctx.fill()
    ctx.set_line_width(tf.lw_in * 0.35)
    r = 0.0055 * sc
    rows = int((bot + L) / (r * 1.4))
    for i in range(rows):
        y = -L + i * r * 1.4
        off = r if i % 2 else 0
        for k in range(-14, 15):
            x = tf.ox + k * r * 2 * tf.kx + off
            px, py = tf.B(x, y)
            ctx.new_path()
            ctx.arc(px, py, r, math.pi * 0.1, math.pi * 0.9)
            ctx.set_source_rgba(*(light(steel, 0.2) if (k + i) % 3 else steel_sh), 0.9)
            ctx.stroke()
    ctx.new_path()
    ctx.rectangle(-tf.wt * 1.6, bot - 0.003 * sc, tf.wt * 3.2, 0.005 * sc)
    ctx.set_source_rgba(*INK, 0.7)
    ctx.fill()


@part("waist", "rope_belt")
def rope_belt(ch, ctx, tf, opt):
    sc = tf.sc
    col = ch.col(opt.get("color", "straw"))
    y = -tf.L * 0.04
    ctx.new_path()
    ctx.move_to(*tf.B(-tf.ww * 1.1, y))
    ctx.line_to(*tf.B(tf.ww * 1.1, y))
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(0.016 * sc)
    ctx.stroke()
    ctx.move_to(*tf.B(-tf.ww * 1.1, y))
    ctx.line_to(*tf.B(tf.ww * 1.1, y))
    ctx.set_source_rgb(*col)
    ctx.set_line_width(0.01 * sc)
    ctx.stroke()
    if tf.front:
        x, yy = tf.B(tf.ox + 0.015 * sc, y)
        for dx in (-0.004, 0.006):
            ctx.move_to(x + dx * sc, yy)
            ctx.line_to(x + dx * sc * 1.5, yy + 0.05 * sc)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(0.009 * sc)
        ctx.stroke()


# =========================================================================== legs
def _shoe(ch, ctx, an, to, sc, lw, col, size=1.0, sole=None):
    ang = math.atan2(to[1] - an[1], to[0] - an[0])
    heel = (an[0] - math.cos(ang) * 0.014 * sc, an[1] + 0.002 * sc)
    tip = (to[0] + math.cos(ang) * 0.012 * sc * size, to[1])
    ch._cap_soft(ctx, heel, tip, 0.024 * sc * size, 0.02 * sc * size, col, R.shade(col, 0.55), lw)
    if sole:
        ctx.move_to(heel[0] - 0.018 * sc, heel[1] + 0.022 * sc)
        ctx.line_to(tip[0] + 0.02 * sc, tip[1] + 0.02 * sc)
        ctx.set_source_rgb(*sole)
        ctx.set_line_width(lw * 0.7)
        ctx.stroke()


@part("legwear", "trousers")
def trousers(ch, ctx, lg, opt):
    """straight trousers with shoes (any era from the 1700s on); wide=True for baggy or pyjama trousers"""
    hp, kn, an, to, sc, lw = lg.hp, lg.kn, lg.an, lg.to, lg.sc, lg.lw
    pants, pants_sh = ch.col(opt.get("color", "pants")), ch.col(opt.get("shadow", "pants_sh"))
    pts = RS._noodle(hp, kn, an)
    wide = opt.get("wide", False)
    ch._limb(ctx, pts, ((0.0, 1.0, pants),), sc, taper=1.05 if wide else 0.9, wmul=1.6 if wide else 1.38)
    n = len(pts) - 1
    th = pts[int(0.4 * n)]
    ch._cap_soft(ctx, hp, th, (0.05 if wide else 0.04) * sc, 0.02 * sc, pants, pants_sh, lw)
    if wide:
        c = pts[int(0.92 * n)]
        ch._cap_soft(ctx, (c[0], c[1] - 0.01 * sc), an, 0.024 * sc, 0.02 * sc, pants, pants_sh, lw * 0.8)
    _shoe(ch, ctx, an, to, sc, lw, ch.col(opt.get("shoes", "boots")), sole=R.shade(ch.col("boots"), 0.5))


@part("legwear", "bare")
@part("legwear", "sandals")
def bare_legs(ch, ctx, lg, opt):
    """bare legs, under a tunic or robe; with sandal straps when kind is sandals (or straps=True)"""
    hp, kn, an, to, sc, lw = lg.hp, lg.kn, lg.an, lg.to, lg.sc, lg.lw
    import rig_ww1 as W
    skin = W.SKIN
    pts = RS._noodle(hp, kn, an)
    ch._limb(ctx, pts, ((0.0, 1.0, skin),), sc, taper=0.8, wmul=1.2)
    straps = opt.get("straps", opt.get("kind") == "sandals" or opt.get("sandals", False))
    ang = math.atan2(to[1] - an[1], to[0] - an[0])
    heel = (an[0] - math.cos(ang) * 0.012 * sc, an[1] + 0.002 * sc)
    tip = (to[0] + math.cos(ang) * 0.01 * sc, to[1])
    ch._cap_soft(ctx, heel, tip, 0.019 * sc, 0.016 * sc, skin, W.SKIN_SH, lw)
    if straps:
        leather = ch.col("leather")
        ctx.move_to(heel[0] - 0.014 * sc, heel[1] + 0.016 * sc)
        ctx.line_to(tip[0] + 0.016 * sc, tip[1] + 0.016 * sc)
        ctx.set_source_rgb(*leather)
        ctx.set_line_width(lw * 1.1)
        ctx.stroke()
        n = len(pts) - 1
        for f in (0.82, 0.9, 0.97):
            p, q = pts[int(f * n)], pts[min(int(f * n) + 1, n)]
            a = math.atan2(q[1] - p[1], q[0] - p[0])
            nx, ny = -math.sin(a), math.cos(a)
            w_ = 0.016 * sc
            ctx.move_to(p[0] - nx * w_, p[1] - ny * w_)
            ctx.line_to(p[0] + nx * w_, p[1] + ny * w_ + 0.004 * sc)
        ctx.set_source_rgb(*R.shade(leather, 0.7))
        ctx.set_line_width(lw * 0.6)
        ctx.stroke()


@part("legwear", "tall_boots")
def tall_boots(ch, ctx, lg, opt):
    """breeches into knee boots (cavalry, pirates, 1700s to 1900s)"""
    hp, kn, an, to, sc, lw = lg.hp, lg.kn, lg.an, lg.to, lg.sc, lg.lw
    pants, pants_sh, boots = ch.col("pants"), ch.col("pants_sh"), ch.col("boots")
    pts = RS._noodle(hp, kn, an)
    n = len(pts) - 1
    ch._limb(ctx, pts, ((0.0, 0.46, pants), (0.46, 1.0, boots)), sc, taper=0.95, wmul=1.4)
    ch._cap_soft(ctx, hp, pts[int(0.4 * n)], 0.05 * sc, 0.02 * sc, pants, pants_sh, lw)
    b0, b1 = pts[int(0.44 * n)], pts[int(0.52 * n)]
    ch._cap_soft(ctx, b0, b1, 0.026 * sc, 0.024 * sc, light(boots, 0.15), boots, lw * 0.8)
    _shoe(ch, ctx, an, to, sc, lw, boots, size=1.05)


@part("legwear", "puttees")
def puttee_legs(ch, ctx, lg, opt):
    """the WW1 breeches and puttees (the base rig's own leg)"""
    RS.StickWW1Character._stick_leg(ch, ctx, lg.hp, lg.kn, lg.an, lg.to, lg.sc, lg.lw)


@part("legwear", "greaves")
def greaves(ch, ctx, lg, opt):
    """bare thighs under a tunic, bronze or steel shin guards and sandals (ancient soldiers)"""
    bare_legs(ch, ctx, lg, dict(opt, straps=True))
    pts = RS._noodle(lg.hp, lg.kn, lg.an)
    n = len(pts) - 1
    a, b = pts[int(0.55 * n)], pts[int(0.92 * n)]
    col = ch.col(opt.get("color", "brass"))
    ch._cap_soft(ctx, a, b, 0.024 * lg.sc, 0.019 * lg.sc, col, R.shade(col, 0.55), lg.lw * 0.9)


# =========================================================================== arms
@part("bracer", "bare_forearm")
def bare_forearm(ch, ctx, ar, opt):
    """short sleeves: skin from the elbow (or a little above) to the wrist"""
    import rig_ww1 as W
    pts = PT._arm_pts(ch, ar)
    n = len(pts) - 1
    i0 = int(opt.get("from", 0.5) * n)
    ch._limb(ctx, pts[i0:], ((0.0, 1.0, W.SKIN),), ar.sc, taper=0.85, wmul=0.98)
    a, b = pts[i0], pts[min(i0 + 1, n)]
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    nx, ny = -math.sin(ang), math.cos(ang)
    w_ = 0.02 * ar.sc
    ctx.move_to(a[0] - nx * w_, a[1] - ny * w_)
    ctx.line_to(a[0] + nx * w_, a[1] + ny * w_)
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(ar.lw * 0.8)
    ctx.stroke()


@part("bracer", "cuff")
def cuff(ch, ctx, ar, opt):
    pts = PT._arm_pts(ch, ar)
    n = len(pts) - 1
    a, b = pts[int(0.84 * n)], pts[int(0.97 * n)]
    col = ch.col(opt.get("color", "trim"))
    ch._cap_soft(ctx, a, b, 0.022 * ar.sc, 0.022 * ar.sc, col, R.shade(col, 0.6), ar.lw * 0.8)


@part("shoulder", "epaulette")
def epaulette(ch, ctx, ar, opt):
    pts = PT._arm_pts(ch, ar)
    a = pts[0]
    b = pts[max(1, int(0.12 * (len(pts) - 1)))]
    col = ch.col(opt.get("color", "brass"))
    ch._cap_soft(ctx, a, b, 0.026 * ar.sc, 0.02 * ar.sc, col, R.shade(col, 0.6), ar.lw * 0.8)


@part("shoulder", "puff")
def puff_sleeve(ch, ctx, ar, opt):
    pts = PT._arm_pts(ch, ar)
    a, b = pts[0], pts[int(0.3 * (len(pts) - 1))]
    col = ch.col(opt.get("color", "shirt"))
    ch._cap_soft(ctx, a, b, 0.032 * ar.sc, 0.026 * ar.sc, light(col, 0.08), R.shade(col, 0.6), ar.lw * 0.8)


# =========================================================================== back
def _back_dir(bk):
    """screen offset that points out of the character's back (biggest in profile)"""
    return -bk.facing * bk.side


@part("back", "cape")
def cape(ch, ctx, bk, opt):
    pts, sc = bk.pts, bk.sc
    col, sh = ch.col(opt.get("color", "cloak")), ch.col(opt.get("shadow", "cloak_sh"))
    ls, rs, hip = pts["l_sh"], pts["r_sh"], pts["hip"]
    ln = opt.get("length", 0.95)
    bd = _back_dir(bk)
    drag = ch.drag() if hasattr(ch, "drag") else 0.0
    sway = math.sin(bk.t * 4.0) * 0.01 * sc
    cx = (ls[0] + rs[0]) / 2
    top = min(ls[1], rs[1]) - 0.005 * sc
    w_top = abs(ls[0] - rs[0]) * 0.5 + 0.03 * sc
    bottom = hip[1] + (ln - 0.4) * sc * 0.6
    w_bot = w_top * 1.5 + 0.03 * sc
    trail = bd * (0.03 * sc + drag * 0.18 * sc) + sway
    lift = drag * 0.12 * sc
    ctx.new_path()
    ctx.move_to(cx - w_top, top)
    ctx.curve_to(cx - w_top * 1.2 + trail * 0.3, lerp(top, bottom, 0.4), cx - w_bot + trail * 0.8,
                 bottom - lift * 0.6, cx - w_bot + trail, bottom - lift)
    for k in range(1, 7):
        f = k / 6
        x = lerp(cx - w_bot, cx + w_bot, f) + trail
        y = bottom - lift + (0.012 * sc if k % 2 else 0)
        ctx.line_to(x, y)
    ctx.curve_to(cx + w_bot + trail * 0.8, bottom - lift * 0.6, cx + w_top * 1.2 + trail * 0.3,
                 lerp(top, bottom, 0.4), cx + w_top, top)
    ctx.close_path()
    g = cairo.LinearGradient(cx - w_bot, 0, cx + w_bot, 0)
    g.add_color_stop_rgb(0, *sh)
    g.add_color_stop_rgb(0.5, *light(col, 0.1))
    g.add_color_stop_rgb(1, *sh)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(bk.lw)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()
    ctx.set_source_rgba(*INK, 0.3)
    ctx.set_line_width(bk.lw * 0.5)
    for f in (0.3, 0.55, 0.78):
        ctx.move_to(lerp(cx - w_top, cx + w_top, f), top + 0.03 * sc)
        ctx.line_to(lerp(cx - w_bot, cx + w_bot, f) + trail * 0.9, bottom - lift - 0.01 * sc)
    ctx.stroke()


def _box(ctx, cx, cy, w, h, ang, r):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(ang)
    ctx.new_path()
    ctx.move_to(-w / 2 + r, -h / 2)
    ctx.arc(w / 2 - r, -h / 2 + r, r, -math.pi / 2, 0)
    ctx.arc(w / 2 - r, h / 2 - r, r, 0, math.pi / 2)
    ctx.arc(-w / 2 + r, h / 2 - r, r, math.pi / 2, math.pi)
    ctx.arc(-w / 2 + r, -h / 2 + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()
    ctx.restore()


@part("back", "pack")
def pack(ch, ctx, bk, opt):
    pts, sc = bk.pts, bk.sc
    nk, hip = pts["neck"], pts["hip"]
    bd = _back_dir(bk)
    cx = lerp(nk[0], hip[0], 0.45) + bd * 0.07 * sc
    cy = lerp(nk[1], hip[1], 0.42)
    w = (0.05 + 0.06 * (1 - bk.side)) * sc
    h = 0.15 * sc
    col = ch.col(opt.get("color", "leather"))
    _box(ctx, cx, cy, w, h, 0, 0.018 * sc)
    fillink(ctx, col, bk.lw)
    _box(ctx, cx, cy - h * 0.3, w * 1.05, h * 0.35, 0, 0.014 * sc)
    fillink(ctx, R.shade(col, 0.8), bk.lw * 0.8)
    if opt.get("bedroll", True):
        rc = ch.col(opt.get("roll", "cloth2"))
        _box(ctx, cx, cy - h * 0.62, w * 1.4, 0.05 * sc, 0, 0.025 * sc)
        fillink(ctx, rc, bk.lw * 0.8)


@part("back", "quiver")
def quiver(ch, ctx, bk, opt):
    pts, sc = bk.pts, bk.sc
    nk, hip = pts["neck"], pts["hip"]
    bd = _back_dir(bk)
    s = opt.get("side", 1)
    top = (nk[0] + bd * 0.05 * sc + s * 0.04 * sc * (1 - bk.side), nk[1] - 0.06 * sc)
    bot = (lerp(nk[0], hip[0], 0.8) + bd * 0.05 * sc - s * 0.03 * sc * (1 - bk.side), lerp(nk[1], hip[1], 0.8))
    col = ch.col(opt.get("color", "leather"))
    ang = math.atan2(bot[1] - top[1], bot[0] - top[0])
    # arrow fletchings out of the top
    for k in range(4):
        o = (k - 1.5) * 0.01 * sc
        fx, fy = top[0] - math.cos(ang) * 0.045 * sc + math.sin(ang) * o, top[1] - math.sin(ang) * 0.045 * sc - math.cos(ang) * o
        ctx.move_to(top[0] + math.sin(ang) * o, top[1] - math.cos(ang) * o)
        ctx.line_to(fx, fy)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(bk.lw * 0.6)
        ctx.stroke()
        ctx.arc(fx, fy, 0.009 * sc, 0, math.tau)
        fillink(ctx, ch.col(opt.get("fletch", "plume")), bk.lw * 0.4)
    ch._cap_soft(ctx, top, bot, 0.026 * sc, 0.02 * sc, col, R.shade(col, 0.6), bk.lw)


@part("back", "shield_on_back")
def shield_on_back(ch, ctx, bk, opt):
    pts, sc = bk.pts, bk.sc
    nk, hip = pts["neck"], pts["hip"]
    bd = _back_dir(bk)
    cx = lerp(nk[0], hip[0], 0.45) + bd * 0.06 * sc
    cy = lerp(nk[1], hip[1], 0.45)
    r = opt.get("radius", 0.13) * sc
    k = 0.25 + 0.75 * (1 - bk.side)
    col = ch.col(opt.get("color", "cloth2"))
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(k, 1)
    ctx.arc(0, 0, r, 0, math.tau)
    ctx.restore()
    fillink(ctx, col, bk.lw)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(k, 1)
    ctx.arc(0, 0, r * 0.25, 0, math.tau)
    ctx.restore()
    fillink(ctx, ch.col("steel"), bk.lw * 0.7)
