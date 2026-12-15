"""
vehicles.py: the "vehicle" kind. Tanks, planes, carts, chariots, cannons and boats are JSON drawings like the
hand items (items.py), plus a few moving parts, so a new vehicle is a new file, not new code.

Vehicle space (side view, facing right): the origin is on the ground under the middle of the vehicle, x runs
forward, y runs DOWN (screen style, so the roof has negative y). Units are body heights at the same scale as the
characters (a standing person is about 1.0 tall), so a person, a horse and a tank drawn with the same scale
line up without any fitting.

    {"name": "Tank (WW2 medium)", "kind": "vehicle", "category": "vehicle/armour", "skeleton": "vehicle",
     "size": [3.4, 1.5],                       # length and height, for layout
     "colors": {"hull": "#5E6448"},
     "body_pivot": [0, -0.4],                  # the suspended body bounces and pitches about this point
     "attach": {"seats": {"commander": {"at": [0.2, -1.3], "pose": "stand_hatch"}},
                "hitch": [2.0, -0.9],          # where an animal's harness meets the shafts (carts, chariots)
                "muzzle": "gun"},              # name of a group whose "tip" is the muzzle
     "parts": [ ...primitives... ]}

Every primitive of items.py works here (haft, blade, rect, circle, ellipse, poly, line, bands, flame, cloth).
A part sits on the suspended body unless it says "on": "ground" (wheels and tracks are on the ground).
Extra primitives, all animated by the state st (channels below):
    wheel     x y r [spokes n] [hub r] [tire col] [rim col]       turns with st["roll"]
    track     x0 x1 y r [wheels n] [col]                          a tank track: belt + road wheels, treads move
    propeller x y r [blades n] [flat]                             spins with st["prop"] (turns per second);
              flat: true lies the disc flat (a helicopter's main rotor, seen edge-on)
    smoke     x y [r] [dir deg] [default]                         exhaust puffs drifting back, from time t
              (state channel "smoke" scales it; "default": 0 keeps it off until a clip turns it on)
    flash     x y [r]                                             muzzle flash while st["fire"] > 0
    group     pivot [x y] parts [...] [rot channel] [shift channel] [shift_len] [rot_sign] [tip [x y]]
              a set of parts that turns about pivot by st[rot] degrees (+ = up / forward) and slides along
              its own x by -st[shift] * shift_len (gun recoil); groups can hold groups
Channels (st): roll (distance travelled in units), bounce (units, + = up), pitch (deg, + = nose up),
prop (turns per second), fire (0..1), plus any group channel (elevation, recoil, oars, flap...).
"""
import math

import cairo

import items as IT
import rig2d as R
from parts import INK, light
from rig2d import lerp

CHANNELS = {"roll", "bounce", "pitch", "prop", "fire", "elevation", "recoil", "oars", "flap", "wobble", "crank"}
EXTRA_PARTS = {"wheel", "track", "propeller", "smoke", "flash", "group"}


def col(spec, key, default="dark"):
    return IT.color_of(spec, key if key is not None else default)


