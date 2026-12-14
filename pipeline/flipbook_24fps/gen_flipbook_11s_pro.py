"""
Pro 11.5s (138 unique frames @ 12fps = 276 true-24fps 'on twos') Flipbook Generator:
Upgrades over v1/v2:
1. Expressive Facial Acting & Multi-Viseme Lip-Sync (wide A, round O, gritted EE, closed M, tongue/teeth)
2. Natural Eye Blinks, Pupil Eye-Tracking toward bullets/action, Animated Brows & Half-Lidded Smug Eyelids
3. Animated Articulated Emu Beak (taunt squawk, smug smirk, hat-chomp, cheeky grin)
4. True 2-Frame Staggered Follow-Through (slouch hats, mustache bounce, Emu neck/head lag & overshoot)
5. Living Holds (snappy transitions into crisp held poses with micro-breathing & blinks)
6. Foot-pivot Squash & Stretch + 1-2 Frame Cartoon Smear Arcs
"""
import math
import os
import sys
import zipfile
import numpy as np
import cv2
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import gen_flipbook_15s as b

OUT_ROOT   = os.path.join(HERE, "flipbook_11s_pro_seqs")
ZIP_PATH   = os.path.join(HERE, "flipbook_11s_pro_seqs.zip")
CHECK_PATH = os.path.join(HERE, "flipbook_11s_pro_poses_check.jpg")

NF_11 = 138  # 138 @ 12fps = 11.50s (1.304x pacing)
S = b.S
C = b.C
kf = b.kf

INK        = b.INK
SKIN       = b.SKIN
SKIN_SH    = b.SKIN_SH
SKIN_RIM   = b.SKIN_RIM
BLUSH      = b.BLUSH
WHITE      = b.WHITE
TONGUE     = b.TONGUE
MOUTH_DK   = b.MOUTH_DK
MUST       = b.MUST
MUST_SH    = b.MUST_SH
SWEAT      = b.SWEAT
UNIF       = b.UNIF
UNIF_SH    = b.UNIF_SH
BELT       = b.BELT
BRASS      = b.BRASS
HAT        = b.HAT
HAT_SH     = b.HAT_SH
HAT_BAND   = b.HAT_BAND
GUN_MET    = b.GUN_MET
GUN_WOOD   = b.GUN_WOOD
FLASH_ORG  = b.FLASH_ORG
FLASH_YEL  = b.FLASH_YEL
SMOKE      = b.SMOKE
EMU_BODY   = b.EMU_BODY
EMU_SH     = b.EMU_SH
EMU_HI     = b.EMU_HI
EMU_NECK   = b.EMU_NECK
EMU_NECK_S = b.EMU_NECK_S
EMU_BEAK   = b.EMU_BEAK
EMU_RING   = b.EMU_RING
SCAR       = b.SCAR
WO, WI     = b.WO, b.WI

SMEAR_TAN = (232, 214, 178, 125)
SMEAR_EMU = (138, 102, 68, 120)
SPARK_YEL = (255, 226, 94, 220)


def f11_to_f15(f11):
    return 1.0 + (f11 - 1) * (179.0 / (NF_11 - 1))


def is_blink(f11, period=29, offset=7):
    m = (f11 + offset) % period
    return m in (0, 1)


def draw_viseme_mouth(c: C, mx, my, viseme):
    """Draw expressive cartoon mouth shapes for clear lip-sync."""
    if viseme == "wide_A":
        c.shape(c.ell(mx, my + 3, 21, 17), MOUTH_DK, None, w=WI)
        c.fill(c.ell(mx, my + 12, 13, 6), TONGUE)
        c.fill([(mx - 14, my - 9), (mx + 14, my - 9), (mx + 12, my - 3), (mx - 12, my - 3)], WHITE)
    elif viseme == "round_O":
        c.shape(c.ell(mx, my + 4, 12, 15), MOUTH_DK, None, w=WI)
        c.fill(c.ell(mx, my + 11, 7, 4), TONGUE)
    elif viseme == "grit_EE":
        c.shape([(mx - 18, my - 3), (mx + 18, my - 3), (mx + 16, my + 10), (mx - 16, my + 10)], WHITE, SKIN_SH, w=WI)
        c.stroke([(mx - 15, my + 3), (mx + 15, my + 3)], INK, 2, closed=False)
    elif viseme == "shock_O":
        c.shape(c.ell(mx, my + 6, 15, 20), MOUTH_DK, None, w=WI)
        c.fill(c.ell(mx, my + 16, 9, 5), TONGUE)
    elif viseme == "smirk":
        c.stroke([(mx - 13, my + 6), (mx + 2, my + 7), (mx + 15, my + 1)], INK, WI + 1, closed=False)
    elif viseme == "frown":
        c.stroke([(mx - 13, my + 8), (mx, my + 2), (mx + 13, my + 8)], INK, WI + 1, closed=False)
    else:  # closed_M
        c.stroke([(mx - 11, my + 4), (mx + 11, my + 4)], INK, WI + 1, closed=False)


