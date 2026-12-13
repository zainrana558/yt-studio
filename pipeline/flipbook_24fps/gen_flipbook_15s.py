"""
15-Second (180 unique frames @ 12fps = 'on twos' at 24fps) High-Motion Flipbook Short Film!
ZERO LOOPS. Constant physical character acting from f1 (0.0s) to f180 (15.0s):
- f1..38   (0.0-3.2s): Meredith & O'Halloran tiptoe-sneak behind sandbags, heave Lewis gun onto wall!
- f39..72  (3.2-6.0s): Hero Scar Emu marches in, leans neck forward tauntingly & waves wing; Meredith points shouting FIRE!
- f73..114 (6.0-9.5s): O'Halloran fires 3 bursts (f74, f84, f94) with full recoil + hat jump;
                       Emu ducks flat (f76), leaps high (f86), Matrix-bends backward (f96);
                       f102 gun JAMS (smoke puff!), O'Halloran frantically shakes gun!
- f115..150(9.5-12.5s): Emu sprints & leaps OVER sandbags, snatches Meredith's hat mid-air (f133)!
                        Meredith & O'Halloran flail & trip backward in chaos!
- f151..180(12.5-15.0s): Emu wearing stolen hat sprints off-screen right glancing back smugly;
                         hatless Meredith & O'Halloran scramble up & chase frantically after it!
"""
import math
import os
import zipfile
import numpy as np
import cv2
from PIL import Image, ImageDraw

OUT_ROOT   = r"C:\Users\PMYLS\.gemini\antigravity\brain\574166a2-8b19-424e-9e36-00ce6b2aefda\scratch\yt_forge\flipbook_15s_seqs"
ZIP_PATH   = r"C:\Users\PMYLS\.gemini\antigravity\brain\574166a2-8b19-424e-9e36-00ce6b2aefda\scratch\yt_forge\flipbook_15s_seqs.zip"
CHECK_PATH = r"C:\Users\PMYLS\.gemini\antigravity\brain\574166a2-8b19-424e-9e36-00ce6b2aefda\scratch\yt_forge\flipbook_15s_poses_check.jpg"

NF = 180  # 180 unique drawings @ 12 fps = 15.0 seconds!
S = 540
WO = 5
WI = 3

def hx(s, a=255):
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)

INK        = hx("#1B1620")
SKIN       = hx("#ECEAE4")
SKIN_SH    = hx("#C9C6BE")
SKIN_RIM   = hx("#FAF9F6")
BLUSH      = hx("#F2A5A0", 125)
WHITE      = hx("#FFFFFF")
TONGUE     = hx("#E86F7B")
MOUTH_DK   = hx("#3A1A22")
MUST       = hx("#5A3A22")
MUST_SH    = hx("#3F2715")
SWEAT      = hx("#9ED0F5")
UNIF       = hx("#6B6B45")
UNIF_SH    = hx("#53532F")
BELT       = hx("#2B2118")
BRASS      = hx("#C9A227")
GOLD       = hx("#FFD23F")
HAT        = hx("#8C7A4B")
HAT_SH     = hx("#6E5F38")
HAT_BAND   = hx("#3A3020")
GUN_MET    = hx("#383C44")
GUN_WOOD   = hx("#6E4423")
FLASH_ORG  = hx("#FF7B24")
FLASH_YEL  = hx("#FFE45E")
SMOKE      = hx("#D8D4CC", 200)
RED        = hx("#D8332F")

EMU_BODY   = hx("#6B4A32")
EMU_SH     = hx("#4A3222")
EMU_HI     = hx("#8A6644")
EMU_NECK   = hx("#8C6A4E")
EMU_NECK_S = hx("#6B4E37")
EMU_BEAK   = hx("#3A2A1E")
EMU_RING   = hx("#E8A33D")
SCAR       = hx("#D9C8B8")


def lerp(a, b, t):
    t = max(0.0, min(1.0, t))
    t = t * t * (3.0 - 2.0 * t)
    return a + (b - a) * t

def kf(f, keys):
    if f <= keys[0][0]: return keys[0][1]
    for i in range(len(keys) - 1):
        f0, v0 = keys[i]; f1, v1 = keys[i + 1]
        if f0 <= f <= f1:
            return lerp(v0, v1, (f - f0) / max(1e-6, f1 - f0))
    return keys[-1][1]


