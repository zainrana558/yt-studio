"""
High-res 2D cartoon puppet generator matching ref_3d_contact_sheet.jpg.
Draws supersampled (2048x2048 -> 1024x1024) crisp vector-quality RGBA sprites
for Major Meredith, Younger Blond Soldier, Gunner Mac, Farmer Jack, Minister Pearce,
Regular Emu, and Hero Scar Emu across angles (front, 3q_left, 3q_right, back, top_down)
and expressions/mouth states (neutral, talk_o, shout, blink, angry, scared, smug).
"""
import math
import os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

OUT_DIR = r"C:\Users\PMYLS\.gemini\antigravity\brain\574166a2-8b19-424e-9e36-00ce6b2aefda\scratch\yt_forge\puppets_v2"
SHEET_PATH = r"C:\Users\PMYLS\.gemini\antigravity\brain\574166a2-8b19-424e-9e36-00ce6b2aefda\scratch\yt_forge\puppets_v2_sheet.jpg"

# Palette from brief (RGBA tuples)
def hx(s, a=255):
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)

INK          = hx("#1B1620")
SKIN         = hx("#ECEAE4")
SKIN_SHAD    = hx("#C9C6BE")
SKIN_RIM     = hx("#FAF9F6")
BLUSH        = hx("#F2A5A0")
WHITE        = hx("#FFFFFF")
TONGUE       = hx("#E86F7B")
MOUTH_DARK   = hx("#3A1A22")
MUSTACHE     = hx("#5A3A22")
MUSTACHE_SH  = hx("#3F2715")
SWEAT        = hx("#9ED0F5")
SWEAT_SH     = hx("#68A8DB")
BLOND        = hx("#E9C46A")
BLOND_SH     = hx("#C89F46")
UNIF         = hx("#6B6B45")
UNIF_SH      = hx("#53532F")
UNIF_HI      = hx("#8A8A5C")
BELT         = hx("#2B2118")
BRASS        = hx("#C9A227")
CHEVRON      = hx("#D9B44A")
HAT          = hx("#8C7A4B")
HAT_SH       = hx("#6E5F38")
HAT_RIM      = hx("#B6A372")
HAT_BAND     = hx("#3A3020")
SUIT         = hx("#2E384D")
SUIT_SH      = hx("#1F2636")
RED_TIE      = hx("#C8302B")
FARM_SHIRT   = hx("#A89872")
FARM_SHIRT_S = hx("#877858")
GREY_MUST    = hx("#9E9A90")
GREY_MUST_SH = hx("#78746B")

EMU_BODY     = hx("#6B4A32")
EMU_SHAD     = hx("#4A3222")
EMU_HI       = hx("#8A6644")
EMU_NECK     = hx("#8C6A4E")
EMU_NECK_SH  = hx("#6B4E37")
EMU_BEAK     = hx("#3A2A1E")
EMU_RING     = hx("#E8A33D")
EMU_LEG      = hx("#2B2118")
SCAR_COL     = hx("#D9C8B8")

# Canvas size: draw at 1024x1024 with 2x SSAA -> 512x512 or 2048 -> 1024.
# 1600 -> 800 is super crisp and fast (~15ms per sprite).
S = 1600
OUT_S = 800
W_OUT = 15   # outer ink thickness at S=1600 (~4px on 1080x1920 when character is ~380-450px tall)
W_IN  = 11   # inner ink thickness (~3px)