def draw_meredith_pro(f11):
    f = f11_to_f15(f11)
    f_lag = f11_to_f15(max(1, f11 - 2))  # 2-frame staggered overlap for hat & mustache!
    c = C(S)

    # Living Holds: crisp snap into poses + subtle breathing
    breath = math.sin(f11 * 0.35) * 2.2
    crouch = kf(f, [(1, 88), (22, 72), (38, 66), (44, 0), (56, 0), (60, -12), (65, 0),
                    (114, 0), (131, -14), (137, 68), (149, 60), (156, 0), (180, 0)]) + breath
    lean   = kf(f, [(1, 24), (38, 18), (45, 26), (72, 26), (102, -16), (132, -40), (144, -46), (156, 32), (180, 36)])
    lean_lag = kf(f_lag, [(1, 24), (38, 18), (45, 26), (72, 26), (102, -16), (132, -40), (144, -46), (156, 32), (180, 36)])
    crouch_lag = kf(f_lag, [(1, 88), (22, 72), (38, 66), (44, 0), (56, 0), (60, -12), (65, 0),
                            (114, 0), (131, -14), (137, 68), (149, 60), (156, 0), (180, 0)])

    walk = 1.0 if (f <= 24) else (2.4 if f >= 154 else 0.0)
    has_hat = (f < 133)
    hat_lift = kf(f_lag, [(1, 0), (54, 0), (58, 14), (63, -4), (66, 0), (102, 0), (106, -32), (114, -4), (132, -22), (133, -22)])
    hat_lag_y = (crouch_lag - crouch) * 0.45

    shouting = (56 <= f <= 72) or (134 <= f <= 148) or (156 <= f <= 178)
    panic    = (f >= 102)
    angry    = (44 <= f <= 98)

    cx = 260 + lean * 0.4
    base_y = 495
    hip_y = base_y - 88 + crouch * 0.55
    step = math.sin(f * 1.15) * 34 if walk == 1.0 else (math.sin(f * 1.65) * 48 if walk > 1.5 else 0.0)

    # Legs
    knee_x = cx + 22 + crouch * 0.25
    if 136 <= f <= 150:
        c.stroke([(cx - 14, hip_y), (cx + 42, hip_y - 16), (cx + 76, hip_y - 36)], INK, 9, closed=False)
        c.stroke([(cx + 12, hip_y), (cx + 58, hip_y + 12), (cx + 88, hip_y - 4)], INK, 9, closed=False)
        c.shape(c.ell(cx + 80, hip_y - 38, 17, 10, -25), BELT, INK, w=WI)
        c.shape(c.ell(cx + 92, hip_y - 4, 17, 10, -15), BELT, INK, w=WI)
    else:
        c.stroke([(cx - 16, hip_y), (knee_x - 16 - step*0.4, (hip_y+base_y)*0.5), (cx - 20 - step, base_y - 8)], INK, 9, closed=False)
        c.stroke([(cx + 16, hip_y), (knee_x + 16 + step*0.4, (hip_y+base_y)*0.5), (cx + 20 + step, base_y - 8)], INK, 9, closed=False)
        c.shape(c.ell(cx - 18 - step, base_y - 6, 18, 9), BELT, INK, w=WI)
        c.shape(c.ell(cx + 22 + step, base_y - 6, 18, 9), BELT, INK, w=WI)

    # Torso
    t_top = hip_y - 98 + crouch * 0.35
    tx = cx + lean * 0.65
    c.shape([(tx - 36, t_top), (tx + 36, t_top), (cx + 42, hip_y + 2), (cx - 42, hip_y + 2)], UNIF, UNIF_SH, w=WO)
    c.shape([(cx - 40, hip_y - 22), (cx + 40, hip_y - 22), (cx + 40, hip_y - 10), (cx - 40, hip_y - 10)], BELT, INK, w=WI)
    c.shape([(cx + 2, hip_y - 24), (cx + 18, hip_y - 24), (cx + 18, hip_y - 8), (cx + 2, hip_y - 8)], BRASS, HAT_SH, w=WI)

    # Head
    hcx, hcy = tx + 6, t_top - 72
    c.shape(c.ell(hcx, hcy, 82, 72), SKIN, SKIN_SH, rim=SKIN_RIM, w=WO)
    ex_l, ex_r = hcx - 12, hcx + 42
    ey = hcy + 8
    c.fill(c.ell(ex_l - 6, ey + 24, 15, 8), BLUSH)
    c.fill(c.ell(ex_r + 4, ey + 24, 15, 8), BLUSH)

    # Expressive Eyes: blinks + pupil tracking + shock shrink!
    blink = is_blink(f11, 31, 4) and not panic
    er = 17 if (132 <= f <= 148) else (15.5 if panic else 13)
    pr = 3.2 if (132 <= f <= 148) else (4.0 if panic else 6.0)
    # Pupils track Emu (right -> overhead -> right)
    look_x = 5.0 if f < 126 else (1.0 if f < 138 else 6.0)
    look_y = -6.0 if (124 <= f <= 135) else (1.5 if f < 40 else 0.0)
    if blink:
        for ex in (ex_l, ex_r):
            c.stroke([(ex - 12, ey + 1), (ex, ey + 4), (ex + 12, ey + 1)], INK, 4, closed=False)
    else:
        for ex in (ex_l, ex_r):
            c.circle(ex, ey, er, WHITE, WI)
            c.circle(ex + look_x, ey + look_y, pr, INK, 0)
            c.circle(ex + look_x + 2, ey + look_y - 2.5, 2.2, WHITE, 0)

    # Dynamic Brows (bounce on syllables & shoot up in shock!)
    syl_bounce = -4.0 if (shouting and (f11 % 3 == 0)) else 0.0
    by = ey - 20 + syl_bounce
    if angry:
        c.stroke([(ex_l - 15, by - 10), (ex_l + 13, by + 9)], INK, 6, closed=False)
        c.stroke([(ex_r + 15, by - 10), (ex_r - 13, by + 9)], INK, 6, closed=False)
    elif panic:
        shock_lift = -7.0 if (132 <= f <= 146) else 0.0
        c.stroke([(ex_l - 15, by + 5 + shock_lift), (ex_l + 13, by - 11 + shock_lift)], INK, 5, closed=False)
        c.stroke([(ex_r + 15, by + 5 + shock_lift), (ex_r - 13, by - 11 + shock_lift)], INK, 5, closed=False)
    else:
        c.stroke([(ex_l - 14, by), (ex_l + 12, by - 2)], INK, 5, closed=False)
        c.stroke([(ex_r - 12, by - 2), (ex_r + 14, by)], INK, 5, closed=False)

    # Multi-Viseme Lip-Sync + Bouncing Mustache!
    mx, my = hcx + 16, hcy + 42
    if shouting:
        vis_seq = ["wide_A", "round_O", "grit_EE", "wide_A", "closed_M"]
        vis = vis_seq[f11 % len(vis_seq)]
    elif 132 <= f <= 146:
        vis = "shock_O"
    elif panic:
        vis = "round_O" if (f11 % 4 < 2) else "frown"
    elif 38 <= f < 56:
        vis = "smirk"
    else:
        vis = "closed_M"
    draw_viseme_mouth(c, mx, my, vis)

    # Mustache bounces with speech + 2-frame overlap!
    mb = -4.5 if vis in ("wide_A", "shock_O") else (-2.0 if vis == "round_O" else 0.0)
    mpts = [(mx - 38, my - 10 + mb), (mx - 20, my - 24 + mb), (mx, my - 14 + mb), (mx + 20, my - 24 + mb),
            (mx + 38, my - 10 + mb), (mx + 30, my + 2 + mb), (mx, my - 4 + mb), (mx - 30, my + 2 + mb)]
    c.shape(mpts, MUST, MUST_SH, w=WI)

    if panic:
        dy = hcy - 12 + (f11 % 8) * 2.8
        c.shape([(hcx - 72, dy - 12), (hcx - 64, dy + 4), (hcx - 72, dy + 12), (hcx - 80, dy + 4)], SWEAT, WHITE, w=WI)

    if has_hat:
        b.draw_slouch_hat(c, hcx - 2, hcy - 52 + hat_lift + hat_lag_y, sc=1.02, tilt=-4 + lean_lag * 0.22)
    else:
        for dx, dy in [(-24, -68), (0, -76), (26, -66)]:
            c.stroke([(hcx + dx, hcy + dy + 8), (hcx + dx + 8, hcy + dy - 18)], MUST, 5, closed=False)

    # Arms
    sh_y = t_top + 16
    if 58 <= f <= 95:
        c.stroke([(tx + 30, sh_y), (tx + 78, sh_y - 12), (tx + 126, sh_y - 18)], INK, 9, closed=False)
        c.circle(tx + 128, sh_y - 18, 10, SKIN, WI)
        c.stroke([(tx - 30, sh_y), (tx - 54, sh_y + 28), (tx - 32, hip_y - 14)], INK, 9, closed=False)
    elif 102 <= f <= 150:
        fl = math.sin(f * 2.2) * 24
        c.stroke([(tx - 30, sh_y), (tx - 64, sh_y - 18 + fl), (tx - 48, sh_y - 62 + fl)], INK, 9, closed=False)
        c.stroke([(tx + 30, sh_y), (tx + 68, sh_y - 18 - fl), (tx + 54, sh_y - 62 - fl)], INK, 9, closed=False)
        c.circle(tx - 48, sh_y - 62 + fl, 10, SKIN, WI)
        c.circle(tx + 54, sh_y - 62 - fl, 10, SKIN, WI)
    elif f >= 151:
        fl = math.sin(f * 1.9) * 26
        c.stroke([(tx + 30, sh_y), (tx + 74, sh_y - 22 + fl), (tx + 112, sh_y - 44 + fl)], INK, 9, closed=False)
        c.stroke([(tx - 30, sh_y), (tx - 68, sh_y + 18 - fl), (tx - 96, sh_y - 6 - fl)], INK, 9, closed=False)
        c.circle(tx + 112, sh_y - 44 + fl, 10, SKIN, WI)
        c.circle(tx - 96, sh_y - 6 - fl, 10, SKIN, WI)
    else:
        c.stroke([(tx + 30, sh_y), (tx + 54, sh_y + 22), (tx + 72, sh_y + 14)], INK, 9, closed=False)
        c.stroke([(tx - 30, sh_y), (tx - 48, sh_y + 30), (tx - 34, sh_y + 52)], INK, 9, closed=False)
        c.circle(tx + 72, sh_y + 14, 10, SKIN, WI)
    return c


