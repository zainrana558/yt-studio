#!/usr/bin/env python3
"""
Version 2 of the 10-second flipbook action demo.

Changes from v1:
- Character restyled (rig_toon.ToonCharacter): reference-reel proportions in the yt-studio CARTOON V2 palette.
- Run: knee bend peaks under the hip, so the back foot no longer flicks past horizontal.
- Grab: the free arm counterbalances backward while reaching, then comes in; the ball is lifted to look at.
- Climb: real hang moment. The hero leaps, catches the ledge, dangles with swinging legs, then pulls up.
  The hang height is solved from the skeleton so the hands sit exactly on the edge.
- Asymmetry: left/right legs and arms differ in reach, timing and swing; strides drift with smooth noise;
  a small "life" layer adds uneven drift to arms, head and brows so no two moments are mirror copies.
- Contact shadow scales with jump height (style bible rule), espresso ink outlines.

    python action_demo_v2.py --out action_demo_v2.mp4 [--char-fps 12]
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
import rig_toon as T  # noqa: E402
import rig_ww1 as W1  # noqa: E402
from rig2d import blend, clamp, lerp, smooth, smooth_noise  # noqa: E402
import action_demo_10s as V1  # noqa: E402  (background layers, dust, labels)

R.INK = W1.INK
T.INK = W1.INK

FPS = 24
DUR = 10.0
SC = 430.0
STRIDE = 0.95 * SC
RIGHT = math.pi / 2

BARREL_X = 1430
BEAM_X, BEAM_H = 2680, 385
TABLE_X, TABLE_H = 3445, 165
CAN_X, CAN_POST_H = 3820, 360
BOX_X0, BOX_X1, BOX_H = 4000, 4300, 400
ROCK_X = 4955

# lying angle: a little short of flat so the head and helmet rest on the ground, not in it
FALL_ROT = 1.3
if "--stick" in sys.argv:
    import rig_stick as STK  # noqa: E402
    HERO = STK.StickWW1Character("hero", scale=SC, seed=11)
    HERO.blinks = sorted([b for b in HERO.blinks if not 8.0 < b < 9.5] + [3.98, 5.47, 9.1, 9.42])
else:
    HERO = W1.WW1Character("hero", scale=SC, seed=11)


def seg(t, a, b):
    return clamp((t - a) / (b - a))


def piecewise(t, keys):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return lerp(v0, v1, (t - t0) / (t1 - t0))
    return keys[-1][1]


def add(pose, delta, w=1.0):
    out = dict(pose)
    for k, v in delta.items():
        out[k] = out.get(k, R.NEUTRAL.get(k, 0.0)) + v * w
    return out


def arc(t, t0, t1, y0, y1, peak):
    u = seg(t, t0, t1)
    return lerp(y0, y1, u) + 4 * peak * u * (1 - u)


# ------------------------------------------------------------------ poses (deliberately not mirror-symmetric)

TAU = math.tau
STAND = {"l_sh_sw": 0.08, "r_sh_sw": -0.02, "l_el": 0.3, "r_el": 0.18, "l_sh_ab": 0.16, "r_sh_ab": 0.1,
         "l_hip_sw": 0.04, "r_hip_sw": -0.03, "l_knee": 0.06, "r_knee": 0.02, "head_tilt": 0.03}
CROUCH = {"l_hip_sw": 1.05, "l_knee": 1.95, "r_hip_sw": 0.82, "r_knee": 1.72, "lean": 0.5, "spine": 0.55,
          "l_sh_sw": -0.45, "r_sh_sw": -0.75, "l_el": 0.55, "r_el": 0.4, "head_pitch": 0.12, "head_tilt": -0.04}
TUCK = {"l_hip_sw": 1.45, "l_knee": 2.2, "r_hip_sw": 0.65, "r_knee": 1.85, "lean": 0.3,
        "l_sh_sw": -0.85, "r_sh_sw": 1.2, "l_el": 0.65, "r_el": 0.6, "r_sh_ab": 0.3, "head_tilt": 0.06,
        "spine": 0.45}
# push-off: legs snap straight, arms drive forward and up, back arches a touch
LAUNCH = {"l_hip_sw": -0.35, "l_knee": 0.12, "r_hip_sw": 0.25, "r_knee": 0.5, "lean": 0.35, "spine": -0.35,
          "l_sh_sw": 1.35, "r_sh_sw": 0.95, "l_el": 0.55, "r_el": 0.75, "head_pitch": -0.18}
LAND = {"l_hip_sw": 1.15, "l_knee": 2.0, "r_hip_sw": 0.72, "r_knee": 1.7, "lean": 0.55, "spine": 0.6,
        "l_sh_sw": 0.95, "r_sh_sw": 0.55, "l_sh_ab": 0.72, "r_sh_ab": 0.5, "l_el": 0.42, "r_el": 0.3}
DUCK_ADD = {"lean": 1.0, "spine": 0.85, "l_knee": 0.95, "r_knee": 0.85, "l_hip_sw": 0.58, "r_hip_sw": 0.52, "head_pitch": -0.35}
REACH = {"lean": 0.6, "spine": 0.45, "l_sh_sw": -0.95, "l_el": 0.95, "l_sh_ab": 0.32, "r_hip_sw": -0.12, "l_hip_sw": 0.28,
         "l_knee": 0.32, "r_knee": 0.08, "head_pitch": 0.25, "head_tilt": -0.05}
HOLD = {"lean": 0.06, "r_sh_sw": 0.95, "r_el": 1.75, "l_sh_sw": 0.3, "l_el": 0.75, "l_sh_ab": 0.2,
        "head_pitch": 0.12, "head_tilt": 0.08}
WINDUP = {"lean": -0.3, "spine": -0.7, "r_sh_sw": -2.6, "r_el": 1.5, "r_sh_ab": 0.3, "l_sh_sw": 1.4, "l_el": 0.25,
          "l_hip_sw": 0.55, "l_knee": 0.5, "r_hip_sw": -0.15, "r_knee": 0.18, "head_pitch": -0.05}
THROW = {"lean": 0.5, "spine": 0.55, "r_sh_sw": 1.3 - TAU, "r_el": 0.1, "l_sh_sw": -0.95, "l_el": 0.55,
         "l_hip_sw": 0.6, "l_knee": 0.15, "r_hip_sw": -0.45, "r_knee": 0.7}
FOLLOW = {"lean": 0.65, "spine": 0.7, "r_sh_sw": 0.25, "r_el": 0.75, "l_sh_sw": -0.55, "l_el": 0.65,
          "l_hip_sw": 0.55, "l_knee": 0.3, "r_hip_sw": -0.5, "r_knee": 1.1}
REACH_UP = {"lean": -0.1, "l_sh_sw": 2.2, "r_sh_sw": 2.3, "l_el": 0.12, "r_el": 0.05, "l_sh_ab": 0.08,
            "r_sh_ab": 0.05, "l_hip_sw": 0.35, "l_knee": 0.7, "r_hip_sw": -0.1, "r_knee": 0.4, "head_pitch": -0.35}
HANG = {"lean": -0.32, "l_sh_sw": 2.05, "r_sh_sw": 2.15, "l_el": 0.05, "r_el": 0.02, "l_sh_ab": 0.06, "r_sh_ab": 0.04,
        "l_hip_sw": 0.12, "l_knee": 0.35, "r_hip_sw": -0.08, "r_knee": 0.22, "head_pitch": -0.3}
PULL = {"lean": 0.75, "l_sh_sw": 1.2, "r_sh_sw": 1.3, "l_el": 1.9, "r_el": 2.0,
        "l_hip_sw": 1.85, "l_knee": 2.3, "r_hip_sw": -0.15, "r_knee": 0.55, "head_pitch": -0.05}
FALLING = {"lean": 0.2, "l_sh_sw": 1.55, "r_sh_sw": 1.2, "l_el": 0.2, "r_el": 0.35, "l_sh_ab": 0.4,
           "r_sh_ab": 0.3, "l_hip_sw": -0.25, "r_hip_sw": 0.2, "l_knee": 0.5, "r_knee": 0.1}
FLAT = {"lean": 0.0, "l_sh_sw": 2.6, "r_sh_sw": 1.7, "l_el": 0.9, "r_el": 1.4, "l_sh_ab": 0.7,
        "r_sh_ab": 0.2, "l_hip_sw": 0.35, "r_hip_sw": -0.05, "l_knee": 1.25, "r_knee": 0.35, "eyes_open": 0.0,
        "spine": -0.15}
KNEEL = {"lean": 0.35, "spine": 0.5, "l_hip_sw": 1.5, "l_knee": 1.6, "r_hip_sw": -0.2, "r_knee": 1.75,
         "l_sh_sw": 0.6, "r_sh_sw": 0.2, "l_el": 0.6, "r_el": 0.5, "head_pitch": 0.15}
PUSHUP = {"lean": 0.9, "spine": 0.4, "l_sh_sw": 1.1, "r_sh_sw": 1.25, "l_el": 0.25, "r_el": 0.15,
          "l_hip_sw": 1.3, "l_knee": 2.2, "r_hip_sw": 0.6, "r_knee": 1.8, "head_pitch": -0.3}
WAVE = {"r_sh_ab": 2.0, "r_sh_sw": 0.15, "r_el": 0.0, "r_el_ab": 2.9, "r_el_abw": 1.0,
        "l_sh_ab": 0.2, "l_sh_sw": 0.08, "l_el": 0.45, "brow": 0.7, "head_tilt": -0.12,
        "l_hip_sw": 0.05, "r_hip_sw": -0.06, "r_knee": 0.12}


def run(x, intensity=1.0):
    p = R.walk_pose(x / STRIDE, run=True, intensity=intensity, asym=1.0, seed=5)
    ph = x / STRIDE * 2 * math.pi
    for sd in ("l", "r"):
        s0 = p[f"{sd}_sh_sw"]
        s1 = s0 * 0.8 - 0.3 * intensity                     # swing further back than forward
        p[f"{sd}_sh_sw"] = s1
        fwd = clamp((s1 + 0.95) / 1.3)                       # elbow folds as the arm comes forward
        p[f"{sd}_el"] = lerp(0.85, 1.45, fwd) * intensity + p[f"{sd}_el"] * (1 - intensity)
        p[f"{sd}_sh_ab"] = p.get(f"{sd}_sh_ab", 0.1) + 0.06
    p["l_knee"] = p["l_knee"] * 1.45
    p["r_knee"] = p["r_knee"] * 1.45
    p["lean"] = p["lean"] + 0.1 * intensity
    p["bob"] = p["bob"] * 1.9
    p["spine"] = (0.12 + 0.06 * math.sin(2 * ph)) * intensity
    return p


def life(pose, t, amt=1.0):
    """Small uneven drift so the two sides never move as mirror copies."""
    p = dict(pose)
    p["l_sh_sw"] = p.get("l_sh_sw", 0) + 0.05 * amt * smooth_noise(t * 1.7, 21)
    p["r_sh_sw"] = p.get("r_sh_sw", 0) + 0.07 * amt * smooth_noise(t * 1.3 + 4, 22)
    p["l_el"] = p.get("l_el", 0) + 0.06 * amt * smooth_noise(t * 2.1, 23)
    p["r_el"] = p.get("r_el", 0) + 0.05 * amt * smooth_noise(t * 1.9 + 9, 24)
    p["head_tilt"] = p.get("head_tilt", 0) + 0.04 * amt * smooth_noise(t * 1.1, 25)
    p["head_pitch"] = p.get("head_pitch", 0) + 0.03 * amt * smooth_noise(t * 1.4 + 2, 26)
    p["lean"] = p.get("lean", 0) + 0.02 * amt * smooth_noise(t * 0.9, 27)
    return p


# ------------------------------------------------------------------ hang solve


def hang_fit(pose):
    """(air, x_offset): feet height and root x so the hands sit on the crate's front top edge."""
    S, P, _ = HERO.solve(pose, RIGHT)
    low = min(S[k][1] for k in ("l_ankle", "r_ankle", "l_toe", "r_toe"))
    wrist_up = max(S["l_wrist"][1], S["r_wrist"][1]) - low + 0.035
    wx = (S["l_wrist"][0] + S["r_wrist"][0]) / 2
    air = BOX_H + 0.01 * SC - wrist_up * SC
    x = BOX_X0 + 0.03 * SC - wx * SC
    return air, x