class C:
    def __init__(self, size=S):
        self.size = size
        self.img = np.zeros((size, size, 4), dtype=np.uint8)

    def _blend(self, src, x0, y0, x1, y1):
        x0, y0 = max(0, int(x0)), max(0, int(y0))
        x1, y1 = min(self.size, int(x1)), min(self.size, int(y1))
        if x1 <= x0 or y1 <= y0: return
        s = src[y0:y1, x0:x1]; d = self.img[y0:y1, x0:x1]
        sa = s[:, :, 3:4].astype(np.float32) * (1.0 / 255.0)
        da = d[:, :, 3:4].astype(np.float32) * (1.0 / 255.0)
        inv = 1.0 - sa; oa = sa + da * inv; safe = np.maximum(oa, 1e-6)
        rgb = (s[:, :, :3].astype(np.float32)*sa + d[:, :, :3].astype(np.float32)*(da*inv)) / safe
        d[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
        d[:, :, 3:4] = np.clip(oa * 255.0, 0, 255).astype(np.uint8)

    def _pts(self, pts):
        return np.array([[int(round(x)), int(round(y))] for x, y in pts], dtype=np.int32)

    def _bb(self, pts, pad=12):
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        return min(xs)-pad, min(ys)-pad, max(xs)+pad, max(ys)+pad

    def ell(self, cx, cy, rx, ry, rot=0.0, n=28):
        ang = np.linspace(0, 2*math.pi, n, endpoint=False)
        ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        return [(cx + rx*math.cos(a)*ca - ry*math.sin(a)*sa,
                 cy + rx*math.cos(a)*sa + ry*math.sin(a)*ca) for a in ang]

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
        if x1i <= x0i or y1i <= y0i: return
        pl = np.array([[int(round(x - x0i)), int(round(y - y0i))] for x, y in pts], dtype=np.int32)
        rw, rh = x1i - x0i, y1i - y0i
        m = np.zeros((rh, rw), dtype=np.uint8)
        cv2.fillPoly(m, [pl], 255, lineType=cv2.LINE_AA)
        l = np.zeros((rh, rw, 4), dtype=np.uint8)
        l[:, :, 0] = fill[0]; l[:, :, 1] = fill[1]; l[:, :, 2] = fill[2]
        l[:, :, 3] = (m.astype(np.float32) * (fill[3] / 255.0)).astype(np.uint8)
        xs = [pt[0] for pt in pts]; ys = [pt[1] for pt in pts]
        bw, bh = max(1.0, max(xs)-min(xs)), max(1.0, max(ys)-min(ys))
        if shad is not None:
            dx, dy = sh[0]*bw, sh[1]*bh
            pl2 = np.array([[int(round(x - dx - x0i)), int(round(y - dy - y0i))] for x, y in pts], dtype=np.int32)
            lm = np.zeros((rh, rw), dtype=np.uint8); cv2.fillPoly(lm, [pl2], 255, lineType=cv2.LINE_AA)
            sm = cv2.subtract(m, lm).astype(np.float32) / 255.0
            for k in range(3): l[:, :, k] = np.clip(l[:, :, k]*(1-sm) + shad[k]*sm, 0, 255).astype(np.uint8)
        if rim is not None:
            dx, dy = -sh[0]*0.2*bw, -sh[1]*0.2*bh
            pl3 = np.array([[int(round(x - dx - x0i)), int(round(y - dy - y0i))] for x, y in pts], dtype=np.int32)
            im = np.zeros((rh, rw), dtype=np.uint8); cv2.fillPoly(im, [pl3], 255, lineType=cv2.LINE_AA)
            rm = (cv2.subtract(m, im).astype(np.float32) / 255.0) * 0.8
            for k in range(3): l[:, :, k] = np.clip(l[:, :, k]*(1-rm) + rim[k]*rm, 0, 255).astype(np.uint8)
        d = self.img[y0i:y1i, x0i:x1i]
        sa = l[:, :, 3:4].astype(np.float32) * (1.0 / 255.0)
        da = d[:, :, 3:4].astype(np.float32) * (1.0 / 255.0)
        inv = 1.0 - sa; oa = sa + da * inv; safe = np.maximum(oa, 1e-6)
        rgb = (l[:, :, :3].astype(np.float32)*sa + d[:, :, :3].astype(np.float32)*(da*inv)) / safe
        d[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
        d[:, :, 3:4] = np.clip(oa * 255.0, 0, 255).astype(np.uint8)
        if w > 0: self.stroke(pts, INK, w, closed=True)

    def circle(self, cx, cy, r, col, w=WI):
        pts = self.ell(cx, cy, r, r, 0, 22)
        self.fill(pts, col)
        if w > 0: self.stroke(pts, INK, w, closed=True)

    def save(self, path):
        Image.fromarray(self.img, "RGBA").save(path)


def draw_slouch_hat(c: C, cx, cy, sc=1.0, tilt=0.0):
    ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    def r(x, y): lx, ly = x-cx, y-cy; return (cx+lx*ca-ly*sa, cy+lx*sa+ly*ca)
    c.shape([r(x, y) for x, y in c.ell(cx, cy + 8*sc, 102*sc, 21*sc)], HAT_SH, HAT_BAND, w=WO)
    c.shape([r(x, y) for x, y in [(cx-64*sc, cy+4*sc), (cx-56*sc, cy-54*sc), (cx, cy-64*sc), (cx+56*sc, cy-52*sc), (cx+64*sc, cy+4*sc)]], HAT, HAT_SH, w=WO)
    c.shape([r(x, y) for x, y in [(cx-64*sc, cy-6*sc), (cx+64*sc, cy-6*sc), (cx+65*sc, cy+8*sc), (cx-65*sc, cy+8*sc)]], HAT_BAND, INK, w=WI)
    c.shape([r(x, y) for x, y in [(cx-54*sc, cy+4*sc), (cx-86*sc, cy-16*sc), (cx-76*sc, cy-50*sc), (cx-52*sc, cy-32*sc)]], HAT, HAT_SH, w=WO)
    bx, by = r(cx-68*sc, cy-22*sc)
    c.circle(bx, by, 5.5*sc, BRASS, WI)


def draw_meredith_15s(f):
    """
    Major Meredith's full 180-frame continuous physical performance:
    - f1..38:   tiptoe-sneaking hunched low, peering over sandbags
    - f39..72:  rises angrily, slams hat down, points right shouting FIRE!!
    - f73..101: pumps fist watching shots, then jaws drops as Emu dodges!
    - f102..114: grabs head in panic when gun jams!
    - f115..150: Emu leaps over & steals his hat at f133 -> Meredith trips backward flailing!
    - f151..180: scrambles up hatless & sprints right waving arms frantically!
    """
    c = C(S)
    crouch = kf(f, [(1, 88), (22, 72), (38, 65), (48, 0), (62, -10), (72, 0),
                    (114, 0), (132, -12), (138, 65), (148, 55), (156, 0), (180, 0)])
    lean   = kf(f, [(1, 24), (38, 18), (58, 28), (72, 24), (102, -16), (133, -38), (144, -46), (156, 32), (180, 36)])
    walk   = 1.0 if (f <= 24) else (2.4 if f >= 154 else 0.0)
    has_hat = (f < 133)
    hat_lift = kf(f, [(1, 0), (54, 0), (58, 10), (62, 0), (102, 0), (106, -26), (114, -4), (132, -18), (133, -18)])
    shouting = (60 <= f <= 72) or (134 <= f <= 148) or (156 <= f <= 178)
    panic    = (f >= 102)
    angry    = (46 <= f <= 95)

    cx = 260 + lean * 0.4
    base_y = 495
    hip_y = base_y - 88 + crouch * 0.55
    step = math.sin(f * 1.15) * 34 * (1.0 if walk > 0 else 0.0)
    if f >= 154:
        step = math.sin(f * 1.65) * 48  # frantic full sprint!

    # Bent animated legs
    knee_x = cx + 22 + crouch * 0.25
    if 136 <= f <= 150:
        # Tripped backward — legs kicked up!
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

    er = 16 if panic else 13
    pr = 3.8 if panic else 6.0
    for ex in (ex_l, ex_r):
        c.circle(ex, ey, er, WHITE, WI)
        c.circle(ex + 4, ey + 1, pr, INK, 0)
        c.circle(ex + 6, ey - 2, 2.0, WHITE, 0)

    # Brows
    by = ey - 20
    if angry:
        c.stroke([(ex_l - 14, by - 9), (ex_l + 12, by + 8)], INK, 6, closed=False)
        c.stroke([(ex_r + 14, by - 9), (ex_r - 12, by + 8)], INK, 6, closed=False)
    elif panic:
        c.stroke([(ex_l - 14, by + 5), (ex_l + 12, by - 10)], INK, 5, closed=False)
        c.stroke([(ex_r + 14, by + 5), (ex_r - 12, by - 10)], INK, 5, closed=False)
    else:
        c.stroke([(ex_l - 14, by), (ex_l + 12, by - 2)], INK, 5, closed=False)
        c.stroke([(ex_r - 12, by - 2), (ex_r + 14, by)], INK, 5, closed=False)

    # Mouth + Mustache
    mx, my = hcx + 16, hcy + 42
    if shouting:
        c.shape(c.ell(mx, my + 2, 18, 15), MOUTH_DK, None, w=WI)
        c.fill(c.ell(mx, my + 10, 12, 6), TONGUE)
    elif panic:
        c.shape(c.ell(mx, my + 2, 11, 13), MOUTH_DK, None, w=WI)
    else:
        c.stroke([(mx - 12, my + 4), (mx + 12, my + 4)], INK, WI, closed=False)

    mpts = [(mx - 38, my - 10), (mx - 20, my - 24), (mx, my - 14), (mx + 20, my - 24), (mx + 38, my - 10),
            (mx + 30, my + 2), (mx, my - 4), (mx - 30, my + 2)]
    c.shape(mpts, MUST, MUST_SH, w=WI)

    # Sweat drops when panicked / chased!
    if panic:
        dy = hcy - 12 + (f % 10) * 2.2
        c.shape([(hcx - 72, dy - 12), (hcx - 64, dy + 4), (hcx - 72, dy + 12), (hcx - 80, dy + 4)], SWEAT, WHITE, w=WI)

    if has_hat:
        draw_slouch_hat(c, hcx - 2, hcy - 52 + hat_lift, sc=1.02, tilt=-4 + lean*0.15)
    else:
        # Messy ruffled hair tufts once hat is stolen!
        for dx, dy in [(-24, -68), (0, -76), (26, -66)]:
            c.stroke([(hcx + dx, hcy + dy + 8), (hcx + dx + 8, hcy + dy - 18)], MUST, 5, closed=False)

    # Expressive articulated arms!
    sh_y = t_top + 16
    if 58 <= f <= 95:
        # Pointing aggressively right shouting FIRE!
        c.stroke([(tx + 30, sh_y), (tx + 78, sh_y - 12), (tx + 126, sh_y - 18)], INK, 9, closed=False)
        c.circle(tx + 128, sh_y - 18, 10, SKIN, WI)
        c.stroke([(tx - 30, sh_y), (tx - 54, sh_y + 28), (tx - 32, hip_y - 14)], INK, 9, closed=False)
    elif 102 <= f <= 150:
        # Flailing hands up in panic / grabbing hatless head!
        fl = math.sin(f * 2.2) * 24
        c.stroke([(tx - 30, sh_y), (tx - 64, sh_y - 18 + fl), (tx - 48, sh_y - 62 + fl)], INK, 9, closed=False)
        c.stroke([(tx + 30, sh_y), (tx + 68, sh_y - 18 - fl), (tx + 54, sh_y - 62 - fl)], INK, 9, closed=False)
        c.circle(tx - 48, sh_y - 62 + fl, 10, SKIN, WI)
        c.circle(tx + 54, sh_y - 62 - fl, 10, SKIN, WI)
    elif f >= 151:
        # Frantic chase waving arms forward!
        fl = math.sin(f * 1.9) * 26
        c.stroke([(tx + 30, sh_y), (tx + 74, sh_y - 22 + fl), (tx + 112, sh_y - 44 + fl)], INK, 9, closed=False)
        c.stroke([(tx - 30, sh_y), (tx - 68, sh_y + 18 - fl), (tx - 96, sh_y - 6 - fl)], INK, 9, closed=False)
        c.circle(tx + 112, sh_y - 44 + fl, 10, SKIN, WI)
        c.circle(tx - 96, sh_y - 6 - fl, 10, SKIN, WI)
    else:
        # Sneaking arms bent low
        c.stroke([(tx + 30, sh_y), (tx + 54, sh_y + 22), (tx + 72, sh_y + 14)], INK, 9, closed=False)
        c.stroke([(tx - 30, sh_y), (tx - 48, sh_y + 30), (tx - 34, sh_y + 52)], INK, 9, closed=False)
        c.circle(tx + 72, sh_y + 14, 10, SKIN, WI)
    return c


def draw_ohalloran_15s(f):
    """
    Gunner O'Halloran (short, round glasses, freckles) full 180-frame performance:
    - f1..38:   sneaks in hauling the chunky Lewis gun & heaves it up onto sandbags!
    - f39..72:  aims nervously behind gun
    - f73..101: FIRES 3 rapid bursts (f74, f84, f94) with violent recoil, muzzle flash & hat pop!
    - f102..114: gun JAMS (smoke puff!), O'Halloran frantically shakes & whacks gun!
    - f115..150: ducks & flails as Emu leaps overhead!
    - f151..180: scrambles up & chases right after Meredith!
    """
    c = C(S)
    crouch = kf(f, [(1, 82), (24, 65), (34, 18), (44, 10), (118, 12), (132, 78), (152, 0), (180, 0)])
    recoil = kf(f, [(1, 0), (73, 0), (75, -24), (80, 0), (83, 0), (85, -26), (90, 0), (93, 0), (95, -28), (100, 0), (180, 0)])
    hat_l  = kf(f, [(1, 0), (73, 0), (75, -34), (81, 0), (84, -36), (91, 0), (94, -38), (101, 0), (104, -22), (112, 0), (180, 0)])
    flash  = (f in (74, 75, 84, 85, 94, 95))
    jammed = (102 <= f <= 130)
    gun_on = (f <= 146)
    step   = math.sin(f * 1.45) * 38 if (f <= 24 or f >= 152) else 0.0

    cx = 235 + recoil + (math.sin(f * 2.8) * 6 if jammed else 0)
    base_y = 495
    hip_y = base_y - 76 + crouch * 0.55

    # Short legs
    c.stroke([(cx - 14, hip_y), (cx - 16 - step, base_y - 8)], INK, 8, closed=False)
    c.stroke([(cx + 14, hip_y), (cx + 16 + step, base_y - 8)], INK, 8, closed=False)
    c.shape(c.ell(cx - 16 - step, base_y - 6, 16, 8), BELT, INK, w=WI)
    c.shape(c.ell(cx + 16 + step, base_y - 6, 16, 8), BELT, INK, w=WI)

    # Torso
    t_top = hip_y - 86 + crouch * 0.3
    c.shape([(cx - 32, t_top), (cx + 32, t_top), (cx + 36, hip_y + 2), (cx - 36, hip_y + 2)], UNIF, UNIF_SH, w=WO)
    c.shape([(cx - 34, hip_y - 20), (cx + 34, hip_y - 20), (cx + 34, hip_y - 10), (cx - 34, hip_y - 10)], BELT, INK, w=WI)

    # Head + round glasses + freckles!
    hcx, hcy = cx + 6, t_top - 66
    c.shape(c.ell(hcx, hcy, 74, 66), SKIN, SKIN_SH, rim=SKIN_RIM, w=WO)
    ex_l, ex_r = hcx - 10, hcx + 38
    ey = hcy + 8
    c.fill(c.ell(ex_l - 4, ey + 22, 13, 7), BLUSH)
    c.fill(c.ell(ex_r + 4, ey + 22, 13, 7), BLUSH)

    if flash:
        for ex in (ex_l, ex_r):
            c.stroke([(ex - 12, ey - 4), (ex + 10, ey + 1), (ex - 12, ey + 6)], INK, WI, closed=False)
    else:
        for ex in (ex_l, ex_r):
            c.circle(ex, ey, 14, WHITE, WI)
            c.circle(ex + 3, ey + 1, 4.0, INK, 0)
            c.circle(ex + 5, ey - 2, 1.8, WHITE, 0)
            c.stroke(c.ell(ex, ey, 17, 16), BRASS, 3, closed=True)
        c.stroke([(ex_l + 17, ey), (ex_r - 17, ey)], INK, 2, closed=False)

    # Freckles + shocked O mouth + sweat!
    for fx, fy in [(ex_l - 8, ey + 18), (ex_r + 8, ey + 18)]:
        c.circle(fx, fy, 1.8, MUST, 0)
    c.shape(c.ell(hcx + 14, hcy + 38, 11, 13), MOUTH_DK, None, w=WI)
    dy = hcy - 10 + (f % 10) * 2.0
    c.shape([(hcx - 64, dy - 10), (hcx - 56, dy + 4), (hcx - 64, dy + 10), (hcx - 72, dy + 4)], SWEAT, WHITE, w=WI)

    draw_slouch_hat(c, hcx - 2, hcy - 48 + hat_l, sc=0.90, tilt=5)

    # Chunky Lewis gun + arms gripping it + comic muzzle flash / jam smoke!
    sh_y = t_top + 16
    if gun_on:
        gy = kf(f, [(1, sh_y + 42), (24, sh_y + 38), (34, sh_y + 6), (180, sh_y + 6)]) + (math.sin(f*3.0)*10 if jammed else 0)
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
            # Tiny comic puff of grey jam smoke curling up!
            sy = gy - 24 - ((f - 102) % 12) * 5
            c.circle(gx + 125, sy, 14, SMOKE, WI)
            c.circle(gx + 136, sy - 14, 10, SMOKE, WI)
    else:
        fl = math.sin(f * 2.0) * 22
        c.stroke([(cx + 24, sh_y), (cx + 68, sh_y - 18 + fl)], INK, 8, closed=False)
        c.stroke([(cx - 24, sh_y), (cx - 62, sh_y + 12 - fl)], INK, 8, closed=False)
    return c


def draw_emu_15s(f):
    """
    Hero Scar Emu's full 180-frame acrobatic comedy performance:
    - f1..54:   marches boldly in from right facing left
    - f55..72:  leans neck way forward tauntingly & waves mocking wing ("come on!")
    - f74..81:  DUCKS FLAT to the ground under Bullet #1!
    - f84..91:  LEAPS HIGH into the air (legs tucked!) over Bullet #2!
    - f94..101: MATRIX-BENDS neck backward as Bullet #3 whizzes past its beak!
    - f102..114: grins smugly as gun jams!
    - f115..140: lowers head & SPRINTS left, LEAPS OVER sandbags, snatches Meredith's hat at f133!
    - f141..180: wearing stolen slouch hat, turns right & SPRINTS off-screen glancing back smugly!
    """
    c = C(S)
    facing_right = (f >= 146)
    wearing_hat  = (f >= 133)

    duck  = kf(f, [(1, 0), (73, 0), (76, 132), (80, 120), (83, 0), (180, 0)])
    jump  = kf(f, [(1, 0), (83, 0), (87, 138), (92, 0), (122, 0), (130, 145), (139, 0), (180, 0)])
    bend  = kf(f, [(1, 0), (93, 0), (97, 88), (102, 0), (180, 0)])
    taunt = (55 <= f <= 71)
    sprint = (f <= 54) or (115 <= f <= 125) or (f >= 146)

    cx = 270
    base_y = 495 - jump
    hip_y = base_y - 122 + duck * 0.45
    step = math.sin(f * (1.8 if f >= 115 else 1.2)) * (42 if sprint else 0)

    # Animated legs (tucked up high during leaps!)
    for sgn, xo in ((-1, -22), (1, 22)):
        if jump > 40:
            c.stroke([(cx + xo, hip_y), (cx + xo + sgn*28, hip_y + 42), (cx + xo + sgn*10, hip_y + 68)], BELT, 8, closed=False)
        else:
            fx = cx + xo + sgn * step
            c.stroke([(cx + xo, hip_y), (cx + xo + sgn*step*0.4, (hip_y+base_y)*0.5), (fx, base_y - 8)], BELT, 8, closed=False)
            c.stroke([(fx, base_y - 8), (fx - 18, base_y - 2)], BELT, 5, closed=False)
            c.stroke([(fx, base_y - 8), (fx + 18, base_y - 2)], BELT, 5, closed=False)

    # Scruffy lumpy feathered body
    bx = cx + (12 if not facing_right else -12)
    by = hip_y - 44 + duck * 0.25
    body = [(bx + math.cos(2*math.pi*i/36)*82*(1.14 if i%4==0 else 0.96),
             by + math.sin(2*math.pi*i/36)*70*(1.14 if i%4==0 else 0.96)) for i in range(36)]
    c.shape(body, EMU_BODY, EMU_SH, rim=EMU_HI, w=WO)

    # Mocking wing wave during taunt (f55..71)!
    if taunt:
        wa = math.sin(f * 1.4) * 24
        c.shape([(bx - 64, by - 6), (bx - 126, by - 56 + wa), (bx - 110, by - 14 + wa), (bx - 64, by + 18)], EMU_BODY, EMU_SH, w=WO)

    # Long bendable neck (leans forward on taunt, ducks flat on f76, Matrix-bends back on f97!)
    sgn = 1 if facing_right else -1
    nx_off = sgn * (55 if taunt else (-24 if f >= 152 else 22)) + (-sgn * bend * 0.95)
    ny_off = duck * 0.95 + bend * 0.45
    hx_c = bx + nx_off
    hy_c = by - 148 + ny_off
    c.shape([(bx - 15, by - 42), (hx_c - 12, hy_c + 14), (hx_c + 12, hy_c + 14), (bx + 15, by - 42)], EMU_NECK, EMU_NECK_S, w=WO)
    c.shape(c.ell(hx_c, hy_c, 38, 33), EMU_NECK, EMU_NECK_S, w=WO)

    # Beak + Smug orange-ring eye + pale scar!
    beak_dir = -1 if (not facing_right or f >= 156) else 1  # glances back smugly during chase!
    c.shape([(hx_c + beak_dir*18, hy_c + 2), (hx_c + beak_dir*68, hy_c + 12), (hx_c + beak_dir*18, hy_c + 22)], EMU_BEAK, INK, w=WI)
    ex, ey = hx_c + beak_dir * 10, hy_c - 4
    c.circle(ex, ey, 12, EMU_RING, WI)
    c.circle(ex, ey, 8.5, WHITE, WI - 1)
    c.circle(ex + beak_dir*2, ey + 1, 4.2, INK, 0)
    c.stroke([(ex - 13, ey - 5), (ex + 13, ey - 2)], INK, 5, closed=False)
    c.stroke([(ex - 8, ey - 14), (ex + 6, ey + 14)], SCAR, 3, closed=False)

    if wearing_hat:
        draw_slouch_hat(c, hx_c, hy_c - 28, sc=0.58, tilt=-8)
    return c


def main():
    os.makedirs(OUT_ROOT, exist_ok=True)
    for sub in ("mer_15s", "oh_15s", "emu_15s"):
        os.makedirs(os.path.join(OUT_ROOT, sub), exist_ok=True)

    picks = [18, 64, 76, 87, 106, 133, 165]
    chk = {k: {} for k in ("m", "o", "e")}
    for f in range(1, NF + 1):
        mc = draw_meredith_15s(f)
        oc = draw_ohalloran_15s(f)
        ec = draw_emu_15s(f)
        mc.save(os.path.join(OUT_ROOT, "mer_15s", f"f_{f:04d}.png"))
        oc.save(os.path.join(OUT_ROOT, "oh_15s",  f"f_{f:04d}.png"))
        ec.save(os.path.join(OUT_ROOT, "emu_15s", f"f_{f:04d}.png"))
        if f in picks:
            chk["m"][f] = Image.fromarray(mc.img, "RGBA")
            chk["o"][f] = Image.fromarray(oc.img, "RGBA")
            chk["e"][f] = Image.fromarray(ec.img, "RGBA")

    tw = 200
    sheet = Image.new("RGB", (tw * len(picks), tw * 3), (175, 152, 118))
    draw = ImageDraw.Draw(sheet)
    for i, f in enumerate(picks):
        for r, k in enumerate(("m", "o", "e")):
            im = chk[k][f].resize((tw, tw), Image.LANCZOS)
            sheet.paste(im, (i*tw, r*tw), im)
        draw.rectangle([i*tw, 0, i*tw + 66, 20], fill=(27, 22, 32))
        draw.text((i*tw + 5, 4), f"f{f}", fill=(255, 255, 255))
    sheet.save(CHECK_PATH, quality=92)

    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for sub in ("mer_15s", "oh_15s", "emu_15s"):
            d = os.path.join(OUT_ROOT, sub)
            for fn in sorted(os.listdir(d)):
                zf.write(os.path.join(d, fn), f"{sub}/{fn}")
    print(f"Generated 180x3 flipbook frames (15.0s @ 12fps) -> {ZIP_PATH} ({os.path.getsize(ZIP_PATH)//1024} KB)")

if __name__ == "__main__":
    main()