def draw_ohalloran_pro(f11):
    f = f11_to_f15(f11)
    f_lag = f11_to_f15(max(1, f11 - 2))
    c = C(S)
    breath = math.sin(f11 * 0.4 + 1.1) * 1.8
    crouch = kf(f, [(1, 82), (24, 65), (34, 18), (44, 10), (118, 12), (132, 78), (152, 0), (180, 0)]) + breath
    recoil = kf(f, [(1, 0), (73, 0), (75, -24), (80, 0), (83, 0), (85, -26), (90, 0), (93, 0), (95, -28), (100, 0), (180, 0)])
    # Hat jump lags 2 frames behind recoil!
    hat_l  = kf(f_lag, [(1, 0), (73, 0), (75, -38), (81, 0), (84, -40), (91, 0), (94, -42), (101, 0), (104, -26), (112, 0), (180, 0)])
    flash  = any(abs(f - sf) <= 1.2 for sf in (74.5, 84.5, 94.5))
    jammed = (102 <= f <= 130)
    gun_on = (f <= 146)
    step   = math.sin(f * 1.45) * 38 if (f <= 24 or f >= 152) else 0.0

    cx = 235 + recoil + (math.sin(f * 2.8) * 6 if jammed else 0)
    base_y = 495
    hip_y = base_y - 76 + crouch * 0.55

    c.stroke([(cx - 14, hip_y), (cx - 16 - step, base_y - 8)], INK, 8, closed=False)
    c.stroke([(cx + 14, hip_y), (cx + 16 + step, base_y - 8)], INK, 8, closed=False)
    c.shape(c.ell(cx - 16 - step, base_y - 6, 16, 8), BELT, INK, w=WI)
    c.shape(c.ell(cx + 16 + step, base_y - 6, 16, 8), BELT, INK, w=WI)

    t_top = hip_y - 86 + crouch * 0.3
    c.shape([(cx - 32, t_top), (cx + 32, t_top), (cx + 36, hip_y + 2), (cx - 36, hip_y + 2)], UNIF, UNIF_SH, w=WO)
    c.shape([(cx - 34, hip_y - 20), (cx + 34, hip_y - 20), (cx + 34, hip_y - 10), (cx - 34, hip_y - 10)], BELT, INK, w=WI)

    hcx, hcy = cx + 6, t_top - 66
    c.shape(c.ell(hcx, hcy, 74, 66), SKIN, SKIN_SH, rim=SKIN_RIM, w=WO)
    ex_l, ex_r = hcx - 10, hcx + 38
    ey = hcy + 8
    c.fill(c.ell(ex_l - 4, ey + 22, 13, 7), BLUSH)
    c.fill(c.ell(ex_r + 4, ey + 22, 13, 7), BLUSH)

    blink = is_blink(f11, 27, 13) and not flash and not jammed
    if flash:
        for ex in (ex_l, ex_r):
            c.stroke([(ex - 12, ey - 4), (ex + 10, ey + 1), (ex - 12, ey + 6)], INK, WI + 1, closed=False)
            c.stroke(c.ell(ex, ey, 17, 16), BRASS, 3, closed=True)
    elif blink:
        for ex in (ex_l, ex_r):
            c.stroke([(ex - 11, ey + 1), (ex + 11, ey + 1)], INK, 3, closed=False)
            c.stroke(c.ell(ex, ey, 17, 16), BRASS, 3, closed=True)
    else:
        pr = 3.2 if (jammed or f >= 128) else 4.5
        ly = -5.0 if (124 <= f <= 136) else 0.5
        for ex in (ex_l, ex_r):
            c.circle(ex, ey, 14, WHITE, WI)
            c.circle(ex + 3.5, ey + ly, pr, INK, 0)
            c.circle(ex + 5.5, ey + ly - 2, 1.8, WHITE, 0)
            c.stroke(c.ell(ex, ey, 17, 16), BRASS, 3, closed=True)
    c.stroke([(ex_l + 17, ey), (ex_r - 17, ey)], INK, 2, closed=False)

    # Expressive brows
    by = ey - 18
    if jammed or f >= 126:
        c.stroke([(ex_l - 12, by + 4), (ex_l + 10, by - 8)], INK, 4, closed=False)
        c.stroke([(ex_r + 12, by + 4), (ex_r - 10, by - 8)], INK, 4, closed=False)
    else:
        c.stroke([(ex_l - 12, by - 2), (ex_l + 10, by + 2)], INK, 4, closed=False)
        c.stroke([(ex_r + 12, by - 2), (ex_r - 10, by + 2)], INK, 4, closed=False)

    for fx, fy in [(ex_l - 8, ey + 18), (ex_r + 8, ey + 18)]:
        c.circle(fx, fy, 1.8, MUST, 0)

    # Dynamic O'Halloran mouth (no more frozen O!)
    if flash:
        o_vis = "grit_EE"
    elif jammed:
        o_vis = ["wide_A", "round_O", "grit_EE"][f11 % 3]
    elif 126 <= f <= 146:
        o_vis = "shock_O"
    elif f >= 152:
        o_vis = "round_O" if (f11 % 3 == 0) else "wide_A"
    elif f < 44:
        o_vis = "closed_M"
    else:
        o_vis = "grit_EE"
    draw_viseme_mouth(c, hcx + 14, hcy + 36, o_vis)

    dy = hcy - 10 + (f11 % 8) * 2.4
    c.shape([(hcx - 64, dy - 10), (hcx - 56, dy + 4), (hcx - 64, dy + 10), (hcx - 72, dy + 4)], SWEAT, WHITE, w=WI)
    b.draw_slouch_hat(c, hcx - 2, hcy - 48 + hat_l, sc=0.90, tilt=5 + recoil * 0.45)

    sh_y = t_top + 16
    if gun_on:
        gy = kf(f, [(1, sh_y + 42), (24, sh_y + 38), (34, sh_y + 6), (180, sh_y + 6)]) + (math.sin(f * 3.0) * 10 if jammed else 0)
        gx = cx + 42 + recoil * 0.7
        c.stroke([(cx + 24, sh_y), (gx + 52, gy + 8)], INK, 8, closed=False)
        c.stroke([(cx - 22, sh_y), (gx - 6, gy + 10)], INK, 8, closed=False)
        c.shape([(gx - 28, gy - 4), (gx + 16, gy - 6), (gx + 16, gy + 10), (gx - 28, gy + 12)], GUN_WOOD, MUST_SH, w=WI)
        c.shape([(gx + 14, gy - 10), (gx + 128, gy - 10), (gx + 128, gy + 8), (gx + 14, gy + 8)], GUN_MET, INK, w=WI)
        c.shape([(gx + 26, gy - 22), (gx + 72, gy - 22), (gx + 72, gy - 8), (gx + 26, gy - 8)], BRASS, HAT_SH, w=WI)
        if flash:
            tip = (gx + 138, gy - 1)
            st = [(tip[0] + math.cos(2*math.pi*k/12)*(46 if k%2==0 else 18),
                   tip[1] + math.sin(2*math.pi*k/12)*(36 if k%2==0 else 14)) for k in range(12)]
            c.shape(st, FLASH_ORG, None, w=WI)
            c.fill(c.ell(tip[0], tip[1], 18, 14), FLASH_YEL)
        if jammed:
            sy = gy - 24 - ((f - 102) % 12) * 5
            c.circle(gx + 125, sy, 14, SMOKE, WI)
            c.circle(gx + 136, sy - 14, 10, SMOKE, WI)
    else:
        fl = math.sin(f * 2.0) * 22
        c.stroke([(cx + 24, sh_y), (cx + 68, sh_y - 18 + fl)], INK, 8, closed=False)
        c.stroke([(cx - 24, sh_y), (cx - 62, sh_y + 12 - fl)], INK, 8, closed=False)
    return c


