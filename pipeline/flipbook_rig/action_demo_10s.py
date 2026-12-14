#!/usr/bin/env python3
"""
10-second flipbook prototype: one code-drawn character runs, jumps, ducks, grabs, throws, climbs,
jumps down, trips, falls, gets up and waves. Every frame is drawn by rig2d.py (pycairo) and piped to ffmpeg.

    python action_demo_10s.py --out action_demo_10s.mp4 [--width 1080 --height 1920 --char-fps 24]

--char-fps 12 animates the character "on twos" (classic flipbook look) while the camera stays at 24 fps.
"""
import argparse
import math
import os
import random
import subprocess
import sys
import time

import cairo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig2d as R  # noqa: E402
from rig2d import blend, clamp, lerp, smooth  # noqa: E402

FPS = 24
DUR = 10.0
SC = 430.0                 # pixels per unit of character height (about 600 px tall with the hat)
STRIDE = 1.25 * SC         # run cycle length in px, ties the leg cycle to distance (less foot sliding)
RIGHT = math.pi / 2

# ------------------------------------------------------------------ props (world px; ground y = 0, up is negative)
BARREL_X = 1430
BEAM_X, BEAM_H = 2680, 455
TABLE_X, TABLE_H = 3445, 230
CAN_X, CAN_POST_H = 3820, 380
BOX_X0, BOX_X1, BOX_H = 4000, 4440, 290
ROCK_X = 5095

# ------------------------------------------------------------------ helpers


def seg(t, a, b):
    return clamp((t - a) / (b - a))