HANG_AIR, HANG_X = hang_fit(HANG)
EDGE_IK = {"r": (BOX_X0 + 10, -BOX_H - 6), "l": (BOX_X0 + 34, -BOX_H - 6)}


def ik_edge(w):
    return {k: (v[0], v[1], w) for k, v in EDGE_IK.items()}


# ------------------------------------------------------------------ root motion


def base_x(t):
    if 3.45 <= t <= 4.0:
        u = seg(t, 3.45, 4.0)
        return lerp(2900, 3262, 1 - (1 - u) ** 2.2)
    keys = [(0.0, -120), (1.2, 960), (1.3, 1050), (1.9, 1590), (2.0, 1680), (2.65, 2265), (3.45, 2900),
            (4.0, 3262), (4.6, 3276), (4.85, 3258), (5.15, 3345), (5.35, 3380), (5.95, 3912), (6.02, 3918),
            (6.95, 4085), (7.25, 4268), (7.75, 4700), (7.85, 4780), (8.1, 4990), (8.5, 5050), (10.0, 5050)]
    return mono_cubic(t, keys)


def mono_cubic(t, keys):
    # Fritsch-Carlson monotone cubic: same keys, but speed eases between them (no velocity jumps)
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    n = len(keys)
    d = [(keys[i + 1][1] - keys[i][1]) / (keys[i + 1][0] - keys[i][0]) for i in range(n - 1)]
    m = [d[0]] + [0.0 if d[i - 1] * d[i] <= 0 else (d[i - 1] + d[i]) / 2 for i in range(1, n - 1)] + [d[-1]]
    for i in range(n - 1):
        if d[i] == 0:
            m[i] = m[i + 1] = 0.0
            continue
        a, b = m[i] / d[i], m[i + 1] / d[i]
        h = a * a + b * b
        if h > 9:
            k = 3 / math.sqrt(h)
            m[i], m[i + 1] = k * a * d[i], k * b * d[i]
    for i in range(n - 1):
        (t0, v0), (t1, v1) = keys[i], keys[i + 1]
        if t <= t1:
            hh = t1 - t0
            u = (t - t0) / hh
            h00 = 2 * u ** 3 - 3 * u ** 2 + 1
            h10 = u ** 3 - 2 * u ** 2 + u
            h01 = -2 * u ** 3 + 3 * u ** 2
            h11 = u ** 3 - u ** 2
            return h00 * v0 + h10 * hh * m[i] + h01 * v1 + h11 * hh * m[i + 1]
    return keys[-1][1]


