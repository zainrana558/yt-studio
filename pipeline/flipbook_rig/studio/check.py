"""
check.py: checks every file in the library against its skeleton and schema, then draws each asset once
off-screen to prove it renders. Run it after any change.

    python3 check.py                 # everything
    python3 check.py props motions   # only these folders
    python3 check.py --no-draw       # schema only (fast)

Each problem prints as   LEVEL  folder/file.json  key: what is wrong -> how to fix it
ERROR stops a render (unknown joint, missing file, bad number); WARN still renders with a safe default.
Exit code 1 when there is any ERROR.
"""
import json
import math
import os
import re
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "rig")]

import cairo  # noqa: E402

LIB = os.path.join(HERE, "library")
HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")
FOLDERS = ["skeletons", "props", "species", "animals", "bodies", "eras", "looks", "vehicles", "motions"]
EASES = {"linear", "in", "out", "inout", "hold", "back"}
EVENTS = {"impact", "plant", "release", "grab", "land", "click"}
PROCS = {"walk", "run", "sneak", "march", "limp"}


class Report:
    def __init__(self):
        self.lines = []
        self.n = {"ERROR": 0, "WARN": 0}
        self.files = 0

    def add(self, level, where, key, msg, fix=""):
        self.n[level] += 1
        self.lines.append(f"{level:5}  {where}  {key}: {msg}" + (f" -> {fix}" if fix else ""))

    def err(self, *a):
        self.add("ERROR", *a)

    def warn(self, *a):
        self.add("WARN", *a)


R = Report()


def load(folder, name):
    path = os.path.join(LIB, folder, name + ".json")
    R.files += 1
    try:
        with open(path) as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        R.err(f"{folder}/{name}.json", "file", f"not valid JSON ({e})", "fix the syntax at that line")
    except OSError as e:
        R.err(f"{folder}/{name}.json", "file", str(e))
    return None


def names(folder, hidden=False):
    d = os.path.join(LIB, folder)
    if not os.path.isdir(d):
        return []
    return sorted(f[:-5] for f in os.listdir(d) if f.endswith(".json") and (hidden or not f.startswith("_")))


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def near(word, options):
    """the closest known name, for the 'did you mean' hint"""
    import difflib
    m = difflib.get_close_matches(str(word), list(options), n=1, cutoff=0.6)
    return f"did you mean '{m[0]}'?" if m else "known: " + ", ".join(sorted(options)[:14]) + (
        " ..." if len(options) > 14 else "")


SK = {}


def check_skeletons():
    for n in ("biped", "beast", "bird", "horse", "item", "vehicle"):
        d = load("skeletons", n)
        if d is None:
            R.err(f"skeletons/{n}.json", "file", "missing", "run python3 tools/make_skeletons.py")
            d = {}
        SK[n] = d


# ------------------------------------------------------------------ props
def check_props(draw):
    import items as IT
    sk = SK["item"]
    kinds, ptypes, mounts = set(sk.get("kinds", [])), set(sk.get("shape_parts", [])), set(sk.get("mounts", []))
    for n in names("props"):
        w = f"props/{n}.json"
        d = load("props", n)
        if d is None:
            continue
        if d.get("kind") not in kinds:
            R.err(w, "kind", f"'{d.get('kind')}' is not a prop kind", near(d.get("kind"), kinds))
            continue
        if d["kind"] != "shape":
            continue
        att = d.get("attach", {})
        if not isinstance(att, dict) or "grip" not in att:
            R.err(w, "attach.grip", "missing", 'add "attach": {"grip": [0, 0]}')
        elif att.get("mount") and att["mount"] not in mounts:
            R.warn(w, "attach.mount", f"'{att['mount']}' unknown, it will hang at the hip", near(att["mount"], mounts))
        for k in ("grip", "grip2", "tip"):
            v = att.get(k) if isinstance(att, dict) else None
            if v is not None and not (isinstance(v, list) and len(v) == 2 and all(is_num(x) for x in v)):
                R.err(w, f"attach.{k}", "must be [x, y] numbers")
        if "hold" in d and not is_num(d["hold"]):
            R.err(w, "hold", "must be a number (degrees)")
        colors = set(IT.HOUSE) | set(d.get("colors", {}))
        for c, v in d.get("colors", {}).items():
            if not HEX.match(str(v)):
                R.err(w, f"colors.{c}", f"'{v}' is not a #RRGGBB colour")
        parts = d.get("parts", [])
        if not parts:
            R.err(w, "parts", "empty: the item would draw nothing")
        for i, p in enumerate(parts):
            t = p.get("type")
            if t not in ptypes:
                R.err(w, f"parts[{i}].type", f"'{t}' unknown", near(t, ptypes))
            col = p.get("color", "steel")
            if isinstance(col, str) and not col.startswith("#") and col not in colors:
                R.warn(w, f"parts[{i}].color", f"'{col}' unknown, drawn as steel",
                       near(col, colors) + " or add it to the item's \"colors\"")
            elif isinstance(col, str) and col.startswith("#") and not HEX.match(col):
                R.err(w, f"parts[{i}].color", f"'{col}' is not a #RRGGBB colour")
        if draw:
            try:
                s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 200, 200)
                c = cairo.Context(s)
                IT.draw_at(c, d, {"draw": 0.5}, (100, 100), -0.6, 150, 2.0, 0.3)
            except Exception as e:
                R.err(w, "draw", f"crashed: {e!r}", "see the traceback with python3 testsheet.py prop " + n)


