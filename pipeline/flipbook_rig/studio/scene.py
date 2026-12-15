"""
scene.py: renders a shot list (scenes/*.json) with the library's characters, animals and props.

    python3 scene.py scenes/horsemen_duel.json out_dir [--frames 0-359] [--stills 10,150,...] [--preview-only]

Writes, per frame: color/####.png (RGBA, transparent background, characters + dust/sparks),
shadow/####.png (RGBA, ground contact shadows only), preview/####.png (both over flat grey),
and camera.json (per frame: camera x, y, zoom, shake, plus the screen ground line of each lane) so the
Blender background can follow the same pans.

Shot list keys (all times in story seconds unless named f):
  format     w, h, fps, frames
  timewarp   [{"f": [a, b], "rate": r}]  story clock speed for frames a..b (0 = hit-stop, 0.3 = slow motion)
  lanes      [{"scale": 1.0, "lift": 0.0}, ...]  depth rows; a far lane is smaller and higher
  cast       id -> {"animal": file, "lane": n} or {"character": file, "mount": horse id}
  tracks     id -> list of segments {"t": [a, b], ...}: animals use gait/x/facing/turn/rear, riders use "do"
             with a move from motions.py, "<id>.face" tracks set brow/eyes_open/viseme/pupil_x/pupil_y
  shots      [{"name", "f": [a, b], "cam": [{"f", "x", "y", "zoom", "follow"?}]}]  cuts happen at shot edges
  fx         [{"t", "do": spark|impact|dust_burst|shake, "at": "<id>.tip"|"<id>.shield"|"<id>.head"|[x, y], ...}]
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "rig")]

import cairo  # noqa: E402

import motions as M  # noqa: E402
from library import Library  # noqa: E402
from rig2d import clamp, hexrgb, lerp  # noqa: E402

INK = hexrgb("#2B2624")
DUST = hexrgb("#B8A68A")
DUST_SH = hexrgb("#8C7B62")


class Scene:
    def __init__(self, path):
        with open(path) as f:
            self.d = json.load(f)
        fm = self.d["format"]
        self.W, self.H, self.fps, self.N = fm["w"], fm["h"], fm["fps"], fm["frames"]
        self.lib = Library()
        self.cast = {}
        self.kind = {}
        for cid, c in self.d["cast"].items():
            if "animal" in c:
                self.cast[cid] = self.lib.animal(c["animal"], scale=300, seed=c.get("seed", 1))
                self.kind[cid] = "animal"
            else:
                self.cast[cid] = self.lib.character(c["character"], scale=400, seed=c.get("seed", 1))
                self.kind[cid] = "character"
        self.tracks = self.d["tracks"]
        self.lanes = self.d.get("lanes", [{"scale": 1.0, "lift": 0.0}])
        # story clock
        self.sclock = [0.0]
        for f in range(self.N + 1):
            self.sclock.append(self.sclock[-1] + self.rate(f) / self.fps)
        self.fx = self.d.get("fx", [])
        for e in self.fx:
            e["f"] = self.frame_of(e["t"][0] if isinstance(e["t"], list) else e["t"])
        self.anchors = {}

    # ---------------------------------------------------------------- clocks
    def rate(self, f):
        for w in self.d.get("timewarp", []):
            if w["f"][0] <= f < w["f"][1]:
                return w["rate"]
        return 1.0

    def story(self, f):
        return self.sclock[f]

    def frame_of(self, s):
        for f in range(self.N + 1):
            if self.sclock[f] >= s - 1e-9:
                return f
        return self.N

    # ---------------------------------------------------------------- camera
    def shot(self, f):
        for sh in self.d["shots"]:
            if sh["f"][0] <= f < sh["f"][1]:
                return sh
        return self.d["shots"][-1]

    def actor_x(self, aid, s):
        if self.kind[aid] == "animal":
            return M.quad_state(self.tracks[aid], s)["x"]
        mount = self.d["cast"][aid].get("mount")
        if mount:
            return M.quad_state(self.tracks[mount], s)["x"]
        return M.foot_x(self.tracks.get(aid, []), s)

    def camera(self, f):
        sh = self.shot(f)
        keys = sh["cam"]
        s = self.story(f)

        def val(k):
            x, y, z = k["x"], k["y"], k["zoom"]
            fol = k.get("follow")
            if fol:
                fol = [fol] if isinstance(fol, str) else fol
                x += sum(self.actor_x(a, s) for a in fol) / len(fol)
            return x, y, z
        if len(keys) == 1 or f <= keys[0]["f"]:
            x, y, z = val(keys[0])
        elif f >= keys[-1]["f"]:
            x, y, z = val(keys[-1])
        else:
            for k0, k1 in zip(keys, keys[1:]):
                if k0["f"] <= f <= k1["f"]:
                    u = M.ss((f - k0["f"]) / max(1, k1["f"] - k0["f"]))
                    a, b = val(k0), val(k1)
                    # zoom interpolates in log space so pushes feel even
                    x, y = lerp(a[0], b[0], u), lerp(a[1], b[1], u)
                    z = math.exp(lerp(math.log(a[2]), math.log(b[2]), u))
                    break
        # shake from fx
        shx = shy = 0.0
        for e in self.fx:
            amp = e.get("shake", 0.0)
            age = f - e["f"]
            if amp and 0 <= age < 14:
                k = amp * math.exp(-age / 4.0)
                shx += k * math.sin(age * 2.7 + e["f"]) * 0.03
                shy += k * math.cos(age * 3.3 + e["f"] * 0.7) * 0.03
        return dict(x=x + shx, y=y + shy, zoom=z, shake=(shx, shy), shot=sh["name"])

    def to_screen(self, cam, x, y, lane=0):
        ln = self.lanes[lane]
        z = cam["zoom"] * ln["scale"]
        return (self.W / 2 + (x - cam["x"]) * z, self.H / 2 + (cam["y"] - y - ln.get("lift", 0.0)) * z), z

    # ---------------------------------------------------------------- one frame
    def render(self, f):
        W, H = self.W, self.H
        col = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        shd = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c, cs = cairo.Context(col), cairo.Context(shd)
        s = self.story(f)
        t = f / self.fps                         # wall time for idle wobble (keeps moving in hit-stop: no)
        t = s + 0.001
        cam = self.camera(f)
        self.anchors = {}
        lane_of = {}
        lanes_used = set()
        for aid, k in self.kind.items():
            if k == "animal":
                ln = self.d["cast"][aid].get("lane", 0)
                lane_of[aid] = ln
                lanes_used.add(ln)
            elif not self.d["cast"][aid].get("mount"):
                lanes_used.add(self.d["cast"][aid].get("lane", 0))
        for lane in sorted(lanes_used, reverse=True):
            # dust behind the animals of this lane
            for aid in lane_of:
                if lane_of[aid] == lane:
                    self.dust(c, cam, aid, s, lane)
            for e in self.fx:
                if e["do"] == "dust_burst" and e.get("lane", 0) == lane:
                    self.dust_burst(c, cam, e, s)
            for aid in lane_of:
                if lane_of[aid] == lane:
                    self.draw_animal(c, cs, cam, aid, s, t, lane)
            for rid, cdef in self.d["cast"].items():
                if self.kind[rid] == "character" and cdef.get("mount") and lane_of.get(cdef.get("mount")) == lane:
                    self.draw_character(c, cs, cam, rid, s, t, lane)
                elif self.kind[rid] == "character" and not cdef.get("mount") and cdef.get("lane", 0) == lane:
                    self.draw_standing_character(c, cs, cam, rid, s, t, lane)
        self.draw_fx(c, cam, f, s)
        return col, shd, cam

    # ---------------------------------------------------------------- animals
    def draw_animal(self, c, cs, cam, aid, s, t, lane):
        h = self.cast[aid]
        q = M.quad_state(self.tracks[aid], s)
        (X, Y), z = self.to_screen(cam, q["x"], 0.0, lane)
        h.scale = z
        st = h.pose(q["gait"], q["phase"], q["speed"], t, q["extra"])
        fx = q["facing"]
        sgn = 1 if fx >= 0 else -1
        sx = max(abs(fx), 0.06)
        c.save()
        c.translate(X, Y)
        c.scale(sx, 1.0)
        c.translate(-X, -Y)
        pts = h.draw(c, X, Y, sgn, st, shadow=False)
        c.restore()
        pts = {k: ((X + (v[0] - X) * sx, v[1]) if isinstance(v, tuple) else v) for k, v in pts.items()}
        self.anchors[aid] = dict(pts=pts, X=X, Y=Y, z=z, facing=fx, q=q, st=st)
        # contact shadow
        self.shadow(cs, X + 0.02 * z * sgn, Y, 0.72 * z * max(sx, 0.55), 0.09 * z, 0.45)

    @staticmethod
    def shadow(cs, x, y, rx, ry, a):
        cs.save()
        cs.translate(x, y)
        cs.scale(rx, ry)
        g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
        g.add_color_stop_rgba(0, 0, 0, 0, a)
        g.add_color_stop_rgba(0.6, 0, 0, 0, a * 0.6)
        g.add_color_stop_rgba(1, 0, 0, 0, 0)
        cs.set_source(g)
        cs.arc(0, 0, 1, 0, 2 * math.pi)
        cs.fill()
        cs.restore()

    # ---------------------------------------------------------------- characters
    def body_seg(self, rid, s):
        last = None
        for sg in self.tracks.get(rid + ".body", []):
            if sg["t"][0] <= s:
                last = sg
        return last

    def draw_standing_character(self, c, cs, cam, rid, s, t, lane):
        r = self.cast[rid]
        fs = M.foot_state(self.tracks.get(rid, []), s)
        fc = M.face(self.tracks.get(rid + ".face", []), s)
        (X, Y), z = self.to_screen(cam, fs["x"], 0.0, lane)
        r.scale = z * r.look.get("scale_vs_horse", 1.6)
        fx = fs["facing"]
        sgn = 1 if fx >= 0 else -1
        r.speed = abs(fs["vx"])
        r.facing_dir = sgn
        r.look["hide_leg"] = None
        ch = fs["ch"]
        pose = {k: ch[k] for k in ("lean", "head_pitch", "bob", "l_hip_sw", "r_hip_sw", "l_knee", "r_knee", "l_hip_ab", "r_hip_ab") if k in ch}
        for k in ("brow", "eyes_open", "pupil_x", "pupil_y"):
            pose[k] = fc[k]
        yaw = 1.12 * fx
        S, _, _ = r.solve(pose, yaw)
        ik = {}
        for side, key in (("r", "r_hand"), ("l", "l_hand")):
            if key in ch:
                shp = (X + S[f"{side}_sh"][0] * r.scale, Y - S[f"{side}_sh"][1] * r.scale)
                hx, hy = ch[key]
                ik[side] = (shp[0] + fx * hx * r.scale, shp[1] - hy * r.scale)
        pts = r.draw(c, X, Y, t, pose, yaw, viseme=fc["viseme"], ik=ik, ground=False)
        self.shadow(cs, X, Y + 0.01 * z, 0.34 * r.scale, 0.055 * r.scale, 0.44)
        a = {"head": pts.get("head"), "hip": pts.get("hip"),
             "r_fist": r.grip_pt.get("r", pts.get("r_wrist")),
             "l_fist": r.grip_pt.get("l", pts.get("l_wrist"))}
        self.anchors[rid] = a

    def draw_character(self, c, cs, cam, rid, s, t, lane):
        r = self.cast[rid]
        cdef = self.d["cast"][rid]
        mount = cdef.get("mount")
        A = self.anchors[mount]
        z = A["z"]
        r.scale = z * r.look["scale_vs_horse"]
        fx = A["facing"]
        sgn = 1 if fx >= 0 else -1
        ch = M.channels(self.tracks.get(rid, []), s)
        fc = M.face(self.tracks.get(rid + ".face", []), s)
        body = self.body_seg(rid, s)
        r.speed = A["q"]["speed"]
        r.facing_dir = sgn
        pose = dict(M.SEAT)
        pose["lean"] = ch["lean"] + 0.05 * math.sin(2 * math.pi * A["q"]["phase"]) * min(1, A["q"]["speed"] / 3)
        pose["head_pitch"] = ch["head_pitch"]
        for k in ("brow", "eyes_open", "pupil_x", "pupil_y"):
            pose[k] = fc[k]
        yaw = 1.15 * fx
        rot = 0.0
        detached = body is not None and body["do"] in ("fall", "propped")
        far = "l" if sgn > 0 else "r"
        r.look["hide_leg"] = far
        if detached:
            r.look["hide_leg"] = None
            fx_dir = body.get("facing", sgn)
            yaw = 1.15 * fx_dir
            sgn = fx_dir
            if body["do"] == "fall":
                u = clamp((s - body["t"][0]) / max(1e-6, body["t"][1] - body["t"][0]))
                pose.update(M.fall_pose(u, t))
                x0, y0 = body["from"]
                x1, y1 = body["to"]
                hx = lerp(x0, x1, u)
                hy = lerp(y0, y1, u) + body.get("arc", 0.6) * 4 * u * (1 - u)
                rot = -fx_dir * body.get("spin", 1.45) * M.ss(u)
            else:
                pose.update(M.propped_pose(t))
                hx, hy = body["at"]
                rot = -fx_dir * body.get("rot", 1.25)
            (HX, HY), _ = self.to_screen(cam, hx, hy, lane)
            S, P, _ = r.solve(pose, yaw)
            ox, oy = S["hip"][0] * r.scale, -S["hip"][1] * r.scale
            cr, sr = math.cos(rot), math.sin(rot)
            feet = (HX - (ox * cr - oy * sr), HY - (ox * sr + oy * cr))
            self.set_props(r, ch, fx_dir, detached=True)
            pts = r.draw(c, feet[0], feet[1], t, pose, yaw, viseme=fc["viseme"], rot=rot, ground=False)
            (GX, GY), _ = self.to_screen(cam, hx, 0.0, lane)
            near_ground = clamp(1 - hy / 1.2)
            self.shadow(cs, GX, GY, 0.45 * r.scale * near_ground + 0.1 * r.scale, 0.05 * r.scale, 0.4 * near_ground)
            self.store_anchor(rid, r, pts)
            return
        # mounted: hips in the saddle
        sad = A["pts"]["saddle"]
        S, P, _ = r.solve(pose, yaw)
        feet = (sad[0] - S["hip"][0] * r.scale, sad[1] + S["hip"][1] * r.scale - 0.02 * r.scale)
        ik = {}
        sp_side, sh_side = self.sides(r)
        for side, key in ((sp_side, "sp_hand"), (sh_side, "sh_hand")):
            if side is None:
                continue
            shp = (feet[0] + S[f"{side}_sh"][0] * r.scale, feet[1] - S[f"{side}_sh"][1] * r.scale)
            hx, hy = ch[key]
            ik[side] = (shp[0] + fx * hx * r.scale, shp[1] - hy * r.scale)
        self.set_props(r, ch, fx)
        pts = r.draw(c, feet[0], feet[1], t, pose, yaw, viseme=fc["viseme"], ik=ik, ground=False)
        self.store_anchor(rid, r, pts)
        # rein from the bit to the rein hand, then the stirrup over the near foot
        hand = r.grip_pt.get(sh_side) if sh_side else None
        if hand and ch.get("rein", 1.0) > 0.5:
            bit = A["pts"]["bit"]
            c.save()
            c.move_to(*bit)
            mx = (bit[0] + hand[0]) / 2
            my = max(bit[1], hand[1]) + 0.05 * z
            c.curve_to(mx, my, mx, my, hand[0], hand[1])
            c.set_source_rgb(*INK)
            c.set_line_width(0.017 * z)
            c.stroke_preserve()
            c.set_source_rgb(*hexrgb("#6B4A30"))
            c.set_line_width(0.009 * z)
            c.stroke()
            c.restore()
        near = "r" if sgn > 0 else "l"
        an = pts.get(f"{near}_ankle")
        if an and abs(fx) > 0.3:
            h = self.cast[mount]
            h.draw_stirrup(c, (an[0], an[1] + 0.012 * z), sgn)

    @staticmethod
    def sides(r):
        sp = sh = None
        for side, p in r.props.items():
            if p.kind == "spear":
                sp = side
            elif p.kind == "shield":
                sh = side
        return sp, sh

    def set_props(self, r, ch, fx, detached=False):
        for side, p in r.props.items():
            if p.kind == "spear":
                a = ch["sp_ang"]
                p.state["ang"] = math.atan2(-math.sin(a), (fx if abs(fx) > 0.05 else 0.05) * math.cos(a))
                if detached:
                    p.state["hidden"] = True
            elif p.kind == "shield":
                p.state["k"] = clamp(ch["sh_k"] * max(abs(fx), 0.2), 0.15, 1.0)
                p.state["ang"] = ch["sh_ang"]

    def store_anchor(self, rid, r, pts):
        sp, sh = self.sides(r)
        a = {"head": pts.get("head"), "hip": pts.get("hip")}
        if sp and sp in r.grip_pt and not r.props[sp].state.get("hidden"):
            p = r.props[sp]
            butt, head = p.tip(r.grip_pt[sp], r.scale)
            a["tip"], a["butt"] = head, butt
        if sh:
            w, e = pts.get(f"{sh}_wrist"), pts.get(f"{sh}_elbow")
            if w and e:
                a["shield"] = (lerp(e[0], w[0], 0.55), lerp(e[1], w[1], 0.55))
        self.anchors[rid] = a

    # ---------------------------------------------------------------- fx
    def dust(self, c, cam, aid, s, lane):
        tr = self.tracks[aid]
        seed = hash(aid) % 997
        for i in range(30):
            age = i / 24.0
            se = s - age
            if se < 0:
                break
            q = M.quad_state(tr, se)
            moving = q["gait"] in ("gallop", "trot") and q["speed"] > 1.0
            rearing = q["extra"].get("rear", 0) > 0.2 or q["seg"].get("turn")
            if not (moving or rearing):
                continue
            n = 2 if moving else 1
            for j in range(n):
                rng = random.Random(seed * 100003 + int(round(se * 48)) * 7 + j)
                if rng.random() > (0.8 if moving else 0.5):
                    continue
                sgn = 1 if q["facing"] >= 0 else -1
                x0 = q["x"] + rng.uniform(-0.55, 0.45) * sgn
                drift = -sgn * min(q["speed"], 5) * 0.12 + rng.uniform(-0.15, 0.15)
                wx = x0 + drift * age
                wy = 0.04 + (0.25 + rng.uniform(0, 0.2)) * age
                rad = 0.05 + (0.28 + rng.uniform(0, 0.15)) * age
                a = 0.32 * (1 - age / 1.25) ** 1.5 * clamp(q["speed"] / 3.0, 0.4, 1.0)
                (X, Y), z = self.to_screen(cam, wx, wy, lane)
                self.puff(c, X, Y, rad * z, a)

    @staticmethod
    def puff(c, X, Y, R_, a):
        if a <= 0.01 or R_ < 1:
            return
        g = cairo.RadialGradient(X - R_ * 0.25, Y - R_ * 0.3, 0, X, Y, R_)
        g.add_color_stop_rgba(0, *DUST, a)
        g.add_color_stop_rgba(0.7, *DUST_SH, a * 0.7)
        g.add_color_stop_rgba(1, *DUST_SH, 0)
        c.set_source(g)
        c.arc(X, Y, R_, 0, 2 * math.pi)
        c.fill()

    def dust_burst(self, c, cam, e, s):
        age = s - e["t"]
        if age < 0 or age > 1.6:
            return
        rng = random.Random(int(e["t"] * 1000))
        for i in range(e.get("n", 16)):
            ang = rng.uniform(0.1, math.pi - 0.1)
            sp = rng.uniform(0.6, 1.6) * e.get("size", 1.0)
            k = 1 - math.exp(-age * 3.5)
            wx = e["at"][0] + math.cos(ang) * sp * k * 0.9
            wy = 0.05 + math.sin(ang) * sp * k * 0.45
            rad = (0.08 + 0.4 * k) * e.get("size", 1.0) * rng.uniform(0.7, 1.2)
            a = 0.45 * (1 - age / 1.6) ** 1.3
            (X, Y), z = self.to_screen(cam, wx, wy, e.get("lane", 0))
            self.puff(c, X, Y, rad * z, a)

    def anchor(self, at, cam):
        if isinstance(at, list):
            return self.to_screen(cam, at[0], at[1], 0)[0]
        aid, key = at.split(".")
        return self.anchors.get(aid, {}).get(key)

    def prop_fly(self, c, cam, e, s):
        a, b = e["t"]
        if s < a:
            return
        u = clamp((s - a) / max(1e-6, b - a))
        r = self.cast[e["who"]]
        side = next(sd for sd, p in r.props.items() if p.kind == e.get("kind", "spear"))
        p = r.props[side]
        x0, y0 = e["from"]
        x1, y1 = e["to"]
        x = lerp(x0, x1, u)
        y = lerp(y0, y1, u) + e.get("arc", 1.0) * 4 * u * (1 - u)
        (X, Y), z = self.to_screen(cam, x, y, e.get("lane", 0))
        sc = z * r.look["scale_vs_horse"]
        ang = e.get("ang0", 1.0) + 2 * math.pi * e.get("spin", 1.0) * (1 - (1 - u) ** 2)
        if u >= 1:
            ang = e.get("rest", math.pi)
        st = dict(p.state, ang=ang, hidden=False)
        ca, sa = math.cos(ang), math.sin(ang)
        el = (X - ca * 0.1 * sc, Y - sa * 0.1 * sc)
        from props import KINDS
        KINDS[p.kind](p.spec, st, r, c, (X, Y), el, sc, s, max(1.2, 0.012 * sc))

    def draw_fx(self, c, cam, f, s):
        for e in self.fx:
            if e["do"] == "prop_fly":
                self.prop_fly(c, cam, e, s)
        for e in self.fx:
            age = f - e["f"]
            if e["do"] in ("spark", "impact") and 0 <= age < e.get("frames", 8):
                p = self.anchor(e["at"], cam)
                if p is None:
                    continue
                size = e.get("size", 1.0) * cam["zoom"] * 0.35
                self.spark(c, p, age, size, e)
                if e["do"] == "impact" and age < e.get("flash", 3):
                    self.impact_star(c, p, age, size * 1.6, e)

    @staticmethod
    def spark(c, p, age, size, e):
        rng = random.Random(e["f"] * 31)
        k = 1 - math.exp(-(age + 1) * 0.6)
        fade = 1 - age / e.get("frames", 8)
        for i in range(e.get("n", 14)):
            ang = rng.uniform(0, 2 * math.pi)
            ln = rng.uniform(0.3, 1.0) * size
            r0 = ln * k * 0.6
            r1 = r0 + ln * 0.35 * fade
            x0, y0 = p[0] + math.cos(ang) * r0, p[1] + math.sin(ang) * r0 + 0.2 * size * k * k
            x1, y1 = p[0] + math.cos(ang) * r1, p[1] + math.sin(ang) * r1 + 0.25 * size * k * k
            c.move_to(x0, y0)
            c.line_to(x1, y1)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_source_rgba(1.0, 0.75, 0.25, fade)
            c.set_line_width(max(1.5, size * 0.035))
            c.stroke_preserve()
            c.set_source_rgba(1.0, 0.97, 0.85, fade)
            c.set_line_width(max(0.8, size * 0.015))
            c.stroke()

    @staticmethod
    def impact_star(c, p, age, size, e):
        rng = random.Random(e["f"] * 17)
        n = 12
        c.new_path()
        for i in range(n * 2):
            a = i / (n * 2) * 2 * math.pi + rng.uniform(-0.08, 0.08)
            rr = size * (rng.uniform(0.75, 1.0) if i % 2 == 0 else rng.uniform(0.22, 0.32)) * (1 + 0.25 * age)
            x, y = p[0] + math.cos(a) * rr, p[1] + math.sin(a) * rr
            c.line_to(x, y) if i else c.move_to(x, y)
        c.close_path()
        c.set_source_rgba(1, 0.98, 0.9, 0.95 - 0.3 * age)
        c.fill_preserve()
        c.set_source_rgba(*INK, 0.9 - 0.3 * age)
        c.set_line_width(max(2, size * 0.03))
        c.stroke()
        # speed lines pulling toward the hit
        for i in range(18):
            a = rng.uniform(0, 2 * math.pi)
            r0, r1 = size * rng.uniform(1.3, 1.8), size * rng.uniform(2.4, 4.0)
            c.move_to(p[0] + math.cos(a) * r0, p[1] + math.sin(a) * r0)
            c.line_to(p[0] + math.cos(a) * r1, p[1] + math.sin(a) * r1)
            c.set_source_rgba(*INK, 0.55 - 0.15 * age)
            c.set_line_width(max(1.5, size * rng.uniform(0.01, 0.03)))
            c.stroke()


def composite(col, shd, bg=(0.62, 0.62, 0.6)):
    W, H = col.get_width(), col.get_height()
    out = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(out)
    c.set_source_rgb(*bg)
    c.paint()
    c.set_source_surface(shd)
    c.paint()
    c.set_source_surface(col)
    c.paint()
    return out


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("scene")
    ap.add_argument("out")
    ap.add_argument("--frames", default=None)
    ap.add_argument("--stills", default=None)
    ap.add_argument("--preview-only", action="store_true")
    a = ap.parse_args()
    sc = Scene(a.scene)
    if a.stills:
        frames = [int(x) for x in a.stills.split(",")]
    elif a.frames:
        f0, f1 = (int(x) for x in a.frames.split("-"))
        frames = range(f0, f1 + 1)
    else:
        frames = range(sc.N)
    for sub in ("color", "shadow", "preview"):
        os.makedirs(os.path.join(a.out, sub), exist_ok=True)
    for f in frames:
        col, shd, cam = sc.render(f)
        if not a.preview_only:
            col.write_to_png(os.path.join(a.out, "color", f"{f:04d}.png"))
            shd.write_to_png(os.path.join(a.out, "shadow", f"{f:04d}.png"))
        composite(col, shd).write_to_png(os.path.join(a.out, "preview", f"{f:04d}.png"))
    # camera.json always covers every frame (it is cheap), so chunks rendered in parallel agree;
    # written to a temp file and renamed so parallel writers never leave a half-written file
    cams = {}
    for f in range(sc.N):
        cam = sc.camera(f)
        lanes = []
        for i in range(len(sc.lanes)):
            (gx, gy), z = sc.to_screen(cam, cam["x"], 0.0, i)
            lanes.append({"ground_y_px": round(gy, 2), "px_per_unit": round(z, 3)})
        cams[f] = {"shot": cam["shot"], "x": round(cam["x"], 4), "y": round(cam["y"], 4),
                   "zoom": round(cam["zoom"], 3), "shake": [round(v, 4) for v in cam["shake"]], "lanes": lanes}
    tmp = os.path.join(a.out, f"camera.json.{os.getpid()}")
    with open(tmp, "w") as fh:
        json.dump({"format": sc.d["format"], "units": "1 unit = horse withers height", "frames": cams}, fh, indent=1)
    os.replace(tmp, os.path.join(a.out, "camera.json"))

if __name__ == "__main__":
    main()
