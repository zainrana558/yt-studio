"""
testsheet.py: an approval sheet for one asset, or the contact sheets for the whole library.

    python3 testsheet.py character medieval knight 3      # a generated person: turnaround, poses, held items
    python3 testsheet.py look rider_heavy                 # a hand-made look file
    python3 testsheet.py prop sword_arming                # an item: angles, held through a swing, worn
    python3 testsheet.py species dog                      # an animal: views, gaits, poses
    python3 testsheet.py motion sword_slash               # a move on three different bodies, frame by frame
    python3 testsheet.py catalog                          # contact sheets of everything (characters, animals,
                                                          #   props, motions)
Sheets go to sheets_out/ (or pass --out <folder>). Grey background, same light as the renders.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "rig")]

import cairo  # noqa: E402

import beast as BE  # noqa: E402
import bird as BD  # noqa: E402
import items as IT  # noqa: E402
import vehicles as VH  # noqa: E402
from generate import Generator  # noqa: E402
from motionlib import Motions  # noqa: E402

BG = (0.64, 0.64, 0.62)
BG2 = (0.6, 0.6, 0.58)
INK = (0.12, 0.11, 0.1)
G = Generator()
LIB = G.lib
M = Motions()

# which hands a motion is shown with, when the character does not carry the right item
CLIP_ITEMS = {
    "sword_slash": {"r": "sword_arming", "l": "shield_heater"}, "block": {"r": "sword_arming", "l": "shield_heater"},
    "shield_block": {"r": "sword_arming", "l": "shield_heater"}, "idle_weapon": {"r": "sword_arming"},
    "overhead_strike": {"r": "axe_dane"}, "thrust": {"r": "spear_simple", "l": "scutum"},
    "shoot_bow": {"l": "bow_long"}, "aim_fire": {"r": "rifle"}, "throw": {"r": "spear_simple"}, "dig": {"r": "shovel"},
    "run_rifle": {"r": "rifle"}, "walk_rifle": {"r": "rifle"}, "reload": {"r": "rifle"},
    "pistol_fire": {"r": "pistol"}, "grenade_throw": {"r": "grenade"}, "drink": {"r": "canteen"},
    "sweep": {"r": "broom"}, "hammer_forge": {"r": "hammer"}, "cast_fish": {"r": "fishing_rod"},
    "fan": {"r": "hand_fan"},
}
UNARMED = {"walk", "march", "run", "sneak", "limp", "punch_jab", "punch_cross", "kick", "idle_guard", "hit_head", "hit_body", "wave", "point", "cheer", "salute",
           "bow", "shrug", "talk", "carry", "push", "pull", "climb", "jump", "get_up", "fall_back", "knockdown",
           "death", "sit_ground", "kneel", "crouch", "duck", "dodge_back", "crawl", "stagger", "laugh",
           "celebrate", "sit_chair", "look_around", "pick_up", "clap", "dance", "hands_up", "pray", "sleep",
           "stretch", "beckon", "cower", "pedal"}


def canvas(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, int(w), int(h))
    c = cairo.Context(s)
    c.set_source_rgb(*BG)
    c.paint()
    c.select_font_face("DejaVu Sans")
    return s, c


def text(c, x, y, s, size=15, col=INK, bold=False):
    c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    c.set_source_rgb(*col)
    c.move_to(x, y)
    c.show_text(s)
    c.new_path()


def band(c, y, h, w, k):
    if k % 2:
        c.set_source_rgb(*BG2)
        c.rectangle(0, y, w, h)
        c.fill()


def mark(c, x, y, w, h):
    c.set_source_rgb(0.8, 0.15, 0.1)
    c.set_line_width(3)
    c.rectangle(x + 3, y + 3, w - 6, h - 6)
    c.stroke()


def save(s, out, name):
    os.makedirs(out, exist_ok=True)
    p = os.path.join(out, name)
    s.write_to_png(p)
    print(p)
    return p


def item_fit(c, sp, ang, x, y, w, h, sc_max):
    """draw an item scaled and centred to fit the box (x, y, w, h)"""
    rec = cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None)
    rc = cairo.Context(rec)
    IT.draw_at(rc, sp, {}, (0, 0), ang, 100, 3.0, 0.3)
    ex, ey, ew, eh = rec.ink_extents()
    k = min(w / max(ew, 1), h / max(eh, 1), sc_max / 100)
    ox = x + w / 2 - (ex + ew / 2) * k
    oy = y + h / 2 - (ey + eh / 2) * k
    IT.draw_at(c, sp, {}, (ox, oy), ang, 100 * k, 3.0, 0.3)


def person(look, hands=None, scale=230, seed=0):
    lk = dict(look)
    if hands is not None:
        lk["hands"] = dict(hands)
    return LIB.character(lk, scale=scale, seed=seed)


# ------------------------------------------------------------------ one motion as a strip
def set_piece(ch, clip, yaw=1.15):
    """a set piece the move needs (a chair under sit_chair), placed for the clip's last pose, or None"""
    if not clip.get("set"):
        return None
    sp = LIB.raw("props", clip["set"]["item"])
    pose, root = M.sample(clip, clip["duration"], body=ch.look.get("prop"))
    S = ch.solve(pose, yaw)[0]
    low = min(S[k][1] for k in ("l_ankle", "r_ankle", "l_toe", "r_toe"))
    j = S[clip["set"].get("under", "hip")]
    seat = -sp["attach"].get("seat", [0, -0.27])[1]
    k = max(0.5, (j[1] - low) / seat)       # the seat meets the bottom of the hips
    return sp, j[0] * ch.scale, k, 1 if math.sin(yaw) >= 0 else -1


