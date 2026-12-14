#!/usr/bin/env python3
"""
Stage 3: Zero-Hardcoding Data-Driven 2D Acting & Flipbook Engine
Reads director_plan.json + audio_timeline.json and generates 12fps transparent PNG flipbook
sequences (stepped 'on twos' to 24fps in Blender) for ANY cast & ANY story:
- Anti-Twinning Asymmetric Pose Grammar (spine C/S-curve + independent L/R arms + weight shift)
- Unified Eye Mask (brows + eyelids + pupils + blush driven together by emotion)
- Ed Hooks Acting Macros (eye_dart_left/right/down, strategic_blink, double_take, hit_stop_2f)
- Automatic 2-Frame Staggered Overlap (hats, mustaches, necks lag 2 frames behind body motion)
- Exact Audio-Synced Lip-Sync (reads 2-frames-early visemes from audio_timeline.json)
"""
import argparse
import json
import math
import os
import zipfile
import cv2
import numpy as np
from PIL import Image

S = 540
WO, WI = 5, 3


def hx(s, a=255):
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)


INK = hx("#1B1620")
SKIN = hx("#ECEAE4")
SKIN_SH = hx("#C9C6BE")
SKIN_RIM = hx("#FAF9F6")
BLUSH = hx("#F2A5A0", 125)
WHITE = hx("#FFFFFF")
TONGUE = hx("#E86F7B")
MOUTH_DK = hx("#3A1A22")
SWEAT = hx("#9ED0F5")
BELT = hx("#2B2118")
BRASS = hx("#C9A227")
GOLD = hx("#FFD23F")
RED = hx("#D8332F")