class Canvas:
    def __init__(self, size=S):
        self.size = size
        self.img = np.zeros((size, size, 4), dtype=np.uint8)

    def _alpha_blend(self, src):
        a = src[:, :, 3]
        nz = cv2.findNonZero(a)
        if nz is None:
            return
        x, y, w, h = cv2.boundingRect(nz)
        s_roi = src[y:y+h, x:x+w]
        d_roi = self.img[y:y+h, x:x+w]
        sa = s_roi[:, :, 3:4].astype(np.float32) * (1.0 / 255.0)
        da = d_roi[:, :, 3:4].astype(np.float32) * (1.0 / 255.0)
        inv_sa = 1.0 - sa
        out_a = sa + da * inv_sa
        safe_a = np.maximum(out_a, 1e-6)
        out_rgb = (s_roi[:, :, :3].astype(np.float32) * sa +
                   d_roi[:, :, :3].astype(np.float32) * (da * inv_sa)) / safe_a
        d_roi[:, :, :3] = np.clip(out_rgb, 0, 255).astype(np.uint8)
        d_roi[:, :, 3:4] = np.clip(out_a * 255.0, 0, 255).astype(np.uint8)

    def _poly_pts(self, pts):
        return np.array([[int(round(x)), int(round(y))] for x, y in pts], dtype=np.int32)

    def bezier(self, p0, p1, p2, p3, n=28):
        ts = np.linspace(0.0, 1.0, n)
        pts = []
        for t in ts:
            u = 1.0 - t
            x = u**3*p0[0] + 3*u**2*t*p1[0] + 3*u*t**2*p2[0] + t**3*p3[0]
            y = u**3*p0[1] + 3*u**2*t*p1[1] + 3*u*t**2*p2[1] + t**3*p3[1]
            pts.append((x, y))
        return pts

    def ellipse_pts(self, cx, cy, rx, ry, rot_deg=0.0, n=64, start_deg=0.0, end_deg=360.0):
        ang = np.radians(np.linspace(start_deg, end_deg, n, endpoint=(end_deg - start_deg < 359.9)))
        ca, sa = math.cos(math.radians(rot_deg)), math.sin(math.radians(rot_deg))
        pts = []
        for a in ang:
            lx = rx * math.cos(a)
            ly = ry * math.sin(a)
            pts.append((cx + lx*ca - ly*sa, cy + lx*sa + ly*ca))
        return pts

    def fill_poly(self, pts, color):
        layer = np.zeros_like(self.img)
        p = self._poly_pts(pts)
        cv2.fillPoly(layer, [p], color, lineType=cv2.LINE_AA)
        self._alpha_blend(layer)

    def stroke_poly(self, pts, color=INK, thickness=W_OUT, closed=True):
        layer = np.zeros_like(self.img)
        p = self._poly_pts(pts)
        cv2.polylines(layer, [p], closed, color, thickness, lineType=cv2.LINE_AA)
        # Round caps at ends & joints
        r = max(1, thickness // 2)
        if not closed and len(p) > 0:
            cv2.circle(layer, tuple(p[0]), r, color, -1, lineType=cv2.LINE_AA)
            cv2.circle(layer, tuple(p[-1]), r, color, -1, lineType=cv2.LINE_AA)
        self._alpha_blend(layer)

    def draw_shape_with_crescent(self, pts, fill, shadow=None, rim=None,
                                 shadow_shift=(-0.22, 0.08), outline=INK,
                                 thickness=W_OUT, extra_clip_fn=None):
        """
        Draws a flat-filled vector shape with:
        - hard-edged crescent shadow (~20-25% on the shadow side, clipped cleanly to shape)
        - optional tiny rim highlight line on the lit side
        - optional extra clipped details (e.g. forehead hat shadow, blush)
        - clean uniform ink outline on top
        """
        p = self._poly_pts(pts)
        mask = np.zeros((self.size, self.size), dtype=np.uint8)
        cv2.fillPoly(mask, [p], 255, lineType=cv2.LINE_AA)

        layer = np.zeros_like(self.img)
        layer[:, :, 0] = fill[0]
        layer[:, :, 1] = fill[1]
        layer[:, :, 2] = fill[2]
        layer[:, :, 3] = (mask.astype(np.float32) * (fill[3] / 255.0)).astype(np.uint8)

        # Bounding box for shadow crescent offset
        xs = [pt[0] for pt in pts]
        ys = [pt[1] for pt in pts]
        w = max(1.0, max(xs) - min(xs))
        h = max(1.0, max(ys) - min(ys))

        if shadow is not None:
            # Subtract a shifted copy of the shape to leave a crisp crescent on the shadow side
            dx = shadow_shift[0] * w
            dy = shadow_shift[1] * h
            shifted = self._poly_pts([(x - dx, y - dy) for x, y in pts])
            lit_mask = np.zeros((self.size, self.size), dtype=np.uint8)
            cv2.fillPoly(lit_mask, [shifted], 255, lineType=cv2.LINE_AA)
            shad_mask = cv2.subtract(mask, lit_mask)
            sm = shad_mask.astype(np.float32) / 255.0
            for c in range(3):
                layer[:, :, c] = np.clip(layer[:, :, c] * (1.0 - sm) + shadow[c] * sm, 0, 255).astype(np.uint8)

        if rim is not None:
            # Tiny crisp highlight crescent on the lit side
            dx = -shadow_shift[0] * 0.22 * w
            dy = -shadow_shift[1] * 0.22 * h
            shifted = self._poly_pts([(x - dx, y - dy) for x, y in pts])
            inner_mask = np.zeros((self.size, self.size), dtype=np.uint8)
            cv2.fillPoly(inner_mask, [shifted], 255, lineType=cv2.LINE_AA)
            rim_mask = cv2.subtract(mask, inner_mask)
            rm = (rim_mask.astype(np.float32) / 255.0) * 0.85
            for c in range(3):
                layer[:, :, c] = np.clip(layer[:, :, c] * (1.0 - rm) + rim[c] * rm, 0, 255).astype(np.uint8)

        self._alpha_blend(layer)

        if extra_clip_fn is not None:
            sub = Canvas(self.size)
            extra_clip_fn(sub)
            # Clip sub to mask
            sub.img[:, :, 3] = np.minimum(sub.img[:, :, 3], mask)
            self._alpha_blend(sub.img)

        if outline is not None and thickness > 0:
            self.stroke_poly(pts, outline, thickness, closed=True)

    def soft_oval(self, cx, cy, rx, ry, color, blur_r=22, alpha=165):
        layer = np.zeros((self.size, self.size, 4), dtype=np.uint8)
        pts = self._poly_pts(self.ellipse_pts(cx, cy, rx, ry, n=48))
        cv2.fillPoly(layer, [pts], (color[0], color[1], color[2], alpha), lineType=cv2.LINE_AA)
        k = int(blur_r) * 2 + 1
        layer = cv2.GaussianBlur(layer, (k, k), 0)
        self._alpha_blend(layer)

    def circle(self, cx, cy, r, fill, outline=INK, thickness=W_IN):
        pts = self.ellipse_pts(cx, cy, r, r, n=48)
        self.fill_poly(pts, fill)
        if outline is not None and thickness > 0:
            self.stroke_poly(pts, outline, thickness, closed=True)

    def line(self, p1, p2, color=INK, thickness=W_OUT):
        self.stroke_poly([p1, p2], color, thickness, closed=False)

    def to_pil(self, out_size=OUT_S):
        im = Image.fromarray(self.img, mode="RGBA")
        if out_size != self.size:
            im = im.resize((out_size, out_size), Image.LANCZOS)
        return im


def draw_mustache(c: Canvas, cx, cy, scale=1.0, style="handlebar", color=MUSTACHE, shadow=MUSTACHE_SH, face_dx=0.0):
    s = scale
    x0 = cx + face_dx
    if style == "handlebar":
        # Thick curled handlebar mustache (left + right lobes joined)
        pts = []
        # Top curve left to right
        pts += c.bezier((x0 - 115*s, cy + 12*s), (x0 - 95*s, cy - 38*s), (x0 - 25*s, cy - 42*s), (x0, cy - 18*s), 20)
        pts += c.bezier((x0, cy - 18*s), (x0 + 25*s, cy - 42*s), (x0 + 95*s, cy - 38*s), (x0 + 115*s, cy + 12*s), 20)
        # Right curl tip
        pts += c.bezier((x0 + 115*s, cy + 12*s), (x0 + 132*s, cy + 32*s), (x0 + 115*s, cy + 56*s), (x0 + 82*s, cy + 44*s), 16)
        # Bottom right to center
        pts += c.bezier((x0 + 82*s, cy + 44*s), (x0 + 48*s, cy + 36*s), (x0 + 20*s, cy + 34*s), (x0, cy + 16*s), 16)
        # Bottom center to left
        pts += c.bezier((x0, cy + 16*s), (x0 - 20*s, cy + 34*s), (x0 - 48*s, cy + 36*s), (x0 - 82*s, cy + 44*s), 16)
        # Left curl tip
        pts += c.bezier((x0 - 82*s, cy + 44*s), (x0 - 115*s, cy + 56*s), (x0 - 132*s, cy + 32*s), (x0 - 115*s, cy + 12*s), 16)
        c.draw_shape_with_crescent(pts, color, shadow, shadow_shift=(-0.05, 0.28), thickness=W_IN)
    elif style == "walrus":
        pts = []
        pts += c.bezier((x0 - 98*s, cy + 32*s), (x0 - 88*s, cy - 34*s), (x0 + 88*s, cy - 34*s), (x0 + 98*s, cy + 32*s), 28)
        pts += c.bezier((x0 + 98*s, cy + 32*s), (x0 + 60*s, cy + 54*s), (x0 + 18*s, cy + 42*s), (x0, cy + 28*s), 16)
        pts += c.bezier((x0, cy + 28*s), (x0 - 18*s, cy + 42*s), (x0 - 60*s, cy + 54*s), (x0 - 98*s, cy + 32*s), 16)
        c.draw_shape_with_crescent(pts, color, shadow, shadow_shift=(-0.05, 0.28), thickness=W_IN)


def draw_slouch_hat(c: Canvas, cx, cy, scale=1.0, tilt_deg=0.0, big=False, pin_side="left", is_back=False):
    """Wide-brim Australian slouch hat with one side pinned up, dented crown, dark band."""
    s = scale * (1.16 if big else 1.0)
    ca, sa = math.cos(math.radians(tilt_deg)), math.sin(math.radians(tilt_deg))
    def rot(px, py):
        lx, ly = px - cx, py - cy
        return (cx + lx*ca - ly*sa, cy + lx*sa + ly*ca)

    # Back brim underside
    brim_pts = [rot(x, y) for x, y in c.ellipse_pts(cx, cy + 20*s, 330*s, 72*s, n=64)]
    c.draw_shape_with_crescent(brim_pts, HAT_SH, HAT_BAND, shadow_shift=(-0.15, 0.25), thickness=W_OUT)

    # Dented crown
    crown = []
    crown += c.bezier((cx - 205*s, cy + 8*s), (cx - 195*s, cy - 175*s), (cx - 105*s, cy - 220*s), (cx - 25*s, cy - 195*s), 20)
    crown += c.bezier((cx - 25*s, cy - 195*s), (cx, cy - 180*s), (cx + 15*s, cy - 185*s), (cx + 42*s, cy - 202*s), 12)
    crown += c.bezier((cx + 42*s, cy - 202*s), (cx + 128*s, cy - 220*s), (cx + 200*s, cy - 165*s), (cx + 205*s, cy + 8*s), 20)
    crown += c.bezier((cx + 205*s, cy + 8*s), (cx + 120*s, cy + 42*s), (cx - 120*s, cy + 42*s), (cx - 205*s, cy + 8*s), 20)
    crown_rot = [rot(x, y) for x, y in crown]

    def draw_band(sub: Canvas):
        band = []
        band += sub.bezier((cx - 210*s, cy - 32*s), (cx - 90*s, cy + 2*s), (cx + 90*s, cy + 2*s), (cx + 210*s, cy - 32*s), 20)
        band += sub.bezier((cx + 210*s, cy - 32*s), (cx + 210*s, cy + 16*s), (cx + 210*s, cy + 16*s), (cx + 210*s, cy + 18*s), 4)
        band += sub.bezier((cx + 210*s, cy + 18*s), (cx + 90*s, cy + 52*s), (cx - 90*s, cy + 52*s), (cx - 210*s, cy + 18*s), 20)
        band_rot = [rot(x, y) for x, y in band]
        sub.fill_poly(band_rot, HAT_BAND)
        sub.stroke_poly(band_rot, INK, W_IN, closed=True)
        # Crown crease dent line
        dent = [rot(x, y) for x, y in sub.bezier((cx - 58*s, cy - 155*s), (cx - 12*s, cy - 110*s), (cx + 22*s, cy - 112*s), (cx + 58*s, cy - 150*s), 16)]
        sub.stroke_poly(dent, HAT_SH, W_IN, closed=False)

    c.draw_shape_with_crescent(crown_rot, HAT, HAT_SH, rim=HAT_RIM, shadow_shift=(-0.24, 0.05), thickness=W_OUT, extra_clip_fn=draw_band)

    # Pinned-up side flap (signature Aussie slouch hat!)
    sgn = -1.0 if pin_side == "left" else 1.0
    if is_back:
        sgn = -sgn
    flap = []
    flap += c.bezier((cx + sgn*165*s, cy + 15*s), (cx + sgn*275*s, cy - 20*s), (cx + sgn*285*s, cy - 130*s), (cx + sgn*205*s, cy - 165*s), 20)
    flap += c.bezier((cx + sgn*205*s, cy - 165*s), (cx + sgn*175*s, cy - 135*s), (cx + sgn*165*s, cy - 60*s), (cx + sgn*165*s, cy + 15*s), 16)
    flap_rot = [rot(x, y) for x, y in flap]
    c.draw_shape_with_crescent(flap_rot, HAT, HAT_SH, rim=HAT_RIM, shadow_shift=(-0.2, 0.1), thickness=W_OUT)
    # Rising Sun brass badge on pinned flap
    bx, by = rot(cx + sgn*212*s, cy - 72*s)
    c.circle(bx, by, 18*s, BRASS, INK, W_IN)


def draw_human_puppet(role="meredith", view="front", expr="neutral", mouth="closed"):
    """
    Draws a crisp 2D cartoon puppet matching ref_3d_contact_sheet.jpg:
    - Big egg/round head (wider than tall, ~50% of total height)
    - Tiny slim torso + noodle stick arms & legs + mitten hands + oval boots
    - Uniform #1B1620 ink outline, flat fill + hard shadow crescent + soft peach blush
    """
    c = Canvas(S)

    # Role styling
    cfg = {
        "meredith":      dict(unif=UNIF, unif_sh=UNIF_SH, unif_hi=UNIF_HI, big_hat=True,  hat_tilt=-4, must="handlebar", must_col=MUSTACHE, must_sh=MUSTACHE_SH, chevrons=3, whistle=True,  blond=False, freckles=False, glasses=False, suit=False, height_scale=1.02),
        "private_blond": dict(unif=UNIF, unif_sh=UNIF_SH, unif_hi=UNIF_HI, big_hat=False, hat_tilt=6,  must=None,        must_col=MUSTACHE, must_sh=MUSTACHE_SH, chevrons=1, whistle=False, blond=True,  freckles=True,  glasses=False, suit=False, height_scale=0.96),
        "gunner_mac":    dict(unif=UNIF, unif_sh=UNIF_SH, unif_hi=UNIF_HI, big_hat=False, hat_tilt=-8, must="walrus",    must_col=MUSTACHE, must_sh=MUSTACHE_SH, chevrons=2, whistle=False, blond=False, freckles=False, glasses=False, suit=False, height_scale=0.95),
        "farmer_jack":   dict(unif=FARM_SHIRT, unif_sh=FARM_SHIRT_S, unif_hi=UNIF_HI, big_hat=False, hat_tilt=5, must="walrus", must_col=GREY_MUST, must_sh=GREY_MUST_SH, chevrons=0, whistle=False, blond=False, freckles=False, glasses=False, suit=False, height_scale=0.98),
        "minister":      dict(unif=SUIT, unif_sh=SUIT_SH, unif_hi=SUIT,    big_hat=False, hat_tilt=0,  must="handlebar", must_col=GREY_MUST, must_sh=GREY_MUST_SH, chevrons=0, whistle=False, blond=False, freckles=False, glasses=True,  suit=True,  height_scale=1.00),
    }[role]

    cx = S * 0.5

    # Special TOP-DOWN view (seen from above like aerial/trench shots)
    if view == "top_down":
        # Tiny boots poking out below
        c.draw_shape_with_crescent(c.ellipse_pts(cx - 75, S*0.64, 48, 30, -15), BELT, INK, thickness=W_OUT)
        c.draw_shape_with_crescent(c.ellipse_pts(cx + 75, S*0.64, 48, 30, 15), BELT, INK, thickness=W_OUT)
        # Shoulders oval
        c.draw_shape_with_crescent(c.ellipse_pts(cx, S*0.54, 185, 92), cfg["unif"], cfg["unif_sh"], shadow_shift=(-0.2, 0.2), thickness=W_OUT)
        # Arms sticking slightly forward
        c.stroke_poly([(cx - 165, S*0.54), (cx - 210, S*0.63)], INK, W_OUT + 4, closed=False)
        c.stroke_poly([(cx + 165, S*0.54), (cx + 210, S*0.63)], INK, W_OUT + 4, closed=False)
        c.circle(cx - 210, S*0.63, 28, SKIN, INK, W_OUT)
        c.circle(cx + 210, S*0.63, 28, SKIN, INK, W_OUT)
        if cfg["suit"]:
            # Head top + balding dome
            c.draw_shape_with_crescent(c.ellipse_pts(cx, S*0.48, 220, 200), SKIN, SKIN_SHAD, rim=SKIN_RIM, thickness=W_OUT)
        else:
            # Wide-brim slouch hat seen from directly above!
            r_b = 335 if cfg["big_hat"] else 295
            c.draw_shape_with_crescent(c.ellipse_pts(cx, S*0.48, r_b, r_b*0.86), HAT, HAT_SH, rim=HAT_RIM, shadow_shift=(-0.22, 0.14), thickness=W_OUT)
            # Crown oval + dent
            c.draw_shape_with_crescent(c.ellipse_pts(cx, S*0.48, r_b*0.62, r_b*0.56), HAT, HAT_SH, rim=HAT_RIM, shadow_shift=(-0.22, 0.14), thickness=W_OUT)
            c.stroke_poly(c.bezier((cx - 80, S*0.44), (cx, S*0.49), (cx, S*0.49), (cx + 80, S*0.44), 16), HAT_SH, W_IN, closed=False)
        return c.to_pil()

    # Ground baseline at y = 1480
    base_y = 1475
    hs = cfg["height_scale"]
    face_dx = 0.0
    if view == "3q_left":
        face_dx = -58.0
    elif view == "3q_right":
        face_dx = 58.0

    # --- 1. STICK LEGS & OVAL BOOTS (bottom ~22% of character) ---
    hip_y = base_y - 260 * hs
    knee_bend = -14 if view == "3q_left" else (14 if view == "3q_right" else 0)
    leg_l = c.bezier((cx - 56, hip_y), (cx - 68 + knee_bend, hip_y + 115*hs), (cx - 66, base_y - 60), (cx - 64, base_y - 22), 18)
    leg_r = c.bezier((cx + 56, hip_y), (cx + 68 + knee_bend, hip_y + 115*hs), (cx + 66, base_y - 60), (cx + 64, base_y - 22), 18)
    c.stroke_poly(leg_l, INK, W_OUT + 10, closed=False)
    c.stroke_poly(leg_r, INK, W_OUT + 10, closed=False)
    # Boots
    boot_dir = -18 if view == "3q_left" else (18 if view == "3q_right" else 0)
    c.draw_shape_with_crescent(c.ellipse_pts(cx - 72 + boot_dir, base_y - 18, 52, 28, -5), BELT, INK, thickness=W_OUT)
    c.draw_shape_with_crescent(c.ellipse_pts(cx + 72 + boot_dir, base_y - 18, 52, 28, 5), BELT, INK, thickness=W_OUT)

    # --- 2. TINY SLIM TORSO (about 26% of height, cute & skinny) ---
    torso_top = hip_y - 315 * hs
    tw_top = 112
    tw_bot = 132
    torso_pts = []
    torso_pts += c.bezier((cx - tw_top, torso_top + 25), (cx - tw_top*0.8, torso_top - 12), (cx + tw_top*0.8, torso_top - 12), (cx + tw_top, torso_top + 25), 16)
    torso_pts += c.bezier((cx + tw_top, torso_top + 25), (cx + tw_bot, torso_top + 140*hs), (cx + tw_bot, hip_y - 25), (cx + tw_bot - 14, hip_y + 8), 16)
    torso_pts += c.bezier((cx + tw_bot - 14, hip_y + 8), (cx + 40, hip_y + 24), (cx - 40, hip_y + 24), (cx - tw_bot + 14, hip_y + 8), 16)
    torso_pts += c.bezier((cx - tw_bot + 14, hip_y + 8), (cx - tw_bot, hip_y - 25), (cx - tw_bot, torso_top + 140*hs), (cx - tw_top, torso_top + 25), 16)

    def torso_details(sub: Canvas):
        if view == "back":
            # Back belt strap only
            belt_y = hip_y - 78*hs
            sub.fill_poly([(cx - 150, belt_y), (cx + 150, belt_y), (cx + 150, belt_y + 38), (cx - 150, belt_y + 38)], BELT)
            sub.stroke_poly([(cx - 150, belt_y), (cx + 150, belt_y), (cx + 150, belt_y + 38), (cx - 150, belt_y + 38)], INK, W_IN)
            return

        if cfg["suit"]:
            # White shirt V + red tie
            v_pts = [(cx - 46 + face_dx*0.3, torso_top), (cx + 46 + face_dx*0.3, torso_top), (cx + face_dx*0.3, torso_top + 120*hs)]
            sub.fill_poly(v_pts, WHITE)
            sub.stroke_poly(v_pts, INK, W_IN)
            tx = cx + face_dx*0.3
            tie = [(tx - 14, torso_top + 12), (tx + 14, torso_top + 12), (tx + 22, torso_top + 155*hs), (tx, torso_top + 190*hs), (tx - 22, torso_top + 155*hs)]
            sub.fill_poly(tie, RED_TIE)
            sub.stroke_poly(tie, INK, W_IN)
        else:
            # Collar + vertical placket
            px = cx + face_dx*0.35
            sub.line((px, torso_top + 10), (px, hip_y + 10), INK, W_IN)
            # Collar flaps
            sub.fill_poly([(px - 52, torso_top + 5), (px, torso_top + 48), (px - 28, torso_top + 62)], cfg["unif_hi"])
            sub.stroke_poly([(px - 52, torso_top + 5), (px, torso_top + 48), (px - 28, torso_top + 62)], INK, W_IN)
            sub.fill_poly([(px + 52, torso_top + 5), (px, torso_top + 48), (px + 28, torso_top + 62)], cfg["unif_hi"])
            sub.stroke_poly([(px + 52, torso_top + 5), (px, torso_top + 48), (px + 28, torso_top + 62)], INK, W_IN)
            # Chest pockets with thin stitching
            for sx in (-62, 62):
                bx = px + sx
                by = torso_top + 96*hs
                p_rect = [(bx - 30, by), (bx + 30, by), (bx + 28, by + 56), (bx - 28, by + 56)]
                sub.fill_poly(p_rect, cfg["unif_sh"])
                sub.stroke_poly(p_rect, INK, W_IN - 2)
                sub.line((bx - 28, by + 16), (bx + 28, by + 16), INK, W_IN - 3)
            # Belt + brass buckle
            belt_y = hip_y - 78*hs
            sub.fill_poly([(cx - 150, belt_y), (cx + 150, belt_y), (cx + 150, belt_y + 40), (cx - 150, belt_y + 40)], BELT)
            sub.stroke_poly([(cx - 150, belt_y), (cx + 150, belt_y), (cx + 150, belt_y + 40), (cx - 150, belt_y + 40)], INK, W_IN)
            sub.fill_poly([(px - 24, belt_y - 4), (px + 24, belt_y - 4), (px + 24, belt_y + 44), (px - 24, belt_y + 44)], BRASS)
            sub.stroke_poly([(px - 24, belt_y - 4), (px + 24, belt_y - 4), (px + 24, belt_y + 44), (px - 24, belt_y + 44)], INK, W_IN)
            # Whistle on cord for Meredith/Sergeant
            if cfg["whistle"]:
                cord = sub.bezier((px - 32, torso_top + 38), (px - 22, torso_top + 115), (px - 5, torso_top + 145), (px + 6, torso_top + 158), 16)
                sub.stroke_poly(cord, INK, W_IN - 2, closed=False)
                sub.draw_shape_with_crescent(sub.ellipse_pts(px + 10, torso_top + 165, 22, 13, 18), BRASS, HAT_SH, thickness=W_IN - 2)

    c.draw_shape_with_crescent(torso_pts, cfg["unif"], cfg["unif_sh"], rim=cfg["unif_hi"], shadow_shift=(-0.24, 0.04), thickness=W_OUT, extra_clip_fn=torso_details)

    # --- 3. STICK NOODLE ARMS + CHEVRONS + FLAG PATCH + MITTEN HANDS ---
    sh_y = torso_top + 46*hs
    # Arm pose varies slightly by expression
    if expr == "scared":
        arm_l = c.bezier((cx - 108, sh_y), (cx - 188, sh_y + 55), (cx - 210, sh_y - 25), (cx - 195, sh_y - 95), 20)
        arm_r = c.bezier((cx + 108, sh_y), (cx + 188, sh_y + 55), (cx + 210, sh_y - 25), (cx + 195, sh_y - 95), 20)
    elif expr == "angry":
        arm_l = c.bezier((cx - 108, sh_y), (cx - 185, sh_y + 85), (cx - 180, sh_y + 150), (cx - 122, sh_y + 185), 20)
        arm_r = c.bezier((cx + 108, sh_y), (cx + 185, sh_y + 85), (cx + 180, sh_y + 150), (cx + 122, sh_y + 185), 20)
    else:
        arm_l = c.bezier((cx - 108, sh_y), (cx - 165, sh_y + 95), (cx - 170, sh_y + 180), (cx - 148, sh_y + 245), 20)
        arm_r = c.bezier((cx + 108, sh_y), (cx + 165, sh_y + 95), (cx + 170, sh_y + 180), (cx + 148, sh_y + 245), 20)

    c.stroke_poly(arm_l, INK, W_OUT + 10, closed=False)
    c.stroke_poly(arm_r, INK, W_OUT + 10, closed=False)

    # Small shoulder sleeve cap + chevrons + tiny national flag patch
    for sgn, arm in ((-1, arm_l), (1, arm_r)):
        sx = cx + sgn * 124
        sy = sh_y + 16
        c.draw_shape_with_crescent(c.ellipse_pts(sx, sy, 34, 48, sgn * 15), cfg["unif"], cfg["unif_sh"], thickness=W_OUT - 2)
        if cfg["chevrons"] > 0 and sgn == -1:
            for k in range(cfg["chevrons"]):
                cy_c = sy + 4 + k * 14
                c.stroke_poly([(sx - 16, cy_c - 6), (sx, cy_c + 6), (sx + 16, cy_c - 6)], CHEVRON, 7, closed=False)
        if not cfg["suit"] and sgn == 1:
            # Tiny Aussie flag patch on right shoulder
            fp = [(sx - 18, sy - 14), (sx + 18, sy - 14), (sx + 18, sy + 10), (sx - 18, sy + 10)]
            c.fill_poly(fp, hx("#1F3A93"))
            c.line((sx - 18, sy - 2), (sx + 4, sy - 2), hx("#D8332F"), 5)
            c.line((sx - 7, sy - 14), (sx - 7, sy + 10), hx("#D8332F"), 5)
            c.stroke_poly(fp, INK, 5)
        # Round mitten hand
        hx_p, hy_p = arm[-1]
        c.draw_shape_with_crescent(c.ellipse_pts(hx_p, hy_p, 32, 30), SKIN, SKIN_SHAD, thickness=W_OUT - 2)

    # --- 4. BIG EGG/ROUND HEAD (~50% of character height, wider than tall) ---
    head_rx = 262
    head_ry = 232
    head_cy = torso_top - 210 * hs
    head_pts = c.ellipse_pts(cx, head_cy, head_rx, head_ry, n=72)

    def head_internals(sub: Canvas):
        if view == "back":
            if cfg["blond"]:
                # Blond hair nape
                hair = sub.ellipse_pts(cx, head_cy + 140, 220, 120)
                sub.fill_poly(hair, BLOND)
                sub.stroke_poly(hair, INK, W_IN)
            return

        # Soft peach-pink blush ovals under each eye (ONLY soft-edged thing!)
        ex_l = cx - 86 + face_dx
        ex_r = cx + 86 + face_dx
        eye_y = head_cy + 26
        sub.soft_oval(ex_l - 14, eye_y + 72, 52, 28, BLUSH, blur_r=22, alpha=175)
        sub.soft_oval(ex_r + 14, eye_y + 72, 52, 28, BLUSH, blur_r=22, alpha=175)

        # Forehead soft shadow cast by hat
        if not cfg["suit"]:
            sub.soft_oval(cx, head_cy - 108, 280, 62, hx("#4A443A"), blur_r=20, alpha=72)

        # Blond messy tufts peeking under hat (visibly below hat brim!)
        if cfg["blond"]:
            tufts = [
                [(cx - 175, head_cy - 105), (cx - 135, head_cy - 18), (cx - 88, head_cy - 82)],
                [(cx - 95,  head_cy - 105), (cx - 42,  head_cy - 4),  (cx + 12, head_cy - 84)],
                [(cx + 8,   head_cy - 100), (cx + 68,  head_cy - 10), (cx + 115, head_cy - 86)],
                [(cx + 98,  head_cy - 102), (cx + 158, head_cy - 24), (cx + 185, head_cy - 105)],
            ]
            for t in tufts:
                sub.draw_shape_with_crescent(t, BLOND, BLOND_SH, thickness=W_IN)

        # Freckles for younger soldier
        if cfg["freckles"]:
            for fx, fy in [(ex_l - 34, eye_y + 58), (ex_l - 12, eye_y + 66), (ex_l + 6, eye_y + 56),
                           (ex_r + 34, eye_y + 58), (ex_r + 12, eye_y + 66), (ex_r - 6, eye_y + 56)]:
                sub.circle(fx, fy, 4.5, MUSTACHE, None, 0)

    c.draw_shape_with_crescent(head_pts, SKIN, SKIN_SHAD, rim=SKIN_RIM, shadow_shift=(-0.22, 0.08), thickness=W_OUT, extra_clip_fn=head_internals)

    # --- 5. FACIAL FEATURES (eyes, brows, mouth, mustache, glasses, sweat) ---
    if view != "back":
        ex_l = cx - 86 + face_dx
        ex_r = cx + 86 + face_dx
        eye_y = head_cy + 26

        # Eyes
        if expr == "blink":
            for ex in (ex_l, ex_r):
                arc = c.bezier((ex - 38, eye_y), (ex - 12, eye_y + 22), (ex + 12, eye_y + 22), (ex + 38, eye_y), 16)
                c.stroke_poly(arc, INK, W_IN + 1, closed=False)
        else:
            er = 44 if expr == "scared" else 36
            pr = 10 if expr == "scared" else (14 if expr == "angry" else 18)
            gaze_x = -8 if view == "3q_left" else (8 if view == "3q_right" else 3)
            for ex in (ex_l, ex_r):
                c.circle(ex, eye_y, er, WHITE, INK, W_IN)
                c.circle(ex + gaze_x, eye_y + 2, pr, INK, None, 0)
                c.circle(ex + gaze_x + 6, eye_y - 6, max(4.5, pr * 0.34), WHITE, None, 0)
                if expr == "smug":
                    # Half-lidded upper lid
                    lid = [(ex - er - 4, eye_y - er - 4), (ex + er + 4, eye_y - er - 4),
                           (ex + er + 4, eye_y - 4), (ex - er - 4, eye_y - 4)]
                    # Clip lid to eye circle
                    sub = Canvas(S)
                    sub.fill_poly(lid, SKIN)
                    em = np.zeros((S, S), dtype=np.uint8)
                    cv2.fillPoly(em, [c._poly_pts(c.ellipse_pts(ex, eye_y, er, er))], 255, lineType=cv2.LINE_AA)
                    sub.img[:, :, 3] = np.minimum(sub.img[:, :, 3], em)
                    c._alpha_blend(sub.img)
                    c.line((ex - er, eye_y - 4), (ex + er, eye_y - 4), INK, W_IN)

        # Round gold spectacles for Minister
        if cfg["glasses"]:
            for ex in (ex_l, ex_r):
                c.stroke_poly(c.ellipse_pts(ex, eye_y, 52, 48), BRASS, 8, closed=True)
                c.stroke_poly(c.ellipse_pts(ex, eye_y, 52, 48), INK, 3, closed=True)
            c.line((ex_l + 52, eye_y), (ex_r - 52, eye_y), INK, 6)

        # Eyebrows (thick black tapered strokes)
        by = eye_y - 58
        if expr == "angry":
            c.stroke_poly([(ex_l - 42, by - 16), (ex_l + 36, by + 22)], INK, 18, closed=False)
            c.stroke_poly([(ex_r + 42, by - 16), (ex_r - 36, by + 22)], INK, 18, closed=False)
        elif expr == "scared":
            c.stroke_poly([(ex_l - 40, by + 6), (ex_l + 32, by - 26)], INK, 15, closed=False)
            c.stroke_poly([(ex_r + 40, by + 6), (ex_r - 32, by - 26)], INK, 15, closed=False)
        elif expr == "smug":
            c.stroke_poly([(ex_l - 38, by + 6), (ex_l + 34, by + 2)], INK, 16, closed=False)
            c.stroke_poly([(ex_r - 34, by - 10), (ex_r + 38, by - 2)], INK, 16, closed=False)
        else:
            c.stroke_poly([(ex_l - 36, by + 4), (ex_l + 32, by - 4)], INK, 15, closed=False)
            c.stroke_poly([(ex_r - 32, by - 4), (ex_r + 36, by + 4)], INK, 15, closed=False)

        # Mouth
        mx = cx + face_dx
        my = head_cy + 132
        if mouth == "shout":
            m_pts = c.ellipse_pts(mx, my + 8, 56, 44)
            def draw_tongue(sub: Canvas):
                sub.fill_poly(sub.ellipse_pts(mx, my + 38, 42, 24), TONGUE)
            c.draw_shape_with_crescent(m_pts, MOUTH_DARK, None, thickness=W_IN, extra_clip_fn=draw_tongue)
        elif mouth == "talk_o":
            c.draw_shape_with_crescent(c.ellipse_pts(mx, my + 4, 28, 32), MOUTH_DARK, None, thickness=W_IN)
        elif expr == "scared":
            wavy = c.bezier((mx - 42, my + 12), (mx - 16, my - 14), (mx + 16, my + 24), (mx + 42, my + 4), 20)
            c.stroke_poly(wavy, INK, W_IN, closed=False)
        elif expr == "smug":
            smirk = c.bezier((mx - 34, my + 6), (mx, my + 18), (mx + 24, my + 10), (mx + 42, my - 10), 18)
            c.stroke_poly(smirk, INK, W_IN, closed=False)
        elif expr == "angry":
            frown = c.bezier((mx - 36, my + 18), (mx - 10, my - 8), (mx + 10, my - 8), (mx + 36, my + 18), 18)
            c.stroke_poly(frown, INK, W_IN, closed=False)
        else:
            smile = c.bezier((mx - 30, my), (mx - 8, my + 14), (mx + 8, my + 14), (mx + 30, my), 18)
            c.stroke_poly(smile, INK, W_IN, closed=False)

        # Mustache (sits right above mouth)
        if cfg["must"] is not None:
            draw_mustache(c, cx, head_cy + 94, scale=1.08 if cfg["big_hat"] else 0.96,
                          style=cfg["must"], color=cfg["must_col"], shadow=cfg["must_sh"], face_dx=face_dx)

        # Sweat drops when scared
        if expr == "scared":
            for sx, sy, sc in [(cx + 210, head_cy - 28, 1.0), (cx + 248, head_cy + 45, 0.72)]:
                drop = []
                drop += c.bezier((sx, sy - 38*sc), (sx + 26*sc, sy + 2*sc), (sx + 24*sc, sy + 32*sc), (sx, sy + 34*sc), 14)
                drop += c.bezier((sx, sy + 34*sc), (sx - 24*sc, sy + 32*sc), (sx - 26*sc, sy + 2*sc), (sx, sy - 38*sc), 14)
                c.draw_shape_with_crescent(drop, SWEAT, SWEAT_SH, rim=WHITE, thickness=W_IN - 2)

    # --- 6. WIDE-BRIM SLOUCH HAT (covers top third of head) ---
    if not cfg["suit"]:
        draw_slouch_hat(c, cx, head_cy - 148, scale=1.02, tilt_deg=cfg["hat_tilt"],
                        big=cfg["big_hat"], pin_side="left", is_back=(view == "back"))

    return c.to_pil()


def draw_emu_puppet(hero=False, view="front", expr="smug", wearing_hat=False):
    """
    Redesigned cartoon Emu matching the soldier ink & cel logic:
    - Lumpy scruffy feather body #6B4A32 / #4A3222 / #8A6644 with spiky tufts
    - Long thin neck #8C6A4E, small head, flat beak #3A2A1E
    - Soldier-style eyes with orange ring #E8A33D + heavy lowered brow (smug!)
    - Thin dark legs #2B2118 with 3 toes
    - Hero Emu: slightly bigger + pale scar over left eye (+ optional stolen slouch hat)
    """
    c = Canvas(S)
    cx = S * 0.5
    sc = 1.08 if hero else 0.96

    if view == "top_down":
        # Scruffy lumpy feathered back from above + neck extending forward
        body_pts = []
        n = 48
        for i in range(n):
            a = 2 * math.pi * i / n
            spike = 1.0 + (0.14 if i % 3 == 0 else -0.02)
            body_pts.append((cx + math.cos(a) * 215 * sc * spike, S*0.54 + math.sin(a) * 265 * sc * spike))
        c.draw_shape_with_crescent(body_pts, EMU_BODY, EMU_SHAD, rim=EMU_HI, thickness=W_OUT)
        # Neck connecting body to head
        c.draw_shape_with_crescent([(cx - 38*sc, S*0.40), (cx + 38*sc, S*0.40), (cx + 32*sc, S*0.27), (cx - 32*sc, S*0.27)], EMU_NECK, EMU_NECK_SH, thickness=W_OUT)
        c.draw_shape_with_crescent(c.ellipse_pts(cx, S*0.24, 72*sc, 82*sc), EMU_NECK, EMU_NECK_SH, thickness=W_OUT)
        c.draw_shape_with_crescent([(cx - 32*sc, S*0.18), (cx + 32*sc, S*0.18), (cx, S*0.09)], EMU_BEAK, INK, thickness=W_IN)
        return c.to_pil()

    base_y = 1480
    flip = -1.0 if view == "3q_left" else 1.0

    # --- 1. THIN DARK LEGS + 3 TOES ---
    hip_y = base_y - 365 * sc
    for sgn, x_off in ((-1, -74*sc), (1, 68*sc)):
        kx = cx + x_off + flip * 22
        ky = hip_y + 175 * sc
        fx = cx + x_off
        fy = base_y - 26
        c.stroke_poly([(cx + x_off, hip_y), (kx, ky), (fx, fy)], EMU_LEG, W_OUT + 10, closed=False)
        # 3 toes
        c.stroke_poly([(fx, fy), (fx - 56*sc, base_y - 6)], EMU_LEG, W_IN + 4, closed=False)
        c.stroke_poly([(fx, fy), (fx + 4*sc, base_y + 6)],  EMU_LEG, W_IN + 4, closed=False)
        c.stroke_poly([(fx, fy), (fx + 58*sc, base_y - 6)], EMU_LEG, W_IN + 4, closed=False)

    # --- 2. SCRUFFY LUMPY FEATHER BODY WITH SPIKY TUFTS ---
    bx = cx - (flip * 45 * sc if view in ("3q_left", "3q_right") else 0)
    by = hip_y - 125 * sc
    rx = (285 if view in ("3q_left", "3q_right") else 235) * sc
    ry = 220 * sc
    body_pts = []
    n = 60
    for i in range(n):
        a = 2 * math.pi * i / n
        # Spiky scruffy feather tufts around perimeter
        tuft = 1.0 + (0.14 if (i % 4 == 0) else (0.06 if i % 4 == 2 else -0.04))
        # Extra tail scruff on back side
        if view in ("3q_left", "3q_right") and math.cos(a) * flip < -0.5:
            tuft += 0.14
        body_pts.append((bx + math.cos(a) * rx * tuft, by + math.sin(a) * ry * tuft))

    def body_feathers(sub: Canvas):
        # A few clean comic feather tuft arcs inside body
        for fx, fy in [(bx - 80*sc, by - 25*sc), (bx + 45*sc, by + 35*sc), (bx - 25*sc, by + 85*sc)]:
            arc = sub.bezier((fx - 34*sc, fy), (fx - 10*sc, fy + 24*sc), (fx + 10*sc, fy + 24*sc), (fx + 34*sc, fy), 14)
            sub.stroke_poly(arc, EMU_SHAD, W_IN, closed=False)

    c.draw_shape_with_crescent(body_pts, EMU_BODY, EMU_SHAD, rim=EMU_HI, shadow_shift=(-0.22, 0.18), thickness=W_OUT, extra_clip_fn=body_feathers)

    # --- 3. LONG THIN NECK ---
    nx0 = bx + (flip * 125 * sc if view in ("3q_left", "3q_right") else 0)
    ny0 = by - 145 * sc
    hx_c = nx0 + (flip * 55 * sc if view in ("3q_left", "3q_right") else (28 if expr == "smug" else 0))
    hy_c = ny0 - 385 * sc
    if expr == "dodge":
        hx_c += flip * 95 * sc
        hy_c += 45 * sc

    # Neck ribbon polygon (tapered, curved)
    neck_l = c.bezier((nx0 - 52*sc, ny0 + 35*sc), (nx0 - 44*sc, (ny0+hy_c)*0.5), (hx_c - 38*sc, hy_c + 120*sc), (hx_c - 34*sc, hy_c + 40*sc), 20)
    neck_r = c.bezier((hx_c + 34*sc, hy_c + 40*sc), (hx_c + 38*sc, hy_c + 120*sc), (nx0 + 44*sc, (ny0+hy_c)*0.5), (nx0 + 52*sc, ny0 + 35*sc), 20)
    c.draw_shape_with_crescent(neck_l + neck_r, EMU_NECK, EMU_NECK_SH, rim=EMU_HI, shadow_shift=(-0.28, 0.0), thickness=W_OUT)

    # --- 4. SMALL HEAD + TUFT CREST ---
    head_pts = c.ellipse_pts(hx_c, hy_c, 118*sc, 102*sc, n=56)
    c.draw_shape_with_crescent(head_pts, EMU_NECK, EMU_NECK_SH, rim=EMU_HI, shadow_shift=(-0.22, 0.1), thickness=W_OUT)
    # Little spiky head feathers on top
    for dx, dy in [(-24, -100), (4, -112), (30, -98)]:
        c.stroke_poly([(hx_c + dx*sc, hy_c + dy*sc + 14*sc), (hx_c + dx*sc + 8*sc, hy_c + dy*sc - 34*sc)], INK, W_IN, closed=False)

    if view != "back":
        # Flat wide beak #3A2A1E
        if view in ("3q_left", "3q_right"):
            beak = [
                (hx_c + flip*65*sc, hy_c + 4*sc),
                (hx_c + flip*205*sc, hy_c + 24*sc),
                (hx_c + flip*195*sc, hy_c + 52*sc),
                (hx_c + flip*62*sc, hy_c + 56*sc),
            ]
        else:
            beak = [
                (hx_c - 58*sc, hy_c + 22*sc),
                (hx_c + 58*sc, hy_c + 22*sc),
                (hx_c + 42*sc, hy_c + 82*sc),
                (hx_c,         hy_c + 96*sc),
                (hx_c - 42*sc, hy_c + 82*sc),
            ]
        c.draw_shape_with_crescent(beak, EMU_BEAK, INK, thickness=W_OUT - 2)

        # Eyes: orange ring #E8A33D + white circle + black dot + white glint + heavy lowered smug brow
        eye_xs = [hx_c - 46*sc, hx_c + 46*sc] if view == "front" else [hx_c + flip*22*sc]
        ey = hy_c - 12*sc
        for ex in eye_xs:
            c.circle(ex, ey, 36*sc, EMU_RING, INK, W_IN)
            c.circle(ex, ey, 25*sc, WHITE, INK, W_IN - 4)
            c.circle(ex + (flip*4 if view != "front" else 0), ey + 2, 12*sc, INK, None, 0)
            c.circle(ex + 5, ey - 5, 4.5*sc, WHITE, None, 0)
            # Heavy lowered smug brow
            lid_pts = [(ex - 42*sc, ey - 42*sc), (ex + 42*sc, ey - 42*sc), (ex + 42*sc, ey - 6*sc), (ex - 42*sc, ey - 10*sc)]
            sub = Canvas(S)
            sub.fill_poly(lid_pts, EMU_NECK)
            em = np.zeros((S, S), dtype=np.uint8)
            cv2.fillPoly(em, [c._poly_pts(c.ellipse_pts(ex, ey, 37*sc, 37*sc))], 255, lineType=cv2.LINE_AA)
            sub.img[:, :, 3] = np.minimum(sub.img[:, :, 3], em)
            c._alpha_blend(sub.img)
            c.stroke_poly([(ex - 42*sc, ey - 12*sc), (ex + 42*sc, ey - 4*sc)], INK, 14, closed=False)

        # Pale scar over left eye for Hero Emu
        if hero:
            sx = eye_xs[0]
            c.stroke_poly([(sx - 28*sc, ey - 46*sc), (sx + 18*sc, ey + 44*sc)], SCAR_COL, 11, closed=False)
            c.stroke_poly([(sx - 16*sc, ey - 14*sc), (sx - 2*sc, ey - 22*sc)], SCAR_COL, 6, closed=False)

    if wearing_hat:
        draw_slouch_hat(c, hx_c, hy_c - 86*sc, scale=0.62*sc, tilt_deg=-10, big=False, pin_side="left")

    return c.to_pil()


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    sprites = {}

    # Generate full library of characters, angles, expressions
    specs = [
        ("meredith_front_neutral",  lambda: draw_human_puppet("meredith", "front", "neutral", "closed")),
        ("meredith_front_shout",    lambda: draw_human_puppet("meredith", "front", "angry",   "shout")),
        ("meredith_front_talk",     lambda: draw_human_puppet("meredith", "front", "neutral", "talk_o")),
        ("meredith_front_scared",   lambda: draw_human_puppet("meredith", "front", "scared",  "talk_o")),
        ("meredith_front_blink",    lambda: draw_human_puppet("meredith", "front", "blink",   "closed")),
        ("meredith_3q_left",        lambda: draw_human_puppet("meredith", "3q_left", "angry", "shout")),
        ("meredith_3q_right",       lambda: draw_human_puppet("meredith", "3q_right", "neutral", "talk_o")),
        ("meredith_back",           lambda: draw_human_puppet("meredith", "back", "neutral",  "closed")),
        ("meredith_top",            lambda: draw_human_puppet("meredith", "top_down", "neutral", "closed")),

        ("blond_front_scared",      lambda: draw_human_puppet("private_blond", "front", "scared", "talk_o")),
        ("blond_front_neutral",     lambda: draw_human_puppet("private_blond", "front", "neutral", "closed")),
        ("blond_front_shout",       lambda: draw_human_puppet("private_blond", "front", "scared", "shout")),
        ("blond_3q_left",           lambda: draw_human_puppet("private_blond", "3q_left", "scared", "closed")),
        ("blond_3q_right",          lambda: draw_human_puppet("private_blond", "3q_right", "neutral", "talk_o")),
        ("blond_back",              lambda: draw_human_puppet("private_blond", "back", "neutral", "closed")),
        ("blond_top",               lambda: draw_human_puppet("private_blond", "top_down", "neutral", "closed")),

        ("mac_front_angry",         lambda: draw_human_puppet("gunner_mac", "front", "angry", "closed")),
        ("mac_front_scared",        lambda: draw_human_puppet("gunner_mac", "front", "scared", "shout")),
        ("mac_3q_right",            lambda: draw_human_puppet("gunner_mac", "3q_right", "angry", "talk_o")),
        ("mac_back",                lambda: draw_human_puppet("gunner_mac", "back", "neutral", "closed")),

        ("farmer_front_angry",      lambda: draw_human_puppet("farmer_jack", "front", "angry", "shout")),
        ("farmer_3q_right",         lambda: draw_human_puppet("farmer_jack", "3q_right", "scared", "talk_o")),
        ("farmer_back",             lambda: draw_human_puppet("farmer_jack", "back", "neutral", "closed")),

        ("minister_front_smug",     lambda: draw_human_puppet("minister", "front", "smug", "closed")),
        ("minister_front_talk",     lambda: draw_human_puppet("minister", "front", "smug", "talk_o")),

        ("emu_hero_front_smug",     lambda: draw_emu_puppet(hero=True,  view="front",    expr="smug")),
        ("emu_hero_3q_left",        lambda: draw_emu_puppet(hero=True,  view="3q_left",  expr="smug")),
        ("emu_hero_3q_right",       lambda: draw_emu_puppet(hero=True,  view="3q_right", expr="smug")),
        ("emu_hero_hat_front",      lambda: draw_emu_puppet(hero=True,  view="front",    expr="smug", wearing_hat=True)),
        ("emu_hero_dodge",          lambda: draw_emu_puppet(hero=True,  view="3q_right", expr="dodge")),
        ("emu_reg_front",           lambda: draw_emu_puppet(hero=False, view="front",    expr="smug")),
        ("emu_reg_3q_left",         lambda: draw_emu_puppet(hero=False, view="3q_left",  expr="smug")),
        ("emu_reg_3q_right",        lambda: draw_emu_puppet(hero=False, view="3q_right", expr="smug")),
        ("emu_reg_top",             lambda: draw_emu_puppet(hero=False, view="top_down", expr="smug")),
    ]

    for name, fn in specs:
        im = fn()
        p = os.path.join(OUT_DIR, f"{name}.png")
        im.save(p)
        sprites[name] = im

    # Build a 4x4 visual inspection sheet on a warm diorama-like tan background
    picks = [
        "meredith_front_shout", "meredith_3q_left", "meredith_back", "meredith_top",
        "blond_front_scared", "blond_3q_right", "mac_front_angry", "farmer_front_angry",
        "minister_front_smug", "meredith_front_scared", "blond_front_shout", "mac_front_scared",
        "emu_hero_front_smug", "emu_hero_hat_front", "emu_hero_3q_right", "emu_reg_top",
    ]
    tw, th = 360, 360
    sheet = Image.new("RGB", (tw * 4, th * 4), (175, 148, 112))
    draw = ImageDraw.Draw(sheet)
    for idx, key in enumerate(picks):
        r, col = divmod(idx, 4)
        tile = sprites[key].resize((tw, th), Image.LANCZOS)
        sheet.paste(tile, (col * tw, r * th), tile)
        draw.rectangle([col*tw, r*th, col*tw + 210, r*th + 24], fill=(27, 22, 32))
        draw.text((col*tw + 6, r*th + 5), key, fill=(255, 255, 255))
    sheet.save(SHEET_PATH, quality=92)
    print(f"Saved {len(specs)} sprites to {OUT_DIR} and sheet to {SHEET_PATH}")

if __name__ == "__main__":
    main()