def draw_set(c, setp, ch, x, y, t):
    """draw set_piece()'s result for a body drawn at ground point (x, y)"""
    if not setp:
        return
    sp, dx, k, fd = setp
    c.save()
    c.translate(x + dx, y)
    c.scale(fd, 1)
    IT.draw_at(c, sp, {}, (0, 0), 0.0, ch.scale * k, ch.scale * 0.012, t)
    c.restore()


def strip(c, ch, clip, x0, y0, cw, chh, nf, yaw=1.15):
    d = clip["duration"]
    imp = M.impact_time(clip)
    H = ch.look["height"] * ch.scale
    ts = [d * f / (nf - 1) if not clip["loop"] else d * f / nf for f in range(nf)]
    if imp is not None:  # put one frame exactly on the impact
        ts[min(range(nf), key=lambda f: abs(ts[f] - imp))] = imp
    shift, fit = 0.0, 1.0              # centre the drawn body in its cell (a lean, a lunge or a body lying flat)
    xs_all, cs, rise = [], [], 0.0
    for t in ts:
        pose, root = M.sample(clip, t, body=ch.look.get("prop"))
        S = ch.solve(pose, yaw)[0]
        low = min(S[k][1] for k in ("l_ankle", "r_ankle", "l_toe", "r_toe"))
        ca, sa = math.cos(root["rot"]), math.sin(root["rot"])
        pts = list(S.values()) + [(S["head"][0] + 0.1, S["head"][1] + 0.2), (S["head"][0] - 0.1, S["head"][1])]
        xs = [(v[0] * ca + (v[1] - low) * sa) * ch.scale for v in pts]   # screen x after the body turn (head + hat)
        xs_all += xs
        cs.append((min(xs) + max(xs)) / 2)
        rise = max(rise, root["y"] if clip.get("lock_feet") is not False else 0.0)
    shift = sum(cs) / len(cs)
    span = max(xs_all) - min(xs_all) + 0.06 * ch.scale
    if span > cw * 0.92:                 # a body lying flat is longer than its cell: draw it a little smaller
        fit = cw * 0.92 / span
    setp = set_piece(ch, clip, yaw)
    for f, t in enumerate(ts):
        pose, root = M.sample(clip, t, body=ch.look.get("prop"))
        x = x0 + f * cw + cw / 2 - shift * fit
        if "speed" not in clip.get("root", {}):
            x += root["x"] * H * fit    # the foot lock: planted feet stay where they are
        y = y0 + chh - 38 - (0 if clip.get("lock_feet") is False else root["y"]) * H
        c.save()                       # each frame stays in its own cell (long poles no longer cross into the next)
        top = y0 - chh * 0.4 if rise > 0.05 else y0 + 1        # only a jump may rise above its row
        c.rectangle(x0 + f * cw + 1, top, cw - 2, y0 + chh - top)
        c.clip()
        gone = {k: ch.props.pop(k) for k in M.thrown(clip, t) if k in ch.props}   # a thrown item leaves the hand
        if fit != 1.0:
            c.translate(x, y)
            c.scale(fit, fit)
            c.translate(-x, -y)
        draw_set(c, setp, ch, x, y, t)
        ch.draw(c, x, y, t, pose, yaw, rot=root["rot"], squash=root["squash"])
        ch.props.update(gone)
        c.restore()
        if t == imp:
            mark(c, x0 + f * cw, y0, cw, chh)