# --------------------------------------------------------------------------- animated primitives
def _wheel(ctx, spec, p, st, lw):
    x, y, r = p["x"], p["y"], p["r"]
    ang = st.get("roll", 0.0) / max(r, 1e-3)
    tire = col(spec, p.get("tire", "dark"))
    rim = col(spec, p.get("rim", p.get("color", "wood")))
    ctx.new_path()
    ctx.arc(x, y, r, 0, math.tau)
    IT._fill(ctx, tire, {"ink": 1}, lw, r)
    rr = r * p.get("rim_k", 0.78)
    ctx.new_path()
    ctx.arc(x, y, rr, 0, math.tau)
    IT._fill(ctx, rim, {"ink": 0.6}, lw, rr)
    n = p.get("spokes", 6)
    if n:
        ctx.set_source_rgb(*R.shade(rim, 0.55))
        ctx.set_line_width(max(lw * 1.4, r * 0.08))
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(n):
            a = ang + i * math.tau / n
            ctx.move_to(x + math.cos(a) * r * 0.18, y + math.sin(a) * r * 0.18)
            ctx.line_to(x + math.cos(a) * rr * 0.92, y + math.sin(a) * rr * 0.92)
        ctx.stroke()
    else:            # a solid disc wheel: a bolt circle shows it turning
        ctx.set_source_rgb(*R.shade(rim, 0.5))
        for i in range(5):
            a = ang + i * math.tau / 5
            ctx.new_path()
            ctx.arc(x + math.cos(a) * rr * 0.55, y + math.sin(a) * rr * 0.55, r * 0.05, 0, math.tau)
            ctx.fill()
    hub = p.get("hub", r * 0.2)
    ctx.new_path()
    ctx.arc(x, y, hub, 0, math.tau)
    IT._fill(ctx, col(spec, p.get("hub_col", "iron")), {"ink": 0.6}, lw, hub)


def _stadium_point(x0, x1, y, r, s):
    """a point on the outside of a track, s in 0..1 around the belt (top run forward, front arc, bottom back)"""
    L = x1 - x0
    per = 2 * L + 2 * math.pi * r
    d = (s % 1.0) * per
    if d < L:
        return x0 + d, y - r
    d -= L
    if d < math.pi * r:
        a = -math.pi / 2 + d / r
        return x1 + math.cos(a) * r, y + math.sin(a) * r
    d -= math.pi * r
    if d < L:
        return x1 - d, y + r
    d -= L
    a = math.pi / 2 + d / r
    return x0 + math.cos(a) * r, y + math.sin(a) * r


def _track(ctx, spec, p, st, lw):
    x0, x1, y, r = p["x0"], p["x1"], p["y"], p["r"]
    belt = col(spec, p.get("color", "dark"))
    ctx.new_path()
    ctx.arc(x1, y, r, -math.pi / 2, math.pi / 2)
    ctx.arc(x0, y, r, math.pi / 2, 1.5 * math.pi)
    ctx.close_path()
    IT._fill(ctx, belt, {"ink": 1}, lw * 1.2, r)
    # road wheels (they turn with the roll)
    n = p.get("wheels", 5)
    wr = r * 0.62
    for i in range(n):
        wx = lerp(x0, x1, i / max(1, n - 1))
        _wheel(ctx, spec, {"x": wx, "y": y + r * 0.12, "r": wr, "spokes": 0, "tire": p.get("wheel_tire", "dark"),
                           "rim": p.get("wheel_col", "hull"), "hub": wr * 0.25}, st, lw)
    # tread plates move round the belt
    per = 2 * (x1 - x0) + 2 * math.pi * r
    k = int(per / (r * 0.22))
    off = (st.get("roll", 0.0) / per) % 1.0
    ctx.set_source_rgb(*R.shade(belt, 0.45))
    ctx.set_line_width(max(lw, r * 0.06))
    for i in range(k):
        s = i / k + off
        px, py = _stadium_point(x0, x1, y, r, s)
        qx, qy = _stadium_point(x0, x1, y, r * 0.86, s)
        ctx.move_to(px, py)
        ctx.line_to(qx + (qx - px) * 0.2, qy + (qy - py) * 0.2)
    ctx.stroke()