def piecewise(t, keys, ease=None):
    """keys: [(t, value), ...] linear (or eased per segment) interpolation."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0)
            return lerp(v0, v1, ease(u) if ease else u)
    return keys[-1][1]


def add(pose, delta, w=1.0):
    out = dict(pose)
    for k, v in delta.items():
        out[k] = out.get(k, R.NEUTRAL.get(k, 0.0)) + v * w
    return out


def jump_y(t, t0, t1, y0, y1, peak):
    """Height above ground (px, up positive) along a ballistic-looking arc."""
    u = seg(t, t0, t1)
    base = lerp(y0, y1, u)
    return base + 4 * peak * u * (1 - u)


# ------------------------------------------------------------------ poses

STAND = {}
CROUCH = {"l_hip_sw": 1.05, "l_knee": 1.95, "r_hip_sw": 0.8, "r_knee": 1.7, "lean": 0.5,
          "l_sh_sw": -0.5, "r_sh_sw": -0.6, "l_el": 0.5, "r_el": 0.5, "head_pitch": 0.15}
TUCK = {"l_hip_sw": 1.45, "l_knee": 2.2, "r_hip_sw": 0.6, "r_knee": 1.9, "lean": 0.3,
        "l_sh_sw": -0.9, "r_sh_sw": 2.5, "l_el": 0.6, "r_el": 0.3, "head_pitch": 0.0}
LAND = {"l_hip_sw": 0.9, "l_knee": 1.6, "r_hip_sw": 0.5, "r_knee": 1.4, "lean": 0.45,
        "l_sh_sw": 0.9, "r_sh_sw": 0.6, "l_sh_ab": 0.6, "r_sh_ab": 0.6, "l_el": 0.4, "r_el": 0.4}
DUCK_ADD = {"lean": 0.95, "l_knee": 0.9, "r_knee": 0.9, "l_hip_sw": 0.55, "r_hip_sw": 0.55, "head_pitch": -0.55}
REACH = {"lean": 0.55, "l_sh_sw": -0.4, "l_el": 0.4, "r_hip_sw": -0.1, "l_hip_sw": 0.25, "l_knee": 0.3,
         "head_pitch": 0.25}
HOLD = {"lean": 0.05, "r_sh_sw": 0.6, "r_el": 1.6, "l_sh_sw": 0.1, "l_el": 0.3}
WINDUP = {"lean": -0.3, "r_sh_sw": -2.5, "r_el": 0.9, "r_sh_ab": 0.3, "l_sh_sw": 1.4, "l_el": 0.2,
          "l_hip_sw": 0.55, "l_knee": 0.5, "r_hip_sw": -0.15, "r_knee": 0.15, "head_pitch": -0.05}
THROW = {"lean": 0.5, "r_sh_sw": 1.9, "r_el": 0.1, "l_sh_sw": -0.9, "l_el": 0.5,
         "l_hip_sw": 0.6, "l_knee": 0.15, "r_hip_sw": -0.45, "r_knee": 0.7}
FOLLOW = {"lean": 0.6, "r_sh_sw": 0.4, "r_el": 0.7, "l_sh_sw": -0.6, "l_el": 0.6,
          "l_hip_sw": 0.55, "l_knee": 0.3, "r_hip_sw": -0.5, "r_knee": 1.1}
HANG = {"lean": 0.1, "l_hip_sw": 0.15, "l_knee": 0.45, "r_hip_sw": -0.1, "r_knee": 0.3, "head_pitch": -0.2}
PULL = {"lean": 0.7, "l_hip_sw": 1.8, "l_knee": 2.3, "r_hip_sw": -0.2, "r_knee": 0.5, "head_pitch": -0.1}
FALLING = {"lean": 0.2, "l_sh_sw": 1.5, "r_sh_sw": 1.3, "l_el": 0.2, "r_el": 0.3, "l_sh_ab": 0.35,
           "r_sh_ab": 0.35, "l_hip_sw": -0.25, "r_hip_sw": 0.2, "l_knee": 0.5, "r_knee": 0.1}
FLAT = {"lean": 0.0, "l_sh_sw": 2.6, "r_sh_sw": 2.4, "l_el": 0.3, "r_el": 0.4, "l_sh_ab": 0.5,
        "r_sh_ab": 0.5, "l_hip_sw": -0.1, "r_hip_sw": 0.05, "l_knee": 0.6, "r_knee": 0.2, "eyes_open": 0.0}
PUSHUP = {"lean": 0.9, "l_sh_sw": 1.1, "r_sh_sw": 1.2, "l_el": 0.2, "r_el": 0.2,
          "l_hip_sw": 1.3, "l_knee": 2.2, "r_hip_sw": 0.6, "r_knee": 1.8, "head_pitch": -0.3}
WAVE = {"r_sh_ab": 2.0, "r_sh_sw": 0.15, "r_el": 0.0, "r_el_ab": 2.9, "r_el_abw": 1.0,
        "l_sh_ab": 0.18, "l_sh_sw": 0.05, "l_el": 0.35,
        "brow": 0.7, "head_tilt": -0.1}


def run(x, intensity=1.0):
    return R.walk_pose(x / STRIDE, run=True, intensity=intensity)


# ------------------------------------------------------------------ root motion


def root_x(t):
    keys = [(0.0, -120), (1.2, 960), (1.3, 1050), (1.9, 1590), (2.0, 1680), (2.65, 2265), (3.45, 2900),
            (4.0, 3255), (4.6, 3270), (4.85, 3255), (5.15, 3345), (5.35, 3380), (5.95, 3900), (6.05, 3915),
            (6.3, 3965), (6.62, 4080), (6.9, 4125), (7.25, 4410), (7.75, 4850), (7.85, 4930), (8.1, 5150),
            (8.5, 5215), (10.0, 5215)]
    # ease the stop at the table
    if 3.45 <= t <= 4.0:
        u = seg(t, 3.45, 4.0)
        return lerp(2900, 3255, 1 - (1 - u) ** 2)
    if 5.35 <= t <= 5.95:
        u = seg(t, 5.35, 5.95)
        return lerp(3380, 3900, u * u * 0.4 + u * 0.6)
    return piecewise(t, keys)


def root_y(t):
    """Feet height above ground, px (up positive)."""
    if 1.3 <= t <= 1.9:
        return jump_y(t, 1.3, 1.9, 0, 0, 330)
    if 6.05 <= t <= 6.3:
        return jump_y(t, 6.05, 6.3, 0, 120, 60)
    if 6.3 <= t <= 6.62:
        return lerp(120, BOX_H, smooth(seg(t, 6.3, 6.62)))
    if 6.62 <= t <= 7.25:
        return BOX_H
    if 7.25 <= t <= 7.75:
        return jump_y(t, 7.25, 7.75, BOX_H, 0, 140)
    return 0.0


# ------------------------------------------------------------------ the performance


def ball_rest():
    return (TABLE_X - 15, -TABLE_H - 30)


def can_top():
    return (CAN_X, -CAN_POST_H)


def ball_flight(t):
    """Ball after release: from release point to the can."""
    t0, t1 = 4.98, 5.42
    u = seg(t, t0, t1)
    (x0, y0), (x1, y1) = HAND_AT_RELEASE[0], (CAN_X, -CAN_POST_H - 45)
    return (lerp(x0, x1, u), lerp(y0, y1, u) - 4 * 180 * u * (1 - u))


HAND_AT_RELEASE = [(3400.0, -700.0)]  # filled in while rendering


def state(t):
    """Everything about the hero at time t."""
    x = root_x(t)
    st = {"x": x, "air": root_y(t), "yaw": RIGHT, "rot": 0.0, "squash": 1.0, "ik": {}, "viseme": "rest",
          "label": ""}
    pose = run(x)
    expr = {"brow": -0.25}

    if t < 1.2:
        st["label"] = "RUN"
    elif t < 1.3:  # anticipation
        pose = blend(run(x), CROUCH, smooth(seg(t, 1.15, 1.3)))
        st["label"] = "JUMP"
    elif t < 1.9:
        u = seg(t, 1.3, 1.9)
        pose = blend(CROUCH, TUCK, smooth(seg(u, 0.0, 0.35)))
        pose = blend(pose, LAND, smooth(seg(u, 0.7, 1.0)))
        st["viseme"] = "O"
        expr = {"brow": 0.7, "eyes_open": 1.2}
        st["label"] = "JUMP"
    elif t < 2.05:
        u = seg(t, 1.9, 2.05)
        st["squash"] = 1.0 + 0.12 * math.sin(math.pi * u)
        pose = blend(LAND, run(x), smooth(u))
        st["viseme"] = "M"
        st["label"] = "JUMP"
    elif t < 2.6:
        st["label"] = "RUN"
    elif t < 3.45:
        w = smooth(seg(t, 2.55, 2.75)) * (1 - smooth(seg(t, 3.25, 3.45)))
        pose = add(run(x, 0.7), DUCK_ADD, w)
        expr = {"brow": 0.9 * w, "eyes_open": 1.0 + 0.3 * w, "pupil_y": -0.6 * w}
        st["viseme"] = "small" if w > 0.5 else "rest"
        st["label"] = "DUCK"
    elif t < 4.0:  # slow to a stop
        u = seg(t, 3.45, 4.0)
        pose = blend(run(x, 1.0 - 0.6 * u), STAND, smooth(seg(u, 0.55, 1.0)))
        expr = {"pupil_y": 0.4 * u}
        st["label"] = "GRAB"
    elif t < 4.5:
        u = seg(t, 4.0, 4.5)
        reach = smooth(seg(u, 0.0, 0.55)) * (1 - smooth(seg(u, 0.65, 1.0)))
        pose = blend(STAND, REACH, reach)
        pose = blend(pose, HOLD, smooth(seg(u, 0.65, 1.0)))
        bx, by = ball_rest()
        st["ik"]["r"] = (bx - 25, by + 10, reach)
        expr = {"pupil_y": 0.7 * reach, "brow": 0.3}
        st["viseme"] = "E" if u > 0.6 else "rest"
        st["label"] = "GRAB"
    elif t < 4.85:
        u = seg(t, 4.5, 4.85)
        pose = blend(HOLD, WINDUP, smooth(u))
        expr = {"brow": -0.8, "pupil_x": 0.3}
        st["viseme"] = "M"
        st["label"] = "THROW"
    elif t < 5.05:
        u = seg(t, 4.85, 5.05)
        pose = blend(WINDUP, THROW, u ** 0.6)
        expr = {"brow": -0.9}
        st["viseme"] = "A"
        st["label"] = "THROW"
    elif t < 5.35:
        u = seg(t, 5.05, 5.35)
        pose = blend(THROW, FOLLOW, smooth(u))
        expr = {"brow": 0.6 if t > 5.42 else -0.4}
        st["viseme"] = "E" if t > 5.42 else "A"
        st["label"] = "THROW"
    elif t < 5.95:
        u = seg(t, 5.35, 5.95)
        pose = blend(FOLLOW, run(x), smooth(seg(u, 0.0, 0.4)))
        expr = {"brow": 0.4}
        st["viseme"] = "E" if t < 5.6 else "rest"
        st["label"] = "RUN"
    elif t < 6.05:
        pose = blend(run(x), CROUCH, smooth(seg(t, 5.9, 6.05)))
        st["label"] = "CLIMB"
    elif t < 6.3:
        u = seg(t, 6.05, 6.3)
        pose = blend(CROUCH, HANG, smooth(u))
        w = smooth(seg(u, 0.3, 1.0))
        st["ik"] = {"r": (BOX_X0 + 18, -BOX_H - 6, w), "l": (BOX_X0 + 40, -BOX_H - 6, w)}
        st["viseme"] = "M"
        expr = {"brow": -0.7}
        st["label"] = "CLIMB"
    elif t < 6.62:
        u = seg(t, 6.3, 6.62)
        pose = blend(HANG, PULL, smooth(u))
        w = 1 - smooth(seg(u, 0.7, 1.0))
        st["ik"] = {"r": (BOX_X0 + 18, -BOX_H - 6, w), "l": (BOX_X0 + 40, -BOX_H - 6, w)}
        st["viseme"] = "E"
        expr = {"brow": -0.9, "eyes_open": 0.5}
        st["label"] = "CLIMB"
    elif t < 6.9:
        u = seg(t, 6.62, 6.9)
        pose = blend(PULL, STAND, smooth(u))
        st["label"] = "CLIMB"
    elif t < 7.25:
        pose = blend(STAND, run(x), smooth(seg(t, 6.9, 7.05)))
        pose = blend(pose, CROUCH, smooth(seg(t, 7.15, 7.25)))
        st["label"] = "JUMP DOWN"
    elif t < 7.75:
        u = seg(t, 7.25, 7.75)
        pose = blend(CROUCH, TUCK, smooth(seg(u, 0, 0.3)))
        pose = blend(pose, LAND, smooth(seg(u, 0.65, 1.0)))
        st["viseme"] = "A"
        expr = {"brow": 0.8, "eyes_open": 1.25}
        st["label"] = "JUMP DOWN"
    elif t < 7.9:
        u = seg(t, 7.75, 7.9)
        st["squash"] = 1.0 + 0.14 * math.sin(math.pi * u)
        pose = blend(LAND, run(x), smooth(u))
        st["label"] = "JUMP DOWN"
    elif t < 8.1:
        st["label"] = "RUN"
    elif t < 8.5:  # trip and fall forward around the feet
        u = seg(t, 8.1, 8.5)
        st["rot"] = 1.48 * (u ** 2.2)
        pose = blend(run(x), FALLING, smooth(seg(u, 0, 0.4)))
        pose = blend(pose, FLAT, smooth(seg(u, 0.75, 1.0)))
        st["viseme"] = "O"
        expr = {"eyes_open": 1.3, "brow": 1.0}
        st["label"] = "TRIP + FALL"
    elif t < 8.85:
        u = seg(t, 8.5, 8.85)
        st["rot"] = 1.48 - 0.07 * math.sin(math.pi * seg(u, 0, 0.35)) * (u < 0.35)
        pose = FLAT
        st["viseme"] = "M"
        expr = {"eyes_open": 0.0 if u < 0.6 else 0.6, "brow": -0.4}
        st["label"] = "TRIP + FALL"
    elif t < 9.3:
        u = seg(t, 8.85, 9.3)
        st["rot"] = 1.48 * (1 - smooth(u))
        pose = blend(PUSHUP, STAND, smooth(seg(u, 0.35, 1.0)))
        pose = blend(FLAT, pose, smooth(seg(u, 0, 0.25)))
        expr = {"brow": -0.5, "eyes_open": 0.8}
        st["viseme"] = "M"
        st["label"] = "GET UP"
    else:  # turn to camera and wave
        u = seg(t, 9.3, 9.6)
        st["yaw"] = lerp(RIGHT, 0.28, smooth(u))
        wv = smooth(seg(t, 9.4, 9.65))
        wave = dict(WAVE)
        wave["r_el_ab"] = 2.75 + 0.35 * math.sin((t - 9.4) * 2 * math.pi * 2.6)
        pose = blend(STAND, wave, wv)
        expr = {"brow": 0.7 * wv, "pupil_x": 0.0}
        st["viseme"] = "E"
        for kt, v in R.mouth_track("ta-da!", 9.55, rate=9):
            if t >= kt:
                st["viseme"] = v if v != "rest" else "E"
        st["label"] = "WAVE"

    pose = dict(pose)
    pose.update(expr)
    st["pose"] = pose
    return st


# ------------------------------------------------------------------ world drawing


def draw_sky(ctx, w, h, cam):
    g = cairo.LinearGradient(0, 0, 0, h)
    g.add_color_stop_rgb(0.0, 0.36, 0.58, 0.86)
    g.add_color_stop_rgb(0.55, 0.78, 0.86, 0.93)
    g.add_color_stop_rgb(1.0, 0.98, 0.9, 0.76)
    ctx.set_source(g)
    ctx.paint()
    # sun
    sx, sy = w * 0.78 - cam["x"] * 0.02, h * 0.16
    rg = cairo.RadialGradient(sx, sy, 10, sx, sy, 260)
    rg.add_color_stop_rgba(0, 1, 0.97, 0.85, 1)
    rg.add_color_stop_rgba(0.25, 1, 0.92, 0.7, 0.7)
    rg.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
    ctx.set_source(rg)
    ctx.arc(sx, sy, 260, 0, 2 * math.pi)
    ctx.fill()


def world_to_screen(cam, w, h, depth=1.0):
    """Return a function that sets up the cairo transform for a parallax layer."""
    def apply(ctx):
        ctx.translate(w / 2, h * 0.62)
        ctx.scale(cam["zoom"] ** depth, cam["zoom"] ** depth)
        ctx.translate(-cam["x"] * depth, -cam["y"] * depth + 0)
    return apply


def draw_layers(ctx, w, h, cam, t):
    # clouds
    for i in range(8):
        rng = random.Random(100 + i)
        cx = (rng.uniform(-400, 8000) + t * 18) * 1.0 - cam["x"] * 0.08
        cx = (cx % 2600) - 600
        cy = rng.uniform(140, 520)
        s = rng.uniform(0.7, 1.4)
        ctx.set_source_rgba(1, 1, 1, 0.85)
        for dx, dy, r in ((0, 0, 70), (70, -25, 85), (150, 0, 65), (75, 20, 70)):
            ctx.arc(cx + dx * s, cy + dy * s, r * s, 0, 2 * math.pi)
            ctx.fill()

    def hills(depth, base, amp, col, seed, freq):
        ctx.save()
        world_to_screen(cam, w, h, depth)(ctx)
        x0 = cam["x"] * depth - 2200 / (cam["zoom"] ** depth)
        x1 = cam["x"] * depth + 2200 / (cam["zoom"] ** depth)
        ctx.move_to(x0, 3000)
        xx = x0
        while xx <= x1:
            yy = base - amp * (0.6 * math.sin(xx * freq + seed) + 0.4 * math.sin(xx * freq * 2.3 + seed * 2))
            ctx.line_to(xx, yy)
            xx += 30
        ctx.line_to(x1, 3000)
        ctx.close_path()
        ctx.set_source_rgb(*col)
        ctx.fill()
        ctx.restore()

    hills(0.15, -520, 120, (0.55, 0.66, 0.78), 1.0, 0.0022)
    hills(0.3, -330, 90, (0.45, 0.62, 0.52), 2.0, 0.003)
    # trees on a mid layer
    ctx.save()
    world_to_screen(cam, w, h, 0.55)(ctx)
    start = int((cam["x"] * 0.55 - 2000) // 260)
    for i in range(start, start + 18):
        rng = random.Random(i * 7 + 3)
        tx = i * 260 + rng.uniform(-60, 60)
        th = rng.uniform(260, 420)
        ctx.set_source_rgb(0.36, 0.26, 0.18)
        ctx.rectangle(tx - 12, -170 - th * 0.35, 24, th * 0.35 + 30)
        ctx.fill()
        g = (0.22 + rng.uniform(-0.04, 0.04), 0.45 + rng.uniform(-0.05, 0.05), 0.3)
        for dx, dy, r in ((0, -170 - th * 0.55, th * 0.3), (-th * 0.18, -170 - th * 0.4, th * 0.22),
                          (th * 0.18, -170 - th * 0.42, th * 0.22)):
            ctx.set_source_rgb(*g)
            ctx.arc(tx + dx, dy, r, 0, 2 * math.pi)
            ctx.fill()
    ctx.restore()
    hills(0.75, -60, 30, (0.42, 0.6, 0.3), 3.0, 0.004)


def draw_ground(ctx, cam):
    x0, x1 = cam["x"] - 2500, cam["x"] + 2500
    g = cairo.LinearGradient(0, 0, 0, 900)
    g.add_color_stop_rgb(0, 0.55, 0.72, 0.32)
    g.add_color_stop_rgb(0.08, 0.47, 0.63, 0.27)
    g.add_color_stop_rgb(1, 0.3, 0.45, 0.2)
    ctx.set_source(g)
    ctx.rectangle(x0, 0, x1 - x0, 1500)
    ctx.fill()
    # dirt path
    ctx.set_source_rgb(0.72, 0.6, 0.42)
    ctx.rectangle(x0, 8, x1 - x0, 70)
    ctx.fill()
    ctx.set_source_rgb(0.62, 0.5, 0.34)
    ctx.rectangle(x0, 8, x1 - x0, 6)
    ctx.fill()
    for i in range(int(x0 // 90), int(x1 // 90)):
        rng = random.Random(i)
        gx = i * 90 + rng.uniform(0, 60)
        ctx.set_source_rgb(0.33, 0.5, 0.2)
        for k in range(3):
            ctx.move_to(gx + k * 6, 4)
            ctx.line_to(gx + k * 6 + rng.uniform(-8, 8), -rng.uniform(14, 28))
            ctx.set_line_width(3)
            ctx.stroke()
        if rng.random() < 0.3:
            ctx.set_source_rgb(0.6, 0.55, 0.5)
            ctx.arc(gx + 30, 40 + rng.uniform(0, 20), rng.uniform(4, 9), 0, 2 * math.pi)
            ctx.fill()


def outline(ctx, lw=5):
    ctx.set_source_rgb(*R.INK)
    ctx.set_line_width(lw)
    ctx.stroke()


def draw_props(ctx, t, ball_pos, can_state):
    # barrel
    bx, bw, bh = BARREL_X, 150, 200
    ctx.new_path()
    ctx.move_to(bx - bw / 2, 0)
    ctx.curve_to(bx - bw * 0.62, -bh * 0.35, bx - bw * 0.62, -bh * 0.65, bx - bw / 2, -bh)
    ctx.line_to(bx + bw / 2, -bh)
    ctx.curve_to(bx + bw * 0.62, -bh * 0.65, bx + bw * 0.62, -bh * 0.35, bx + bw / 2, 0)
    ctx.close_path()
    g = cairo.LinearGradient(bx - bw / 2, 0, bx + bw / 2, 0)
    g.add_color_stop_rgb(0, 0.62, 0.4, 0.22)
    g.add_color_stop_rgb(0.4, 0.78, 0.52, 0.3)
    g.add_color_stop_rgb(1, 0.45, 0.28, 0.15)
    ctx.set_source(g)
    ctx.fill_preserve()
    outline(ctx)
    for fy in (0.18, 0.82):
        ctx.set_source_rgb(0.3, 0.3, 0.32)
        ctx.rectangle(bx - bw * 0.58, -bh * fy - 7, bw * 1.16, 14)
        ctx.fill()
    # beam on two posts
    for px in (BEAM_X - 190, BEAM_X + 190):
        ctx.rectangle(px - 18, -BEAM_H - 40, 36, BEAM_H + 40)
        ctx.set_source_rgb(0.45, 0.3, 0.18)
        ctx.fill_preserve()
        outline(ctx, 4)
    ctx.rectangle(BEAM_X - 240, -BEAM_H - 60, 480, 60)
    g = cairo.LinearGradient(0, -BEAM_H - 60, 0, -BEAM_H)
    g.add_color_stop_rgb(0, 0.66, 0.46, 0.27)
    g.add_color_stop_rgb(1, 0.42, 0.27, 0.15)
    ctx.set_source(g)
    ctx.fill_preserve()
    outline(ctx, 4)
    # table
    ctx.set_source_rgb(0.5, 0.33, 0.2)
    for lx in (TABLE_X - 80, TABLE_X + 64):
        ctx.rectangle(lx, -TABLE_H, 16, TABLE_H)
        ctx.fill_preserve()
        outline(ctx, 3)
        ctx.set_source_rgb(0.5, 0.33, 0.2)
    ctx.rectangle(TABLE_X - 100, -TABLE_H - 22, 200, 22)
    ctx.set_source_rgb(0.62, 0.42, 0.25)
    ctx.fill_preserve()
    outline(ctx, 4)
    # post + can
    ctx.rectangle(CAN_X - 14, -CAN_POST_H, 28, CAN_POST_H)
    ctx.set_source_rgb(0.45, 0.3, 0.18)
    ctx.fill_preserve()
    outline(ctx, 4)
    ctx.rectangle(CAN_X - 45, -CAN_POST_H - 12, 90, 12)
    ctx.fill_preserve()
    outline(ctx, 3)
    cx, cy, ca = can_state
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(ca)
    ctx.rectangle(-26, -80, 52, 80)
    g = cairo.LinearGradient(-26, 0, 26, 0)
    g.add_color_stop_rgb(0, 0.75, 0.75, 0.78)
    g.add_color_stop_rgb(0.4, 0.95, 0.95, 0.97)
    g.add_color_stop_rgb(1, 0.55, 0.55, 0.6)
    ctx.set_source(g)
    ctx.fill_preserve()
    outline(ctx, 4)
    ctx.set_source_rgb(0.8, 0.15, 0.15)
    ctx.rectangle(-26, -55, 52, 28)
    ctx.fill()
    ctx.restore()
    # crate
    ctx.rectangle(BOX_X0, -BOX_H, BOX_X1 - BOX_X0, BOX_H)
    ctx.set_source_rgb(0.7, 0.5, 0.28)
    ctx.fill_preserve()
    outline(ctx, 5)
    ctx.set_source_rgb(0.52, 0.35, 0.18)
    ctx.set_line_width(5)
    for k in range(1, 4):
        yy = -BOX_H * k / 4
        ctx.move_to(BOX_X0, yy)
        ctx.line_to(BOX_X1, yy)
        ctx.stroke()
    ctx.move_to(BOX_X0 + 10, -10)
    ctx.line_to(BOX_X1 - 10, -BOX_H + 10)
    ctx.stroke()
    ctx.rectangle(BOX_X0, -BOX_H, BOX_X1 - BOX_X0, BOX_H)
    outline(ctx, 5)
    # rock
    ctx.new_path()
    ctx.move_to(ROCK_X - 45, 2)
    ctx.curve_to(ROCK_X - 40, -45, ROCK_X + 30, -55, ROCK_X + 48, 2)
    ctx.close_path()
    ctx.set_source_rgb(0.55, 0.55, 0.58)
    ctx.fill_preserve()
    outline(ctx, 4)
    # ball (apple)
    if ball_pos is not None:
        ax, ay = ball_pos
        ctx.arc(ax, ay, 26, 0, 2 * math.pi)
        rg = cairo.RadialGradient(ax - 8, ay - 10, 3, ax, ay, 28)
        rg.add_color_stop_rgb(0, 1, 0.55, 0.5)
        rg.add_color_stop_rgb(1, 0.75, 0.08, 0.1)
        ctx.set_source(rg)
        ctx.fill_preserve()
        outline(ctx, 4)
        ctx.set_source_rgb(0.35, 0.22, 0.1)
        ctx.set_line_width(4)
        ctx.move_to(ax, ay - 24)
        ctx.line_to(ax + 4, ay - 38)
        ctx.stroke()


def draw_dust(ctx, t, events):
    for (t0, x, y, n, spread) in events:
        u = (t - t0) / 0.6
        if not 0 <= u <= 1:
            continue
        rng = random.Random(int(t0 * 100))
        for i in range(n):
            ang = rng.uniform(math.pi * 1.05, math.pi * 1.95)
            sp = rng.uniform(0.5, 1.0) * spread
            px = x + math.cos(ang) * sp * u * (1 if i % 2 else -1)
            py = y + math.sin(ang) * sp * 0.35 * u
            r = 14 + 40 * u * rng.uniform(0.6, 1.0)
            ctx.set_source_rgba(0.85, 0.78, 0.65, 0.55 * (1 - u))
            ctx.arc(px, py, r, 0, 2 * math.pi)
            ctx.fill()


def draw_impact(ctx, t, t0, x, y):
    u = (t - t0) / 0.25
    if not 0 <= u <= 1:
        return
    ctx.set_source_rgba(1, 0.95, 0.4, 1 - u)
    ctx.set_line_width(8)
    for k in range(8):
        a = k * math.pi / 4
        r0, r1 = 30 + 60 * u, 70 + 90 * u
        ctx.move_to(x + math.cos(a) * r0, y + math.sin(a) * r0)
        ctx.line_to(x + math.cos(a) * r1, y + math.sin(a) * r1)
        ctx.stroke()


def draw_label(ctx, w, h, label, t, label_start):
    if not label:
        return
    a = clamp((t - label_start) / 0.15)
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(64)
    ext = ctx.text_extents(label)
    x = (w - ext.width) / 2
    y = h * 0.12 - (1 - a) * 20
    ctx.move_to(x, y)
    ctx.text_path(label)
    ctx.set_source_rgba(0, 0, 0, 0.85 * a)
    ctx.set_line_width(10)
    ctx.stroke_preserve()
    ctx.set_source_rgba(1, 0.86, 0.2, a)
    ctx.fill()


# ------------------------------------------------------------------ camera


def camera_track(n):
    cams = []
    cx, cy, cz = root_x(0) + 150, -330.0, 1.35
    for i in range(n):
        t = i / FPS
        st_x, air = root_x(t), root_y(t)
        tx = st_x + 170
        ty = -330 - air * 0.75
        tz = 1.35
        if 4.0 <= t < 5.9:  # show the throw and the can together
            w = smooth(seg(t, 4.3, 4.8)) * (1 - smooth(seg(t, 5.6, 5.9)))
            tx = lerp(tx, (st_x + CAN_X) / 2, w)
            ty = lerp(ty, -420, w)
            tz = lerp(1.35, 0.95, w)
        if t >= 9.25:
            w = smooth(seg(t, 9.25, 9.9))
            tx = lerp(tx, st_x, w)
            ty = lerp(ty, -470, w)
            tz = lerp(1.35, 1.75, w)
        k = 0.16 if i else 1.0
        cx += (tx - cx) * k
        cy += (ty - cy) * k
        cz += (tz - cz) * 0.12
        shake = 0.0
        for ts, amp in ((1.9, 10), (7.75, 14), (8.5, 22), (5.42, 6)):
            if 0 <= t - ts < 0.25:
                shake = max(shake, amp * (1 - (t - ts) / 0.25))
        cams.append({"x": cx + math.sin(i * 2.7) * shake, "y": cy + math.cos(i * 3.1) * shake, "zoom": cz})
    return cams


# ------------------------------------------------------------------ main


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="action_demo_10s.mp4")
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--height", type=int, default=1920)
    ap.add_argument("--char-fps", type=int, default=24, help="24 = smooth, 12 = animate on twos")
    ap.add_argument("--frames", type=int, default=0, help="render only N frames (testing)")
    ap.add_argument("--stills", default="", help="folder to save a few PNG stills")
    args = ap.parse_args()

    W, H = args.width, args.height
    n = int(DUR * FPS) if not args.frames else args.frames
    s = W / 1080.0
    hero = R.Character("hero", {"coat": "#2B3E5E", "mustache": True, "hat": "shako", "hair": "#5A3A22"},
                       scale=SC, seed=7)
    cams = camera_track(n)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                           "-pix_fmt", "yuv420p", "-movflags", "+faststart", args.out], stdin=subprocess.PIPE)
    dust = [(1.9, 1590, 0, 7, 160), (3.85, 3200, 0, 5, 120), (7.75, 4850, 0, 8, 180), (8.5, 5350, 0, 10, 260),
            (6.05, 3915, 0, 4, 100)]
    held = False
    released = False
    can = [CAN_X, -CAN_POST_H - 12, 0.0]
    last_label, label_start = "", 0.0
    if args.stills:
        os.makedirs(args.stills, exist_ok=True)
    t_start = time.time()
    for i in range(n):
        t = i / FPS
        tc = math.floor(t * args.char_fps) / args.char_fps if args.char_fps < FPS else t
        st = state(tc)
        cam = cams[i]
        ctx.save()
        ctx.scale(s, s)
        draw_sky(ctx, 1080, 1920, cam)
        draw_layers(ctx, 1080, 1920, cam, t)
        ctx.save()
        world_to_screen(cam, 1080, 1920, 1.0)(ctx)
        draw_ground(ctx, cam)
        # ball position
        if t < 4.3:
            ball = ball_rest()
        elif t < 4.98:
            ball = HAND_POS[0]
        elif t < 5.42:
            ball = ball_flight(t)
        else:
            u = t - 5.42
            ball = (CAN_X - 60 - 250 * u, -CAN_POST_H - 40 + 0.5 * 2600 * u * u - 300 * u)
            if ball[1] > -26:
                ball = (ball[0], -26)
        if t >= 5.42:
            u = t - 5.42
            can = [CAN_X + 520 * u, -CAN_POST_H - 12 - 700 * u + 0.5 * 2600 * u * u, 9.0 * u]
            if can[1] > 0:
                can[1] = 0
                can[2] = 1.57
        draw_props(ctx, t, ball if t < 4.3 or t >= 4.98 else None, can)
        draw_dust(ctx, t, dust)
        pts = hero.draw(ctx, st["x"], -st["air"], tc, st["pose"], st["yaw"], viseme=st["viseme"], ik=st["ik"],
                        rot=st["rot"], squash=st["squash"])
        wx, wy = pts["r_wrist"]
        ex, ey = pts["r_elbow"]
        a = math.atan2(wy - ey, wx - ex)
        HAND_POS[0] = (wx + math.cos(a) * 30, wy + math.sin(a) * 30)
        if t < 4.98:
            HAND_AT_RELEASE[0] = HAND_POS[0]
        if 4.3 <= t < 4.98:
            draw_props_ball_only(ctx, HAND_POS[0])
        draw_impact(ctx, t, 5.42, CAN_X, -CAN_POST_H - 50)
        ctx.restore()
        ctx.restore()
        if st["label"] != last_label:
            last_label, label_start = st["label"], t
        ctx.save()
        ctx.scale(s, s)
        draw_label(ctx, 1080, 1920, st["label"], t, label_start)
        ctx.restore()
        surf.flush()
        ff.stdin.write(bytes(surf.get_data()))
        if args.stills and i % 12 == 0:
            surf.write_to_png(os.path.join(args.stills, f"f{i:03d}.png"))
    ff.stdin.close()
    ff.wait()
    dt = time.time() - t_start
    print(f"rendered {n} frames {W}x{H} in {dt:.1f}s ({1000 * dt / max(1, n):.0f} ms/frame) -> {args.out}")


HAND_POS = [(0.0, 0.0)]


def draw_props_ball_only(ctx, pos):
    ax, ay = pos
    ctx.arc(ax, ay, 26, 0, 2 * math.pi)
    rg = cairo.RadialGradient(ax - 8, ay - 10, 3, ax, ay, 28)
    rg.add_color_stop_rgb(0, 1, 0.55, 0.5)
    rg.add_color_stop_rgb(1, 0.75, 0.08, 0.1)
    ctx.set_source(rg)
    ctx.fill_preserve()
    outline(ctx, 4)


if __name__ == "__main__":
    main()