# ------------------------------------------------------------------ species and animals
def get_path(d, path):
    for k in path.split("."):
        if not isinstance(d, dict) or k not in d:
            return None
        d = d[k]
    return d


def check_species(draw):
    for n in names("species"):
        w = f"species/{n}.json"
        d = load("species", n)
        if d is None:
            continue
        sk = d.get("skeleton")
        if sk not in ("beast", "bird", "horse"):
            R.err(w, "skeleton", f"'{sk}' is not an animal skeleton", "use beast, bird or horse")
            continue
        for path, opts in SK[sk].get("species_enums", {}).items():
            v = get_path(d, path)
            if v is not None and v not in opts:
                R.err(w, path, f"'{v}' unknown", near(v, opts))
        for k, v in (d.get("coat") or {}).items():
            if isinstance(v, str) and v.startswith("#") and not HEX.match(v):
                R.err(w, f"coat.{k}", f"'{v}' is not a #RRGGBB colour")
        for sec in ("body", "legs", "neck", "head", "tail", "wing"):
            for k, v in (d.get(sec) or {}).items():
                if isinstance(v, (list, tuple)) and not all(is_num(x) for x in v):
                    R.err(w, f"{sec}.{k}", "list must hold numbers")
                elif isinstance(v, float) and not math.isfinite(v):
                    R.err(w, f"{sec}.{k}", "not a finite number")
        if draw and sk in ("beast", "bird"):
            try:
                s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 300, 300)
                c = cairo.Context(s)
                if sk == "beast":
                    import beast as BE
                    b = BE.Beast(d, scale=100)
                    for g in ("stand", "walk", "run"):
                        b.draw(c, 150, 250, b.pose(g, 0.3, 1.0, 0.5), math.pi / 2)
                    b.draw(c, 150, 250, b.pose("stand", 0, 0, 0, {"sit": 1}), -math.pi / 2)
                else:
                    import bird as BD
                    b = BD.Bird(d, scale=100)
                    for a in SK["bird"].get("actions", []):
                        b.draw(c, 150, 250, b.pose(a, 0.3, 0.5), 1)
            except Exception as e:
                R.err(w, "draw", f"crashed: {e!r}", "python3 testsheet.py species " + n)
    sp = set(names("species"))
    for n in names("animals"):
        d = load("animals", n)
        if d and d.get("species", "horse") not in sp:
            R.err(f"animals/{n}.json", "species", f"'{d.get('species')}' has no species file", near(d.get("species"), sp))


# ------------------------------------------------------------------ characters
def part_ok(w, key, slot, v):
    import parts as PT
    if v is None:
        return
    if isinstance(v, list):
        for i, x in enumerate(v):
            part_ok(w, f"{key}[{i}]", slot, x)
        return
    name = v.get("kind") if isinstance(v, dict) else v
    if slot not in SK["biped"].get("part_slots", []):
        R.err(w, key, f"slot '{slot}' does not exist", near(slot, SK["biped"].get("part_slots", [])))
        return
    if name not in PT.known(slot):
        R.err(w, key, f"no part '{name}' in slot '{slot}'", near(name, PT.known(slot)))