def draw_emu_pro(f11):
    f = f11_to_f15(f11)
    f_lag = f11_to_f15(max(1, f11 - 2))  # 2-frame staggered neck & hat follow-through!
    c = C(S)
    facing_right = (f >= 146)
    wearing_hat  = (f >= 133)

    duck  = kf(f, [(1, 0), (73, 0), (76, 132), (80, 120), (83, 0), (180, 0)])
    jump  = kf(f, [(1, 0), (83, 0), (87, 138), (92, 0), (122, 0), (130, 145), (139, 0), (180, 0)])
    bend  = kf(f, [(1, 0), (93, 0), (97, 88), (102, 0), (180, 0)])
    jump_lag = kf(f_lag, [(1, 0), (83, 0), (87, 138), (92, 0), (122, 0), (130, 145), (139, 0), (180, 0)])
    taunt = (55 <= f <= 71)
    sprint = (f <= 54) or (115 <= f <= 125) or (f >= 146)

    cx = 270
    base_y = 495 - jump
    hip_y = base_y - 122 + duck * 0.45
    step = math.sin(f * (1.8 if f >= 115 else 1.2)) * (42 if sprint else 0)

    for sgn, xo in ((-1, -22), (1, 22)):
        if jump > 40:
            c.stroke([(cx + xo, hip_y), (cx + xo + sgn*28, hip_y + 42), (cx + xo + sgn*10, hip_y + 68)], BELT, 8, closed=False)
        else:
            fx = cx + xo + sgn * step
            c.stroke([(cx + xo, hip_y), (cx + xo + sgn*step*0.4, (hip_y+base_y)*0.5), (fx, base_y - 8)], BELT, 8, closed=False)
            c.stroke([(fx, base_y - 8), (fx - 18, base_y - 2)], BELT, 5, closed=False)
            c.stroke([(fx, base_y - 8), (fx + 18, base_y - 2)], BELT, 5, closed=False)

    bx = cx + (12 if not facing_right else -12)
    by = hip_y - 44 + duck * 0.25
    body = [(bx + math.cos(2*math.pi*i/36)*82*(1.14 if i%4==0 else 0.96),
             by + math.sin(2*math.pi*i/36)*70*(1.14 if i%4==0 else 0.96)) for i in range(36)]
    c.shape(body, EMU_BODY, EMU_SH, rim=EMU_HI, w=WO)

    if taunt:
        wa = math.sin(f * 1.4) * 24
        c.shape([(bx - 64, by - 6), (bx - 126, by - 56 + wa), (bx - 110, by - 14 + wa), (bx - 64, by + 18)], EMU_BODY, EMU_SH, w=WO)

    # Neck & head with 2-frame follow-through lag on leaps!
    sgn = 1 if facing_right else -1
    nx_off = sgn * (55 if taunt else (-24 if f >= 152 else 22)) + (-sgn * bend * 0.95)
    ny_off = duck * 0.95 + bend * 0.45 + (jump - jump_lag) * 0.28
    hx_c = bx + nx_off
    hy_c = by - 148 + ny_off
    c.shape([(bx - 15, by - 42), (hx_c - 12, hy_c + 14), (hx_c + 12, hy_c + 14), (bx + 15, by - 42)], EMU_NECK, EMU_NECK_S, w=WO)
    c.shape(c.ell(hx_c, hy_c, 38, 33), EMU_NECK, EMU_NECK_S, w=WO)

    # Articulated Animated Beak (opens to squawk during taunt & chomp hat!)
    beak_dir = -1 if (not facing_right or f >= 156) else 1
    beak_open = 14.0 if (taunt and (f11 % 4 < 2)) else (16.0 if (128 <= f <= 135) else (6.0 if (102 <= f <= 114) else 0.0))
    # Upper mandible
    c.shape([(hx_c + beak_dir*18, hy_c + 2), (hx_c + beak_dir*68, hy_c + 9 - beak_open*0.45), (hx_c + beak_dir*18, hy_c + 14)], EMU_BEAK, INK, w=WI)
    # Lower mandible + pink tongue when open!
    if beak_open > 4.0:
        c.fill([(hx_c + beak_dir*18, hy_c + 12), (hx_c + beak_dir*48, hy_c + 14), (hx_c + beak_dir*18, hy_c + 20 + beak_open*0.4)], TONGUE)
    c.shape([(hx_c + beak_dir*18, hy_c + 13), (hx_c + beak_dir*62, hy_c + 16 + beak_open*0.65), (hx_c + beak_dir*18, hy_c + 23)], EMU_BEAK, INK, w=WI)

    # Expressive Smug Eye + Blink + Bullet Tracking!
    ex, ey = hx_c + beak_dir * 10, hy_c - 4
    blink = is_blink(f11, 33, 19) and not (72 <= f <= 102)
    c.circle(ex, ey, 12.5, EMU_RING, WI)
    if blink:
        c.stroke([(ex - 10, ey + 1), (ex + 10, ey + 1)], INK, 4, closed=False)
    else:
        c.circle(ex, ey, 9.0, WHITE, WI - 1)
        py_off = -3.0 if (73 <= f <= 80) else (3.0 if (84 <= f <= 90) else 0.5)
        c.circle(ex + beak_dir*2.5, ey + py_off, 4.2, INK, 0)
        c.circle(ex + beak_dir*3.5, ey + py_off - 2.0, 1.6, WHITE, 0)
        # Heavy smug lowered brow (raises slightly on Matrix bend)
        brow_y = ey - (8 if bend > 20 else 5)
        c.stroke([(ex - 13, brow_y - 1), (ex + 13, brow_y + 2)], INK, 5, closed=False)
    c.stroke([(ex - 8, ey - 14), (ex + 6, ey + 14)], SCAR, 3, closed=False)

    if wearing_hat:
        hat_lag = (jump - jump_lag) * 0.25
        b.draw_slouch_hat(c, hx_c, hy_c - 28 + hat_lag, sc=0.58, tilt=-8 + (jump - jump_lag) * 0.12)
    return c


