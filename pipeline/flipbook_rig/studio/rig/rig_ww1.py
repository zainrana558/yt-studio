"""
WW1 doughboy look for the rig2d skeleton (version 3), drawn to match the user's reference contact sheet.

Reference traits copied: big round white head with soft shading and a thick dark outline; small oval eyes
with dot pupils and heavy lids; thin ink brows that carry the mood; pink cheeks with freckles; blond tufts
under the helmet (private) or a bushy grey mustache (sergeant); olive Brodie helmet or campaign hat with
gradient shading; chunky olive/khaki uniform with US flag patch, pockets, webbing, belt pouches, chevrons
and a whistle; thin ink arms and legs; round white hands; dark chunky boots.
Motion, bones, IK and views are the same as rig2d.Character.
"""
import math

import cairo

import rig2d as R
from rig2d import clamp, hexrgb, lerp
import rig_toon as T

INK = hexrgb("#2B2624")
SKIN = hexrgb("#ECE7DE")
SKIN_SH = hexrgb("#A9A196")
PINK = hexrgb("#C98A7E")
MOUTH = hexrgb("#3A1820")
TONGUE = hexrgb("#E07A7A")

# version 4: smaller head on a short neck, taller and narrower body, longer limbs
WW1_PROP = {"thigh": 0.19, "shin": 0.19, "spine": 0.255, "upper": 0.165, "fore": 0.158, "hip_w": 0.042,
            "sh_w": 0.066, "head_r": 0.14, "foot": 0.06, "head_follow": 0.6, "head_lift": 1.3}

PRIVATE = {
    "rank": "private", "shirt": "#9C9273", "shirt_sh": "#5F5844", "pants": "#5E5C45", "pants_sh": "#36352A",
    "boots": "#3E3029", "puttee": "#77705A", "web": "#5D5C47", "web_sh": "#3B3A2E",
    "leather": "#7A5D42", "leather_sh": "#4A3828", "brass": "#A88F5C",
    "hair": "#CDAE6E", "hair_sh": "#8E7444", "mustache": False, "mustache_col": "#9A8F86",
    "hat": "brodie", "hat_col": "#5E5D45", "hat_sh": "#33322A", "lid": 0.34, "freckles": True, "face": "A",
    "belly": 1.0, "prop": WW1_PROP,
}

SERGEANT = dict(PRIVATE, rank="sergeant", shirt="#5F5E46", shirt_sh="#36352A", pants="#5F5E46",
                pants_sh="#36352A", hair="#8B857D", hair_sh="#5E5850", mustache=True, mustache_col="#8A7C6E",
                hat="campaign", hat_col="#6E6048", hat_sh="#3F3628", lid=0.42, freckles=False, belly=1.15)


_TEX = {}


def _tex_rng(seed):
    """A fixed set of faint blotches per character, so the texture does not flicker between frames."""
    if seed not in _TEX:
        import random
        rnd = random.Random(seed * 7 + 3)
        _TEX[seed] = [(rnd.uniform(-0.7, 0.7), rnd.uniform(-0.5, 0.8), rnd.uniform(0.15, 0.32),
                       rnd.uniform(0.04, 0.08)) for _ in range(9)]
    return _TEX[seed]


def _rgb(lk, k):
    return hexrgb(lk[k])


def _light(c, k):
    return tuple(min(1.0, v + (1 - v) * k) for v in c)