def _propeller(ctx, spec, p, st, t, lw):
    x, y, r = p["x"], p["y"], p["r"]
    rate = st.get("prop", 0.0)
    ctx.save()
    flat = p.get("flat", False)         # a helicopter's main rotor: the disc lies flat, seen edge-on
    if rate > 3:                        # fast: a soft disc, the eye cannot follow the blades
        ctx.new_path()
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(r, r * 0.06) if flat else ctx.scale(r * 0.12, r)
        ctx.arc(0, 0, 1, 0, math.tau)
        ctx.restore()
        ctx.set_source_rgba(0.9, 0.9, 0.88, 0.35)
        ctx.fill()
    n = p.get("blades", 2)
    a0 = rate * t * math.tau
    for i in range(n):
        a = a0 + i * math.tau / n
        h = r * math.cos(a)            # side view: the blade length we see
        if abs(h) < r * 0.05:
            continue
        ctx.new_path()
        if flat:
            IT._rr(ctx, x + h / 2, y, abs(h), r * 0.035, r * 0.015)
        else:
            IT._rr(ctx, x, y + h / 2, r * 0.07, abs(h), r * 0.03)
        c = col(spec, p.get("color", "wood"))
        ctx.set_source_rgba(*c, 0.45 if rate > 3 else 1.0)
        ctx.fill_preserve()
        ctx.set_source_rgba(*INK, 0.35 if rate > 3 else 1.0)
        ctx.set_line_width(lw * 0.7)
        ctx.stroke()
    hub = r * (0.04 if flat else 0.12)
    ctx.new_path()
    ctx.arc(x, y, hub, 0, math.tau)
    IT._fill(ctx, col(spec, "iron"), {"ink": 1}, lw, hub)
    ctx.restore()


def _smoke(ctx, spec, p, st, t, lw, hold=None):
    x, y, r = p["x"], p["y"], p.get("r", 0.06)
    d = math.radians(p.get("dir", 160))
    n = p.get("n", 5)
    life = p.get("life", 1.2)
    k = st.get("smoke", p.get("default", 1.0)) if hold is None else hold
    if k <= 0:
        return
    for i in range(n):
        u = ((t / life) + i / n) % 1.0
        dist = u * r * 9
        px = x + math.cos(d) * dist - u * u * r * 2
        py = y - math.sin(d) * dist - u * r * 4
        rr = r * (0.5 + 1.6 * u)
        ctx.new_path()
        ctx.arc(px, py, rr, 0, math.tau)
        ctx.set_source_rgba(0.55, 0.55, 0.53, 0.55 * (1 - u) * k)
        ctx.fill()


def _flash(ctx, spec, p, st, lw):
    f = st.get("fire", 0.0)
    if f <= 0.02:
        return
    x, y, r = p["x"], p["y"], p.get("r", 0.12) * (0.6 + 0.6 * f)
    pts = []
    for i in range(14):
        a = i * math.tau / 14
        rr = r * (1.0 if i % 2 == 0 else 0.45) * (1.6 if i in (0, 1, 13) else 1.0)
        pts.append((x + math.cos(a) * rr * 1.4, y + math.sin(a) * rr))
    ctx.new_path()
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.set_source_rgba(1.0, 0.82, 0.35, min(1.0, f * 1.4))
    ctx.fill_preserve()
    ctx.set_source_rgba(0.95, 0.45, 0.15, min(1.0, f * 1.2))
    ctx.set_line_width(lw)
    ctx.stroke()


# --------------------------------------------------------------------------- drawing
def _parts(ctx, spec, parts, st, t, lw, layer):
    for p in parts:
        typ = p.get("type")
        on = p.get("on", "body")
        if layer is not None and on != layer:
            continue
        if typ == "group":
            px, py = p.get("pivot", [0, 0])
            ctx.save()
            ctx.translate(px, py)
            ang = st.get(p["rot"], 0.0) if p.get("rot") else 0.0
            ctx.rotate(-math.radians(ang) * p.get("rot_sign", 1))
            if p.get("shift"):
                ctx.translate(-st.get(p["shift"], 0.0) * p.get("shift_len", 0.1), 0)
            ctx.translate(-px, -py)
            _parts(ctx, spec, p.get("parts", []), st, t, lw, None)
            ctx.restore()
        elif typ == "wheel":
            _wheel(ctx, spec, p, st, lw)
        elif typ == "track":
            _track(ctx, spec, p, st, lw)
        elif typ == "propeller":
            _propeller(ctx, spec, p, st, t, lw)
        elif typ == "smoke":
            _smoke(ctx, spec, p, st, t, lw)
        elif typ == "flash":
            _flash(ctx, spec, p, st, lw)
        else:
            IT.draw_parts(ctx, {"parts": [p], "colors": spec.get("colors", {})}, st, lw, t)