def base_air(t):
    if 1.3 <= t <= 1.9:
        return arc(t, 1.3, 1.9, 0, 0, 330)
    if 6.8 <= t <= 7.25:
        return BOX_H
    if 7.25 <= t <= 7.75:
        return arc(t, 7.25, 7.75, BOX_H, 0, 150)
    return 0.0


def _state_raw(t):
    x = base_x(t)
    st = {"x": x, "air": base_air(t), "yaw": RIGHT, "rot": 0.0, "squash": 1.0, "ik": {}, "viseme": "rest",
          "label": "", "surface": 0.0}
    pose = run(x)
    expr = {"brow": -0.2}
    lifeamt = 0.6

    if t < 1.2:
        st["label"] = "RUN"
    elif t < 1.3:
        pose = blend(run(x), CROUCH, smooth(seg(t, 1.15, 1.3)))
        st["label"] = "JUMP"
    elif t < 1.9:
        u = seg(t, 1.3, 1.9)
        # the right arm leads into the tuck a beat before the left (asymmetric timing)
        pose = blend(CROUCH, LAUNCH, smooth(seg(u, 0.0, 0.1)))
        pose = blend(pose, TUCK, smooth(seg(u, 0.12, 0.42)))
        pose["r_sh_sw"] = lerp(pose["r_sh_sw"], TUCK["r_sh_sw"], smooth(seg(u, 0.1, 0.3)))
        pose = blend(pose, LAND, smooth(seg(u, 0.72, 1.0)))
        st["viseme"] = "O"
        expr = {"brow": 0.7, "eyes_open": 1.2}
        st["label"] = "JUMP"
    elif t < 2.05:
        u = seg(t, 1.9, 2.05)
        st["squash"] = 1.0 + 0.13 * math.sin(math.pi * u)
        pose = blend(LAND, run(x), smooth(seg(u, 0.35, 1.0)))
        st["viseme"] = "M"
        st["label"] = "JUMP"
    elif t < 2.6:
        st["label"] = "RUN"
    elif t < 3.45:
        w = smooth(seg(t, 2.52, 2.72)) * (1 - smooth(seg(t, 3.22, 3.45)))
        pose = add(run(x, 0.7), DUCK_ADD, w)
        expr = {"brow": 0.9 * w, "eyes_open": 1.0 + 0.3 * w, "pupil_y": -0.6 * w, "pupil_x": 0.2 * w}
        st["viseme"] = "small" if w > 0.5 else "rest"
        st["label"] = "DUCK"
    elif t < 4.0:  # slow to a stop; arms carry momentum forward, then settle (overlap)
        u = seg(t, 3.45, 4.0)
        pose = blend(run(x, 1.0 - 0.6 * u), STAND, smooth(seg(u, 0.5, 1.0)))
        over = math.sin(seg(u, 0.45, 1.0) * math.pi * 1.5) * (1 - seg(u, 0.45, 1.0)) * (u > 0.45)
        pose = add(pose, {"l_sh_sw": 0.55, "r_sh_sw": 0.4, "lean": 0.12, "head_pitch": 0.1}, over)
        expr = {"pupil_y": 0.4 * u, "pupil_x": 0.3 * u}
        st["label"] = "GRAB"
    elif t < 4.55:
        u = seg(t, 4.0, 4.55)
        reach = smooth(seg(u, 0.0, 0.5)) * (1 - smooth(seg(u, 0.6, 1.0)))
        pose = blend(STAND, REACH, reach)
        # free arm swings back a little later than the reach starts, then swings in past neutral
        pose["l_sh_sw"] = lerp(STAND["l_sh_sw"], REACH["l_sh_sw"], smooth(seg(u, 0.1, 0.55)))
        pose = blend(pose, HOLD, smooth(seg(u, 0.6, 1.0)))
        bx, by = ball_rest()
        st["ik"]["r"] = (bx - 22, by + 8, reach)
        expr = {"pupil_y": 0.7 * reach, "brow": 0.3, "pupil_x": 0.4}
        st["viseme"] = "E" if u > 0.65 else "rest"
        st["label"] = "GRAB"
    elif t < 4.85:
        u = seg(t, 4.55, 4.85)
        pose = blend(HOLD, WINDUP, smooth(u))
        expr = {"brow": -0.8, "pupil_x": 0.6, "pupil_y": -0.25, "eyes_open": 0.8}
        st["viseme"] = "M"
        st["label"] = "THROW"
    elif t < 5.05:
        u = seg(t, 4.85, 5.05)
        pose = blend(WINDUP, THROW, u ** 0.6)
        pose["r_el"] = lerp(WINDUP["r_el"], THROW["r_el"], smooth(seg(u, 0.45, 0.9)))
        expr = {"brow": -0.9, "eyes_open": 0.75}
        st["viseme"] = "A"
        st["label"] = "THROW"
    elif t < 5.35:
        u = seg(t, 5.05, 5.35)
        fw = dict(FOLLOW)
        fw["r_sh_sw"] -= TAU
        pose = blend(THROW, fw, smooth(u))
        expr = {"brow": 0.6 if t > 5.42 else -0.4}
        st["viseme"] = "E" if t > 5.42 else "A"
        st["label"] = "THROW"
    elif t < 5.95:
        u = seg(t, 5.35, 5.95)
        pose = blend(FOLLOW, run(x), smooth(seg(u, 0.0, 0.4)))
        pose = blend(pose, CROUCH, smooth(seg(t, 5.85, 5.95)))
        expr = {"brow": 0.4}
        st["viseme"] = "E" if t < 5.6 else "rest"
        st["label"] = "RUN" if t < 5.85 else "CLIMB"
    elif t < 6.02:
        pose = CROUCH
        expr = {"brow": -0.5, "pupil_y": -0.6}
        st["label"] = "CLIMB"
    elif t < 6.22:  # leap up to the ledge
        u = seg(t, 6.02, 6.22)
        pose = blend(CROUCH, REACH_UP, smooth(seg(u, 0, 0.6)))
        pose = blend(pose, HANG, smooth(seg(u, 0.7, 1.0)))
        e = 1 - (1 - u) ** 2
        st["air"] = lerp(0, HANG_AIR, e) + 30 * math.sin(math.pi * u)
        st["x"] = lerp(x, HANG_X, e)
        st["ik"] = ik_edge(smooth(seg(u, 0.75, 1.0)))
        st["viseme"] = "M"
        expr = {"brow": -0.6, "pupil_y": -0.8}
        st["label"] = "CLIMB"
    elif t < 6.52:  # hang: catch dip, legs swing and settle (left leg swings wider)
        u = seg(t, 6.22, 6.52)
        tt = t - 6.22
        sw = math.sin(tt * 2 * math.pi * 2.3) * math.exp(-tt * 4.0)
        pose = add(HANG, {"l_hip_sw": 0.42 * sw, "r_hip_sw": 0.3 * math.sin(tt * 2 * math.pi * 2.3 - 0.5)
                          * math.exp(-tt * 4.0), "l_knee": 0.25 * max(0, sw), "lean": -0.06 * sw})
        st["air"] = HANG_AIR - 16 * math.sin(min(tt * 14, math.pi)) * (tt < 0.23)
        st["x"] = HANG_X
        st["ik"] = ik_edge(1.0)
        st["viseme"] = "E"
        expr = {"brow": -0.9, "eyes_open": 0.75, "pupil_y": -0.5}
        st["label"] = "HANG"
    elif t < 6.82:  # pull up, knee onto the ledge
        u = seg(t, 6.52, 6.82)
        e = smooth(u)
        pose = blend(HANG, PULL, smooth(seg(u, 0, 0.7)))
        pose = blend(pose, CROUCH, smooth(seg(u, 0.75, 1.0)))
        st["air"] = lerp(HANG_AIR, BOX_H, e)
        st["x"] = lerp(HANG_X, BOX_X0 + 70, smooth(seg(u, 0.35, 1.0)))
        st["ik"] = ik_edge(1 - smooth(seg(u, 0.7, 1.0)))
        st["viseme"] = "E" if u < 0.6 else "M"
        expr = {"brow": -1.0, "eyes_open": 0.55}
        st["label"] = "CLIMB"
    elif t < 6.95:
        u = seg(t, 6.82, 6.95)
        pose = blend(CROUCH, STAND, smooth(u))
        st["air"] = BOX_H
        st["x"] = lerp(BOX_X0 + 70, 4085, u)
        expr = {"brow": 0.3}
        st["label"] = "CLIMB"
    elif t < 7.25:
        pose = blend(STAND, run(x), smooth(seg(t, 6.95, 7.07)))
        pose = blend(pose, CROUCH, smooth(seg(t, 7.15, 7.25)))
        st["label"] = "JUMP DOWN"
    elif t < 7.75:
        u = seg(t, 7.25, 7.75)
        pose = blend(CROUCH, LAUNCH, smooth(seg(u, 0.0, 0.1)))
        pose = blend(pose, TUCK, smooth(seg(u, 0.12, 0.35)))
        pose = blend(pose, LAND, smooth(seg(u, 0.68, 1.0)))
        st["viseme"] = "A"
        expr = {"brow": 0.8, "eyes_open": 1.25}
        st["label"] = "JUMP DOWN"
    elif t < 7.9:
        u = seg(t, 7.75, 7.9)
        st["squash"] = 1.0 + 0.15 * math.sin(math.pi * u)
        pose = blend(LAND, run(x), smooth(seg(u, 0.3, 1.0)))
        st["label"] = "JUMP DOWN"
    elif t < 8.08:
        st["label"] = "RUN"
    elif t < 8.5:
        u = seg(t, 8.08, 8.5)
        st["rot"] = FALL_ROT * (u ** 2.2)
        pose = blend(run(x), FALLING, smooth(seg(u, 0, 0.4)))
        pose = blend(pose, FLAT, smooth(seg(u, 0.75, 1.0)))
        st["viseme"] = "O"
        expr = {"eyes_open": 1.3, "brow": 1.0}
        st["label"] = "TRIP + FALL"
    elif t < 8.85:
        u = seg(t, 8.5, 8.85)
        st["rot"] = FALL_ROT - 0.08 * math.sin(math.pi * seg(u, 0, 0.35)) * (u < 0.35)
        pose = dict(FLAT)
        imp = math.exp(-(t - 8.5) * 9) * math.sin((t - 8.5) * 30)
        pose["l_knee"] += 0.35 * imp
        pose["l_sh_sw"] += 0.25 * imp
        pose["head_pitch"] = pose.get("head_pitch", 0) - 0.25 * imp
        st["viseme"] = "E" if u < 0.55 else "M"
        expr = {"eyes_open": 0.0 if u < 0.6 else 0.45, "brow": -0.85 if u < 0.6 else -0.3}
        st["label"] = "TRIP + FALL"
    elif t < 9.3:
        u = seg(t, 8.85, 9.3)
        st["rot"] = FALL_ROT * (1 - smooth(seg(u, 0.05, 0.75)))
        pose = blend(PUSHUP, KNEEL, smooth(seg(u, 0.3, 0.6)))
        pose = blend(pose, STAND, smooth(seg(u, 0.62, 1.0)))
        pose = blend(FLAT, pose, smooth(seg(u, 0, 0.25)))
        shake = math.sin((t - 9.05) * 2 * math.pi * 4.5) * math.exp(-max(0.0, t - 9.05) * 6) * (t > 9.05)
        pose["head_yaw"] = pose.get("head_yaw", 0) + 0.28 * shake
        expr = {"brow": -0.5 + 0.6 * smooth(seg(u, 0.7, 1.0)), "eyes_open": 0.55 + 0.4 * smooth(seg(u, 0.5, 1.0))}
        st["viseme"] = "M"
        st["label"] = "GET UP"
    else:
        u = seg(t, 9.3, 9.6)
        st["yaw"] = lerp(RIGHT, 0.3, smooth(u))
        wv = smooth(seg(t, 9.4, 9.65))
        wave = dict(WAVE)
        # uneven wave: the beat speeds up slightly and the arc is wider outward than inward
        ph = (t - 9.4) * 2 * math.pi * (2.4 + 0.3 * (t - 9.4))
        s_ = math.sin(ph)
        wave["r_el_ab"] = 2.78 + (0.42 if s_ > 0 else 0.3) * s_
        pose = blend(STAND, wave, wv)
        pose["head_tilt"] = pose.get("head_tilt", 0) + 0.05 * math.sin(ph * 0.5)
        expr = {"brow": 0.7 * wv}
        st["viseme"] = "E"
        for kt, v in R.mouth_track("ta-da!", 9.55, rate=9):
            if t >= kt:
                st["viseme"] = v if v != "rest" else "E"
        st["label"] = "WAVE"
        lifeamt = 1.0

    if 4.0 <= t < 5.35 or t >= 8.85:
        lifeamt = 1.0
    pose = life(pose, t, lifeamt)
    pose.update(expr)
    st["pose"] = pose
    if BOX_X0 - 10 < st["x"] < BOX_X1 + 10 and st["air"] >= BOX_H * 0.6:
        st["surface"] = BOX_H
    return st


