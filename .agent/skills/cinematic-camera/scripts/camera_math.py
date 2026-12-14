#!/usr/bin/env python3
"""
camera_math.py - universal camera maths for yt-studio (cinematic-camera skill).

Pure Python, no dependencies. Import it or run it as a CLI.

  python3 camera_math.py fov 35                         # field of view of a 35 mm lens (36 mm long side)
  python3 camera_math.py lens-for-fov 40                # lens that gives a 40 deg field of view
  python3 camera_math.py dolly-zoom --d0 4 --f0 35 --f1 80
  python3 camera_math.py frame --size MCU --aspect 9:16 --height 1.0 [--ground 0] [--landmarks landmarks_big_head]
  python3 camera_math.py keys --shot shot.json --profile camera_profile.json --w 1080 --h 1920 --fps 24
  python3 camera_math.py blender-distance --lens 35 --zoom 600 --w 1080 --h 1920 --unit-m 1.6

Conventions (same as pipeline/flipbook_rig/studio/scene.py):
  world x right, world y up, 1 unit = whatever the scene says (camera.json "units").
  flipbook camera: x, y = world point at the frame centre, zoom = screen pixels per world unit.
  screen_x = W/2 + (x - cam_x) * zoom * lane_scale
  screen_y = H/2 + (cam_y - y - lane_lift) * zoom * lane_scale
  A key with "follow" adds the followed actors' mean x to the key's x, so x becomes an offset.

Nothing here knows about any particular scene: subjects, heights and lanes come from a camera profile JSON.
"""
import argparse
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VOCAB_PATH = os.path.join(HERE, "..", "templates", "camera_vocab.json")
SENSOR_LONG_MM = 36.0


# ------------------------------------------------------------------ vocabulary
def load_vocab(path=None):
    with open(path or VOCAB_PATH) as fh:
        return json.load(fh)


def aspect_key(w, h):
    r = w / float(h)
    if abs(r - 16 / 9) < 0.05:
        return "16:9"
    if abs(r - 9 / 16) < 0.05:
        return "9:16"
    if abs(r - 1.0) < 0.05:
        return "1:1"
    return "16:9" if r > 1 else "9:16"


def _by_aspect(table, aspect, size=None):
    t = table.get(aspect) or table.get("16:9")
    if isinstance(t, (int, float)):
        return float(t)
    if size and size in t:
        return float(t[size])
    return float(t.get("default", 0.0))


# ------------------------------------------------------------------ lens maths
def fov_deg(lens_mm, sensor_mm=SENSOR_LONG_MM):
    """Field of view across the sensor dimension given (default: the long side, 36 mm)."""
    return math.degrees(2 * math.atan(sensor_mm / (2.0 * lens_mm)))


def lens_for_fov(fov, sensor_mm=SENSOR_LONG_MM):
    return sensor_mm / (2.0 * math.tan(math.radians(fov) / 2.0))


def lens_band(lens_mm, vocab=None):
    vocab = vocab or load_vocab()
    for name, b in vocab["lens_bands"].items():
        if name.startswith("_"):
            continue
        lo, hi = b["mm"]
        if lo <= lens_mm <= hi:
            return name, b["feel"]
    return ("ultra_wide", vocab["lens_bands"]["ultra_wide"]["feel"]) if lens_mm < 14 else ("tele", vocab["lens_bands"]["tele"]["feel"])


def dolly_zoom_distance(d0, f0, f1):
    """Keep the subject the same size while the lens goes f0 -> f1: distance scales with focal length."""
    return d0 * f1 / float(f0)


def distance_for_visible(lens_mm, visible_long, sensor_mm=SENSOR_LONG_MM):
    """Camera-to-subject distance at which a perspective camera shows `visible_long` (same units) across the long side."""
    return lens_mm * visible_long / sensor_mm


