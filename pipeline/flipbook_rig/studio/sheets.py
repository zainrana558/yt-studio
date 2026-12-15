"""
sheets.py: approval sheets made before (or with) a render.

    python3 sheets.py horses  out.png  horse_bay horse_grey
    python3 sheets.py riders  out.png  rider_heavy:horse_bay rider_quick:horse_grey
    python3 sheets.py board   out.png  scenes/horsemen_duel.json      (one still per shot, mid-shot)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "rig")]

import cairo  # noqa: E402

import motions as M  # noqa: E402
from library import Library  # noqa: E402

BG = (0.62, 0.62, 0.6)
INK = (0.17, 0.15, 0.14)


def canvas(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
    c = cairo.Context(s)
    c.set_source_rgb(*BG)
    c.paint()
    return s, c


def label(c, x, y, text, size=26):
    c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    c.set_source_rgb(*INK)
    c.move_to(x, y)
    c.show_text(text)
    c.new_path()


def horses(out, names):
    lib = Library()
    W, H = 2400, 900 * len(names)
    s, c = canvas(W, H)
    for row, name in enumerate(names):
        y0 = row * 900
        label(c, 30, y0 + 44, name.replace("_", " "), 34)
        sc = 230
        h = lib.animal(name, scale=sc, seed=3)
        h.draw(c, 260, y0 + 640, 1, h.pose("stand", 0, 0, 1.7))
        label(c, 180, y0 + 700, "stand", 22)
        for i in range(6):
            ph = i / 6
            h2 = lib.animal(name, scale=125, seed=3)
            h2.draw(c, 680 + i * 290, y0 + 330, 1, h2.pose("gallop", ph, 4.0, 1.7 + ph))
            label(c, 640 + i * 290, y0 + 370, f"gallop {i + 1}/6", 18)
        h3 = lib.animal(name, scale=150, seed=3)
        h3.draw(c, 760, y0 + 800, -1, h3.pose("trot", 0.3, 1.5, 2.0))
        label(c, 700, y0 + 840, "trot", 18)
        h4 = lib.animal(name, scale=150, seed=3)
        h4.draw(c, 1250, y0 + 800, 1, h4.pose("trot", 0.3, 0.6, 2.0, {"rear": 0.6}))
        label(c, 1190, y0 + 840, "rear", 18)
        h5 = lib.animal(name, scale=150, seed=3)
        h5.draw(c, 1800, y0 + 800, -1, h5.pose("walk", 0.6, 0.8, 2.3, {"head": 0.4, "ear": -0.8}))
        label(c, 1720, y0 + 840, "walk, ears back", 18)
    s.write_to_png(out)


EXPR = [("calm", dict(brow=0.0, viseme="rest")), ("war cry", dict(brow=-1.0, viseme="A")),
        ("gritted", dict(brow=-0.9, viseme="E", eyes_open=0.8)), ("smug", dict(brow=-0.5, viseme="E", eyes_open=0.65)),
        ("scared", dict(brow=1.0, viseme="O")), ("alarmed", dict(brow=0.8, viseme="small"))]


def characters(out, names):
    lib = Library()
    W, H = 2200, 920 * len(names)
    s, c = canvas(W, H)
    for row, name in enumerate(names):
        y0 = row * 920
        label(c, 30, y0 + 44, name.replace("_", " "), 34)
        for i, yaw in enumerate((1.12, 0.45, -1.12)):
            r = lib.character(name, scale=560, seed=2)
            r.facing_dir = 1 if yaw > 0 else -1
            r.draw(c, 190 + i * 310, y0 + 830, 1.7, {"lean": 0.06, "l_hip_sw": -0.22, "r_hip_sw": 0.22, "l_knee": 0.28, "r_knee": 0.26}, yaw)
        for i, (ename, f) in enumerate(EXPR):
            cx, cy = 1280 + (i % 3) * 300, y0 + 340 + (i // 3) * 410
            c.save()
            c.rectangle(cx - 135, cy - 270, 270, 300)
            c.clip()
            r2 = lib.character(name, scale=900, seed=2, equip=False)
            pose = {"lean": 0.0, "brow": f["brow"], "eyes_open": f.get("eyes_open", 1.0)}
            S2, _, _ = r2.solve(pose, 0.55)
            r2.draw(c, cx - S2["neck"][0] * 900, cy + S2["neck"][1] * 900 - 0.02 * 900, 1.7, pose, 0.55,
                    viseme=f["viseme"], ground=False)
            c.restore()
            label(c, cx - 110, cy + 50, ename, 20)
    s.write_to_png(out)


def riders(out, pairs):
    lib = Library()
    W, H = 2400, 1000 * len(pairs)
    s, c = canvas(W, H)
    for row, pair in enumerate(pairs):
        look, horse = pair.split(":")
        y0 = row * 1000
        label(c, 30, y0 + 44, look.replace("_", " "), 34)
        # standing, three views
        for i, yaw in enumerate((1.15, 0.45, -1.15)):
            r = lib.character(look, scale=560, seed=2)
            r.facing_dir = 1 if yaw > 0 else -1
            for p in r.props.values():
                p.state["ang"] = -1.5 if p.kind == "spear" else 0.0
            r.draw(c, 170 + i * 290, y0 + 900, 1.7, {"lean": 0.0}, yaw)
        # mounted
        h = lib.animal(horse, scale=260, seed=3)
        hp = h.draw(c, 1170, y0 + 880, 1, h.pose("stand", 0, 0, 1.7))
        r = lib.character(look, scale=260 * r.look["scale_vs_horse"], seed=2)
        r.facing_dir = 1
        r.look["hide_leg"] = "l"
        for p in r.props.values():
            p.state["ang"] = -1.2 if p.kind == "spear" else 0.0
        S, P, _ = r.solve(M.SEAT, 1.15)
        fx = hp["saddle"][0] - S["hip"][0] * r.scale
        fy = hp["saddle"][1] + S["hip"][1] * r.scale - 0.02 * r.scale
        r.draw(c, fx, fy, 1.7, M.SEAT, 1.15, ground=False)
        # expressions (head and shoulders)
        for i, (name, f) in enumerate(EXPR):
            cx, cy = 1580 + (i % 3) * 270, y0 + 360 + (i // 3) * 420
            c.save()
            c.rectangle(cx - 125, cy - 280, 250, 300)
            c.clip()
            r2 = lib.character(look, scale=900, seed=2, equip=False)
            pose = {"lean": 0.0, "brow": f["brow"], "eyes_open": f.get("eyes_open", 1.0)}
            S2, _, _ = r2.solve(pose, 0.55)
            r2.draw(c, cx - S2["neck"][0] * 900, cy + S2["neck"][1] * 900 - 0.02 * 900, 1.7, pose, 0.55,
                    viseme=f["viseme"], ground=False)
            c.restore()
            label(c, cx - 110, cy + 50, name, 20)
    s.write_to_png(out)


def board(out, scene_path):
    import scene as SC
    sc = SC.Scene(scene_path)
    shots = sc.d["shots"]
    tw, th = (640, 360) if sc.W >= sc.H else (360, 640)
    cols = 3 if sc.W >= sc.H else 6
    rows = math.ceil(len(shots) / cols)
    s, c = canvas(cols * (tw + 12) + 12, rows * (th + 64) + 12)
    for i, sh in enumerate(shots):
        f0, f1 = sh["f"]
        f = sh.get("board", (f0 + f1) // 2)
        col, shd, cam = sc.render(f)
        frame = SC.composite(col, shd)
        x, y = 12 + (i % cols) * (tw + 12), 12 + (i // cols) * (th + 64)
        c.save()
        c.translate(x, y)
        c.scale(tw / sc.W, th / sc.H)
        c.set_source_surface(frame)
        c.paint()
        c.restore()
        label(c, x, y + th + 26, sh["name"][:34], 17)
        label(c, x, y + th + 50, f"frames {f0}-{f1 - 1}  ({(f1 - f0) / sc.fps:.1f} s)", 15)
    s.write_to_png(out)


if __name__ == "__main__":
    kind, out = sys.argv[1], sys.argv[2]
    {"horses": horses, "riders": riders, "characters": characters, "board": lambda o, a: board(o, a[0])}[kind](out, sys.argv[3:])