class WW1Character(T.ToonCharacter):
    def __init__(self, name, look=None, scale=430.0, seed=0):
        lk = dict(PRIVATE)
        lk.update(look or {})
        super().__init__(name, lk, scale=scale, seed=seed)
        self.seed = seed

    # soft shading: lit top-left to shaded bottom-right, then the thick outline
    def _soft(self, ctx, path_fn, base, shadow, lw, box, ink=True):
        x0, y0, x1, y1 = box
        path_fn()
        g = cairo.LinearGradient(x0, y0, x1, y1)
        g.add_color_stop_rgb(0.0, *_light(base, 0.16))
        g.add_color_stop_rgb(0.4, *base)
        g.add_color_stop_rgb(1.0, *shadow)
        ctx.set_source(g)
        if ink:
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw)
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.stroke()
        else:
            ctx.fill()

    def _cap_soft(self, ctx, a, b, w0, w1, base, shadow, lw):
        d = max(w0, w1) * 1.2
        box = (min(a[0], b[0]) - d, min(a[1], b[1]) - d, max(a[0], b[0]) + d, max(a[1], b[1]) + d)
        self._soft(ctx, lambda: self._capsule_path(ctx, a, b, w0, w1), base, shadow, lw, box)

    def _hose_ink(self, ctx, pts, w):
        ctx.new_path()
        (x0, y0), (x1, y1), (x2, y2) = pts
        ctx.move_to(x0, y0)
        ctx.curve_to(lerp(x0, x1, 0.8), lerp(y0, y1, 0.8), lerp(x2, x1, 0.8), lerp(y2, y1, 0.8), x2, y2)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(w)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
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

        lw = 0.0105 * sc
        lw_in = 0.0055 * sc
        hose = 0.017 * sc
        cy, sy = math.cos(yaw), math.sin(yaw)
        shirt, shirt_sh = _rgb(lk, "shirt"), _rgb(lk, "shirt_sh")
        pants, pants_sh = _rgb(lk, "pants"), _rgb(lk, "pants_sh")
        boots, puttee = _rgb(lk, "boots"), _rgb(lk, "puttee")
        web, web_sh = _rgb(lk, "web"), _rgb(lk, "web_sh")
        leather, leather_sh = _rgb(lk, "leather"), _rgb(lk, "leather_sh")
        brass = _rgb(lk, "brass")
        belly = lk.get("belly", 1.0)
        sarge = lk.get("rank") == "sergeant"
        facing = 1 if sy >= 0 else -1
        parts = []
        far_arm = {}
        # keep the shoulder joints inside the torso outline, so an upper arm never floats off the body
        nk = pts["neck"]
        tw0 = P.get("twist", 0.0)
        half = sc * (0.088 * abs(math.cos(yaw + tw0)) + 0.064 * abs(math.sin(yaw + tw0))) * 0.82
        for sd in ("l", "r"):
            shp = pts[f"{sd}_sh"]
            dx = shp[0] - nk[0]
            if abs(dx) > half:
                k = half / abs(dx)
                ddx = dx * (1 - k)
                for j in ("sh", "elbow", "wrist"):
                    q = pts[f"{sd}_{j}"]
                    pts[f"{sd}_{j}"] = (q[0] - ddx, q[1])

        for side in ("l", "r"):
            dl = (S[f"{side}_hip"][2] + S[f"{side}_ankle"][2]) / 2

            def leg(side=side):
                hp, kn, an, to = (pts[f"{side}_{j}"] for j in ("hip", "knee", "ankle", "toe"))
                if getattr(self, "stick_limbs", False):
                    self._stick_leg(ctx, hp, kn, an, to, sc, lw)
                    return
                # wrapped puttee from just below the knee to the boot
                p_top = (lerp(kn[0], an[0], 0.08), lerp(kn[1], an[1], 0.08))
                self._cap_soft(ctx, p_top, an, 0.026 * sc, 0.021 * sc, puttee, R.shade(puttee, 0.62), lw)
                ang = math.atan2(an[1] - p_top[1], an[0] - p_top[0])
                nx, ny = -math.sin(ang), math.cos(ang)
                ctx.set_source_rgba(*INK, 0.4)
                ctx.set_line_width(lw_in * 0.55)
                for f in (0.18, 0.36, 0.54, 0.72, 0.88):
                    px, py = lerp(p_top[0], an[0], f), lerp(p_top[1], an[1], f)
                    w_ = lerp(0.025, 0.021, f) * sc
                    ctx.move_to(px - nx * w_, py - ny * w_ + 0.006 * sc)
                    ctx.line_to(px + nx * w_, py + ny * w_ - 0.006 * sc)
                ctx.stroke()
                # breeches: full at the thigh, tapering into the knee
                self._cap_soft(ctx, hp, kn, 0.045 * sc, 0.028 * sc, pants, pants_sh, lw)
                # knee crease
                ctx.set_source_rgba(*INK, 0.35)
                ctx.set_line_width(lw_in * 0.6)
                ctx.arc(kn[0], kn[1] - 0.01 * sc, 0.016 * sc, 0.3, 2.6)
                ctx.stroke()
                # boot
                ang = math.atan2(to[1] - an[1], to[0] - an[0])
                heel = (an[0] - math.cos(ang) * 0.016 * sc, an[1] + 0.002 * sc)
                tip = (to[0] + math.cos(ang) * 0.01 * sc, to[1])
                self._cap_soft(ctx, heel, tip, 0.028 * sc, 0.024 * sc, boots, R.shade(boots, 0.55), lw)
                ctx.move_to(heel[0] - 0.02 * sc, heel[1] + 0.024 * sc)
                ctx.line_to(tip[0] + 0.02 * sc, tip[1] + 0.022 * sc)
                ctx.set_source_rgba(*INK, 0.6)
                ctx.set_line_width(lw_in * 0.8)
                ctx.stroke()
            if lk.get("hide_leg") != side:
                parts.append((min(dl, 0.0) - 0.004, leg))   # the tunic always covers the hips

            da = (S[f"{side}_sh"][2] + S[f"{side}_wrist"][2]) / 2
            near_arm = (S[f"{side}_sh"][2] >= S["l_sh" if side == "r" else "r_sh"][2])

            def arm(side=side, near_arm=near_arm):
                sh, el, wr = pts[f"{side}_sh"], pts[f"{side}_elbow"], pts[f"{side}_wrist"]
                if getattr(self, "stick_limbs", False):
                    self._stick_arm(ctx, sh, el, wr, sc, lw, near_arm and sarge, side)
                    return
                ang = math.atan2(wr[1] - el[1], wr[0] - el[0])
                # mitten hand with a thumb (drawn first so the cuff overlaps it)
                hx, hy = wr[0] + math.cos(ang) * 0.024 * sc, wr[1] + math.sin(ang) * 0.024 * sc
                tside = -1 if (side == "r") == (math.cos(ang) >= 0) else 1
                ta = ang + tside * 1.15
                tx, ty = wr[0] + math.cos(ta) * 0.02 * sc + math.cos(ang) * 0.012 * sc, \
                    wr[1] + math.sin(ta) * 0.02 * sc + math.sin(ang) * 0.012 * sc
                box = (hx - 0.03 * sc, hy - 0.03 * sc, hx + 0.03 * sc, hy + 0.03 * sc)
                self._soft(ctx, lambda: self._path_ellipse(ctx, tx, ty, 0.013 * sc, 0.009 * sc, ta), SKIN, SKIN_SH,
                           lw_in * 1.2, box)
                self._soft(ctx, lambda: self._path_ellipse(ctx, hx, hy, 0.027 * sc, 0.02 * sc, ang), SKIN, SKIN_SH,
                           lw, box)
                # sleeve: forearm then upper arm, slight taper, with a darker cuff
                self._cap_soft(ctx, el, wr, 0.025 * sc, 0.021 * sc, shirt, shirt_sh, lw)
                cuff0 = (wr[0] - math.cos(ang) * 0.018 * sc, wr[1] - math.sin(ang) * 0.018 * sc)
                self._cap_soft(ctx, cuff0, wr, 0.023 * sc, 0.023 * sc, R.shade(shirt, 0.82), shirt_sh, lw_in)
                self._cap_soft(ctx, sh, el, 0.03 * sc, 0.025 * sc, shirt, shirt_sh, lw)
                # elbow fold
                ctx.set_source_rgba(*INK, 0.35)
                ctx.set_line_width(lw_in * 0.55)
                ctx.arc(el[0], el[1], 0.014 * sc, ang + 1.9, ang + 3.6)
                ctx.stroke()
                if sarge and near_arm:
                    mx_, my_ = lerp(sh[0], el[0], 0.35), lerp(sh[1], el[1], 0.35)
                    a2 = math.atan2(el[1] - sh[1], el[0] - sh[0])
                    ctx.save()
                    ctx.translate(mx_, my_)
                    ctx.rotate(a2 - math.pi / 2)
                    ctx.set_source_rgb(*hexrgb("#C8B47E"))
                    ctx.set_line_width(0.006 * sc)
                    for k in range(3):
                        o = (k - 1) * 0.011 * sc
                        ctx.move_to(-0.02 * sc, o - 0.008 * sc)
                        ctx.line_to(0, o + 0.005 * sc)
                        ctx.line_to(0.02 * sc, o - 0.008 * sc)
                    ctx.stroke()
                    ctx.restore()
            parts.append((da + 0.002, arm))
            fns = [arm]
            if hasattr(self, "_kit_hand_prop"):
                hp_fn = (lambda side=side: self._kit_hand_prop(ctx, side, pts, sc, lw, t, yaw))
                parts.append((da + 0.003, hp_fn))
                fns.append(hp_fn)
            far_arm[side] = fns if not near_arm else None

        def torso():
            hx_, hy_ = pts["hip"]
            nx_, ny_ = pts["neck"]
            L = math.dist((hx_, hy_), (nx_, ny_))
            ang = math.atan2(nx_ - hx_, -(ny_ - hy_))
            tw_ = P.get("twist", 0.0)
            cyc, syc = math.cos(yaw + tw_), math.sin(yaw + tw_)
            wt = sc * (0.088 * abs(cyc) + 0.064 * abs(syc))               # shoulders (follow the chest twist)
            ww = sc * (0.06 * abs(cy) + 0.056 * abs(sy)) * belly ** 1.6    # waist at the belt
            wb = sc * (0.07 * abs(cy) + 0.064 * abs(sy)) * belly           # skirt hem
            ctx.save()
            ctx.translate(hx_, hy_)
            ctx.rotate(ang)
            skirt = lk.get("skirt_len", 0.08) * sc          # tunic skirt; long values make robes and gowns
            if lk.get("skirt_len", 0.08) > 0.12:
                spread = abs(pts["l_ankle"][0] - pts["r_ankle"][0]) * 0.5
                wb = max(wb * lk.get("hem_flare", 1.25), spread + 0.03 * sc)
            bulge = facing * abs(sy) * (belly - 1.0) * 0.6 * sc * 0.1

            # spine: >0 rounds the back (curls forward), <0 arches it; hem: >0 the tunic skirt trails back
            sbend = -facing * abs(sy) * P.get("spine", 0.0) * 0.07 * sc + cy * 0.0
            hemo = -facing * abs(sy) * P.get("hem", 0.0) * 0.03 * sc

            def B(xv, yv):
                u = clamp(-yv / L, 0.0, 1.0)
                off = sbend * 4 * u * (1 - u)
                if yv > 0:
                    off += hemo * (yv / skirt)
                return xv + off, yv

            def mv(*a):
                ctx.move_to(*B(*a))

            def cv(x1, y1, x2, y2, x3, y3):
                ctx.curve_to(*B(x1, y1), *B(x2, y2), *B(x3, y3))

            self._spine_B = B

            def tunic():
                ctx.new_path()
                mv(-wt * 0.55, -L * 1.02)
                cv(-wt * 0.9, -L * 1.01, -wt * 1.02, -L * 0.98, -wt, -L * 0.86)   # shoulder
                cv(-wt * 0.95, -L * 0.5, -ww * 1.05 + bulge, -L * 0.2, -ww, -L * 0.02)  # taper to waist
                cv(-ww * 1.1, skirt * 0.4, -wb, skirt * 0.8, -wb, skirt)            # skirt flare
                cv(-wb * 0.4, skirt + 0.012 * sc, wb * 0.4, skirt + 0.012 * sc, wb, skirt)
                cv(wb, skirt * 0.8, ww * 1.1, skirt * 0.4, ww, -L * 0.02)
                cv(ww * 1.05 + bulge, -L * 0.2, wt * 0.95, -L * 0.5, wt, -L * 0.86)
                cv(wt * 1.02, -L * 0.98, wt * 0.9, -L * 1.01, wt * 0.55, -L * 1.02)
                ctx.close_path()
            self._soft(ctx, tunic, shirt, shirt_sh, lw, (-wt * 1.3, -L, wt * 1.6, skirt))
            if lk.get("kit"):
                self._kit_torso(ctx, tunic, B, L, wt, ww, wb, skirt, lw, lw_in, facing, cy, sy, sc, t)
                ctx.restore()
                return
            front = cy > -0.25
            ox = facing * abs(sy) * wt * 0.5
            kx = max(abs(cy), 0.3)
            ctx.save()
            tunic()
            ctx.clip()
            if front:
                # placket and buttons
                ctx.set_source_rgba(*INK, 0.5)
                ctx.set_line_width(lw_in * 0.7)
                for k in range(13):
                    yy = lerp(-L * 0.95, skirt, k / 12)
                    (ctx.move_to if k == 0 else ctx.line_to)(*B(ox, yy))
                ctx.stroke()
                for i in range(4):
                    self._path_ellipse(ctx, *B(ox + 0.009 * sc, -L * (0.12 + 0.2 * i)), 0.007 * sc, 0.007 * sc)
                    ctx.set_source_rgb(*brass)
                    ctx.fill_preserve()
                    ctx.set_source_rgb(*INK)
                    ctx.set_line_width(lw_in * 0.45)
                    ctx.stroke()
                # chest pockets with flaps
                for s in (-1, 1):
                    px = B(ox + s * wt * 0.52 * kx, -L * 0.73)[0]
                    pw = 0.05 * sc * kx
                    ctx.rectangle(px - pw / 2, -L * 0.76, pw, 0.055 * sc)
                    ctx.set_source_rgb(*R.shade(shirt, 0.9))
                    ctx.fill_preserve()
                    ctx.set_source_rgba(*INK, 0.7)
                    ctx.set_line_width(lw_in * 0.6)
                    ctx.stroke()
                    ctx.move_to(px - pw / 2, -L * 0.76)
                    ctx.line_to(px + pw / 2, -L * 0.76)
                    ctx.line_to(px + pw / 2, -L * 0.76 + 0.018 * sc)
                    ctx.line_to(px, -L * 0.76 + 0.026 * sc)
                    ctx.line_to(px - pw / 2, -L * 0.76 + 0.018 * sc)
                    ctx.close_path()
                    ctx.set_source_rgb(*R.shade(shirt, 0.8))
                    ctx.fill_preserve()
                    ctx.set_source_rgba(*INK, 0.7)
                    ctx.stroke()
                # US flag patch on the wearer's right chest (viewer's left pocket area)
                fx0 = B(ox - wt * 0.52 * kx - 0.022 * sc * kx, -L * 0.92)[0]
                fy0 = -L * 0.94
                fw, fh = 0.044 * sc * kx, 0.03 * sc
                for k in range(5):
                    ctx.rectangle(fx0, fy0 + fh * k / 5, fw, fh / 5)
                    ctx.set_source_rgb(*(hexrgb("#C8312F") if k % 2 == 0 else hexrgb("#F3EEE4")))
                    ctx.fill()
                ctx.rectangle(fx0, fy0, fw * 0.42, fh * 0.55)
                ctx.set_source_rgb(*hexrgb("#2D3E73"))
                ctx.fill()
                ctx.rectangle(fx0, fy0, fw, fh)
                ctx.set_source_rgb(*INK)
                ctx.set_line_width(lw_in * 0.5)
                ctx.stroke()
                if sarge:
                    # Sam Browne strap and whistle lanyard
                    ctx.set_source_rgb(*leather)
                    ctx.set_line_width(0.018 * sc)
                    ctx.move_to(-wt * 0.85 * kx + ox, -L * 0.98)
                    ctx.line_to(wb * 0.95 * kx + ox, -L * 0.02)
                    ctx.stroke()
                    ctx.set_source_rgb(*hexrgb("#EFE9DA"))
                    ctx.set_line_width(0.005 * sc)
                    ctx.move_to(ox + wt * 0.15, -L * 0.98)
                    ctx.curve_to(ox + wt * 0.3, -L * 0.7, ox + wt * 0.55 * kx, -L * 0.62, ox + wt * 0.55 * kx,
                                 -L * 0.52)
                    ctx.stroke()
                    wx_, wy_ = ox + wt * 0.55 * kx, -L * 0.5
                    ctx.rectangle(wx_ - 0.014 * sc, wy_, 0.028 * sc, 0.014 * sc)
                    ctx.set_source_rgb(*hexrgb("#C9CDD3"))
                    ctx.fill_preserve()
                    ctx.set_source_rgb(*INK)
                    ctx.set_line_width(lw_in * 0.5)
                    ctx.stroke()
                else:
                    # webbing suspenders
                    for s in (-1, 1):
                        ctx.set_source_rgb(*web)
                        ctx.set_line_width(0.016 * sc)
                        ctx.move_to(ox + s * wt * 0.7 * kx, -L * 1.0)
                        ctx.line_to(ox + s * wb * 0.55 * kx, -L * 0.02)
                        ctx.stroke()
            # belt (cartridge belt for the private, leather for the sergeant)
            ctx.rectangle(-ww * 1.4, -L * 0.04, ww * 2.8, 0.036 * sc)
            self._soft(ctx, lambda: (ctx.new_path(), ctx.rectangle(-ww * 1.4, -L * 0.04, ww * 2.8, 0.036 * sc)),
                       leather if sarge else web, leather_sh if sarge else web_sh, lw_in,
                       (0, -L * 0.04, 0, -L * 0.04 + 0.036 * sc))
            if not sarge and front:
                for k in range(-3, 4):
                    if k == 0:
                        continue
                    bx = ox + k * 0.024 * sc * kx
                    ctx.rectangle(bx - 0.009 * sc * kx, -L * 0.04 + 0.006 * sc, 0.018 * sc * kx, 0.024 * sc)
                    ctx.set_source_rgb(*R.shade(web, 0.85))
                    ctx.fill_preserve()
                    ctx.set_source_rgba(*INK, 0.6)
                    ctx.set_line_width(lw_in * 0.4)
                    ctx.stroke()
            if front:
                ctx.rectangle(ox - 0.014 * sc, -L * 0.04 - 0.002 * sc, 0.028 * sc, 0.04 * sc)
                ctx.set_source_rgb(*brass)
                ctx.fill_preserve()
                ctx.set_source_rgb(*INK)
                ctx.set_line_width(lw_in * 0.6)
                ctx.stroke()
            # collar shadow
            g = cairo.LinearGradient(0, -L, 0, -L * 0.78)
            g.add_color_stop_rgba(0, 0, 0, 0, 0.3)
            g.add_color_stop_rgba(1, 0, 0, 0, 0.0)
            ctx.rectangle(-wt * 1.4, -L * 1.1, wt * 2.8, L * 0.35)
            ctx.set_source(g)
            ctx.fill()
            ctx.restore()
            # pouch on the near hip
            px = -facing * wb * 0.62 if abs(sy) > 0.3 else wb * 0.66
            box = (px - 0.03 * sc, 0, px + 0.03 * sc, 0.05 * sc)
            self._soft(ctx, lambda: (ctx.new_path(), ctx.rectangle(px - 0.028 * sc, -0.004 * sc, 0.056 * sc,
                                                                    0.05 * sc)),
                       leather, leather_sh, lw_in * 1.2, box)
            # collar
            ctx.new_path()
            ctx.move_to(-wt * 0.62, -L * 0.96)
            ctx.line_to(-wt * 0.45, -L * 1.08)
            ctx.line_to(0, -L * 0.98)
            ctx.line_to(wt * 0.45, -L * 1.08)
            ctx.line_to(wt * 0.62, -L * 0.96)
            ctx.set_source_rgb(*R.shade(shirt, 0.85))
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw_in)
            ctx.stroke()
            ctx.restore()
        parts.append((0.0, torso))
        if hasattr(self, "_kit_back"):
            parts.append((-0.2 * math.cos(yaw) - 0.001, lambda: self._kit_back(ctx, pts, sc, lw, t, yaw)))

        def neck():
            n0 = pts["neck"]
            hc = pts["head"]
            top = (lerp(n0[0], hc[0], 0.55), lerp(n0[1], hc[1], 0.55))
            nw = getattr(self, "neck_w", 0.032)
            self._cap_soft(ctx, n0, top, nw * sc, nw * 0.94 * sc, SKIN, SKIN_SH, lw * 0.9)
        parts.append((0.006, neck))

        def head():
            self._draw_head(ctx, pts["head"], head_r * sc, yaw + P.get("twist", 0.0) + P["head_yaw"], P, t, viseme,
                            None, None, lw, None)
        parts.append((0.012, head))

        for _, fn in sorted(parts, key=lambda p: p[0]):
            fn()
        # Cartoon cheat for the big head: a far arm thrown forward (a punch, a thrust, a reach) is really in
        # front of the face, but its depth sorts it behind the head. Redraw that arm's outer part on top,
        # clipped to the space ahead of the face, so the fist never comes out from behind the skull.
        hc = pts["head"]
        hr_px = head_r * sc
        if abs(sy) > 0.35:
            for side in ("l", "r"):
                if far_arm.get(side) is None:
                    continue
                wr = pts[f"{side}_wrist"]
                ahead = (wr[0] - hc[0]) * facing
                if ahead > 0.55 * hr_px and wr[1] < hc[1] + 1.6 * hr_px:
                    ctx.save()
                    edge = hc[0] + facing * 0.45 * hr_px
                    big = 10 * sc
                    ctx.rectangle(edge if facing > 0 else edge - big, hc[1] - big / 2, big, big)
                    ctx.clip()
                    for fn in far_arm[side]:
                        fn()
                    ctx.restore()
        return pts

    # ------------------------------------------------------------------ head

    def _draw_head(self, ctx, c, r, yaw, P, t, viseme, skin, hair, lw, mix):
        lk = self.look
        cx, cy_ = c
        fy = max(-1.05, min(1.05, yaw))
        cyaw, syaw = math.cos(fy), math.sin(fy)
        pitch = P["head_pitch"]
        hair, hair_sh = _rgb(lk, "hair"), _rgb(lk, "hair_sh")
        sarge = lk.get("rank") == "sergeant"

        def sph(lon, lat):
            lat += pitch
            lat_v = math.sin(lon) * math.cos(lat)
            fwd = math.cos(lon) * math.cos(lat)
            up = math.sin(lat)
            return (lat_v * cyaw + fwd * syaw) * r, -up * r * 1.04, -lat_v * syaw + fwd * cyaw

        ctx.save()
        ctx.translate(cx, cy_)
        ctx.rotate(P["head_tilt"])
        lw_in = lw * 0.6
        vis = lambda d: d > 0.1  # noqa: E731

        if hasattr(self, "_kit_head_back"):
            self._kit_head_back(ctx, sph, r, syaw, cyaw, P, t, lw, lw_in)
        hw_k, hh_k = lk.get("head_w", 1.0), lk.get("head_h", 1.0)

        # skull: an egg with a narrower jaw and a small chin (not a perfect circle), lit from the upper left
        def skull():
            ctx.new_path()
            n = 40
            for j in range(n + 1):
                a = 2 * math.pi * j / n
                ca, sa = math.cos(a), math.sin(a)
                down = max(0.0, sa)
                # slightly squarer than an ellipse (superellipse), with a softly narrower jaw and a small chin
                sq_x = math.copysign(abs(ca) ** 0.82, ca)
                sq_y = math.copysign(abs(sa) ** 0.9, sa)
                px = (r * sq_x * (1.0 - 0.1 * down ** 2) + syaw * 0.035 * r * down ** 4) * hw_k
                py = (r * 1.1 * sq_y + 0.035 * r * down ** 10) * hh_k
                if j == 0:
                    ctx.move_to(px, py)
                else:
                    ctx.line_to(px, py)
            ctx.close_path()
        skull()
        g = cairo.RadialGradient(-0.35 * r, -0.45 * r, 0.05 * r, 0.0, 0.1 * r, 1.2 * r)
        g.add_color_stop_rgb(0.0, *_light(SKIN, 0.35))
        g.add_color_stop_rgb(0.5, *SKIN)
        g.add_color_stop_rgb(1.0, *SKIN_SH)
        ctx.set_source(g)
        ctx.fill_preserve()
        ctx.save()
        ctx.clip_preserve()
        # ambient occlusion: shadow cast by the helmet brim, and a darker jaw underside
        g = cairo.LinearGradient(0, -0.45 * r, 0, 0.02 * r)
        g.add_color_stop_rgba(0, 0.16, 0.13, 0.1, 0.55)
        g.add_color_stop_rgba(1, 0.18, 0.15, 0.12, 0.0)
        ctx.set_source(g)
        ctx.fill_preserve()
        g = cairo.LinearGradient(0, 0.6 * r, 0, 1.15 * r)
        g.add_color_stop_rgba(0, 0.2, 0.17, 0.14, 0.0)
        g.add_color_stop_rgba(1, 0.2, 0.17, 0.14, 0.3)
        ctx.set_source(g)
        ctx.fill_preserve()
        # faint skin texture: a few soft blotches so the head is not flat paper-white
        rng = _tex_rng(self.seed)
        for (u, v, rr, al) in rng:
            g = cairo.RadialGradient(u * r, v * r, 0, u * r, v * r, rr * r)
            g.add_color_stop_rgba(0, 0.45, 0.38, 0.33, al)
            g.add_color_stop_rgba(1, 0.45, 0.38, 0.33, 0.0)
            ctx.set_source(g)
            ctx.arc(u * r, v * r, rr * r, 0, 2 * math.pi)
            ctx.fill()
        ctx.restore()
        skull()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(lw)
        ctx.stroke()

        # hair: blond spiky tufts poking out under the helmet at the sides and fringe (private),
        # short grey sides (sergeant)
        def tuft(bx0, by0, out, ln, droop):
            ctx.new_path()
            ctx.move_to(bx0 - 0.06 * r * out, by0 - 0.04 * r)
            ctx.curve_to(bx0 + 0.04 * r * out, by0 - 0.02 * r, bx0 + (0.08 + ln) * r * out, by0 + 0.0 * r,
                         bx0 + (0.04 + ln) * r * out, by0 + droop * r)
            ctx.curve_to(bx0 + 0.03 * r * out, by0 + 0.06 * r, bx0 - 0.02 * r * out, by0 + 0.08 * r,
                         bx0 - 0.06 * r * out, by0 - 0.04 * r)
            ctx.close_path()
            g = cairo.LinearGradient(bx0, by0 - 0.05 * r, bx0, by0 + droop * r)
            g.add_color_stop_rgb(0, *_light(hair, 0.2))
            g.add_color_stop_rgb(1, *hair_sh)
            ctx.set_source(g)
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw_in)
            ctx.stroke()

        for side_lon in ((1.0, -1.0) if not lk.get("kit") else ()):
            hx, hy, hd = sph(side_lon * 1.25, 0.1)
            if hd < -0.5 or abs(hx) < 0.62 * r:   # only at the edge of the head, never across the face
                continue
            out = 1 if hx >= 0 else -1
            if sarge:
                tuft(hx, hy, out, 0.08, 0.16)
            else:
                for j, (dx, dy, ln, dr) in enumerate(((0.0, 0.0, 0.26, 0.24), (0.06, 0.1, 0.22, 0.22),
                                                      (-0.04, 0.17, 0.16, 0.18), (0.02, -0.08, 0.2, 0.16))):
                    tuft(hx + dx * r * out, hy + dy * r, out, ln, dr)
        if hasattr(self, "_kit_head_front"):
            self._kit_head_front(ctx, sph, r, syaw, cyaw, P, t, lw, lw_in)
        fstyle = getattr(self, 'face_style', None) or lk.get('face')
        face_post = None
        brows = []
        if fstyle:
            import face_styles as FS
            face_post = FS.draw_face(self, ctx, sph, r, syaw, P, t, viseme, lk, lw_in, sarge, hair, fstyle)
        else:
            # eyes: small white ovals with dot pupils and a heavy lid line
            blink = self.blink_amount(t)
            eo = P["eyes_open"]
            lid = clamp(lk["lid"] * clamp(1 - (eo - 1) * 3) + max(0.0, 1 - eo) + blink, 0, 1)
            brows = []
            for i, lon in enumerate((0.34, -0.34)):
                ex, ey, ed = sph(lon, -0.1)
                if not vis(ed):
                    continue
                k = clamp(ed, 0.25, 1.0)
                grow = 1.0 + max(0.0, eo - 1.0) * 0.8
                rx, ry = 0.185 * r * k * grow, 0.215 * r * grow
                if i == 1:
                    rx *= 0.95
                    ry *= 0.96
                self._path_ellipse(ctx, ex, ey, rx, ry)
                ctx.set_source_rgb(*_light(SKIN, 0.55))
                ctx.fill_preserve()
                ctx.save()
                ctx.clip()
                px = ex + (P["pupil_x"] * 0.4 + syaw * 0.3) * rx
                py = ey + P["pupil_y"] * 0.35 * ry + 0.03 * r
                pr = 0.078 * r * (0.8 if eo > 1.15 else 1.0)
                self._path_ellipse(ctx, px, py, pr * k, pr * 1.08)
                ctx.set_source_rgb(*INK)
                ctx.fill()
                if lid > 0.02:
                    ly = ey - ry + 2 * ry * lid
                    ctx.rectangle(ex - rx * 1.3, ey - ry * 1.4, rx * 2.6, ly - (ey - ry * 1.4))
                    ctx.set_source_rgb(*R.shade(SKIN, 0.95))
                    ctx.fill()
                    ctx.move_to(ex - rx * 1.1, ly + 0.01 * r)
                    ctx.curve_to(ex - rx * 0.4, ly - 0.012 * r, ex + rx * 0.4, ly - 0.012 * r, ex + rx * 1.1,
                                 ly + 0.01 * r)
                    ctx.set_source_rgb(*INK)
                    ctx.set_line_width(lw_in * 2.2)
                    ctx.stroke()
                ctx.restore()
                self._path_ellipse(ctx, ex, ey, rx, ry)
                ctx.set_source_rgb(*INK)
                ctx.set_line_width(lw_in * 0.9)
                if lid < 0.97:
                    ctx.stroke()
                else:
                    ctx.new_path()
                    ctx.move_to(ex - rx, ey + ry * 0.15)
                    ctx.curve_to(ex - rx * 0.3, ey + ry * 0.4, ex + rx * 0.3, ey + ry * 0.4, ex + rx, ey + ry * 0.15)
                    ctx.set_line_width(lw_in * 1.3)
                    ctx.stroke()
                # brow: collected and drawn last, just above the eye, so the helmet and fringe never hide it
                b = P["brow"] + (0.1 if i == 0 else -0.04)
                inner = -1 if lon > 0 else 1
                ix, _, _ = sph(lon + inner * 0.15, 0.0)
                ox_, _, _ = sph(lon - inner * 0.2, 0.0)
                top = ey - ry - 0.06 * r
                brows.append((ix, top - 0.14 * b * r, ox_, top - 0.03 * b * r + 0.01 * r))

            # pink cheeks with freckles
            for lon in (0.6, -0.6):
                fx, fy_, fd = sph(lon * 1.1, -0.2)
                if not vis(fd):
                    continue
                k = clamp(fd, 0.3, 1)
                g = cairo.RadialGradient(fx, fy_, 0, fx, fy_, 0.13 * r)
                g.add_color_stop_rgba(0, *PINK, 0.55 if sarge else 0.42)
                g.add_color_stop_rgba(1, *PINK, 0.0)
                self._path_ellipse(ctx, fx, fy_, 0.15 * r * k, 0.11 * r)
                ctx.set_source(g)
                ctx.fill()
                if lk.get("freckles"):
                    ctx.set_source_rgba(*hexrgb("#9A6A54"), 0.7)
                    for dx, dy in ((-0.045, -0.02), (0.025, -0.03), (0.0, 0.025)):
                        self._path_ellipse(ctx, fx + dx * r * k, fy_ + dy * r, 0.014 * r, 0.014 * r)
                        ctx.fill()

            # nose: a small rounded bump, shaded underneath
            nx, ny, nd = sph(0.0, -0.2)
            if nd > -0.2:
                nx += syaw * 0.05 * r
                self._path_ellipse(ctx, nx, ny, 0.075 * r * (1 - 0.3 * abs(syaw)) + 0.02 * r * abs(syaw), 0.06 * r)
                g = cairo.RadialGradient(nx - 0.02 * r, ny - 0.02 * r, 0, nx, ny, 0.08 * r)
                g.add_color_stop_rgb(0, *_light(SKIN, 0.3))
                g.add_color_stop_rgb(1, *R.shade(SKIN_SH, 1.05))
                ctx.set_source(g)
                ctx.fill()
                ctx.arc(nx, ny, 0.07 * r, 0.25, 2.9)
                ctx.set_source_rgb(*INK)
                ctx.set_line_width(lw_in * 0.9)
                ctx.stroke()

            # mouth: small dark shape with a pink tongue when open
            mx, my, md = sph(0.05 * syaw, -0.4 if not sarge else -0.56)
            if md > -0.15:
                k = clamp(md + 0.3, 0.35, 1.0)
                shapes = {"rest": (0.13, 0.0), "M": (0.11, 0.0), "small": (0.09, 0.07), "E": (0.17, 0.09),
                          "A": (0.15, 0.19), "O": (0.09, 0.15), "F": (0.13, 0.05)}
                w, h = shapes.get(viseme, shapes["rest"])
                w *= r * k
                h *= r
                mood = clamp(P.get("brow", 0.0), -1.0, 1.0)   # frown when the brows are angry
                if h < 0.01 * r:
                    # closed: a soft curve whose corners follow the mood, small corner ticks and a lip shadow
                    cu = (0.025 + 0.09 * min(mood, 0.0) + 0.02 * max(mood, 0.0)) * r          # >0 corners up (smile), <0 down (frown)
                    ctx.new_path()
                    ctx.move_to(mx - w, my - cu)
                    ctx.curve_to(mx - w * 0.45, my + cu * 0.9 + 0.006 * r, mx + w * 0.45, my + cu * 0.9 + 0.006 * r,
                                 mx + w, my - cu)
                    ctx.set_source_rgb(*INK)
                    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                    ctx.set_line_width(lw_in * 1.35)
                    ctx.stroke()
                    ctx.set_line_width(lw_in * 0.9)
                    for sgn in ((-1, 1) if cu > 0.005 * r else ()):
                        ctx.move_to(mx + sgn * w * 1.02, my - cu - 0.022 * r * (1 if cu >= 0 else -0.6))
                        ctx.line_to(mx + sgn * w * 1.12, my - cu + 0.012 * r * (1 if cu >= 0 else -1))
                        ctx.stroke()
                    # lower lip shadow
                    ctx.move_to(mx - w * 0.35, my + cu * 0.6 + 0.05 * r)
                    ctx.curve_to(mx - w * 0.1, my + cu * 0.6 + 0.065 * r, mx + w * 0.1, my + cu * 0.6 + 0.065 * r,
                                 mx + w * 0.35, my + cu * 0.6 + 0.05 * r)
                    ctx.set_source_rgba(*SKIN_SH, 0.8)
                    ctx.set_line_width(lw_in * 1.1)
                    ctx.stroke()
                else:
                    w *= 1.1
                    top_curve = 0.25 + 0.2 * max(mood, 0.0)

                    def mpath():
                        ctx.new_path()
                        ctx.move_to(mx - w, my - h * 0.35)
                        ctx.curve_to(mx - w * 0.5, my - h * top_curve, mx + w * 0.5, my - h * top_curve,
                                     mx + w, my - h * 0.35)
                        ctx.curve_to(mx + w * 0.95, my + h * 0.7, mx + w * 0.45, my + h * 1.15, mx, my + h * 1.15)
                        ctx.curve_to(mx - w * 0.45, my + h * 1.15, mx - w * 0.95, my + h * 0.7, mx - w, my - h * 0.35)
                        ctx.close_path()
                    mpath()
                    g = cairo.LinearGradient(mx, my - h * 0.4, mx, my + h * 1.15)
                    g.add_color_stop_rgb(0, *R.shade(MOUTH, 0.75))
                    g.add_color_stop_rgb(1, *MOUTH)
                    ctx.set_source(g)
                    ctx.fill()
                    ctx.save()
                    mpath()
                    ctx.clip()
                    # top teeth band
                    ctx.rectangle(mx - w * 1.1, my - h * 0.6, w * 2.2, h * 0.42 + 0.012 * r)
                    ctx.set_source_rgb(*_light(SKIN, 0.6))
                    ctx.fill()
                    ctx.move_to(mx - w * 1.1, my - h * 0.18 + 0.012 * r)
                    ctx.line_to(mx + w * 1.1, my - h * 0.18 + 0.012 * r)
                    ctx.set_source_rgba(*INK, 0.35)
                    ctx.set_line_width(lw_in * 0.5)
                    ctx.stroke()
                    # tongue
                    self._path_ellipse(ctx, mx + 0.12 * w, my + h * 1.05, w * 0.62, h * 0.48)
                    ctx.set_source_rgb(*TONGUE)
                    ctx.fill()
                    ctx.restore()
                    mpath()
                    ctx.set_source_rgb(*INK)
                    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
                    ctx.set_line_width(lw_in * 1.15)
                    ctx.stroke()
                    # lower lip shadow under the open mouth
                    ctx.move_to(mx - w * 0.35, my + h * 1.15 + 0.045 * r)
                    ctx.curve_to(mx - w * 0.1, my + h * 1.15 + 0.06 * r, mx + w * 0.1, my + h * 1.15 + 0.06 * r,
                                 mx + w * 0.35, my + h * 1.15 + 0.045 * r)
                    ctx.set_source_rgba(*SKIN_SH, 0.7)
                    ctx.set_line_width(lw_in * 1.0)
                    ctx.stroke()

        if hasattr(self, "_kit_after_face"):
            self._kit_after_face(ctx, sph, r, syaw, cyaw, P, t, lw, lw_in)
        # bushy grey mustache (sergeant)
        if lk["mustache"]:
            mx2, my2, md2 = sph(0.0, -0.64 if fstyle else -0.3)
            if md2 > -0.25:
                k = clamp(md2 + 0.3, 0.3, 1.0)
                mc = _rgb(lk, "mustache_col")
                for s in (1, -1):
                    ctx.save()
                    ctx.translate(mx2 + syaw * 0.07 * r, my2)
                    ms = 1.2 if fstyle else 1.35
                    ctx.scale(ms * k * s * (1.0 if s > 0 else 0.94), ms)
                    ctx.new_path()
                    ctx.move_to(0, -0.06 * r)
                    ctx.curve_to(0.12 * r, -0.13 * r, 0.32 * r, -0.1 * r, 0.42 * r, 0.02 * r)
                    # scalloped lower edge for a bushy look
                    ctx.curve_to(0.4 * r, 0.12 * r, 0.33 * r, 0.12 * r, 0.3 * r, 0.08 * r)
                    ctx.curve_to(0.26 * r, 0.14 * r, 0.18 * r, 0.13 * r, 0.16 * r, 0.09 * r)
                    ctx.curve_to(0.12 * r, 0.14 * r, 0.04 * r, 0.12 * r, 0, 0.08 * r)
                    ctx.close_path()
                    ctx.restore()
                    g = cairo.LinearGradient(mx2, my2 - 0.12 * r, mx2, my2 + 0.14 * r)
                    g.add_color_stop_rgb(0, *_light(mc, 0.35))
                    g.add_color_stop_rgb(1, *R.shade(mc, 0.62))
                    ctx.set_source(g)
                    ctx.fill_preserve()
                    ctx.set_source_rgb(*INK)
                    ctx.set_line_width(lw_in)
                    ctx.stroke()

        # headgear (rides on the head with a little lag: hat_jig rotates it, hat_lift raises it)
        ctx.save()
        ctx.translate(0, -0.36 * r)
        ctx.rotate(P.get("hat_jig", 0.0))
        ctx.translate(0, 0.36 * r - P.get("hat_lift", 0.0) * r)
        hc, hsh = _rgb(lk, "hat_col"), _rgb(lk, "hat_sh")
        brim_cx = syaw * 0.1 * r
        self._face_hidden = False
        if hasattr(self, "_kit_hat") and lk["hat"] not in ("brodie", "campaign"):
            spec_x, spec_y = self._kit_hat(ctx, sph, r, syaw, cyaw, P, pitch, t, lw, lw_in, brim_cx)
        elif lk["hat"] == "brodie":
            by = -0.36 * r
            tilt_v = 0.2 + 0.1 * math.sin(-pitch)
            def brim():
                self._path_ellipse(ctx, brim_cx, by, 1.45 * r, tilt_v * r)

            def crown():
                ctx.new_path()
                w0, hh = 0.95 * r, 0.66 * r
                ox = brim_cx * 0.5
                ctx.move_to(ox - w0, by)
                ctx.curve_to(ox - w0 * 0.95, by - hh * 0.9, ox - w0 * 0.45, by - hh, ox, by - hh)
                ctx.curve_to(ox + w0 * 0.45, by - hh, ox + w0 * 0.95, by - hh * 0.9, ox + w0, by)
                ctx.curve_to(ox + w0 * 0.5, by + 0.1 * r, ox - w0 * 0.5, by + 0.1 * r, ox - w0, by)
                ctx.close_path()
            self._soft(ctx, brim, hc, hsh, lw, (brim_cx - 1.45 * r, by - 0.25 * r, brim_cx + 1.45 * r, by + 0.25 * r))
            self._soft(ctx, crown, hc, hsh, lw, (-1.0 * r, by - 0.7 * r, 1.0 * r, by + 0.1 * r))
            # rolled rim line and rivet
            self._path_ellipse(ctx, brim_cx, by, 1.36 * r, tilt_v * r * 0.78)
            ctx.set_source_rgba(*_light(hc, 0.3), 0.6)
            ctx.set_line_width(lw_in * 0.8)
            ctx.stroke()
            self._path_ellipse(ctx, brim_cx * 0.5, by - 0.66 * r, 0.035 * r, 0.025 * r)
            ctx.set_source_rgb(*hsh)
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(lw_in * 0.6)
            ctx.stroke()
            spec_x, spec_y = brim_cx * 0.5 - 0.35 * r, by - 0.38 * r
            if not sarge and lk["hat"] == "brodie":
                # fringe spikes under the brim
                # uneven, swept locks peeking out under the brim (fixed per seed, so they don't flicker)
                import random as _rnd
                rng = _rnd.Random(getattr(self, "seed", 0) * 13 + 5)
                locks = ((0.55, 0.12, 0.15, 0.4), (0.27, 0.2, 0.19, 0.8), (-0.04, 0.23, 0.2, 1.0), (-0.34, 0.13, 0.15, 0.5))
                fy0 = by + tilt_v * r * 0.5
                for lon, ln, wd, sweep in locks:
                    fx_, _, fd = sph(lon, 0.3)
                    if fd < 0.05:
                        continue
                    ln = ln * (0.85 + 0.3 * rng.random())
                    wd = wd * (0.85 + 0.3 * rng.random())
                    sw = sweep * 0.09 * r  # tip swings sideways, like hair pushed under a helmet
                    tx, ty = fx_ + sw, fy0 + ln * r
                    ctx.new_path()
                    ctx.move_to(fx_ - wd * r, fy0 - 0.03 * r)
                    ctx.curve_to(fx_ - wd * 0.7 * r, fy0 + ln * 0.55 * r, tx - 0.09 * r, ty + 0.01 * r, tx, ty)
                    ctx.curve_to(tx + 0.06 * r, ty - 0.01 * r, fx_ + wd * 0.8 * r, fy0 + ln * 0.35 * r,
                                 fx_ + wd * r, fy0 - 0.03 * r)
                    ctx.close_path()
                    ctx.set_source_rgb(*hair)
                    ctx.fill_preserve()
                    ctx.set_source_rgb(*INK)
                    ctx.set_line_width(lw_in * 0.85)
                    ctx.stroke()
                    # one shade strand inside the lock
                    ctx.move_to(fx_ - wd * 0.15 * r, fy0 + 0.01 * r)
                    ctx.curve_to(fx_ + sw * 0.3, fy0 + ln * 0.4 * r, tx - 0.03 * r, ty - 0.1 * r, tx - 0.015 * r, ty - 0.05 * r)
                    ctx.set_source_rgba(*R.shade(hair, 0.7), 0.8)
                    ctx.set_line_width(lw_in * 0.6)
                    ctx.stroke()
        else:
            # campaign hat: wide flat brim and a pinched "Montana peak" crown
            by = -0.4 * r
            tilt_v = 0.2 + 0.1 * math.sin(-pitch)

            def brim():
                self._path_ellipse(ctx, brim_cx, by, 1.55 * r, tilt_v * r)

            def crown():
                ctx.new_path()
                w0, hh = 0.72 * r, 0.78 * r
                ox = brim_cx * 0.5
                ctx.move_to(ox - w0, by)
                ctx.line_to(ox - w0 * 0.62, by - hh * 0.88)
                ctx.curve_to(ox - w0 * 0.4, by - hh * 1.02, ox - w0 * 0.15, by - hh * 0.92, ox, by - hh * 1.02)
                ctx.curve_to(ox + w0 * 0.15, by - hh * 0.92, ox + w0 * 0.4, by - hh * 1.02, ox + w0 * 0.62,
                             by - hh * 0.88)
                ctx.line_to(ox + w0, by)
                ctx.curve_to(ox + w0 * 0.5, by + 0.08 * r, ox - w0 * 0.5, by + 0.08 * r, ox - w0, by)
                ctx.close_path()
            self._soft(ctx, brim, hc, hsh, lw, (brim_cx - 1.4 * r, by - 0.25 * r, brim_cx + 1.4 * r, by + 0.25 * r))
            self._soft(ctx, crown, hc, hsh, lw, (-0.8 * r, by - 0.8 * r, 0.8 * r, by + 0.1 * r))
            # pinch creases and band
            ox = brim_cx * 0.5
            ctx.set_source_rgba(*INK, 0.55)
            ctx.set_line_width(lw_in * 0.8)
            for s in (-1, 1):
                ctx.move_to(ox + s * 0.18 * r, by - 0.72 * r)
                ctx.curve_to(ox + s * 0.22 * r, by - 0.5 * r, ox + s * 0.3 * r, by - 0.35 * r,
                             ox + s * 0.32 * r, by - 0.2 * r)
            ctx.stroke()
            ctx.save()
            crown()
            ctx.clip()
            ctx.new_path()
            ctx.move_to(-r, by - 0.1 * r)
            ctx.curve_to(-0.4 * r, by, 0.4 * r, by, r, by - 0.1 * r)
            ctx.set_source_rgb(*R.shade(hsh, 0.8))
            ctx.set_line_width(0.1 * r)
            ctx.stroke()
            ctx.restore()
            spec_x, spec_y = ox - 0.3 * r, by - 0.5 * r
        g = cairo.RadialGradient(spec_x, spec_y, 0, spec_x, spec_y, 0.3 * r)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.32)
        g.add_color_stop_rgba(1, 1, 1, 1, 0.0)
        ctx.arc(spec_x, spec_y, 0.3 * r, 0, 2 * math.pi)
        ctx.set_source(g)
        ctx.fill()
        ctx.restore()
        if getattr(self, "_face_hidden", False):
            face_post, brows = None, []
        if face_post:
            face_post()
        for (bx0, by0, bx1, by1) in brows:
            ctx.move_to(bx0, by0)
            ctx.curve_to(lerp(bx0, bx1, 0.35), lerp(by0, by1, 0.35) - 0.035 * r,
                         lerp(bx0, bx1, 0.75), lerp(by0, by1, 0.75) - 0.03 * r, bx1, by1)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            if sarge:
                ctx.set_source_rgb(*INK)
                ctx.set_line_width(0.12 * r)
                ctx.stroke_preserve()
                ctx.set_source_rgb(*_rgb(lk, "mustache_col"))
                ctx.set_line_width(0.08 * r)
                ctx.stroke()
            else:
                ctx.set_source_rgb(*INK)
                ctx.set_line_width(0.075 * r)
                ctx.stroke_preserve()
                ctx.set_source_rgb(*R.shade(hair, 0.75))
                ctx.set_line_width(0.04 * r)
                ctx.stroke()
        ctx.restore()