def blender_distance_from_zoom(lens_mm, zoom, w, h, unit_m=1.0):
    """Perspective camera distance (metres) that matches a flipbook zoom at the subject plane."""
    visible_long_m = max(w, h) / float(zoom) * unit_m
    return distance_for_visible(lens_mm, visible_long_m)


def ortho_scale_from_zoom(zoom, w, h, unit_m=1.0):
    """Blender ortho_scale (spans the long side with sensor_fit AUTO) that matches a flipbook zoom."""
    return max(w, h) / float(zoom) * unit_m


# ------------------------------------------------------------------ subjects and profiles
def landmarks_for(subject, vocab):
    lm = subject.get("landmarks", "landmarks_default")
    if isinstance(lm, str):
        lm = vocab[lm]
    out = dict(vocab["landmarks_default"])
    out.update({k: v for k, v in lm.items() if not k.startswith("_")})
    return out


def subject_info(profile, sid):
    """profile = {"default": {...}, "subjects": {id: {...}}}. Missing keys fall back to default, then to 1 unit tall."""
    base = {"height_u": 1.0, "ground_u": 0.0, "lane_scale": 1.0, "lane_lift": 0.0,
            "landmarks": "landmarks_default"}
    base.update((profile or {}).get("default", {}))
    base.update(((profile or {}).get("subjects") or {}).get(sid, {}))
    return base


def world_y(subject, landmark, vocab):
    lm = landmarks_for(subject, vocab)
    return subject["ground_u"] + subject["height_u"] * lm[landmark]


# ------------------------------------------------------------------ framing
def frame_shot(size, w, h, subjects, vocab=None, x_third=None, headroom=None, span_u=None, prop_u=None):
    """
    Compute a flipbook camera (x, y, zoom) that frames `subjects` (list of subject dicts from subject_info)
    at shot size `size`. Returns dict with x, y, zoom, visible_w, visible_h (world units) and `bound` = which side
    limited the zoom. x is absolute (add nothing); use x - mean(subject x) as the offset for a follow key.
    """
    vocab = vocab or load_vocab()
    asp = aspect_key(w, h)
    sizes = vocab["sizes"]
    size = size.upper()
    if size not in sizes:
        raise ValueError(f"unknown size {size!r}; use one of {[k for k in sizes if not k.startswith('_')]}")
    spec = dict(sizes[size])
    if size in ("2S", "OTS", "POV"):            # composition variants: frame as MS (2S), MCU (OTS), FS (POV)
        spec = dict(sizes[{"2S": "MS", "OTS": "MCU", "POV": "FS"}[size]])
    s0 = subjects[0]
    sc = s0.get("lane_scale", 1.0)
    lift = s0.get("lane_lift", 0.0)
    hgt = max(sub["height_u"] for sub in subjects)
    xs = [sub.get("x_u", 0.0) for sub in subjects]
    xmid = sum(xs) / len(xs)
    if span_u is None:
        span_u = (max(xs) - min(xs)) if len(subjects) > 1 else 0.0
        if len(subjects) > 1 and any("x_u" not in sub for sub in subjects):
            span_u = 1.5 * hgt                  # positions unknown: assume 1.5 heights apart
    hr = headroom if headroom is not None else spec.get("headroom", _by_aspect(vocab["headroom"], asp, size))
    bottom = _by_aspect(vocab["bottom_limit"], asp, size)

    if size == "INSERT":
        obj = prop_u or 0.3 * hgt
        zoom = min(w, h) * 0.7 / (obj * sc)
        cy = world_y(s0, "chest", vocab)
        return dict(x=xmid, y=cy + lift, zoom=zoom, visible_w=w / (zoom * sc), visible_h=h / (zoom * sc), bound="object")

    if "frame_h" in spec:                       # EWS / WS: subject takes a share of the frame height
        zoom = h * spec["frame_h"] / (hgt * sc)
        need_w = (span_u + 0.6 * hgt) * sc
        if need_w * zoom > w * 0.9:
            zoom = w * 0.9 / need_w
        gy = _by_aspect(vocab["ground_y"], asp)
        ground = min(sub["ground_u"] for sub in subjects)
        cam_y = ground + lift + (h * gy - h / 2.0) / (zoom * sc)
        bound = "frame_h"
    else:
        top_lm = spec.get("top", "top")
        cut_lm = spec["cut"]
        top = max(world_y(sub, top_lm, vocab) for sub in subjects)
        cut = min(world_y(sub, cut_lm, vocab) for sub in subjects) - spec.get("foot_room", 0.0) * hgt
        used = max(0.2, bottom - hr)
        zoom_h = h * used / ((top - cut) * sc)
        zoom_w = w / ((spec.get("width_h", 0.5) * hgt + span_u) * sc)
        zoom = min(zoom_h, zoom_w)
        bound = "height" if zoom_h <= zoom_w else "width"
        cam_y = top + lift + (h * hr - h / 2.0) / (zoom * sc)
        # keep the eyes from riding up to the top edge when width is the limit
        eyes = max(world_y(sub, "eyes", vocab) for sub in subjects) + lift
        eyes_scr = h / 2.0 + (cam_y - eyes) * zoom * sc
        emin = _by_aspect(vocab["eyes_min_y"], asp) * h
        if bound == "width" and eyes_scr < emin:
            cam_y += (emin - eyes_scr) / (zoom * sc)

    # horizontal placement: thirds / lead room
    xf = {"left_third": 1 / 3.0, "center": 0.5, "right_third": 2 / 3.0, None: 0.5}.get(x_third, 0.5)
    cam_x = xmid - (w * xf - w / 2.0) / (zoom * sc)
    return dict(x=cam_x, y=cam_y, zoom=zoom, visible_w=w / (zoom * sc), visible_h=h / (zoom * sc), bound=bound)