# ------------------------------------------------------------------ secondary motion
# Everything here is a function of t only (it samples the raw timeline a few steps back),
# so single stills render the same as the video.

SDT = 1.0 / 24


def _lag(fn, t, tau=2.2, k=7):
    ws = [math.exp(-i / tau) for i in range(k)]
    return sum(w * fn(t - i * SDT) for i, w in enumerate(ws)) / sum(ws)


def _vel(fn, t):
    return (fn(t) - fn(t - SDT)) / SDT


def _settle(u, amp):
    # quick squash, then a damped wobble back to rest
    return 1.0 + amp * min(1.0, u / 0.035) * math.exp(-u * 11.0) * math.cos(2 * math.pi * u / 0.21)


def state(t):
    st = _state_raw(t)
    pose = st["pose"]
    sw = lambda f: (lambda tt: _state_raw(tt)["pose"].get(f, 0.0))
    # landings: squash, overshoot, settle (instead of a single bump)
    if 1.9 <= t < 2.4:
        st["squash"] = _settle(t - 1.9, 0.15)
    elif 7.75 <= t < 8.08:
        st["squash"] = _settle(t - 7.75, 0.16)
    # anticipation: sink a little before the jumps
    if 1.12 <= t < 1.3:
        st["squash"] *= 1.0 + 0.06 * math.sin(math.pi * seg(t, 1.12, 1.34))
    if 7.08 <= t < 7.25:
        st["squash"] *= 1.0 + 0.05 * math.sin(math.pi * seg(t, 7.08, 7.29))
    free = not st["ik"] and not (5.8 <= t < 7.3) and not (8.05 <= t < 9.3)
    vy = _vel(base_air, t)
    vy_lag = _lag(lambda tt: _vel(base_air, tt), t)
    # stretch along the arc when moving fast in the air
    if st["air"] > 20 and free:
        st["squash"] *= 1.0 - min(0.07, abs(vy) * 3.2e-5)
    # head and helmet trail the body: nod on stops and landings, lift on hard starts
    vx, vx_lag = _vel(base_x, t), _lag(lambda tt: _vel(base_x, tt), t)
    nod = clamp((vx_lag - vx) * 7e-5, -0.09, 0.14)
    if st["air"] < 60:
        nod += clamp((vy - vy_lag) * 4e-5, 0.0, 0.14)
    pose["head_pitch"] = pose.get("head_pitch", 0.0) + nod
    pose["head_tilt"] = pose.get("head_tilt", 0.0) + 0.35 * nod * math.sin(7 * t)
    if free:
        # arms float up while falling, drag a touch while rising
        flo = clamp(-vy_lag * 1.6e-4, -0.08, 0.4)
        pose["l_sh_ab"] = pose.get("l_sh_ab", 0.06) + flo
        pose["r_sh_ab"] = pose.get("r_sh_ab", 0.06) + flo * 0.85
    # forearms and hands trail the upper arm: bend the hose against the swing
    for side in ("l", "r"):
        f = sw(f"{side}_sh_sw")
        cur = f(t)
        # wrap-aware lag (the throw takes the arm right round the circle)
        lag = cur + _lag(lambda tt: math.remainder(f(tt) - cur, TAU), t, tau=1.6, k=5)
        pose[f"{side}_whip"] = clamp((lag - cur) * 0.55, -0.3, 0.3)
    # the tunic skirt trails with speed and flips up a little when dropping
    pose["hem"] = pose.get("hem", 0.0) + clamp(vx_lag / 1500.0, -0.4, 0.75) + clamp(-vy * 2e-4, -0.2, 0.3)
    # helmet rides loose: it lags the head's nods and gets knocked down on impacts
    hp = lambda tt: _state_raw(tt)["pose"].get("head_pitch", 0.0) + _state_raw(tt)["pose"].get("lean", 0.0)
    pose["hat_jig"] = clamp((_lag(hp, t, tau=1.2, k=4) - hp(t)) * 0.45 + nod * 0.3, -0.12, 0.12)
    pose["hat_lift"] = clamp((vy_lag - vy) * 1.6e-5, -0.06, 0.03)
    if 8.5 <= t < 8.8:
        pose["hat_lift"] = 0.07 * math.exp(-(t - 8.5) * 10) * math.sin((t - 8.5) * 28)
    # eyes lead the body: look at the next thing a beat before acting on it
    looks = ((0.8, 1.3, 0.55, 0.45, 0.06), (2.2, 2.6, 0.5, -0.45, -0.05), (3.3, 3.62, 0.5, 0.55, 0.1),
             (5.38, 5.7, 0.7, -0.35, -0.06), (5.62, 5.95, 0.6, -0.25, -0.04), (6.95, 7.25, 0.5, 0.7, 0.14),
             (7.9, 8.12, 0.3, 0.6, 0.05))
    for a, b, px, py, hpch in looks:
        if a <= t < b:
            w = math.sin(math.pi * seg(t, a, b)) ** 0.5
            pose["pupil_x"] = lerp(pose.get("pupil_x", 0.0), px, w)
            pose["pupil_y"] = lerp(pose.get("pupil_y", 0.0), py, w)
            pose["head_pitch"] = pose.get("head_pitch", 0.0) + hpch * w
    # anticipation reads in the face too: focus before the jumps and the climb
    if 0.95 <= t < 1.3 or 6.95 <= t < 7.25 or 5.7 <= t < 5.95:
        pose["brow"] = min(pose.get("brow", 0.0), -0.55)
    # alive in the hold: breathing and a slow weight shift while waving
    if t >= 9.3:
        br = math.sin((t - 9.3) * 2 * math.pi / 1.7)
        pose["spine"] = pose.get("spine", 0.0) + 0.06 * br
        pose["lean"] = pose.get("lean", 0.0) + 0.015 * br
        pose["l_hip_sw"] = pose.get("l_hip_sw", 0.0) + 0.04 * math.sin((t - 9.3) * 1.9)
    st["pose"] = pose
    return st


