"""
Four alternative face styles for the WW1 head (rig_ww1). Pick one with character.face_style = "A".."D".

A  reference: round white eyes with dot pupils and heavy lids, thick short brows, no real nose, small mouth.
B  expressive: big eyes set lower, tinted irises with highlights, a real rounded nose, wider mouth with lips.
C  graphic: solid dot eyes, one bold brow stroke each, a hook nose line, bold simple mouth.
D  grown-up: smaller almond eyes with lid creases, low brow ridge, long nose, lower mouth, light stubble.

All styles move the features down onto the middle of the face (the old face sat high under the brim)
and react to the same pose keys: brow (-1 angry .. +1 worried), eyes_open, pupil_x/y, blink and viseme.
draw_face draws everything under the helmet and returns a function that draws the brows after the
helmet, so the brim and fringe never hide them.
"""
import math

import cairo

import rig2d as R
from rig2d import clamp, hexrgb, lerp

INK = hexrgb("#2B2624")
SKIN = hexrgb("#ECE7DE")
SKIN_SH = hexrgb("#A9A196")
PINK = hexrgb("#C98A7E")
MOUTH = hexrgb("#3A1820")
TONGUE = hexrgb("#D9767A")
TEETH = hexrgb("#F6F2EA")


def _light(c, k):
    return tuple(v + (1 - v) * k for v in c)


SPEC = {
    # eye lat, spacing lon, eye rx, ry, pupil r, nose lat, mouth lat, mouth width k, brow width, brow gap
    "A": dict(eye_lat=-0.24, eye_lon=0.31, rx=0.165, ry=0.185, pr=0.06, nose_lat=-0.42, mouth_lat=-0.6,
              mw=0.85, brow_w=0.085, brow_gap=0.07, lid=0.3),
    "B": dict(eye_lat=-0.26, eye_lon=0.35, rx=0.2, ry=0.245, pr=0.115, nose_lat=-0.5, mouth_lat=-0.72,
              mw=1.15, brow_w=0.075, brow_gap=0.09, lid=0.12),
    "C": dict(eye_lat=-0.24, eye_lon=0.3, rx=0.07, ry=0.1, pr=0.0, nose_lat=-0.44, mouth_lat=-0.64,
              mw=1.0, brow_w=0.075, brow_gap=0.075, lid=0.0),
    "D": dict(eye_lat=-0.2, eye_lon=0.34, rx=0.16, ry=0.1, pr=0.055, nose_lat=-0.44, mouth_lat=-0.7,
              mw=1.05, brow_w=0.085, brow_gap=0.05, lid=0.18),
}