def third_for(cam_block):
    fr = (cam_block or {}).get("frame", {}) or {}
    if fr.get("x"):
        return fr["x"]
    look = fr.get("look") or (cam_block or {}).get("look")
    if look in ("right", "L2R"):
        return "left_third"                     # lead room: look/travel right -> sit on the left third
    if look in ("left", "R2L"):
        return "right_third"
    return "center"


# ------------------------------------------------------------------ flipbook camera keys for one shot
def flipbook_keys(shot, f0, f1, w, h, profile=None, vocab=None, follow=True, seed=0):
    """
    Turn one shot from a universal shotlist (see film-director templates/shotlist.json) into flipbook
    camera keys [{"f", "x", "y", "zoom", "follow"?}] plus notes for moves the 2D camera can't do.
    f0..f1 are the shot's first and last frame (inclusive start, exclusive end like scene.py).
    """
    vocab = vocab or load_vocab()
    cam = shot.get("camera", {}) or {}
    size = (cam.get("size") or shot.get("size") or "MS").upper()
    sids = shot.get("subjects") or ["_default"]
    subs = [subject_info(profile, s) for s in sids]
    fr = frame_shot(size, w, h, subs, vocab, x_third=third_for(cam),
                    headroom=(cam.get("frame") or {}).get("headroom"),
                    span_u=(cam.get("frame") or {}).get("span_u"),
                    prop_u=(cam.get("frame") or {}).get("prop_u"))
    use_follow = follow and sids != ["_default"] and cam.get("follow", True) is not False
    xmid = sum(s.get("x_u", 0.0) for s in subs) / len(subs)
    base_x = fr["x"] - xmid if use_follow else fr["x"]
    x0, y0, z0 = base_x, fr["y"], fr["zoom"]
    sc = subs[0].get("lane_scale", 1.0)
    vw, vh = w / (z0 * sc), h / (z0 * sc)
    mv = cam.get("move") or {"type": "static"}
    if isinstance(mv, str):
        mv = {"type": mv}
    kind = mv.get("type", "static")
    spec = vocab["moves"].get(kind)
    if spec is None:
        raise ValueError(f"unknown move {kind!r}")
    amt = float(mv.get("amount", spec.get("amount", 0.0)))
    notes = []
    last = max(f0, f1 - 1)

    def key(f, x, y, z):
        k = {"f": int(f), "x": round(x, 4), "y": round(y, 4), "zoom": round(z, 3)}
        if use_follow:
            k["follow"] = sids[0] if len(sids) == 1 else list(sids)
        return k

    # anchor: the point that stays put on screen during a push or pull (default the subject's eyes)
    anchor_lm = mv.get("anchor", "eyes" if size not in ("EWS", "WS") else "hips")
    ay = world_y(subs[0], anchor_lm if anchor_lm in landmarks_for(subs[0], vocab) else "eyes", vocab) + subs[0].get("lane_lift", 0.0)
    a_scr = h / 2.0 + (y0 - ay) * z0 * sc

    def zoom_about_anchor(z1):
        return ay + (a_scr - h / 2.0) / (z1 * sc)

    keys = [key(f0, x0, y0, z0)]
    if kind in ("static", "follow", "rack_focus"):
        keys.append(key(last, x0, y0, z0))
        if kind == "rack_focus":
            notes.append("rack_focus: no depth of field in the flipbook layer; do it in Blender (focus_distance keys) or blur the layer in comp.")
    elif kind in ("push_in", "zoom"):
        z1 = z0 * (1 + amt)
        keys.append(key(last, x0, zoom_about_anchor(z1), z1))
    elif kind == "pull_out":
        z1 = z0 / (1 + amt)
        keys.append(key(last, x0, zoom_about_anchor(z1), z1))
    elif kind in ("pan", "truck"):
        keys.append(key(last, x0 + amt * vw, y0, z0))
        if kind == "pan":
            notes.append("pan: in the orthographic flipbook a pan and a truck look the same; the Blender background gives the difference.")
    elif kind in ("tilt", "pedestal"):
        keys.append(key(last, x0, y0 + amt * vh, z0))
    elif kind == "crane_up":
        z1 = z0 / (1 + 0.3 * amt)
        keys.append(key(last, x0, y0 + amt * vh, z1))
        notes.append("crane_up: approximated as tilt + slight pull out; true crane parallax comes from the Blender background.")
    elif kind == "crane_down":
        z_start = z0 / (1 + 0.3 * amt)
        keys = [key(f0, x0, y0 + amt * vh, z_start), key(last, x0, y0, z0)]
        notes.append("crane_down: approximated as tilt down + slight push in.")
    elif kind == "handheld":
        rnd = random.Random(seed or (f0 * 7919 + 13))
        step = int(mv.get("step_frames", 6))
        a = amt / 100.0
        keys = []
        for f in range(f0, last + 1, step):
            keys.append(key(f, x0 + rnd.uniform(-a, a) * vw, y0 + rnd.uniform(-a, a) * vh, z0 * (1 + rnd.uniform(-a, a) * 0.5)))
        if keys[-1]["f"] != last:
            keys.append(key(last, x0, y0, z0))
        notes.append("handheld: jitter keys every %d frames; keep amount <= 1 (percent of frame) or it reads as an earthquake." % step)
    elif kind == "whip_pan":
        n = int(mv.get("frames", 5))
        fw = max(f0, last - n)
        sign = -1.0 if mv.get("direction", "right") == "left" else 1.0
        keys = [key(f0, x0, y0, z0), key(fw, x0, y0, z0), key(last, x0 + sign * amt * vw, y0, z0)]
        notes.append("whip_pan: the flipbook layer has no motion blur. Blur the last %d frames in comp (ffmpeg tmix=frames=3 or a directional blur) and start the next shot mid-whip." % n)
    elif kind in ("orbit", "dolly_zoom"):
        keys.append(key(last, x0, y0, z0))
        notes.append(f"{kind}: not possible in the 2D flipbook layer. Hold the character layer still and do the move on the Blender background camera (blender_camera_rig.py).")
    else:
        keys.append(key(last, x0, y0, z0))
    if cam.get("angle") == "dutch" or cam.get("roll_deg"):
        notes.append("dutch: the flipbook camera has no roll; rotate the composite in Blender or ffmpeg (rotate filter), 6-12 deg.")
    return {"cam": keys, "notes": notes, "framing": fr, "size": size}