# ------------------------------------------------------------------ props


def ball_rest():
    return (TABLE_X - 15, -TABLE_H - 22 - 26)


HAND = {"pos": (0.0, 0.0), "release": (0.0, 0.0)}


def ball_flight(t):
    t0, t1 = 4.98, 5.42
    u = seg(t, t0, t1)
    (x0, y0), (x1, y1) = HAND["release"], (CAN_X, -CAN_POST_H - 45)
    return (lerp(x0, x1, u), lerp(y0, y1, u) - 4 * 170 * u * (1 - u))


def draw_ball(ctx, pos):
    ax, ay = pos
    ctx.arc(ax, ay, 26, 0, 2 * math.pi)
    ctx.set_source_rgb(*R.hexrgb("#AA3E20"))
    ctx.fill()
    ctx.arc(ax - 4, ay - 4, 23, 0, 2 * math.pi)
    ctx.set_source_rgb(*R.hexrgb("#D95D39"))
    ctx.fill()
    ctx.arc(ax, ay, 26, 0, 2 * math.pi)
    V1.outline(ctx, 4)
    ctx.set_source_rgba(1, 1, 1, 0.6)
    ctx.set_line_width(4)
    ctx.arc(ax, ay, 17, math.pi * 1.1, math.pi * 1.4)
    ctx.stroke()
    ctx.set_source_rgb(0.35, 0.22, 0.1)
    ctx.move_to(ax, ay - 24)
    ctx.line_to(ax + 4, ay - 38)
    ctx.stroke()