LAYERS = ("ground_back", "body", "ground", "front")


def draw(ctx, spec, x, y, sc, st=None, t=0.0, facing=1, lw=None, layers=LAYERS):
    """draw a vehicle with its ground origin at screen (x, y); sc = pixels per body height.
    layers: draw only some layers (riders go between "body" and "ground"/"front"):
        ground_back  far-side wheels    body  the suspended body    ground  near wheels and tracks
        front        body parts that sit over the wheels (mudguards, hatch rims, a boat's near side)"""
    st = st or {}
    lw = (lw or max(1.2, 0.012 * sc)) / sc
    bx, by = spec.get("body_pivot", [0, -0.4])
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(sc * facing, sc)
    for layer in layers:
        ctx.save()
        if layer in ("body", "front"):
            ctx.translate(bx, by - st.get("bounce", 0.0))
            ctx.rotate(-math.radians(st.get("pitch", 0.0)))
            ctx.translate(-bx, -by)
        _parts(ctx, spec, spec.get("parts", []), st, t, lw, layer)
        ctx.restore()
    ctx.restore()


def seat(spec, name, st=None, x=0.0, y=0.0, sc=1.0, facing=1):
    """screen point of a seat (where a rider's hips go), following the body's bounce and pitch"""
    st = st or {}
    s = spec["attach"]["seats"][name]
    sx, sy = s["at"]
    bx, by = spec.get("body_pivot", [0, -0.4])
    a = math.radians(st.get("pitch", 0.0))
    dx, dy = sx - bx, sy - by
    rx = dx * math.cos(a) + dy * math.sin(a)
    ry = -dx * math.sin(a) + dy * math.cos(a)
    return x + facing * (bx + rx) * sc, y + (by + ry - st.get("bounce", 0.0)) * sc


def hitch(spec, x=0.0, y=0.0, sc=1.0, facing=1):
    hx, hy = spec["attach"]["hitch"]
    return x + facing * hx * sc, y + hy * sc


# --------------------------------------------------------------------------- clips
def sample(clip, t, spec=None):
    """state for a vehicle clip at time t: root speed drives roll, channel tracks give the rest"""
    from motionlib import track
    d = clip.get("duration", 1.0)
    lt = (t % d) if clip.get("loop") else min(t, d)
    st = dict(clip.get("state", {}))
    sp = clip.get("root", {}).get("speed", 0.0)
    st["roll"] = sp * t
    for k, keys in clip.get("channels", {}).items():
        st[k] = track(keys, lt, st.get(k, 0.0))
    shake = clip.get("shake", 0.0)       # engine rumble or a rough road
    if shake:
        st["bounce"] = st.get("bounce", 0.0) + shake * (0.6 * math.sin(t * 31.0) + 0.4 * math.sin(t * 17.0 + 1.3))
        st["pitch"] = st.get("pitch", 0.0) + shake * 25 * math.sin(t * 13.0 + 0.4)
    bob = clip.get("bob")                # boats and planes: slow swell
    if bob:
        st["bounce"] = st.get("bounce", 0.0) + bob[0] * math.sin(t * math.tau / bob[1])
        st["pitch"] = st.get("pitch", 0.0) + bob[2] * math.sin(t * math.tau / bob[1] + 1.1)
    root = {"x": sp * t, "y": 0.0}
    if "x" in clip.get("root", {}):      # a keyed slide (a cannon running back after the shot)
        root["x"] = track(clip["root"]["x"], lt, 0.0)
        st["roll"] = root["x"]
    if "y" in clip.get("root", {}):
        root["y"] = track(clip["root"]["y"], lt, 0.0)
    return st, root