def draw_face(ch, ctx, sph, r, syaw, P, t, viseme, lk, lw_in, sarge, hair, style):
    sp = dict(SPEC[style])
    sp.update(lk.get("face_tweak", {}))
    blink = ch.blink_amount(t)
    eo = P["eyes_open"]
    b = clamp(P.get("brow", 0.0), -1.2, 1.2)
    mood = clamp(b, -1.0, 1.0)
    scared = clamp((eo - 1.0) * 2.5)            # 0 normal .. 1 wide-eyed
    ell = ch._path_ellipse

    # soft cheeks (no freckle dots; they read as dirt), a little lower than before
    for lon in (0.62, -0.62):
        fx, fy, fd = sph(lon * 1.05, sp["eye_lat"] - 0.26)
        if fd < 0.15:
            continue
        k = clamp(fd, 0.3, 1)
        g = cairo.RadialGradient(fx, fy, 0, fx, fy, 0.16 * r)
        a = {"A": 0.38, "B": 0.42, "C": 0.3, "D": 0.18}[style] * (1.25 if sarge else 1.0)
        g.add_color_stop_rgba(0, *PINK, a)
        g.add_color_stop_rgba(1, *PINK, 0.0)
        ell(ctx, fx, fy, 0.17 * r * k, 0.12 * r)
        ctx.set_source(g)
        ctx.fill()

    if style == "D":
        # light stubble on the jaw and upper lip, and a faint cheekbone shadow
        ctx.save()
        for lon in (0.55, -0.55):
            fx, fy, fd = sph(lon, -0.62)
            if fd < 0.1:
                continue
            g = cairo.RadialGradient(fx, fy, 0, fx, fy, 0.34 * r)
            g.add_color_stop_rgba(0, 0.42, 0.38, 0.33, 0.16)
            g.add_color_stop_rgba(1, 0.42, 0.38, 0.33, 0.0)
            ctx.set_source(g)
            ctx.arc(fx, fy, 0.34 * r, 0, 2 * math.pi)
            ctx.fill()
        cx_, cy_, cd = sph(0.0, -0.86)
        g = cairo.RadialGradient(cx_, cy_, 0, cx_, cy_, 0.3 * r)
        g.add_color_stop_rgba(0, 0.42, 0.38, 0.33, 0.14)
        g.add_color_stop_rgba(1, 0.42, 0.38, 0.33, 0.0)
        ctx.set_source(g)
        ctx.arc(cx_, cy_, 0.3 * r, 0, 2 * math.pi)
        ctx.fill()
        ctx.restore()

    # ---------------- eyes ----------------
    lid_base = sp["lid"]
    angry = clamp(-mood)
    brows = []
    for i, lon in enumerate((sp["eye_lon"], -sp["eye_lon"])):
        ex, ey, ed = sph(lon, sp["eye_lat"])
        if ed < 0.1:
            continue
        k = clamp(ed, 0.25, 1.0)
        inner = -1 if lon > 0 else 1      # direction toward the nose on screen
        grow = 1.0 + scared * (0.45 if style != "C" else 0.0)
        rx, ry = sp["rx"] * r * k * grow, sp["ry"] * r * grow
        if style == "D":
            ry *= 1.0 + scared * 0.6
        if i == 1:
            rx *= 0.96
        lid = clamp(lid_base * (1 - scared) * (1 - 0.5 * angry) + max(0.0, 1 - eo) * 0.9 + 0.12 * angry + blink, 0, 1)
        px_off = (P["pupil_x"] * 0.35 + syaw * 0.25)
        py_off = P["pupil_y"] * 0.3

        if style == "C" and scared < 0.5:
            # solid dot eye; lids slice the top when tired or angry
            ell(ctx, ex + px_off * 0.25 * rx, ey + py_off * 0.3 * ry, rx, ry * (1 - 0.95 * blink))
            ctx.set_source_rgb(*INK)
            ctx.fill()
            if lid > 0.15 and blink < 0.9:
                # angled lid cut: lower on the inner side when angry
                ctx.save()
                ell(ctx, ex, ey, rx * 1.05, ry * 1.05)
                ctx.clip()
                cut = ey - ry + 2 * ry * lid * 0.6
                ctx.move_to(ex - rx * 1.5, cut - inner * angry * 0.6 * ry)
                ctx.line_to(ex + rx * 1.5, cut + inner * angry * 0.6 * ry)
                ctx.line_to(ex + rx * 1.5, ey - ry * 2)
                ctx.line_to(ex - rx * 1.5, ey - ry * 2)
                ctx.close_path()
                ctx.set_source_rgb(*SKIN)
                ctx.fill()
                ctx.restore()
            if blink < 0.5:
                ell(ctx, ex - 0.3 * rx + px_off * 0.25 * rx, ey - 0.35 * ry, 0.28 * rx, 0.22 * ry)
                ctx.set_source_rgba(1, 1, 1, 0.9)
                ctx.fill()
        else:
            if style == "C":
                rx, ry = 0.15 * r * k, 0.17 * r
            if style == "D":
                # almond: pointed corners
                def eye_path(ex=ex, ey=ey, rx=rx, ry=ry, inner=inner):
                    ctx.new_path()
                    ctx.move_to(ex + inner * rx, ey + 0.1 * ry)
                    ctx.curve_to(ex + inner * rx * 0.5, ey - ry * 1.25, ex - inner * rx * 0.6, ey - ry * 1.25,
                                 ex - inner * rx, ey - 0.1 * ry)
                    ctx.curve_to(ex - inner * rx * 0.55, ey + ry * 1.05, ex + inner * rx * 0.5, ey + ry * 1.05,
                                 ex + inner * rx, ey + 0.1 * ry)
                    ctx.close_path()
            else:
                def eye_path(ex=ex, ey=ey, rx=rx, ry=ry):
                    ell(ctx, ex, ey, rx, ry)
            eye_path()
            ctx.set_source_rgb(*_light(SKIN, 0.6))
            ctx.fill_preserve()
            ctx.save()
            ctx.clip()
            pcx = ex + px_off * rx
            pcy = ey + py_off * ry + (0.02 * r if style in ("A", "C") else 0.0)
            if style == "B":
                ir = 0.13 * r * (1 - 0.25 * scared)
                ell(ctx, pcx, pcy, ir * k, ir)
                g = cairo.RadialGradient(pcx, pcy - 0.3 * ir, 0.1 * ir, pcx, pcy, ir)
                g.add_color_stop_rgb(0, *hexrgb("#7FA3B5"))
                g.add_color_stop_rgb(1, *hexrgb("#3E5D6E"))
                ctx.set_source(g)
                ctx.fill_preserve()
                ctx.set_source_rgb(*INK)
                ctx.set_line_width(lw_in * 0.6)
                ctx.stroke()
                ell(ctx, pcx, pcy, 0.55 * ir * k, 0.55 * ir)
                ctx.set_source_rgb(*INK)
                ctx.fill()
                ell(ctx, pcx - 0.35 * ir, pcy - 0.4 * ir, 0.26 * ir, 0.26 * ir)
                ctx.set_source_rgb(1, 1, 1)
                ctx.fill()
                ell(ctx, pcx + 0.3 * ir, pcy + 0.35 * ir, 0.11 * ir, 0.11 * ir)
                ctx.fill()
            elif style == "D":
                ir = 0.08 * r * (1 - 0.2 * scared)
                ell(ctx, pcx, pcy, ir * k, ir)
                ctx.set_source_rgb(*hexrgb("#5A4232"))
                ctx.fill()
                ell(ctx, pcx, pcy, 0.5 * ir * k, 0.5 * ir)
                ctx.set_source_rgb(*INK)
                ctx.fill()
                ell(ctx, pcx - 0.3 * ir, pcy - 0.35 * ir, 0.2 * ir, 0.2 * ir)
                ctx.set_source_rgb(1, 1, 1)
                ctx.fill()
            else:
                pr = (sp["pr"] if style == "A" else 0.055) * r * (1 - 0.35 * scared)
                ell(ctx, pcx, pcy, pr * k, pr * 1.08)
                ctx.set_source_rgb(*INK)
                ctx.fill()
            # upper lid: skin fill plus a thick lid line; angled down toward the nose when angry
            if lid > 0.02:
                ly = ey - ry + 2 * ry * lid
                tilt = inner * angry * 0.7 * ry
                ctx.new_path()
                ctx.move_to(ex - rx * 1.4, ey - ry * 1.5)
                ctx.line_to(ex + rx * 1.4, ey - ry * 1.5)
                ctx.line_to(ex + rx * 1.4, ly + tilt * 1.4)
                ctx.line_to(ex - rx * 1.4, ly - tilt * 1.4)
                ctx.close_path()
                ctx.set_source_rgb(*R.shade(SKIN, 0.94))
                ctx.fill()
                ctx.move_to(ex - rx * 1.2, ly - tilt * 1.2 + 0.01 * r)
                ctx.curve_to(ex - rx * 0.4, ly - tilt * 0.4 - 0.012 * r, ex + rx * 0.4, ly + tilt * 0.4 - 0.012 * r,
                             ex + rx * 1.2, ly + tilt * 1.2 + 0.01 * r)
                ctx.set_source_rgb(*INK)
                ctx.set_line_width(lw_in * (2.4 if style == "A" else 1.8))
                ctx.stroke()
            ctx.restore()
            eye_path()
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw_in * {"A": 1.1, "B": 1.0, "C": 1.0, "D": 0.85}[style])
            if lid < 0.97:
                ctx.stroke()
            else:
                ctx.new_path()
                ctx.move_to(ex - rx, ey + ry * 0.15)
                ctx.curve_to(ex - rx * 0.3, ey + ry * 0.4, ex + rx * 0.3, ey + ry * 0.4, ex + rx, ey + ry * 0.15)
                ctx.set_line_width(lw_in * 1.3)
                ctx.stroke()
            if style == "B" and lid < 0.9:
                # top lash line, thicker toward the outer corner
                ctx.new_path()
                ly = ey - ry + 2 * ry * lid
                ctx.move_to(ex + inner * rx * 0.8, ly + 0.15 * ry if lid > 0.05 else ey - ry * 0.6)
                ctx.curve_to(ex + inner * 0.2 * rx, ly - 0.05 * ry - (0.4 * ry if lid < 0.05 else 0),
                             ex - inner * 0.6 * rx, ly - (0.3 * ry if lid < 0.05 else 0),
                             ex - inner * rx * 1.08, ey - ry * 0.35 + (ly - (ey - ry)) * 0.6)
                ctx.set_line_width(lw_in * 2.0)
                ctx.stroke()
            if style == "D" and lid < 0.9:
                # lid crease above the eye and a soft lower lid line
                ctx.move_to(ex - rx * 0.9, ey - ry * 1.25)
                ctx.curve_to(ex - rx * 0.3, ey - ry * 1.85, ex + rx * 0.3, ey - ry * 1.85, ex + rx * 0.95,
                             ey - ry * 1.2)
                ctx.set_source_rgba(*INK, 0.5)
                ctx.set_line_width(lw_in * 0.7)
                ctx.stroke()
            if scared > 0.3 and style == "A":
                # a sweat drop like the reference's "goes pale" shot
                pass

        # brow points for this eye, drawn after the helmet
        bb = b + (0.08 if i == 0 else -0.04)
        ix = ex + inner * (rx * 0.95 + 0.02 * r)
        ox = ex - inner * (rx * 1.05 + 0.03 * r)
        top = ey - (sp["ry"] * r * grow) - sp["brow_gap"] * r - scared * 0.06 * r
        if style == "D":
            top = ey - ry * 2.0 - 0.05 * r - scared * 0.08 * r
        rise_in = 0.13 * bb * r           # inner end up when worried, down when angry
        rise_out = 0.03 * bb * r
        iy = top - rise_in
        oy = top - rise_out + 0.015 * r
        if bb < 0:
            ix += inner * 0.03 * r * (-bb)   # angry brows pinch together
        lim = 0.0 * r
        push = max(0.0, lim - min(iy, oy))      # keep the brows under the brim but keep their slant
        iy, oy = iy + push, oy + push
        brows.append((ix, iy, ox, oy, inner))

    # ---------------- nose ----------------
    nx, ny, nd = sph(0.0, sp["nose_lat"])
    if nd > -0.2:
        nx += syaw * 0.08 * r
        sw = 1 - 0.3 * abs(syaw)
        if style == "A":
            ctx.new_path()
            ctx.arc(nx, ny, 0.045 * r, 0.35, math.pi - 0.35)
            ctx.set_source_rgba(*INK, 0.75)
            ctx.set_line_width(lw_in * 0.9)
            ctx.stroke()
        elif style == "B":
            ell(ctx, nx, ny, 0.11 * r * sw + 0.02 * r * abs(syaw), 0.085 * r)
            g = cairo.RadialGradient(nx - 0.04 * r, ny - 0.04 * r, 0, nx, ny + 0.02 * r, 0.12 * r)
            tip = tuple(lerp(a_, b_, 0.3) for a_, b_ in zip(SKIN, PINK))
            g.add_color_stop_rgb(0, *_light(tip, 0.25))
            g.add_color_stop_rgb(0.55, *tip)
            g.add_color_stop_rgb(1, *R.shade(SKIN_SH, 0.95))
            ctx.set_source(g)
            ctx.fill()
            ctx.new_path()
            ctx.arc(nx, ny + 0.005 * r, 0.1 * r * sw, 0.35, math.pi - 0.35)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw_in * 0.9)
            ctx.stroke()
            for s in (-1, 1):
                ell(ctx, nx + s * 0.04 * r * sw, ny + 0.045 * r, 0.014 * r, 0.01 * r)
                ctx.set_source_rgba(*INK, 0.6)
                ctx.fill()
        elif style == "C":
            d = 1 if syaw >= 0 else -1
            ctx.new_path()
            ctx.move_to(nx - d * 0.01 * r, ny - 0.09 * r)
            ctx.curve_to(nx + d * 0.05 * r, ny - 0.02 * r, nx + d * 0.06 * r, ny + 0.03 * r, nx + d * 0.01 * r, ny + 0.04 * r)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw_in * 1.0)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.stroke()
        else:
            # long nose: bridge shadow from between the eyes, rounded tip, nostril wing
            bx, by_, _ = sph(0.0, sp["eye_lat"] - 0.05)
            bx += syaw * 0.05 * r
            g = cairo.LinearGradient(bx - 0.06 * r, 0, bx + 0.06 * r, 0)
            g.add_color_stop_rgba(0, 0.4, 0.36, 0.32, 0.0)
            g.add_color_stop_rgba(0.6, 0.4, 0.36, 0.32, 0.1)
            g.add_color_stop_rgba(1, 0.4, 0.36, 0.32, 0.0)
            ctx.rectangle(bx - 0.06 * r, by_, 0.12 * r, ny - by_)
            ctx.set_source(g)
            ctx.fill()
            ctx.new_path()
            ctx.move_to(nx + 0.035 * r, ny - 0.17 * r)
            ctx.curve_to(nx + 0.05 * r, ny - 0.1 * r, nx + 0.08 * r, ny - 0.02 * r, nx + 0.06 * r, ny + 0.03 * r)
            ctx.curve_to(nx + 0.04 * r, ny + 0.06 * r, nx - 0.02 * r, ny + 0.06 * r, nx - 0.05 * r, ny + 0.035 * r)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw_in * 0.85)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.stroke()
            ctx.new_path()
            ctx.arc(nx - 0.075 * r, ny + 0.015 * r, 0.03 * r, 0.6, 2.6)
            ctx.set_source_rgba(*INK, 0.6)
            ctx.set_line_width(lw_in * 0.7)
            ctx.stroke()

    # ---------------- mouth ----------------
    mx, my, md = sph(0.05 * syaw, sp["mouth_lat"] - (0.27 if sarge else 0.0))
    if md > -0.15:
        k = clamp(md + 0.3, 0.35, 1.0)
        shapes = {"rest": (0.13, 0.0), "M": (0.11, 0.0), "small": (0.09, 0.07), "E": (0.17, 0.09),
                  "A": (0.17, 0.2), "O": (0.09, 0.16), "F": (0.13, 0.05)}
        w, h = shapes.get(viseme, shapes["rest"])
        w *= r * k * sp["mw"]
        h *= r * (1.15 if style == "B" else 1.0)
        line_w = lw_in * {"A": 1.3, "B": 1.15, "C": 1.7, "D": 1.0}[style]
        if h < 0.01 * r:
            cu = (0.025 + 0.085 * min(mood, 0.0) + 0.015 * max(mood, 0.0)) * r   # >0 smile, <0 frown
            ctx.new_path()
            ctx.move_to(mx - w, my - cu)
            ctx.curve_to(mx - w * 0.45, my + cu * 0.9 + 0.006 * r, mx + w * 0.45, my + cu * 0.9 + 0.006 * r,
                         mx + w, my - cu)
            ctx.set_source_rgb(*INK)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_line_width(line_w)
            ctx.stroke()
            if style in ("B", "D"):
                # lower lip: a short shaded curve
                ctx.move_to(mx - w * 0.4, my + cu * 0.5 + 0.06 * r)
                ctx.curve_to(mx - w * 0.15, my + cu * 0.5 + 0.08 * r, mx + w * 0.15, my + cu * 0.5 + 0.08 * r,
                             mx + w * 0.4, my + cu * 0.5 + 0.06 * r)
                ctx.set_source_rgba(*R.shade(SKIN_SH, 0.9), 0.9)
                ctx.set_line_width(lw_in * 1.0)
                ctx.stroke()
            if style == "A" and cu > 0.005 * r:
                ctx.set_line_width(lw_in * 0.9)
                for sgn in (-1, 1):
                    ctx.move_to(mx + sgn * w * 1.0, my - cu - 0.02 * r)
                    ctx.line_to(mx + sgn * w * 1.1, my - cu + 0.012 * r)
                    ctx.stroke()
        else:
            # open mouth: corners drop and the top lip flattens when the mood is angry;
            # a scared O is taller and narrower
            down = max(0.0, -mood)
            up = max(0.0, mood)
            ww = w * (1.1 + 0.55 * down)
            hh = h * (1.0 + 0.05 * down)
            cdrop = down * 0.3 * hh

            def mpath():
                ctx.new_path()
                ctx.move_to(mx - ww, my - hh * 0.3 + cdrop)
                top_c = hh * (0.25 + 0.15 * up + 0.2 * down)
                ctx.curve_to(mx - ww * 0.5, my - hh * 0.3 - top_c, mx + ww * 0.5, my - hh * 0.3 - top_c,
                             mx + ww, my - hh * 0.3 + cdrop)
                sq = 0.5 + 0.4 * down       # squarer bottom when shouting
                ctx.curve_to(mx + ww * (0.98 + 0.1 * down), my + hh * 0.7, mx + ww * sq, my + hh * 1.15, mx, my + hh * 1.15)
                ctx.curve_to(mx - ww * sq, my + hh * 1.15, mx - ww * (0.98 + 0.1 * down), my + hh * 0.7, mx - ww,
                             my - hh * 0.3 + cdrop)
                ctx.close_path()
            mpath()
            ctx.set_source_rgb(*MOUTH)
            ctx.fill()
            ctx.save()
            mpath()
            ctx.clip()
            if style != "C" or down > 0.3:
                # top teeth, and bottom teeth too when shouting angrily
                ctx.rectangle(mx - ww * 1.1, my - hh * 0.8, ww * 2.2, hh * 0.55 + 0.01 * r)
                ctx.set_source_rgb(*TEETH)
                ctx.fill()
                if down > 0.3:
                    ctx.rectangle(mx - ww * 1.1, my + hh * 0.78, ww * 2.2, hh * 0.5)
                    ctx.fill()
            if down < 0.5:
                ell(ctx, mx + 0.1 * ww, my + hh * 1.05, ww * 0.6, hh * 0.45)
                ctx.set_source_rgb(*TONGUE)
                ctx.fill()
            ctx.restore()
            mpath()
            ctx.set_source_rgb(*INK)
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.set_line_width(line_w)
            ctx.stroke()
            if style in ("B", "D"):
                ctx.move_to(mx - ww * 0.35, my + hh * 1.15 + 0.045 * r)
                ctx.curve_to(mx - ww * 0.1, my + hh * 1.15 + 0.06 * r, mx + ww * 0.1, my + hh * 1.15 + 0.06 * r,
                             mx + ww * 0.35, my + hh * 1.15 + 0.045 * r)
                ctx.set_source_rgba(*SKIN_SH, 0.8)
                ctx.set_line_width(lw_in * 1.0)
                ctx.stroke()
        if style == "D" and h > 0.08 * r:
            # smile/strain folds beside the mouth
            for s in (-1, 1):
                ctx.move_to(mx + s * w * 1.5, my - 0.16 * r)
                ctx.curve_to(mx + s * w * 1.75, my - 0.06 * r, mx + s * w * 1.7, my + 0.02 * r, mx + s * w * 1.55,
                             my + 0.08 * r)
                ctx.set_source_rgba(*INK, 0.35)
                ctx.set_line_width(lw_in * 0.7)
                ctx.stroke()

    def post():
        bw = sp["brow_w"] * r
        for (ix, iy, ox, oy, inner) in brows:
            ctx.new_path()
            arch = 0.035 * r * (1 - 0.6 * angry)
            if style == "C":
                ctx.move_to(ix, iy)
                ctx.line_to(ox, oy)
                ctx.set_source_rgb(*INK)
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                ctx.set_line_width(bw)
                ctx.stroke()
                continue
            # tapered brow: thick at the inner end, thin at the tail
            nxv, nyv = ox - ix, oy - iy
            L = math.hypot(nxv, nyv) or 1.0
            px, py = -nyv / L, nxv / L
            if py > 0:
                px, py = -px, -py
            mxp, myp = lerp(ix, ox, 0.45) + px * arch, lerp(iy, oy, 0.45) + py * arch
            w0, w1 = bw * 0.55, bw * 0.18
            ctx.move_to(ix + px * w0, iy + py * w0)
            ctx.curve_to(mxp + px * w0 * 0.9, myp + py * w0 * 0.9, mxp + px * w0 * 0.6, myp + py * w0 * 0.6,
                         ox + px * w1, oy + py * w1)
            ctx.line_to(ox - px * w1, oy - py * w1)
            ctx.curve_to(mxp - px * w0 * 0.6, myp - py * w0 * 0.6, mxp - px * w0 * 0.9, myp - py * w0 * 0.9,
                         ix - px * w0, iy - py * w0)
            ctx.close_path()
            if sarge:
                col = hexrgb(lk.get("mustache_col", "#8A7C6E"))
            elif style in ("B", "D"):
                col = R.shade(hair, 0.62)
            else:
                col = INK
            ctx.set_source_rgb(*col)
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.set_line_width(lw_in * 0.7)
            ctx.stroke()

    return post