def motion_person(name, look_key=("ww1", "tommy", 4), scale=230):
    look = G.look(*look_key)
    if name in CLIP_ITEMS:
        hands = CLIP_ITEMS[name]
        era = {"sword_arming": ("medieval", "knight", 4), "axe_dane": ("viking", "raider", 4),
               "spear_simple": ("roman", "legionary", 4), "bow_long": ("medieval", "archer", 4),
               "shovel": ("victorian", "worker", 4)}.get(hands.get("r") or hands.get("l"))
        if era and look_key == ("ww1", "tommy", 4):
            look = G.look(*era)
        if name == "throw":
            look = G.look("steppe", "horse_archer", 4)
        return person(look, hands, scale)
    return person(look, {} if name in UNARMED else None, scale)


# ------------------------------------------------------------------ sheets for one asset
def sheet_character(look, title, out, fname):
    ch = person(look, None, 300, look.get("generated", {}).get("seed", 0))
    bare = person(look, {}, 300)
    cw, chh = 230, 470
    yaws = [0.0, 0.55, 1.2, 1.57, -0.9]
    P = M.poses("biped")
    poses = ["guard", "weapon_ready", "slash_wind", "slash_hit", "crouch", "kneel", "wave_up"]
    s, c = canvas(cw * max(len(yaws) + 1, len(poses)), chh * 2 + 70)
    text(c, 14, 30, title, 20, bold=True)
    for i, yw in enumerate(yaws):
        ch.draw(c, cw * i + cw / 2, 60 + chh - 40, 0.4, {}, yw)
        text(c, cw * i + 10, 60 + chh - 12, f"yaw {yw}", 12)
    bare.draw(c, cw * len(yaws) + cw / 2, 60 + chh - 40, 0.4, {}, 0.55)
    text(c, cw * len(yaws) + 10, 60 + chh - 12, "no items", 12)
    for i, pn in enumerate(poses):
        ch.draw(c, cw * i + cw / 2, 60 + 2 * chh - 40, 0.4, P[pn], 1.15)
        text(c, cw * i + 10, 60 + 2 * chh - 12, pn, 12)
    return save(s, out, fname)


def sheet_prop(name, out):
    sp = LIB.raw("props", name)
    size = sp.get("size", 0.5)
    s, c = canvas(1600, 820)
    text(c, 14, 30, f"prop {name}: {sp.get('name', '')}  ({sp.get('category', '')})", 20, bold=True)
    sc = min(260 / max(size, 0.25), 650)
    for i, a in enumerate((0.0, -math.pi / 4, -math.pi / 2, math.pi / 5)):
        x, y = 200 + i * 300, 260
        IT.draw_at(c, sp, {"draw": 0.6 if i == 1 else 0.0}, (x - math.cos(a) * size * sc * 0.4,
                                                             y - math.sin(a) * size * sc * 0.4), a, sc, 3.0, 0.3)
        c.set_source_rgb(0.8, 0.15, 0.1)
        c.arc(x - math.cos(a) * size * sc * 0.4, y - math.sin(a) * size * sc * 0.4, 4, 0, 6.3)
        c.fill()
    text(c, 14, 420, "red dot = grip. Below: held in the right hand through a swing, then worn at its mount.", 13)
    look = G.look("medieval", "peasant", 2)
    ch = person(dict(look, worn={}), {"r": name}, 250)
    P = M.poses("biped")
    for i, pn in enumerate(["stand", "weapon_ready", "slash_wind", "slash_hit", "thrust_out"]):
        ch.draw(c, 120 + i * 220, 790, 0.3, P[pn], 1.15)
        text(c, 70 + i * 220, 812, pn, 12)
    mount = sp.get("attach", {}).get("mount", "hip")
    w = person(dict(look, worn={mount if mount != "hand" else "hip": name}), {}, 250)
    w.draw(c, 1250, 790, 0.3, {}, 1.0)
    w.draw(c, 1450, 790, 0.3, {}, -1.0)
    text(c, 1200, 812, f"worn: {mount}", 12)
    return save(s, out, f"prop_{name}.png")


def make_animal(name, scale):
    sp = LIB.raw("species", name)
    if sp.get("skeleton") == "bird":
        return sp, BD.Bird(sp, scale=scale * 1.3 * min(1.4, max(0.8, (0.16 / sp.get("size", 0.15)) ** 0.3)))
    b = BE.Beast(sp)
    b.scale = scale * min(1.5, max(0.9, 1 / (sp.get("size", 1) ** 0.3)))
    return sp, b


def still(sp, rig):
    return rig.pose("stand", 0, 0.3) if sp.get("skeleton") == "bird" else rig.pose("stand", 0, 0, 0.3)


def draw_animal(c, sp, rig, x, y, st, facing=1):
    if sp.get("skeleton") == "bird":
        rig.draw(c, x, y, st, facing)
    else:
        rig.draw(c, x, y, st, math.pi / 2 * facing)