def squash_stretch_rgba(img, sx=1.0, sy=1.0, shear_x=0.0, px=270.0, py=495.0):
    if abs(sx - 1.0) < 1e-3 and abs(sy - 1.0) < 1e-3 and abs(shear_x) < 1e-3:
        return img
    M = np.array([[sx, shear_x, px - sx * px - shear_x * py], [0.0, sy, py - sy * py]], dtype=np.float32)
    return cv2.warpAffine(img, M, (S, S), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))


def blend_over(dst, src):
    out = dst.copy()
    sa = src[:, :, 3:4].astype(np.float32) / 255.0
    da = out[:, :, 3:4].astype(np.float32) / 255.0
    inv = 1.0 - sa; oa = sa + da * inv; safe = np.maximum(oa, 1e-6)
    rgb = (src[:, :, :3].astype(np.float32) * sa + out[:, :, :3].astype(np.float32) * (da * inv)) / safe
    out[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    out[:, :, 3:4] = np.clip(oa * 255.0, 0, 255).astype(np.uint8)
    return out


def add_smear_arcs(img, cx, cy, direction="down", col=SMEAR_EMU):
    ov = np.zeros_like(img)
    if direction == "down":
        for off, th in [(-45, 7), (0, 10), (45, 7)]:
            pts = np.array([[cx + off, cy - 130], [cx + off * 0.7, cy - 40], [cx + off * 0.4, cy + 20]], np.int32)
            cv2.polylines(ov, [pts], False, col, th, cv2.LINE_AA); cv2.polylines(ov, [pts], False, INK, 2, cv2.LINE_AA)
    elif direction == "up":
        for off, th in [(-42, 7), (0, 11), (42, 7)]:
            pts = np.array([[cx + off, cy + 120], [cx + off * 0.7, cy + 35], [cx + off * 0.4, cy - 35]], np.int32)
            cv2.polylines(ov, [pts], False, col, th, cv2.LINE_AA); cv2.polylines(ov, [pts], False, INK, 2, cv2.LINE_AA)
    elif direction == "arc_left":
        for r_off, th in [(0, 14), (24, 8), (-22, 7)]:
            pts = np.array([[int(cx + math.cos(a)*(120+r_off)), int(cy - math.sin(a)*(95+r_off))] for a in np.linspace(-0.2, 1.35, 12)], np.int32)
            cv2.polylines(ov, [pts], False, col, th, cv2.LINE_AA); cv2.polylines(ov, [pts], False, INK, 2, cv2.LINE_AA)
    elif direction == "burst":
        for ang_deg in range(-150, 30, 30):
            a = math.radians(ang_deg)
            p0 = (int(cx + math.cos(a)*65), int(cy + math.sin(a)*65))
            p1 = (int(cx + math.cos(a)*115), int(cy + math.sin(a)*115))
            cv2.line(ov, p0, p1, SPARK_YEL, 5, cv2.LINE_AA); cv2.line(ov, p0, p1, INK, 2, cv2.LINE_AA)
    return blend_over(ov, img)


def pulse(f15, center, width=3.5):
    d = abs(f15 - center)
    if d >= width: return 0.0
    u = 1.0 - d / width
    return u * u * (3.0 - 2.0 * u)


def physics(role, f15):
    sx, sy, sh, smear = 1.0, 1.0, 0.0, None
    if role == "emu":
        p_ant1, p_sq1 = pulse(f15, 73.0, 2.5), pulse(f15, 76.5, 3.2)
        p_ant2, p_str2, p_lnd2 = pulse(f15, 83.0, 2.5), pulse(f15, 86.5, 3.2), pulse(f15, 90.5, 2.8)
        p_mat3 = pulse(f15, 96.5, 3.8)
        p_ant4, p_vlt4, p_lnd4 = pulse(f15, 124.0, 3.0), pulse(f15, 131.5, 4.0), pulse(f15, 138.0, 3.0)
        sx += 0.24*p_sq1 + 0.18*p_ant2 + 0.22*p_lnd2 + 0.22*p_ant4 + 0.20*p_lnd4 - 0.12*p_ant1 - 0.22*p_str2 - 0.24*p_vlt4
        sy -= 0.22*p_sq1 + 0.16*p_ant2 + 0.20*p_lnd2 + 0.18*p_ant4 + 0.18*p_lnd4 - 0.14*p_ant1 - 0.26*p_str2 - 0.28*p_vlt4
        sh += -0.22*p_mat3 - 0.18*p_vlt4
        if f15 >= 148:
            b0 = math.sin(f15 * 1.55); sx += 0.08*b0; sy -= 0.08*b0; sh += 0.12
        if 74.5 <= f15 <= 77.5: smear = "down"
        elif 84.8 <= f15 <= 87.8: smear = "up"
        elif 128.5 <= f15 <= 134.5: smear = "arc_left"
    elif role == "mer":
        p_slam, p_jam = pulse(f15, 58.0, 3.0), pulse(f15, 104.0, 3.5)
        p_steal, p_trip = pulse(f15, 133.5, 3.2), pulse(f15, 139.0, 3.5)
        sx += 0.16*p_slam + 0.22*p_trip - 0.14*p_jam - 0.16*p_steal
        sy -= 0.14*p_slam + 0.20*p_trip - 0.18*p_jam - 0.20*p_steal
        sh += -0.18*p_steal
        if f15 >= 154:
            b0 = math.sin(f15 * 1.65); sx += 0.07*b0; sy -= 0.07*b0; sh += 0.14
        if 132.5 <= f15 <= 135.5: smear = "burst"
    elif role == "oh":
        for sf in (74.0, 84.0, 94.0):
            p = pulse(f15, sf + 0.6, 2.4)
            sx += 0.15*p; sy -= 0.12*p; sh -= 0.14*p
        if 102 <= f15 <= 114: sh += math.sin(f15 * 2.8) * 0.12
        p_shk = pulse(f15, 134.0, 3.5); sx -= 0.14*p_shk; sy += 0.18*p_shk
        if f15 >= 152:
            b0 = math.sin(f15 * 1.65); sx += 0.07*b0; sy -= 0.07*b0; sh += 0.12
    return sx, sy, sh, smear


def render_role(role, draw_fn, sub):
    d = os.path.join(OUT_ROOT, sub)
    os.makedirs(d, exist_ok=True)
    prev_img = None
    for f11 in range(1, NF_11 + 1):
        f15 = f11_to_f15(f11)
        raw = draw_fn(f11).img
        sx, sy, sh, smear = physics(role, f15)
        img = squash_stretch_rgba(raw, sx=sx, sy=sy, shear_x=sh, px=270.0, py=495.0)
        if smear is not None:
            if prev_img is not None:
                ghost = prev_img.copy()
                ghost[:, :, 3] = (ghost[:, :, 3].astype(np.float32) * 0.26).astype(np.uint8)
                img = blend_over(ghost, img)
            img = add_smear_arcs(img, 270, 260, direction=smear, col=(SMEAR_EMU if role == "emu" else SMEAR_TAN))
        Image.fromarray(img, "RGBA").save(os.path.join(d, f"f_{f11:04d}.png"))
        prev_img = img


def main():
    os.makedirs(OUT_ROOT, exist_ok=True)
    render_role("mer", draw_meredith_pro, "mer_15s")
    render_role("oh",  draw_ohalloran_pro, "oh_15s")
    render_role("emu", draw_emu_pro, "emu_15s")

    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for sub in ("mer_15s", "oh_15s", "emu_15s"):
            d = os.path.join(OUT_ROOT, sub)
            for fn in sorted(os.listdir(d)):
                zf.write(os.path.join(d, fn), f"{sub}/{fn}")

    sample_f = [10, 48, 58, 82, 102, 128]
    rows = []
    for sub in ("mer_15s", "oh_15s", "emu_15s"):
        row = []
        for f11 in sample_f:
            im = Image.open(os.path.join(OUT_ROOT, sub, f"f_{f11:04d}.png")).convert("RGBA").resize((220, 220), Image.LANCZOS)
            bg = Image.new("RGBA", (220, 220), (235, 225, 205, 255))
            bg.alpha_composite(im)
            row.append(np.array(bg.convert("RGB")))
        rows.append(np.hstack(row))
    Image.fromarray(np.vstack(rows)).save(CHECK_PATH, quality=90)
    print(f"DONE PRO {NF_11}x3 -> {ZIP_PATH} ({os.path.getsize(ZIP_PATH)//1024} KB)")


if __name__ == "__main__":
    main()