def leaves(pool):
    """every value a generator pool can produce"""
    if isinstance(pool, dict) and "pick" in pool:
        for x in pool["pick"]:
            yield from leaves(x)
    else:
        yield pool


def check_bodies():
    import rig_ww1 as W
    known = set(W.WW1_PROP) | {"head_r"}
    for n in names("bodies"):
        w = f"bodies/{n}.json"
        d = load("bodies", n)
        if d is None:
            continue
        if d.get("skeleton", "biped") != "biped":
            R.err(w, "skeleton", "bodies are for the biped skeleton")
        for k in ("belly", "head_w", "head_h"):
            if k in d and not (is_num(d[k]) and 0.3 < d[k] < 3):
                R.err(w, k, f"{d[k]!r} out of range 0.3..3")
        for k, v in d.get("prop", {}).items():
            if k not in known:
                R.warn(w, f"prop.{k}", "unknown proportion, ignored", near(k, known))
            elif not (is_num(v) and 0 < v < 1):
                R.err(w, f"prop.{k}", f"{v!r} must be a number between 0 and 1 (fraction of height)")


def check_eras():
    tones = load("eras", "_tones") or {}
    props, bodies = set(names("props")), set(names("bodies"))
    mounts = set(SK["item"].get("mounts", []))
    for n in names("eras"):
        w = f"eras/{n}.json"
        d = load("eras", n)
        if d is None:
            continue
        for g in d.get("skin", []):
            if g not in tones.get("skin", {}):
                R.err(w, "skin", f"tone group '{g}' unknown", near(g, tones.get("skin", {})))
        for g in d.get("hair_tone", []):
            if g not in tones.get("hair", {}):
                R.err(w, "hair_tone", f"hair group '{g}' unknown", near(g, tones.get("hair", {})))
        pal = d.get("palette", {})
        for g, cols in pal.items():
            for c in cols:
                if not HEX.match(str(c)):
                    R.err(w, f"palette.{g}", f"'{c}' is not a #RRGGBB colour")
        if not d.get("roles"):
            R.err(w, "roles", "no roles: the generator has nothing to make")
        for rn, r in d.get("roles", {}).items():
            k0 = f"roles.{rn}"
            for b in r.get("bodies", ["average"]):
                if b not in bodies:
                    R.err(w, f"{k0}.bodies", f"no body '{b}'", near(b, bodies))
            for slot, pool in r.get("parts", {}).items():
                for v in leaves(pool):
                    part_ok(w, f"{k0}.parts.{slot}", slot, v)
            for look_key, group in r.get("colors", {}).items():
                if not (group is None or group in pal or HEX.match(str(group))):
                    R.err(w, f"{k0}.colors.{look_key}", f"palette group '{group}' missing from this era",
                          near(group, pal))
            for side, pool in r.get("hands", {}).items():
                if side not in ("r", "l"):
                    R.err(w, f"{k0}.hands", f"hand '{side}' must be r or l")
                for v in leaves(pool):
                    if v and v not in props:
                        R.err(w, f"{k0}.hands.{side}", f"no prop '{v}'", near(v, props))
            for where, pool in r.get("worn", {}).items():
                if where not in mounts:
                    R.warn(w, f"{k0}.worn", f"'{where}' unknown, hung at the hip", near(where, mounts))
                for v in leaves(pool):
                    if v and v not in props:
                        R.err(w, f"{k0}.worn.{where}", f"no prop '{v}'", near(v, props))


def check_looks():
    props = set(names("props"))
    for n in names("looks"):
        w = f"looks/{n}.json"
        d = load("looks", n)
        if d is None:
            continue
        for slot, v in d.get("parts", {}).items():
            part_ok(w, f"parts.{slot}", slot, v)
        for k, v in d.get("colors", {}).items():
            if not HEX.match(str(v)):
                R.err(w, f"colors.{k}", f"'{v}' is not a #RRGGBB colour")
        for side, v in d.get("hands", {}).items():
            if v and v not in props:
                R.err(w, f"hands.{side}", f"no prop '{v}'", near(v, props))