def sheet_species(name, out):
    sp, rig = make_animal(name, 120)
    bird = sp.get("skeleton") == "bird"
    sk = "bird" if bird else "beast"
    clips = M.names(sk)
    cw, chh = 260, 240
    s, c = canvas(cw * 8 + 140, chh * (len(clips) + 1) + 50)
    text(c, 14, 30, f"{'bird' if bird else 'animal'} {name}", 20, bold=True)
    for i, f in enumerate((1, -1)):
        st = still(sp, rig)
        draw_animal(c, sp, rig, 220 + i * 300, 50 + chh - 30, st, f)
    if not bird:
        for i, yw in enumerate((0.9, 2.2)):
            rig.draw(c, 820 + i * 300, 50 + chh - 30, rig.pose("stand", 0, 0, 0.3), yw)
    for r, n in enumerate(clips):
        y0 = 50 + chh * (r + 1)
        band(c, y0, chh, cw * 8 + 140, r)
        clip = M.clip(sk, n)
        d = clip["duration"]
        for f in range(8):
            t = d * f / 7 if not clip["loop"] else d * f / 8
            st, _ = M.drive(rig, clip, t)
            draw_animal(c, sp, rig, 140 + f * cw + cw / 2, y0 + chh - 30, st, 1)
        text(c, 10, y0 + chh / 2, n, 14)
    return save(s, out, f"species_{name}.png")


def sheet_motion(name, out):
    clip = M.clip("biped", name)
    bodies = [("ww1", "tommy", 4, "slim"), ("medieval", "peasant", 3, "heavy"), ("victorian", "lady", 1, "woman")]
    cw, chh, nf = 170, 300, 10
    s, c = canvas(140 + cw * nf, 60 + chh * len(bodies))
    ev = ", ".join(f"{e['type']} {e['t']}s" for e in clip["events"]) or "no events"
    text(c, 14, 30, f"motion {name}: {clip['duration']}s{' loop' if clip['loop'] else ''}, mask {clip['mask']}, {ev}",
         18, bold=True)
    for r, (era, role, seed, body) in enumerate(bodies):
        base = motion_person(name)
        look = G.look(era, role, seed, body)
        ch = person(look, base.look["hands"], 230)
        band(c, 60 + r * chh, chh, 140 + cw * nf, r)
        strip(c, ch, clip, 140, 60 + r * chh, cw, chh, nf)
        text(c, 10, 60 + r * chh + chh / 2, f"{role}", 13)
        text(c, 10, 60 + r * chh + chh / 2 + 16, body or "", 11)
    return save(s, out, f"motion_{name}.png")