def draw_props(ctx, can):
    ink = V1.outline
    # barrel
    bx, bw, bh = BARREL_X, 150, 200
    ctx.new_path()
    ctx.move_to(bx - bw / 2, 0)
    ctx.curve_to(bx - bw * 0.62, -bh * 0.35, bx - bw * 0.62, -bh * 0.65, bx - bw / 2, -bh)
    ctx.line_to(bx + bw / 2, -bh)
    ctx.curve_to(bx + bw * 0.62, -bh * 0.65, bx + bw * 0.62, -bh * 0.35, bx + bw / 2, 0)
    ctx.close_path()
    ctx.set_source_rgb(*R.hexrgb("#B9773F"))
    ctx.fill_preserve()
    ink(ctx, 5)
    ctx.rectangle(bx + bw * 0.12, -bh + 6, bw * 0.4, bh - 12)
    ctx.set_source_rgba(0.35, 0.18, 0.08, 0.35)
    ctx.fill()
    for fy in (0.18, 0.82):
        ctx.rectangle(bx - bw * 0.58, -bh * fy - 8, bw * 1.16, 16)
        ctx.set_source_rgb(*R.hexrgb("#3D3540"))
        ctx.fill_preserve()
        ink(ctx, 3)
    # beam on posts
    for px in (BEAM_X - 190, BEAM_X + 190):
        ctx.rectangle(px - 18, -BEAM_H - 40, 36, BEAM_H + 40)
        ctx.set_source_rgb(*R.hexrgb("#8A5A32"))
        ctx.fill_preserve()
        ink(ctx, 4)
    ctx.rectangle(BEAM_X - 240, -BEAM_H - 60, 480, 60)
    ctx.set_source_rgb(*R.hexrgb("#A8703F"))
    ctx.fill_preserve()
    ink(ctx, 5)
    ctx.rectangle(BEAM_X - 236, -BEAM_H - 20, 472, 18)
    ctx.set_source_rgba(0.3, 0.15, 0.05, 0.35)
    ctx.fill()
    # table
    for lx in (TABLE_X - 80, TABLE_X + 64):
        ctx.rectangle(lx, -TABLE_H, 16, TABLE_H)
        ctx.set_source_rgb(*R.hexrgb("#8A5A32"))
        ctx.fill_preserve()
        ink(ctx, 3)
    ctx.rectangle(TABLE_X - 100, -TABLE_H - 22, 200, 22)
    ctx.set_source_rgb(*R.hexrgb("#E3C08D"))
    ctx.fill_preserve()
    ink(ctx, 4)
    # post + can
    ctx.rectangle(CAN_X - 14, -CAN_POST_H, 28, CAN_POST_H)
    ctx.set_source_rgb(*R.hexrgb("#8A5A32"))
    ctx.fill_preserve()
    ink(ctx, 4)
    ctx.rectangle(CAN_X - 45, -CAN_POST_H - 12, 90, 12)
    ctx.fill_preserve()
    ink(ctx, 3)
    cx, cy, ca = can
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(ca)
    ctx.rectangle(-26, -80, 52, 80)
    ctx.set_source_rgb(*R.hexrgb("#DCD6CF"))
    ctx.fill_preserve()
    ink(ctx, 4)
    ctx.rectangle(-26, -55, 52, 28)
    ctx.set_source_rgb(*R.hexrgb("#2E5B9A"))
    ctx.fill()
    ctx.rectangle(-22, -78, 10, 76)
    ctx.set_source_rgba(1, 1, 1, 0.5)
    ctx.fill()
    ctx.restore()
    # crate (ledge to climb)
    ctx.rectangle(BOX_X0, -BOX_H, BOX_X1 - BOX_X0, BOX_H)
    ctx.set_source_rgb(*R.hexrgb("#C98F55"))
    ctx.fill()
    ctx.rectangle(BOX_X1 - 60, -BOX_H, 60, BOX_H)
    ctx.set_source_rgb(*R.hexrgb("#A56F3E"))
    ctx.fill()
    ctx.set_source_rgb(*R.hexrgb("#7A4B2A"))
    ctx.set_line_width(5)
    for k in range(1, 5):
        yy = -BOX_H * k / 5
        ctx.move_to(BOX_X0, yy)
        ctx.line_to(BOX_X1, yy)
        ctx.stroke()
    ctx.move_to(BOX_X0 + 10, -10)
    ctx.line_to(BOX_X1 - 10, -BOX_H + 10)
    ctx.stroke()
    ctx.rectangle(BOX_X0, -BOX_H, BOX_X1 - BOX_X0, BOX_H)
    ink(ctx, 6)
    # rock
    ctx.new_path()
    ctx.move_to(ROCK_X - 45, 2)
    ctx.curve_to(ROCK_X - 40, -45, ROCK_X + 30, -55, ROCK_X + 48, 2)
    ctx.close_path()
    ctx.set_source_rgb(*R.hexrgb("#8E8A91"))
    ctx.fill_preserve()
    ink(ctx, 4)