# ------------------------------------------------------------------ CLI
def _cli():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("fov"); p.add_argument("lens", type=float); p.add_argument("--sensor", type=float, default=SENSOR_LONG_MM)
    p = sub.add_parser("lens-for-fov"); p.add_argument("fov", type=float); p.add_argument("--sensor", type=float, default=SENSOR_LONG_MM)
    p = sub.add_parser("dolly-zoom"); p.add_argument("--d0", type=float, required=True); p.add_argument("--f0", type=float, required=True); p.add_argument("--f1", type=float, required=True)
    p = sub.add_parser("frame")
    p.add_argument("--size", required=True); p.add_argument("--aspect", default="9:16")
    p.add_argument("--height", type=float, default=1.0); p.add_argument("--ground", type=float, default=0.0)
    p.add_argument("--x", type=float, default=0.0); p.add_argument("--landmarks", default="landmarks_default")
    p.add_argument("--third", default=None, choices=[None, "left_third", "center", "right_third"])
    p = sub.add_parser("keys")
    p.add_argument("--shot", required=True, help="a JSON file holding one shot (or a shotlist + --id)")
    p.add_argument("--id"); p.add_argument("--profile"); p.add_argument("--w", type=int, default=1080)
    p.add_argument("--h", type=int, default=1920); p.add_argument("--fps", type=float, default=24.0)
    p = sub.add_parser("blender-distance")
    p.add_argument("--lens", type=float, required=True); p.add_argument("--zoom", type=float, required=True)
    p.add_argument("--w", type=int, default=1080); p.add_argument("--h", type=int, default=1920); p.add_argument("--unit-m", type=float, default=1.0)
    a = ap.parse_args()
    vocab = load_vocab()
    if a.cmd == "fov":
        name, feel = lens_band(a.lens, vocab)
        print(json.dumps({"lens_mm": a.lens, "fov_long_side_deg": round(fov_deg(a.lens, a.sensor), 2), "band": name, "feel": feel}, indent=1))
    elif a.cmd == "lens-for-fov":
        print(round(lens_for_fov(a.fov, a.sensor), 2))
    elif a.cmd == "dolly-zoom":
        print(json.dumps({"d0": a.d0, "d1": round(dolly_zoom_distance(a.d0, a.f0, a.f1), 4), "f0": a.f0, "f1": a.f1}))
    elif a.cmd == "frame":
        w, h = (1920, 1080) if a.aspect == "16:9" else (1080, 1920) if a.aspect == "9:16" else (1080, 1080)
        sub0 = {"height_u": a.height, "ground_u": a.ground, "x_u": a.x, "landmarks": a.landmarks}
        r = frame_shot(a.size, w, h, [subject_info({"default": sub0}, "x")], vocab, x_third=a.third)
        print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}, indent=1))
    elif a.cmd == "keys":
        d = json.load(open(a.shot))
        shot = d
        if "shots" in d:
            shot = next(s for s in d["shots"] if s["id"] == a.id)
        prof = json.load(open(a.profile)) if a.profile else None
        t = shot.get("t")
        f0, f1 = (shot["f"] if "f" in shot else (int(round(t[0] * a.fps)), int(round(t[1] * a.fps))))
        r = flipbook_keys(shot, f0, f1, a.w, a.h, prof, vocab)
        print(json.dumps(r, indent=1))
    elif a.cmd == "blender-distance":
        print(json.dumps({"distance_m": round(blender_distance_from_zoom(a.lens, a.zoom, a.w, a.h, a.unit_m), 4),
                          "ortho_scale_m": round(ortho_scale_from_zoom(a.zoom, a.w, a.h, a.unit_m), 4)}))


if __name__ == "__main__":
    _cli()