# ------------------------------------------------------------------ contact sheets
def catalog_characters(out, seeds=(1, 2)):
    cast = [(e, r) for e in G.eras() for r in G.roles(e)]
    cols, cw, chh = 11, 220, 470
    files = []
    for seed in seeds:
        rows = (len(cast) + cols - 1) // cols
        s, c = canvas(cols * cw, rows * chh + 50)
        text(c, 14, 32, f"Characters: {len(G.eras())} eras, {len(cast)} roles (seed {seed}; every seed gives "
                        f"a new person)", 20, bold=True)
        for i, (era, role) in enumerate(cast):
            x0, y0 = (i % cols) * cw, 50 + (i // cols) * chh
            ch = G.character(era, role, seed, scale=380)
            c.save(); c.rectangle(x0 + 1, y0 + 1, cw - 2, chh - 2); c.clip()   # long weapons stay in their cell
            ch.draw(c, x0 + cw / 2, y0 + chh - 45, 1.0 + i * 0.13, {}, 0.55)
            c.restore()
            text(c, x0 + 8, y0 + chh - 14, f"{era} {role}", 14)
        files.append(save(s, out, f"1_characters_seed{seed}.png"))
    # one role, many people: the variety a single era/role gives
    cols, n = 10, 20
    s, c = canvas(cols * cw, 2 * chh + 50)
    text(c, 14, 32, "One role, 10 seeds: medieval peasant (top) and ww1 tommy (bottom)", 20, bold=True)
    for r, (era, role) in enumerate((("medieval", "peasant"), ("ww1", "tommy"))):
        for i in range(cols):
            ch = G.character(era, role, 100 + i, scale=380)
            c.save(); c.rectangle(i * cw + 1, 50 + r * chh + 1, cw - 2, chh - 2); c.clip()
            ch.draw(c, i * cw + cw / 2, 50 + (r + 1) * chh - 45, 0.5, {}, 0.55)
            c.restore()
    files.append(save(s, out, "1_characters_variety.png"))
    files.append(catalog_new_characters(out))
    return files


NEW_ROLES = [("aztec", "eagle_warrior"), ("aztec", "priest"), ("aztec", "farmer"), ("china", "soldier"),
             ("china", "general"), ("china", "scholar"), ("china", "peasant"), ("persia", "immortal"),
             ("persia", "king"), ("persia", "archer"), ("modern", "doctor"), ("modern", "firefighter"),
             ("modern", "builder"), ("modern", "soldier")]


def catalog_new_characters(out, seeds=(1, 2, 3, 4)):
    cw, chh = 220, 470
    cols = len(seeds) * 2
    rows = (len(NEW_ROLES) + 1) // 2
    s, c = canvas(cols * cw + 20, rows * chh + 50)
    text(c, 14, 32, f"New this batch: {len(NEW_ROLES)} roles, 4 seeds each (Aztec, China, Persia, modern jobs; "
                    f"the modern soldier is the darker, fixed one)", 20, bold=True)
    for i, (era, role) in enumerate(NEW_ROLES):
        for j, seed in enumerate(seeds):
            col = (i % 2) * len(seeds) + j
            x0, y0 = col * cw + (20 if i % 2 else 0), 50 + (i // 2) * chh
            ch = G.character(era, role, seed, scale=380)
            c.save(); c.rectangle(x0 + 1, y0 + 1, cw - 2, chh - 2); c.clip()
            ch.draw(c, x0 + cw / 2, y0 + chh - 45, 1.0 + j * 0.3, {}, (0.55, 1.15, 0.0, -0.6)[j])
            c.restore()
            if j == 0:
                text(c, x0 + 8, y0 + chh - 14, f"{era} {role}", 14, bold=True)
    return save(s, out, "1_characters_new.png")


def catalog_animals(out):
    beasts = [n for n in LIB.names("species") if LIB.raw("species", n).get("skeleton") == "beast"]
    birds = [n for n in LIB.names("species") if LIB.raw("species", n).get("skeleton") == "bird"]
    cols, cw, chh = 5, 440, 340
    rows_b = (len(beasts) + cols - 1) // cols
    rows_r = (len(birds) + cols - 1) // cols
    s, c = canvas(cols * cw, 50 + (rows_b + rows_r) * chh + 40)
    text(c, 14, 32, f"Animals: {len(beasts)} four-legged on one skeleton, {len(birds)} birds on another "
                    "(the horse keeps its own rig)", 20, bold=True)
    for i, n in enumerate(beasts):
        sp, rig = make_animal(n, 160)
        x0, y0 = (i % cols) * cw, 50 + (i // cols) * chh
        draw_animal(c, sp, rig, x0 + cw / 2, y0 + chh - 50, still(sp, rig))
        text(c, x0 + 10, y0 + chh - 14, n, 16)
    yb = 50 + rows_b * chh + 20
    for i, n in enumerate(birds):
        sp, rig = make_animal(n, 150)
        x0, y0 = (i % cols) * cw, yb + (i // cols) * chh
        draw_animal(c, sp, rig, x0 + cw / 2, y0 + chh - 40, still(sp, rig))
        text(c, x0 + 10, y0 + chh - 12, n, 16)
    files = [save(s, out, "2_animals.png")]
    # animal moves
    rows = [("dog", "walk"), ("dog", "trot"), ("dog", "run"), ("deer", "run"), ("dog", "sit"), ("cow", "graze"),
            ("wolf", "howl"), ("goat", "rear"), ("cat", "lie_down"), ("crow", "hop"), ("crow", "fly"),
            ("eagle", "glide"), ("chicken", "peck"), ("tiger", "walk"), ("leopard", "run"), ("fox", "trot"),
            ("boar", "run"), ("llama", "graze"), ("zebra", "run"), ("seagull", "fly"), ("goose", "walk")]
    nf, cw, chh = 8, 220, 230
    s, c = canvas(150 + nf * cw, 50 + len(rows) * chh)
    text(c, 14, 32, "Animal moves (one clip file each, any species on the skeleton can use it)", 20, bold=True)
    for r, (n, cl) in enumerate(rows):
        sp, rig = make_animal(n, 110)
        sk = "bird" if sp.get("skeleton") == "bird" else "beast"
        clip = M.clip(sk, cl)
        y0 = 50 + r * chh
        band(c, y0, chh, 150 + nf * cw, r)
        d = clip["duration"]
        for f in range(nf):
            t = d * f / (nf - 1) if not clip["loop"] else d * f / nf
            st, _ = M.drive(rig, clip, t)
            lift = 20 if cl in ("fly", "glide") else 0
            draw_animal(c, sp, rig, 150 + f * cw + cw / 2, y0 + chh - 30 - lift, st)
        text(c, 10, y0 + chh / 2, f"{n} {cl}", 14)
        text(c, 10, y0 + chh / 2 + 16, f"{d}s" + (" loop" if clip["loop"] else ""), 11)
    files.append(save(s, out, "2_animal_moves.png"))
    return files


def catalog_props(out):
    props = [n for n in LIB.names("props") if LIB.raw("props", n).get("kind") == "shape"]
    props.sort(key=lambda n: (LIB.raw("props", n).get("category", ""), n))
    cols, cw, chh = 9, 260, 230
    rows = (len(props) + cols - 1) // cols
    s, c = canvas(cols * cw, 50 + rows * chh)
    text(c, 14, 32, f"Weapons and props: {len(props)} items, one drawing system, same outline and light as the "
                    "characters", 20, bold=True)
    for i, n in enumerate(props):
        sp = LIB.raw("props", n)
        x0, y0 = (i % cols) * cw, 50 + (i // cols) * chh
        size = sp.get("size", 0.5)
        flat = sp.get("set") or sp.get("category", "").startswith(("armour", "prop/container", "prop/music", "prop/paper", "set"))
        ang = -math.pi / 4 if size > 0.35 and not flat else 0
        item_fit(c, sp, ang, x0 + 10, y0 + 24, cw - 20, chh - 50, min(210 / max(size, 0.25), 560))
        text(c, x0 + 8, y0 + chh - 10, n, 13)
        text(c, x0 + 8, y0 + 16, sp.get("category", ""), 10, (0.3, 0.3, 0.3))
    return [save(s, out, "3_props.png")]


def catalog_motions(out):
    groups = [
        ("Moving", ["idle", "walk", "run", "sneak", "march", "limp", "jump", "climb", "push", "pull", "carry"]),
        ("Body and falls", ["crouch", "duck", "dodge_back", "kneel", "sit_ground", "fall_back", "get_up",
                            "knockdown", "death"]),
        ("Gestures", ["wave", "point", "cheer", "salute", "bow", "shrug", "talk", "dig"]),
        ("Fighting", ["idle_guard", "punch_jab", "punch_cross", "kick", "hit_head", "hit_body", "idle_weapon",
                      "sword_slash", "overhead_strike", "thrust", "block", "shield_block", "shoot_bow",
                      "aim_fire", "throw"]),
        ("New this batch", ["sweep", "hammer_forge", "cast_fish", "fan", "clap", "dance", "hands_up", "pray",
                            "sleep", "stretch", "beckon", "cower", "pedal"]),
        ("Batch 2", ["run_rifle", "walk_rifle", "crawl", "reload", "pistol_fire", "grenade_throw",
                            "stagger", "laugh", "celebrate", "sit_chair", "look_around", "pick_up", "drink"]),
    ]
    files = []
    nf, cw, chh = 8, 170, 290
    for gi, (title, names) in enumerate(groups):
        cw = 215 if title in ("Fighting", "New this batch", "Batch 2") else 170     # weapons need wider cells
        s, c = canvas(150 + nf * cw, 50 + len(names) * chh)
        text(c, 14, 32, f"Moves: {title.lower()} (red box = the impact frame that reactions sync to)", 20, bold=True)
        for r, n in enumerate(names):
            clip = M.clip("biped", n)
            y0 = 50 + r * chh
            band(c, y0, chh, 150 + nf * cw, r)
            strip(c, motion_person(n), clip, 150, y0, cw, chh, nf)
            text(c, 10, y0 + chh / 2, n, 15)
            text(c, 10, y0 + chh / 2 + 18, f"{clip['duration']}s" + (" loop" if clip["loop"] else ""), 11)
        files.append(save(s, out, f"4_moves_{gi + 1}_{title.split()[0].lower()}.png"))
    files.append(save(_layering(nf, cw, chh), out, "4_moves_9_layering.png"))
    return files


def _layering(nf, cw, chh):
    # layering and hit sync
    s, c = canvas(150 + nf * cw, 50 + 2 * chh)
    text(c, 14, 32, "Layering and timing: legs walk while the arms slash; the hit reaction starts on the punch's "
                    "impact frame", 18, bold=True)
    kn = person(G.look("medieval", "knight", 4), {"r": "sword_arming", "l": "shield_heater"}, 230)
    walk, sl = M.clip("biped", "walk"), M.clip("biped", "sword_slash")
    for f in range(nf):
        t = 0.85 * f / (nf - 1)
        p = M.layer(M.sample(walk, t)[0], M.sample(sl, t)[0], "upper")
        kn.draw(c, 150 + f * cw + cw / 2, 50 + chh - 38, t, p, 1.15)
    text(c, 10, 50 + chh / 2, "walk + slash", 15)
    a = person(G.look("ww1", "tommy", 4), {}, 220)
    b = person(G.look("ww1", "german", 2), {}, 220)
    pc, hh, guard = M.clip("biped", "punch_cross"), M.clip("biped", "hit_head"), M.clip("biped", "idle_guard")
    rs = M.react_start(pc, 0.0, hh)
    y0 = 50 + chh
    band(c, y0, chh, 150 + nf * cw, 1)
    for f in range(nf):
        t = 1.0 * f / (nf - 1)
        pa, ra = M.sample(pc, t)
        pb, rb = M.sample(hh, t - rs) if t >= rs else M.sample(guard, t)
        x = 150 + f * cw + cw / 2
        a.draw(c, x - 52 + ra["x"] * 130, y0 + chh - 38, t, pa, 1.2)
        b.draw(c, x + 52 - rb["x"] * 130, y0 + chh - 38, t, pb, -1.15)
        if abs(t - rs) < 0.072:
            mark(c, 150 + f * cw, y0, cw, chh)
    text(c, 10, y0 + chh / 2, "punch + hit", 15)
    text(c, 10, y0 + chh / 2 + 18, f"reaction at {rs:.2f}s", 11)
    return s


# ------------------------------------------------------------------ vehicles
VEHICLE_SHOW = [  # vehicle, its clips, who rides it (era, role, seed), the animal at the hitch
    ("tank", ["drive", "fire"], ("ww2", "british", 2), None),
    ("biplane", ["taxi", "fly", "dive_climb"], ("ww1", "tommy", 4), None),
    ("jeep", ["drive"], ("modern", "soldier", 3), None),
    ("cart", ["roll"], ("medieval", "peasant", 3), "horse_bay"),
    ("chariot", ["gallop_chariot"], ("egypt", "soldier", 2), "horse_grey"),
    ("cannon", ["fire_cannon"], ("napoleonic", "infantry", 3), None),
    ("rowboat", ["row"], ("pirate", "sailor", 2), None),
    ("bicycle", ["cycle"], ("victorian", "gentleman", 2), None),
    ("motorcycle", ["drive"], ("ww2", "british", 5), None),
    ("helicopter", ["hover", "heli_fly"], ("modern", "soldier", 4), None),
    ("longship", ["row", "sail"], ("viking", "raider", 3), None),
]


def draw_vehicle_scene(c, spec, clip, t, x, y, sc, riders, animal=None, facing=1):
    """one vehicle at time t with its riders in their seats (hidden below the rim) and an animal in the shafts.
    x, y: the vehicle's ground origin on screen. Returns the vehicle root (for a moving ground)."""
    st, root = VH.sample(clip, t, spec)
    seats = spec.get("attach", {}).get("seats", {})
    if animal:                                  # the horse walks or gallops in the shafts, drawn first
        horse, gait, period, speed = animal
        hx, hy = VH.hitch(spec, x, y, sc, facing)
        horse.draw(c, hx - facing * 0.28 * horse.scale, y, facing,
                   horse.pose(gait, (t / period) % 1.0, speed, t))
    VH.draw(c, spec, x, y, sc, st, t, facing, layers=("ground_back", "body"))
    for name, ch in riders.items():
        if name not in seats:
            continue
        seat = seats[name]
        sx, sy = VH.seat(spec, name, st, x, y, sc, facing)
        sp = seat.get("pose", "sit")
        if sp == "pedal":                       # a cyclist pedals in time with the crank
            pose = M.sample(M.clip("biped", clip.get("rider_clip", "pedal")), t)[0]
            if "rider_clip" not in clip:        # coasting: feet level on the pedals
                pose = M.poses("biped")["ride_moto"]
        else:
            pose = M.poses("biped")[{"sit": "sit_chair", "stand": "stand", "hatch": "stand",
                                     "ride": "ride_moto"}[sp]]
        S = ch.solve(pose, 1.15)[0]
        c.save()
        if "clip_below" in seat:
            cy = sy + (seat["clip_below"] - seat["at"][1]) * sc
            c.rectangle(sx - 3 * sc, cy - 3 * sc, 6 * sc, 3 * sc)
            c.clip()
        yaw = 1.15 * facing * seat.get("facing", 1)
        ch.draw(c, sx, sy + S["hip"][1] * ch.scale, t, pose, yaw, ground=False)
        c.restore()
    VH.draw(c, spec, x, y, sc, st, t, facing, layers=("ground", "front"))
    return root


def catalog_vehicles(out, nf=5):
    rows = [(v, cl, who, an) for v, cls, who, an in VEHICLE_SHOW for cl in cls]
    cw, chh = 400, 300
    s, c = canvas(170 + nf * cw, 50 + len(rows) * chh)
    text(c, 14, 32, "Vehicles: side-view rigs with moving parts (wheels, tracks, propellers, guns, oars), seats "
                    "for riders and a hitch for a horse; the ground ticks show the speed", 18, bold=True)
    for r, (vname, cname, who, an) in enumerate(rows):
        spec = LIB.raw("vehicles", vname)
        clip = M.clip("vehicle", cname)
        span_w = spec.get("size", [2.5, 1.2])[0] + (1.6 if an else 0.4)
        sc = min(110.0, (cw - 40) / span_w)
        y0 = 50 + r * chh
        band(c, y0, chh, 170 + nf * cw, r)
        seats = list(spec.get("attach", {}).get("seats", {}))
        riders = {n: person(G.look(*who[:2], who[2] + i), {}, sc) for i, n in enumerate(seats)}
        animal = None
        if an:                          # the riding horse, at the size the riders use (a person is 1.6 horse units)
            horse = LIB.animal(an, scale=sc / 1.6, seed=3)
            fast = "gallop" in cname
            sp_ = clip.get("root", {}).get("speed", 1.0) * 1.6
            animal = (horse, "gallop", 0.45, sp_) if fast else (horse, "walk", 0.95, sp_)
        d = clip["duration"]
        gy = y0 + chh - 40
        for f in range(nf):
            t = d * f / nf if clip.get("loop") else d * f / (nf - 1)
            x0 = 170 + f * cw
            c.save()
            c.rectangle(x0 + 1, y0, cw - 2, chh)
            c.clip()
            st, root = VH.sample(clip, t, spec)
            c.set_source_rgba(*INK, 0.35)    # ground line with ticks that slide back as the vehicle moves
            c.set_line_width(1.2)
            c.move_to(x0, gy + 2)
            c.line_to(x0 + cw, gy + 2)
            step = 0.4 * sc
            off = (root["x"] * sc) % step
            k = 0
            while k * step - off < cw + step:
                tx = x0 + k * step - off
                c.move_to(tx, gy + 2)
                c.line_to(tx - 6, gy + 12)
                k += 1
            c.stroke()
            if spec.get("water"):          # water for a boat
                c.rectangle(x0, gy - 0.3 * sc, cw, chh)
                c.set_source_rgba(0.35, 0.5, 0.62, 0.55)
                c.fill()
            cx = x0 + cw / 2 - (span_w / 2 - spec.get("size", [2.5])[0] / 2 - (0.2 if not an else 0)) * sc * 0.5
            if an:
                cx = x0 + 40 + spec.get("size", [2.5])[0] * 0.55 * sc
            draw_vehicle_scene(c, spec, clip, t, cx, gy - min(root["y"] * sc, 45), sc, riders, animal)
            if vname == "cannon":         # a gunner stands beside the gun
                g = riders.get("_gunner") or person(G.look(*who), {}, sc)
                riders["_gunner"] = g
                g.draw(c, cx - 1.1 * sc, gy, t, M.poses("biped")["stand"], 1.15)
            c.restore()
        text(c, 10, y0 + chh / 2, f"{vname}", 16, bold=True)
        text(c, 10, y0 + chh / 2 + 18, f"{cname} {d}s" + (" loop" if clip.get("loop") else ""), 11)
    return save(s, out, "5_vehicles.png")


def main(argv):
    out = os.path.join(HERE, "sheets_out")
    if "--out" in argv:
        i = argv.index("--out")
        out = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    if not argv:
        print(__doc__)
        return 2
    kind, args = argv[0], argv[1:]
    if kind == "character":
        era, role = args[0], (args[1] if len(args) > 1 else None)
        seed = int(args[2]) if len(args) > 2 else 0
        look = G.look(era, role, seed)
        sheet_character(look, f"character {era} {role} seed {seed}: {look['name']}", out,
                        f"character_{era}_{role}_{seed}.png")
    elif kind == "look":
        sheet_character(LIB.raw("looks", args[0]), f"look {args[0]}", out, f"look_{args[0]}.png")
    elif kind == "prop":
        sheet_prop(args[0], out)
    elif kind == "species":
        sheet_species(args[0], out)
    elif kind == "motion":
        sheet_motion(args[0], out)
    elif kind == "catalog":
        catalog_characters(out)
        catalog_animals(out)
        catalog_props(out)
        catalog_motions(out)
        catalog_vehicles(out)
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