def contact_shadow(ctx, st):
    h = st["air"] - st["surface"]
    k = clamp(1 - h / 260, 0.42, 1.08)
    w = 95 * k * (1 + 1.6 * abs(math.sin(st["rot"])))
    cx = st["x"] + 0.45 * SC * math.sin(st["rot"]) * 0.9
    ctx.save()
    ctx.translate(cx, -st["surface"] + 4)
    ctx.scale(w, 16 * k)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgba(*T.INK, 0.26)
    ctx.fill()


# ------------------------------------------------------------------ camera


def camera_track(n, states):
    cams = []
    st0 = states[0]
    cx, cy, cz = st0["x"] + 130, -300.0, 1.65
    for i in range(n):
        t = i / FPS
        st = states[i]
        tx = st["x"] + 140
        ty = -300 - st["air"] * 0.75
        tz = 1.65
        if 4.0 <= t < 5.9:
            w = smooth(seg(t, 4.3, 4.8)) * (1 - smooth(seg(t, 5.6, 5.9)))
            tx = lerp(tx, st["x"] * 0.6 + CAN_X * 0.4 + 40, w)
            ty = lerp(ty, -380, w)
            tz = lerp(1.65, 1.42, w)
        if 6.0 <= t < 6.9:  # push in on the hang
            w = smooth(seg(t, 6.05, 6.3)) * (1 - smooth(seg(t, 6.6, 6.9)))
            tz = lerp(tz, 1.95, w)
            ty = lerp(ty, -BOX_H - 60, w)
            tx = lerp(tx, BOX_X0 - 40, w)
        if t >= 9.25:
            w = smooth(seg(t, 9.25, 9.9))
            tx = lerp(tx, st["x"], w)
            ty = lerp(ty, -310, w)
            tz = lerp(1.65, 2.2, w)
        k = 0.16 if i else 1.0
        cx += (tx - cx) * k
        cy += (ty - cy) * k
        cz += (tz - cz) * 0.12
        shake = 0.0
        for ts, amp in ((1.9, 10), (6.22, 8), (7.75, 14), (8.5, 22), (5.42, 6)):
            if 0 <= t - ts < 0.25:
                shake = max(shake, amp * (1 - (t - ts) / 0.25))
        cams.append({"x": cx + math.sin(i * 2.7) * shake, "y": cy + math.cos(i * 3.1) * shake, "zoom": cz})
    return cams


# ------------------------------------------------------------------ main