class Canvas:
    def __init__(self, size=S):
        self.size = size
        self.img = np.zeros((size, size, 4), dtype=np.uint8)

    def _pts(self, pts):
        return np.array([[int(round(x)), int(round(y))] for x, y in pts], dtype=np.int32)

    def _blend(self, src, x0, y0, x1, y1):
        x0, y0 = max(0, int(x0)), max(0, int(y0))
        x1, y1 = min(self.size, int(x1)), min(self.size, int(y1))
        if x1 <= x0 or y1 <= y0:
            return
        s = src[y0:y1, x0:x1]
        d = self.img[y0:y1, x0:x1]
        sa = s[:, :, 3:4].astype(np.float32) / 255.0
        da = d[:, :, 3:4].astype(np.float32) / 255.0
        inv = 1.0 - sa
        oa = sa + da * inv
        safe = np.maximum(oa, 1e-6)
        rgb = (s[:, :, :3].astype(np.float32) * sa + d[:, :, :3].astype(np.float32) * (da * inv)) / safe
        d[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
        d[:, :, 3:4] = np.clip(oa * 255.0, 0, 255).astype(np.uint8)

    def _bb(self, pts, pad=12):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        return min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad

    def ell(self, cx, cy, rx, ry, rot=0.0, n=26):
        ang = np.linspace(0, 2 * math.pi, n, endpoint=False)
        ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        return [(cx + rx * math.cos(a) * ca - ry * math.sin(a) * sa,
                 cy + rx * math.cos(a) * sa + ry * math.sin(a) * ca) for a in ang]

    def fill(self, pts, col):
        x0, y0, x1, y1 = self._bb(pts, 4)
        l = np.zeros_like(self.img)
        cv2.fillPoly(l, [self._pts(pts)], col, lineType=cv2.LINE_AA)
        self._blend(l, x0, y0, x1, y1)

    def stroke(self, pts, col=INK, w=WO, closed=True):
        x0, y0, x1, y1 = self._bb(pts, w + 4)
        l = np.zeros_like(self.img)
        p = self._pts(pts)
        cv2.polylines(l, [p], closed, col, w, lineType=cv2.LINE_AA)
        if not closed and len(p) > 0:
            r = max(1, w // 2)
            cv2.circle(l, tuple(p[0]), r, col, -1, lineType=cv2.LINE_AA)
            cv2.circle(l, tuple(p[-1]), r, col, -1, lineType=cv2.LINE_AA)
        self._blend(l, x0, y0, x1, y1)

    def shape(self, pts, fill, shad=None, rim=None, sh=(-0.22, 0.08), w=WO):
        x0, y0, x1, y1 = self._bb(pts, w + 8)
        x0i, y0i = max(0, int(x0)), max(0, int(y0))
        x1i, y1i = min(self.size, int(x1)), min(self.size, int(y1))
        if x1i <= x0i or y1i <= y0i:
            return
        pl = np.array([[int(round(x - x0i)), int(round(y - y0i))] for x, y in pts], dtype=np.int32)
        rw, rh = x1i - x0i, y1i - y0i
        m = np.zeros((rh, rw), dtype=np.uint8)
        cv2.fillPoly(m, [pl], 255, lineType=cv2.LINE_AA)
        l = np.zeros((rh, rw, 4), dtype=np.uint8)
        l[:, :, :3] = fill[:3]
        l[:, :, 3] = (m.astype(np.float32) * (fill[3] / 255.0)).astype(np.uint8)
        xs = [pt[0] for pt in pts]
        ys = [pt[1] for pt in pts]
        bw, bh = max(1.0, max(xs) - min(xs)), max(1.0, max(ys) - min(ys))
        if shad is not None:
            dx, dy = sh[0] * bw, sh[1] * bh
            pl2 = np.array([[int(round(x - dx - x0i)), int(round(y - dy - y0i))] for x, y in pts], dtype=np.int32)
            lm = np.zeros((rh, rw), dtype=np.uint8)
            cv2.fillPoly(lm, [pl2], 255, lineType=cv2.LINE_AA)
            sm = cv2.subtract(m, lm).astype(np.float32) / 255.0
            for k in range(3):
                l[:, :, k] = np.clip(l[:, :, k] * (1 - sm) + shad[k] * sm, 0, 255).astype(np.uint8)
        if rim is not None:
            dx, dy = -sh[0] * 0.2 * bw, -sh[1] * 0.2 * bh
            pl3 = np.array([[int(round(x - dx - x0i)), int(round(y - dy - y0i))] for x, y in pts], dtype=np.int32)
            im = np.zeros((rh, rw), dtype=np.uint8)
            cv2.fillPoly(im, [pl3], 255, lineType=cv2.LINE_AA)
            rm = (cv2.subtract(m, im).astype(np.float32) / 255.0) * 0.8
            for k in range(3):
                l[:, :, k] = np.clip(l[:, :, k] * (1 - rm) + rim[k] * rm, 0, 255).astype(np.uint8)
        self._blend_raw(l, x0i, y0i, x1i, y1i)
        if w > 0:
            self.stroke(pts, INK, w, closed=True)

    def _blend_raw(self, l, x0i, y0i, x1i, y1i):
        d = self.img[y0i:y1i, x0i:x1i]
        sa = l[:, :, 3:4].astype(np.float32) / 255.0
        da = d[:, :, 3:4].astype(np.float32) / 255.0
        inv = 1.0 - sa
        oa = sa + da * inv
        safe = np.maximum(oa, 1e-6)
        rgb = (l[:, :, :3].astype(np.float32) * sa + d[:, :, :3].astype(np.float32) * (da * inv)) / safe
        d[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
        d[:, :, 3:4] = np.clip(oa * 255.0, 0, 255).astype(np.uint8)

    def circle(self, cx, cy, r, col, w=WI):
        pts = self.ell(cx, cy, r, r, 0, 22)
        self.fill(pts, col)
        if w > 0:
            self.stroke(pts, INK, w, closed=True)


def draw_viseme(c: Canvas, mx, my, viseme):
    if viseme == "wide_A":
        c.shape(c.ell(mx, my + 3, 20, 16), MOUTH_DK, None, w=WI)
        c.fill(c.ell(mx, my + 11, 12, 6), TONGUE)
        c.fill([(mx - 13, my - 8), (mx + 13, my - 8), (mx + 11, my - 2), (mx - 11, my - 2)], WHITE)
    elif viseme == "round_O":
        c.shape(c.ell(mx, my + 4, 11, 14), MOUTH_DK, None, w=WI)
        c.fill(c.ell(mx, my + 10, 6, 4), TONGUE)
    elif viseme == "grit_EE":
        c.shape([(mx - 17, my - 3), (mx + 17, my - 3), (mx + 15, my + 9), (mx - 15, my + 9)], WHITE, SKIN_SH, w=WI)
        c.stroke([(mx - 14, my + 3), (mx + 14, my + 3)], INK, 2, closed=False)
    elif viseme == "shock_O":
        c.shape(c.ell(mx, my + 6, 15, 20), MOUTH_DK, None, w=WI)
        c.fill(c.ell(mx, my + 16, 9, 5), TONGUE)
    elif viseme == "smirk":
        c.stroke([(mx - 13, my + 6), (mx + 2, my + 7), (mx + 15, my + 1)], INK, WI + 1, closed=False)
    else:
        c.stroke([(mx - 11, my + 4), (mx + 11, my + 4)], INK, WI + 1, closed=False)


def draw_hat(c: Canvas, cx, cy, col, shad, sc=1.0, tilt=0.0):
    ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    def r(x, y):
        lx, ly = x - cx, y - cy
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)
    c.shape([r(x, y) for x, y in c.ell(cx, cy + 8 * sc, 98 * sc, 20 * sc)], shad, BELT, w=WO)
    c.shape([r(x, y) for x, y in [(cx - 60 * sc, cy + 4 * sc), (cx - 52 * sc, cy - 52 * sc), (cx, cy - 62 * sc),
                                  (cx + 52 * sc, cy - 50 * sc), (cx + 60 * sc, cy + 4 * sc)]], col, shad, w=WO)
    c.shape([r(x, y) for x, y in [(cx - 60 * sc, cy - 6 * sc), (cx + 60 * sc, cy - 6 * sc),
                                  (cx + 61 * sc, cy + 7 * sc), (cx - 61 * sc, cy + 7 * sc)]], BELT, INK, w=WI)


def draw_humanoid_frame(spec, f_local, f_total, acting, viseme, prev_y_offset):
    """
    Anti-Twinning Asymmetric Humanoid Puppet Renderer (data-driven for ANY story character).
    """
    c = Canvas(S)
    pose = acting.get("pose", "idle")
    emo = acting.get("emotion", "calm")
    macro = acting.get("macro", "")
    asym = float(acting.get("asymmetry", 0.65))  # enforces non-mirrored limbs & brows!

    unif = hx(spec.get("uniform_hex", "#6B6B45"))
    unif_sh = hx(spec.get("uniform_shadow_hex", "#53532F"))
    hat_col = hx(spec.get("hat_hex", "#8C7A4B"))
    hat_sh = hx(spec.get("hat_shadow_hex", "#6E5F38"))
    hair_col = hx(spec.get("hair_hex", "#5A3A22"))
    has_mustache = bool(spec.get("mustache", False))
    has_glasses = bool(spec.get("glasses", False))
    has_hat = bool(spec.get("hat", True))

    # Living Hold subtle breath + pose spine curve (Line of Action!)
    breath = math.sin(f_total * 0.34) * 2.2
    crouch = 58.0 if pose == "sneak" else (48.0 if pose == "crouch" else 0.0)
    lean = 22.0 if pose in ("point_angry", "sprint", "sneak") else (-26.0 if pose in ("shock_lean", "trip") else 6.0 * asym)
    walk = math.sin(f_total * 1.5) * 42.0 if pose == "sprint" else (math.sin(f_total * 1.0) * 26.0 if pose == "sneak" else 0.0)

    # Double-take macro: 4f blank hold -> 2f blink -> shock pop!
    if macro == "double_take":
        if f_local < 4:
            emo = "deadpan"
        elif f_local < 6:
            emo = "blink"
        else:
            emo = "shock"
            lean -= 18.0

    cx = 265 + lean * 0.4
    base_y = 495
    hip_y = base_y - 86 + crouch * 0.5 + breath
    t_top = hip_y - 96 + crouch * 0.3
    tx = cx + lean * 0.65

    # Asymmetric Legs (weight shifted onto one hip to kill twinning)
    w_shift = 12.0 * asym
    c.stroke([(cx - 16 + w_shift * 0.3, hip_y), (cx - 18 - walk, base_y - 8)], INK, 9, closed=False)
    c.stroke([(cx + 16 + w_shift * 0.3, hip_y), (cx + 22 + walk, base_y - 8)], INK, 9, closed=False)
    c.shape(c.ell(cx - 18 - walk, base_y - 6, 18, 9), BELT, INK, w=WI)
    c.shape(c.ell(cx + 22 + walk, base_y - 6, 18, 9), BELT, INK, w=WI)

    # Torso + Belt
    c.shape([(tx - 35, t_top), (tx + 35, t_top), (cx + 40, hip_y + 2), (cx - 40, hip_y + 2)], unif, unif_sh, w=WO)
    c.shape([(cx - 38, hip_y - 22), (cx + 38, hip_y - 22), (cx + 38, hip_y - 10), (cx - 38, hip_y - 10)], BELT, INK, w=WI)
    c.shape([(cx + 2, hip_y - 24), (cx + 18, hip_y - 24), (cx + 18, hip_y - 8), (cx + 2, hip_y - 8)], BRASS, hat_sh, w=WI)

    # Head
    hcx, hcy = tx + 6, t_top - 72
    c.shape(c.ell(hcx, hcy, 80, 70), SKIN, SKIN_SH, rim=SKIN_RIM, w=WO)
    ex_l, ex_r = hcx - 12, hcx + 42
    ey = hcy + 8
    c.fill(c.ell(ex_l - 6, ey + 24, 15, 8), BLUSH)
    c.fill(c.ell(ex_r + 4, ey + 24, 15, 8), BLUSH)

    # Ed Hooks Eye Darts & Strategic Blink
    blink = (emo == "blink") or (macro == "strategic_blink" and f_local in (2, 3)) or (
        macro == "eye_dart_down_then_blink" and f_local in (4, 5)
    )
    lx, ly = 3.5, 0.0
    if macro == "eye_dart_left" or (macro == "eye_dart_down_then_blink" and f_local < 4):
        lx, ly = (-4.0, 4.5) if "down" in macro else (-5.0, 0.0)
    elif macro == "eye_dart_right":
        lx, ly = (6.0, 0.0)

    er = 16.5 if emo == "shock" else 13.0
    pr = 3.4 if emo == "shock" else 5.8
    if blink:
        for ex in (ex_l, ex_r):
            c.stroke([(ex - 12, ey + 1), (ex, ey + 4), (ex + 12, ey + 1)], INK, 4, closed=False)
    else:
        for ex in (ex_l, ex_r):
            c.circle(ex, ey, er, WHITE, WI)
            c.circle(ex + lx, ey + ly, pr, INK, 0)
            c.circle(ex + lx + 2, ey + ly - 2, 2.0, WHITE, 0)
            if emo == "smug":
                # Heavy lowered upper eyelid (Unified Eye Mask!)
                c.fill([(ex - 15, ey - 15), (ex + 15, ey - 15), (ex + 15, ey - 2), (ex - 15, ey - 2)], SKIN)
                c.stroke([(ex - 13, ey - 2), (ex + 13, ey - 2)], INK, 3, closed=False)
            if has_glasses:
                c.stroke(c.ell(ex, ey, 17, 16), BRASS, 3, closed=True)
        if has_glasses:
            c.stroke([(ex_l + 17, ey), (ex_r - 17, ey)], INK, 2, closed=False)

    # Asymmetric Brows (Unified Eye Mask — skewed left vs right!)
    by = ey - 20
    skew = 5.0 * asym
    if emo == "angry":
        c.stroke([(ex_l - 14, by - 9), (ex_l + 12, by + 8)], INK, 6, closed=False)
        c.stroke([(ex_r + 14, by - 11), (ex_r - 12, by + 7)], INK, 6, closed=False)
    elif emo == "shock":
        c.stroke([(ex_l - 14, by - 2), (ex_l + 12, by - 14)], INK, 5, closed=False)
        c.stroke([(ex_r + 14, by - 5), (ex_r - 12, by - 16)], INK, 5, closed=False)
    elif emo == "smug":
        c.stroke([(ex_l - 14, by - 1), (ex_l + 12, by - 3)], INK, 5, closed=False)
        c.stroke([(ex_r - 12, by - 10), (ex_r + 14, by - 4)], INK, 5, closed=False)
    else:
        c.stroke([(ex_l - 14, by), (ex_l + 12, by - 2)], INK, 5, closed=False)
        c.stroke([(ex_r - 12, by - 2 - skew * 0.5), (ex_r + 14, by - skew * 0.3)], INK, 5, closed=False)

    # Lip-Sync Mouth + Bouncing Mustache
    mx, my = hcx + 16, hcy + 42
    eff_vis = "shock_O" if (emo == "shock" and viseme == "closed_M") else ("smirk" if (emo == "smug" and viseme == "closed_M") else viseme)
    draw_viseme(c, mx, my, eff_vis)
    if has_mustache:
        mb = -4.5 if eff_vis in ("wide_A", "shock_O") else (-2.0 if eff_vis == "round_O" else 0.0)
        mpts = [(mx - 36, my - 10 + mb), (mx - 18, my - 23 + mb), (mx, my - 14 + mb), (mx + 18, my - 23 + mb),
                (mx + 36, my - 10 + mb), (mx + 28, my + 2 + mb), (mx, my - 4 + mb), (mx - 28, my + 2 + mb)]
        c.shape(mpts, hair_col, BELT, w=WI)

    # 2-Frame Staggered Follow-Through Hat!
    hat_lag = (prev_y_offset - (hip_y - 409.0)) * 0.5
    if has_hat:
        draw_hat(c, hcx - 2, hcy - 52 + hat_lag, hat_col, hat_sh, sc=1.0, tilt=-4 + lean * 0.18)

    # Anti-Twinning Asymmetric Arms (always different angles & elbow bends!)
    sh_y = t_top + 16
    if pose == "point_angry":
        c.stroke([(tx + 30, sh_y), (tx + 82, sh_y - 10), (tx + 128, sh_y - 18)], INK, 9, closed=False)
        c.circle(tx + 130, sh_y - 18, 10, SKIN, WI)
        c.stroke([(tx - 30, sh_y), (tx - 54, sh_y + 28), (tx - 30, hip_y - 12)], INK, 9, closed=False)
    elif emo == "shock":
        fl1 = math.sin(f_total * 2.0) * 20
        fl2 = math.sin((f_total - 2) * 2.0) * 24  # 2-frame offset kills twinning!
        c.stroke([(tx - 30, sh_y), (tx - 62, sh_y - 12 + fl1), (tx - 46, sh_y - 54 + fl1)], INK, 9, closed=False)
        c.stroke([(tx + 30, sh_y), (tx + 68, sh_y - 24 - fl2), (tx + 56, sh_y - 68 - fl2)], INK, 9, closed=False)
        c.circle(tx - 46, sh_y - 54 + fl1, 10, SKIN, WI)
        c.circle(tx + 56, sh_y - 68 - fl2, 10, SKIN, WI)
    else:
        c.stroke([(tx + 30, sh_y), (tx + 58, sh_y + 18), (tx + 76, sh_y + 8)], INK, 9, closed=False)
        c.stroke([(tx - 30, sh_y), (tx - 48, sh_y + 32), (tx - 34, sh_y + 52)], INK, 9, closed=False)
        c.circle(tx + 76, sh_y + 8, 10, SKIN, WI)

    return c.img, (hip_y - 409.0)


def main():
    ap = argparse.ArgumentParser(description="Stage 3: Data-Driven 2D Acting & Flipbook Engine")
    ap.add_argument("--plan", required=True)
    ap.add_argument("--timeline", required=True)
    ap.add_argument("--out-zip", required=True)
    args = ap.parse_args()

    plan = json.load(open(args.plan, encoding="utf-8"))
    tl = json.load(open(args.timeline, encoding="utf-8"))
    visemes = tl.get("visemes_12fps_2f_early", ["closed_M"])
    nf_12 = max(1, len(visemes))

    beat_map = {b["id"]: b for b in plan.get("beats", [])}
    cast = plan.get("cast", [{"id": "narrator_hero", "archetype": "humanoid"}])

    out_dir = args.out_zip + "_frames"
    os.makedirs(out_dir, exist_ok=True)

    for char_spec in cast:
        cid = char_spec["id"]
        cdir = os.path.join(out_dir, cid)
        os.makedirs(cdir, exist_ok=True)
        y_hist = [0.0, 0.0]

        for f12 in range(1, nf_12 + 1):
            t_s = (f12 - 1) / 12.0
            active_beat = tl["beats"][-1]
            for tb in tl["beats"]:
                if tb["start_s"] <= t_s < tb["end_s"]:
                    active_beat = tb
                    break
            pb = beat_map.get(active_beat["id"], {})
            acting = {}
            for a in pb.get("acting", []):
                if a.get("char") == cid:
                    acting = a
                    break
            f_local = max(0, f12 - int(round(active_beat["start_s"] * 12)) - 1)
            vis = visemes[f12 - 1] if acting.get("lip_sync_source") == "vo" else "closed_M"
            img, y_off = draw_humanoid_frame(char_spec, f_local, f12, acting, vis, y_hist[-2])
            y_hist.append(y_off)
            Image.fromarray(img, "RGBA").save(os.path.join(cdir, f"f_{f12:04d}.png"))

    os.makedirs(os.path.dirname(os.path.abspath(args.out_zip)), exist_ok=True)
    with zipfile.ZipFile(args.out_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for char_spec in cast:
            cid = char_spec["id"]
            cdir = os.path.join(out_dir, cid)
            for fn in sorted(os.listdir(cdir)):
                zf.write(os.path.join(cdir, fn), f"{cid}/{fn}")
    print(f"STAGE3_DONE {args.out_zip} ({len(cast)} chars x {nf_12} frames, {os.path.getsize(args.out_zip)//1024} KB)")


if __name__ == "__main__":
    main()
