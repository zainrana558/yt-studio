"""
16:9 Landscape Pro Flipbook Generator (138 unique frames @ 12fps = 11.50s @ 24fps 'on twos'):
Builds on gen_flipbook_11s_pro.py and adds:
1. Comic Anger Vein (#) & Shouting Impact Marks on Meredith when shouting FIRE / hat stolen
2. Flying Shock Sweat Splash droplets on Meredith & O'Halloran during gun jam & hat theft
3. Smug 4-Point Sparkle Glint next to Hero Emu's scarred eye during taunt & Matrix-bend
4. 2-Frame Comic Hit-Stop on the exact hat-snatch moment (f133) for snappy cartoon punch!
"""
import math
import os
import sys
import zipfile
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import gen_flipbook_11s_pro as pro

OUT_ROOT = os.path.join(HERE, "flipbook_11s_wide_seqs")
ZIP_PATH = os.path.join(HERE, "flipbook_11s_wide_seqs.zip")
NF_11 = pro.NF_11
S = pro.S
INK = (27, 22, 32, 245)
RED = (216, 51, 47, 245)
GOLD = (255, 224, 92, 245)
SWEAT = (158, 208, 245, 235)
WHITE = (255, 255, 255, 245)


def draw_anger_vein(img, cx, cy, sc=1.0):
    ov = np.zeros_like(img)
    r = int(14 * sc)
    for sx, sy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        pts = np.array([
            [cx + sx * int(r * 0.9), cy + sy * int(r * 0.25)],
            [cx + sx * int(r * 0.35), cy + sy * int(r * 0.35)],
            [cx + sx * int(r * 0.25), cy + sy * int(r * 0.9)],
        ], np.int32)
        cv2.polylines(ov, [pts], False, INK, 6, cv2.LINE_AA)
        cv2.polylines(ov, [pts], False, RED, 3, cv2.LINE_AA)
    return pro.blend_over(img, ov)


def draw_sparkle(img, cx, cy, r=18):
    ov = np.zeros_like(img)
    pts = np.array([
        [cx, cy - r], [cx + r // 4, cy - r // 4],
        [cx + r, cy], [cx + r // 4, cy + r // 4],
        [cx, cy + r], [cx - r // 4, cy + r // 4],
        [cx - r, cy], [cx - r // 4, cy - r // 4],
    ], np.int32)
    cv2.fillPoly(ov, [pts], GOLD, cv2.LINE_AA)
    cv2.polylines(ov, [pts], True, INK, 2, cv2.LINE_AA)
    return pro.blend_over(img, ov)


def draw_sweat_splash(img, cx, cy, phase=0.0):
    ov = np.zeros_like(img)
    for ang_deg, dist in [(-145, 78), (-125, 92), (-55, 84), (-35, 72)]:
        a = math.radians(ang_deg)
        d = dist + phase * 18
        x0, y0 = int(cx + math.cos(a) * d), int(cy + math.sin(a) * d)
        x1, y1 = int(cx + math.cos(a) * (d + 16)), int(cy + math.sin(a) * (d + 16))
        cv2.line(ov, (x0, y0), (x1, y1), INK, 8, cv2.LINE_AA)
        cv2.line(ov, (x0, y0), (x1, y1), SWEAT, 4, cv2.LINE_AA)
    return pro.blend_over(img, ov)


def draw_exclaim(img, cx, cy):
    ov = np.zeros_like(img)
    pts = np.array([[cx - 6, cy - 34], [cx + 6, cy - 34], [cx + 3, cy - 6], [cx - 3, cy - 6]], np.int32)
    cv2.fillPoly(ov, [pts], GOLD, cv2.LINE_AA)
    cv2.polylines(ov, [pts], True, INK, 3, cv2.LINE_AA)
    cv2.circle(ov, (cx, cy + 6), 5, GOLD, -1, cv2.LINE_AA)
    cv2.circle(ov, (cx, cy + 6), 5, INK, 2, cv2.LINE_AA)
    return pro.blend_over(img, ov)


def render_role_wide(role, draw_fn, sub):
    d = os.path.join(OUT_ROOT, sub)
    os.makedirs(d, exist_ok=True)
    prev_img = None
    # 2-frame comic hit-stop at exact hat-snatch frame (f11=102 -> f15~133)
    HITSTOP_F = 102
    for f11 in range(1, NF_11 + 1):
        eff_f11 = HITSTOP_F if f11 == HITSTOP_F + 1 else f11
        f15 = pro.f11_to_f15(eff_f11)
        raw = draw_fn(eff_f11).img
        sx, sy, sh, smear = pro.physics(role, f15)
        img = pro.squash_stretch_rgba(raw, sx=sx, sy=sy, shear_x=sh, px=270.0, py=495.0)
        if smear is not None:
            if prev_img is not None:
                ghost = prev_img.copy()
                ghost[:, :, 3] = (ghost[:, :, 3].astype(np.float32) * 0.26).astype(np.uint8)
                img = pro.blend_over(ghost, img)
            img = pro.add_smear_arcs(img, 270, 260, direction=smear, col=(pro.SMEAR_EMU if role == "emu" else pro.SMEAR_TAN))

        # Comic accents for extra life & readability in 16:9!
        if role == "mer":
            if 58 <= f15 <= 74 or f15 >= 154:
                img = draw_anger_vein(img, 206, 208, sc=1.05 + 0.1 * math.sin(f11 * 1.4))
            if 131 <= f15 <= 140:
                img = draw_sweat_splash(img, 265, 225, phase=(f15 - 131) / 9.0)
                img = draw_exclaim(img, 275, 118)
        elif role == "oh":
            if 102 <= f15 <= 114:
                img = draw_exclaim(img, 245, 130)
            if 131 <= f15 <= 139:
                img = draw_sweat_splash(img, 240, 240, phase=(f15 - 131) / 8.0)
        elif role == "emu":
            if (58 <= f15 <= 68) or (95 <= f15 <= 104):
                r_sp = int(14 + 7 * abs(math.sin(f11 * 0.9)))
                img = draw_sparkle(img, 215, 145, r=r_sp)
            if 132 <= f15 <= 138:
                img = draw_sparkle(img, 265, 95, r=20)

        Image.fromarray(img, "RGBA").save(os.path.join(d, f"f_{f11:04d}.png"))
        prev_img = img


def main():
    os.makedirs(OUT_ROOT, exist_ok=True)
    render_role_wide("mer", pro.draw_meredith_pro, "mer_15s")
    render_role_wide("oh",  pro.draw_ohalloran_pro, "oh_15s")
    render_role_wide("emu", pro.draw_emu_pro, "emu_15s")
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for sub in ("mer_15s", "oh_15s", "emu_15s"):
            d = os.path.join(OUT_ROOT, sub)
            for fn in sorted(os.listdir(d)):
                zf.write(os.path.join(d, fn), f"{sub}/{fn}")
    print(f"DONE WIDE PRO {NF_11}x3 -> {ZIP_PATH} ({os.path.getsize(ZIP_PATH)//1024} KB)")


if __name__ == "__main__":
    main()