def make_grain(w, h, seed=0):
    """A few film-grain tiles (premade, so the cost per frame is one paint)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    tiles = []
    for _ in range(4):
        n = rng.normal(0.5, 0.18, (h, w)).clip(0, 1)
        g = (n * 255).astype(np.uint8)
        a = np.full((h, w), 20, np.uint8)          # about 8% strength
        arr = np.dstack([g * a // 255, g * a // 255, g * a // 255, a]).astype(np.uint8)  # premultiplied BGRA
        surf = cairo.ImageSurface.create_for_data(bytearray(arr.tobytes()), cairo.FORMAT_ARGB32, w, h, w * 4)
        tiles.append(surf)
    return tiles


def mute_background(ctx):
    """Earthy, dusty set colours: drop the saturation of everything drawn so far and warm it a little."""
    ctx.save()
    ctx.identity_matrix()
    ctx.set_operator(cairo.OPERATOR_HSL_SATURATION)
    ctx.set_source_rgba(0.5, 0.5, 0.5, 0.55)
    ctx.paint()
    ctx.set_operator(cairo.OPERATOR_SOFT_LIGHT)
    ctx.set_source_rgba(0.62, 0.5, 0.32, 0.45)
    ctx.paint()
    ctx.restore()


def grade(ctx, W, H, i, grain):
    """Warm key light from the upper left, soft vignette and grain, so characters sit in the scene's light."""
    g = cairo.LinearGradient(0, 0, W, H)
    g.add_color_stop_rgba(0, 1.0, 0.86, 0.6, 0.10)
    g.add_color_stop_rgba(1, 0.12, 0.1, 0.16, 0.16)
    ctx.set_source(g)
    ctx.paint()
    v = cairo.RadialGradient(W / 2, H * 0.45, H * 0.3, W / 2, H * 0.45, H * 0.75)
    v.add_color_stop_rgba(0, 0, 0, 0, 0)
    v.add_color_stop_rgba(1, 0.05, 0.03, 0.02, 0.35)
    ctx.set_source(v)
    ctx.paint()
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_OVERLAY)
    ctx.set_source_surface(grain[i % len(grain)], 0, 0)
    ctx.paint()
    ctx.restore()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="action_demo_v3.mp4")
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--height", type=int, default=1920)
    ap.add_argument("--char-fps", type=int, default=24)
    ap.add_argument("--frames", type=int, default=0)
    ap.add_argument("--stills", default="")
    ap.add_argument("--still-every", type=int, default=12)
    ap.add_argument("--stick", action="store_true", help="stickman version of the soldier")
    ap.add_argument("--only-times", default="", help="comma list of seconds: save those stills, no video")
    args = ap.parse_args()

    W, H = args.width, args.height
    n = int(DUR * FPS) if not args.frames else args.frames
    s = W / 1080.0
    states = []
    for i in range(n):
        t = i / FPS
        tc = math.floor(t * args.char_fps) / args.char_fps if args.char_fps < FPS else t
        states.append(state(tc))
    cams = camera_track(n, states)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    only = [round(float(v) * FPS) for v in args.only_times.split(',')] if args.only_times else None
    ff = None if only else subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                           "-pix_fmt", "yuv420p", "-movflags", "+faststart", args.out], stdin=subprocess.PIPE)
    dust = [(1.9, 1590, 0, 7, 160), (3.85, 3210, 0, 5, 120), (7.75, 4700, 0, 8, 180), (8.5, 5150, 0, 10, 260),
            (6.02, 3918, 0, 4, 100), (6.82, 4060, -BOX_H, 4, 90)]
    last_label, label_start = "", 0.0
    if args.stills:
        os.makedirs(args.stills, exist_ok=True)
    grain = make_grain(W, H, 5)
    t_start = time.time()
    for i in (only or range(n)):
        t = i / FPS
        tc = math.floor(t * args.char_fps) / args.char_fps if args.char_fps < FPS else t
        st = states[i]
        cam = cams[i]
        ctx.save()
        ctx.scale(s, s)
        V1.draw_sky(ctx, 1080, 1920, cam)
        V1.draw_layers(ctx, 1080, 1920, cam, t)
        ctx.save()
        V1.world_to_screen(cam, 1080, 1920, 1.0)(ctx)
        V1.draw_ground(ctx, cam)
        if t < 5.42:
            can = [CAN_X, -CAN_POST_H - 12, 0.0]
        else:
            u = t - 5.42
            can = [CAN_X + 520 * u, -CAN_POST_H - 12 - 700 * u + 0.5 * 2600 * u * u, 9.0 * u]
            if can[1] > 0:
                can = [can[0], 0, 1.57]
        draw_props(ctx, can)
        V1.draw_dust(ctx, t, dust)
        mute_background(ctx)
        contact_shadow(ctx, st)
        pts = HERO.draw(ctx, st["x"], -st["air"], tc, st["pose"], st["yaw"], viseme=st["viseme"], ik=st["ik"],
                        rot=st["rot"], squash=st["squash"])
        wx, wy = pts["r_wrist"]
        ex, ey = pts["r_elbow"]
        a = math.atan2(wy - ey, wx - ex)
        HAND["pos"] = (wx + math.cos(a) * 0.02 * SC, wy + math.sin(a) * 0.02 * SC)
        if t < 4.98:
            HAND["release"] = HAND["pos"]
        if t < 4.3:
            draw_ball(ctx, ball_rest())
        elif t < 4.98:
            draw_ball(ctx, HAND["pos"])
        elif t < 5.42:
            draw_ball(ctx, ball_flight(t))
        else:
            u = t - 5.42
            bx_, by_ = CAN_X - 60 - 250 * u, -CAN_POST_H - 40 + 0.5 * 2600 * u * u - 300 * u
            draw_ball(ctx, (bx_, min(by_, -26)))
        V1.draw_impact(ctx, t, 5.42, CAN_X, -CAN_POST_H - 50)
        ctx.restore()
        ctx.restore()
        if st["label"] != last_label:
            last_label, label_start = st["label"], t
        ctx.save()
        ctx.scale(s, s)
        V1.draw_label(ctx, 1080, 1920, st["label"], t, label_start)
        ctx.restore()
        grade(ctx, W, H, i, grain)
        surf.flush()
        if ff:
            ff.stdin.write(bytes(surf.get_data()))
        if args.stills and (only or i % args.still_every == 0):
            surf.write_to_png(os.path.join(args.stills, f"f{i:03d}.png"))
    if ff:
        ff.stdin.close()
        ff.wait()
    dt = time.time() - t_start
    print(f"rendered {n} frames {W}x{H} in {dt:.1f}s ({1000 * dt / max(1, n):.0f} ms/frame) -> {args.out}")


if __name__ == "__main__":
    main()