def draw_characters():
    from generate import Generator
    import parts as PT
    PT.STRICT = True
    g = Generator()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 300, 500)
    c = cairo.Context(s)
    for era in g.eras():
        for role in g.roles(era):
            for seed in range(3):
                try:
                    ch = g.character(era, role, seed, scale=300)
                    for yaw in (0.55, 1.4, -1.0):
                        ch.draw(c, 150, 460, 0.5, {}, yaw)
                except Exception as e:
                    R.err(f"eras/{era}.json", f"roles.{role} seed {seed}", f"draw crashed: {e!r}",
                          f"python3 testsheet.py character {era} {role} {seed}")
                    break
    for n in names("looks"):
        try:
            g.lib.character(n, scale=300).draw(c, 150, 460, 0.5, {}, 0.6)
        except Exception as e:
            R.err(f"looks/{n}.json", "draw", f"crashed: {e!r}")
    PT.STRICT = False


# ------------------------------------------------------------------ motions
def check_channels(w, key, pose, chans, unitless, strict=True):
    for k, v in pose.items():
        if k == "use":
            continue
        if k not in chans:
            R.err(w, f"{key}.{k}", "not a channel of this skeleton", near(k, chans))
            continue
        if not is_num(v):
            R.err(w, f"{key}.{k}", f"{v!r} is not a number")
            continue
        lo, hi = chans[k]
        if not lo <= v <= hi:
            unit = "" if k in unitless else " deg"
            R.warn(w, f"{key}.{k}", f"{v}{unit} is outside the usual {lo}..{hi}{unit}",
                   "radians by mistake?" if k not in unitless and abs(v) < 4 and lo > -4 else "")


def check_motions(draw):
    bip = SK["biped"]
    chans, unit = bip.get("channels", {}), set(bip.get("unitless", []))
    masks = set(bip.get("masks", []))
    for sk in sorted(os.listdir(os.path.join(LIB, "motions"))):
        if not os.path.isdir(os.path.join(LIB, "motions", sk)):
            continue
        folder = f"motions/{sk}"
        if sk not in SK or not SK[sk]:
            R.err(folder, "folder", f"no skeleton '{sk}'", near(sk, SK))
            continue
        poses = {}
        if sk == "biped":
            poses = load(folder, "_poses") or {}
            for pn, p in poses.items():
                check_channels(f"{folder}/_poses.json", pn, p, chans, unit)
        for n in names(folder):
            w = f"{folder}/{n}.json"
            c = load(folder, n)
            if c is None:
                continue
            if c.get("skeleton", sk) != sk:
                R.err(w, "skeleton", f"says '{c.get('skeleton')}' but sits in motions/{sk}", "move the file")
            dur = c.get("duration")
            if not (is_num(dur) and dur > 0):
                R.err(w, "duration", f"{dur!r} must be seconds > 0")
                dur = 1.0
            if c.get("mask", "full") not in masks:
                R.err(w, "mask", f"'{c.get('mask')}' unknown", near(c.get("mask"), masks))
            if c.get("base") and c["base"] not in poses:
                R.err(w, "base", f"no pose '{c['base']}'", near(c["base"], poses))
            if sk == "vehicle":
                vch = set(SK["vehicle"]["channels"])
                for ck in list(c.get("channels", {})) + list(c.get("state", {})):
                    if ck not in vch:
                        R.err(w, f"channels.{ck}", "not a vehicle channel", near(ck, vch))
                for ck, tr in c.get("channels", {}).items():
                    if not all(isinstance(p, list) and len(p) == 2 and all(is_num(v) for v in p) for p in tr):
                        R.err(w, f"channels.{ck}", "must be [[t, value], ...]")
                for rk, tr in c.get("root", {}).items():
                    if rk not in ("speed", "x", "y"):
                        R.err(w, f"root.{rk}", "unknown", "use speed, x or y")
                continue
            if "keys" not in c and "proc" not in c:
                R.err(w, "keys", "a clip needs keys or proc")
            if sk == "biped" and "proc" in c and c["proc"].get("type", "walk") not in PROCS:
                R.err(w, "proc.type", f"'{c['proc'].get('type')}' unknown", near(c["proc"].get("type"), PROCS))
            if sk == "biped" and "proc" in c:
                check_channels(w, "proc.add", c["proc"].get("add", {}), chans, unit)
            if sk == "beast" and "proc" in c and c["proc"].get("gait") not in SK["beast"]["gaits"]:
                R.err(w, "proc.gait", f"'{c['proc'].get('gait')}' unknown", near(c["proc"].get("gait"),
                                                                                    SK["beast"]["gaits"]))
            if sk == "bird" and "proc" in c and c["proc"].get("action") not in SK["bird"]["actions"]:
                R.err(w, "proc.action", f"'{c['proc'].get('action')}' unknown",
                      near(c["proc"].get("action"), SK["bird"]["actions"]))
            last = -1.0
            for i, k in enumerate(c.get("keys", [])):
                kk = f"keys[{i}]"
                t = k.get("t")
                if not is_num(t):
                    R.err(w, f"{kk}.t", "missing or not a number")
                    continue
                if t < last:
                    R.err(w, f"{kk}.t", f"{t} comes before the key above it", "keys must be in time order")
                if t > dur + 1e-6:
                    R.warn(w, f"{kk}.t", f"{t} is after the clip ends ({dur}s)", "raise duration or move the key")
                last = t
                if k.get("ease", "inout") not in EASES:
                    R.err(w, f"{kk}.ease", f"'{k.get('ease')}' unknown", near(k.get("ease"), EASES))
                if sk == "biped":
                    p = k.get("pose", {})
                    if isinstance(p, str):
                        if p not in poses:
                            R.err(w, f"{kk}.pose", f"no pose '{p}'", near(p, poses))
                    else:
                        if "use" in p and p["use"] not in poses:
                            R.err(w, f"{kk}.pose.use", f"no pose '{p['use']}'", near(p["use"], poses))
                        check_channels(w, f"{kk}.pose", p, chans, unit)
                else:
                    opts = SK[sk].get("gaits") or SK[sk].get("actions") or []
                    mv = k.get("gait", k.get("action", "stand"))
                    if mv not in opts:
                        R.err(w, f"{kk}.gait", f"'{mv}' unknown", near(mv, opts))
                    check_channels(w, f"{kk}.extra", k.get("extra", {}), SK[sk].get("extras", {}),
                                   set(SK[sk].get("extras", {})))
            for i, e in enumerate(c.get("events", [])):
                if e.get("type") not in EVENTS:
                    R.err(w, f"events[{i}].type", f"'{e.get('type')}' unknown", near(e.get("type"), EVENTS))
                if not (is_num(e.get("t")) and 0 <= e["t"] <= dur + 1e-6):
                    R.err(w, f"events[{i}].t", f"{e.get('t')!r} must be within 0..{dur}")
                if e.get("part") and e["part"] not in SK[sk].get("joints", []):
                    R.err(w, f"events[{i}].part", f"'{e['part']}' is not a joint", near(e["part"], SK[sk]["joints"]))
            for rk, tr in c.get("root", {}).items():
                if rk == "speed":
                    if not is_num(tr):
                        R.err(w, "root.speed", "must be a number (body heights per second)")
                    continue
                if rk not in ("x", "y", "rot", "squash"):
                    R.err(w, f"root.{rk}", "unknown", "use speed, x, y, rot or squash")
                    continue
                if not all(isinstance(p, list) and len(p) == 2 and all(is_num(v) for v in p) for p in tr):
                    R.err(w, f"root.{rk}", "must be [[t, value], ...]")
    if draw:
        draw_motions()


def check_vehicles(draw):
    import vehicles as VH
    vs = SK.get("vehicle", {})
    types = set(vs.get("part_types", []))
    layers = set(vs.get("layers", []))
    clips = set(names("motions/vehicle"))

    def walk(w, parts, where):
        for i, p in enumerate(parts):
            k = f"{where}[{i}]"
            if p.get("type") not in types:
                R.err(w, f"{k}.type", f"'{p.get('type')}' unknown", near(p.get("type"), types))
            if (p.get("on") or "body") not in layers:
                R.err(w, f"{k}.on", f"'{p.get('on')}' unknown", near(p.get("on"), layers))
            for ck in ("rot", "shift"):
                if p.get(ck) and p[ck] not in vs.get("channels", []):
                    R.err(w, f"{k}.{ck}", f"'{p[ck]}' is not a vehicle channel", near(p[ck], vs["channels"]))
            if p.get("type") == "group":
                walk(w, p.get("parts", []), k + ".parts")

    for n in names("vehicles"):
        w = f"vehicles/{n}.json"
        d = load("vehicles", n)
        if d is None:
            continue
        if d.get("kind") != "vehicle" or d.get("skeleton") != "vehicle":
            R.err(w, "kind", "must say kind 'vehicle' and skeleton 'vehicle'")
        for ck, v in d.get("colors", {}).items():
            if not (isinstance(v, str) and HEX.match(v)):
                R.err(w, f"colors.{ck}", f"{v!r} is not #RRGGBB")
        walk(w, d.get("parts", []), "parts")
        for sn, seat in d.get("attach", {}).get("seats", {}).items():
            if not (isinstance(seat.get("at"), list) and len(seat["at"]) == 2):
                R.err(w, f"attach.seats.{sn}.at", "must be [x, y]")
            if seat.get("pose", "sit") not in vs.get("seat_poses", []):
                R.err(w, f"attach.seats.{sn}.pose", f"'{seat.get('pose')}' unknown", near(seat.get("pose"),
                                                                                        vs["seat_poses"]))
        for cn in d.get("clips", []):
            if cn not in clips:
                R.err(w, "clips", f"no clip '{cn}' in motions/vehicle", near(cn, clips))
        if draw:
            try:
                s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 400, 300)
                c = cairo.Context(s)
                from motionlib import Motions
                for cn in d.get("clips", []):
                    clip = Motions().clip("vehicle", cn)
                    for i in range(4):
                        st, _ = VH.sample(clip, clip["duration"] * i / 3, d)
                        VH.draw(c, d, 200, 260, 80, st, i * 0.3)
            except Exception as e:
                R.err(w, "draw", f"crashed: {e!r}", "python3 testsheet.py catalog")


def draw_motions():
    from motionlib import Motions
    from generate import Generator
    M = Motions()
    g = Generator()
    ch = g.character("medieval", "knight", 1, scale=250)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 400, 400)
    c = cairo.Context(s)
    for n in M.names("biped"):
        try:
            clip = M.clip("biped", n)
            for i in range(5):
                p, r = M.sample(clip, clip["duration"] * i / 4)
                ch.draw(c, 200, 360, 0.0, p, 1.1, rot=r["rot"], squash=r["squash"])
        except Exception as e:
            R.err(f"motions/biped/{n}.json", "draw", f"crashed: {e!r}", "python3 testsheet.py motion " + n)
    import beast as BE
    import bird as BD
    rigs = {"beast": BE.Beast(json.load(open(os.path.join(LIB, "species", "dog.json"))), scale=100),
            "bird": BD.Bird(json.load(open(os.path.join(LIB, "species", "crow.json"))), scale=100)}
    for sk, rig in rigs.items():
        for n in M.names(sk):
            try:
                clip = M.clip(sk, n)
                for i in range(5):
                    st, _ = M.drive(rig, clip, clip["duration"] * i / 4)
                    if sk == "bird":
                        rig.draw(c, 200, 360, st, 1)
                    else:
                        rig.draw(c, 200, 360, st, math.pi / 2)
            except Exception as e:
                R.err(f"motions/{sk}/{n}.json", "draw", f"crashed: {e!r}")


# ------------------------------------------------------------------ main
def main(argv):
    draw = "--no-draw" not in argv
    want = [a for a in argv if not a.startswith("--")] or FOLDERS
    bad = [a for a in want if a not in FOLDERS]
    if bad:
        print("unknown folder:", ", ".join(bad), "| folders:", ", ".join(FOLDERS))
        return 2
    import biped  # noqa: F401  (registers every part)
    check_skeletons()
    steps = [("props", lambda: check_props(draw)), ("species", lambda: check_species(draw)),
             ("animals", lambda: None), ("bodies", check_bodies), ("eras", check_eras), ("looks", check_looks),
             ("vehicles", lambda: check_vehicles(draw)),
             ("motions", lambda: check_motions(draw))]
    for name, fn in steps:
        if name in want:
            try:
                fn()
            except Exception as e:
                R.err(name, "checker", f"crashed: {e!r}")
                traceback.print_exc()
    if draw and ("eras" in want or "looks" in want):
        draw_characters()
    for line in R.lines:
        print(line)
    print(f"\nchecked {R.files} files: {R.n['ERROR']} errors, {R.n['WARN']} warnings"
          + ("" if draw else " (no draw test)"))
    return 1 if R.n["ERROR"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
