"""
preview.py: short video previews of motions, to judge timing and weight in motion (stills can't show that).

    python3 tools/preview.py walk run sword_slash      # one mp4 per move in previews/
    python3 tools/preview.py --grid                    # every biped move in one grid video (moves_all.mp4)
    python3 tools/preview.py --vehicles                # vehicles with riders, one grid video (vehicles.mp4)
    python3 tools/preview.py --out some/dir --fps 24 ...

The ground has tick marks fixed to the world, and the camera follows a walking body, so a sliding foot
shows at once against the ticks. Needs ffmpeg on the PATH.
"""
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, os.path.join(HERE, "rig"), os.path.join(HERE, "tools")]

import cairo  # noqa: E402

import testsheet as T  # noqa: E402

M = T.M


class Video:
    def __init__(self, path, w, h, fps):
        self.w, self.h = w, h
        self.p = subprocess.Popen(
            ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{w}x{h}",
             "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23",
             "-movflags", "+faststart", path], stdin=subprocess.PIPE)

    def add(self, surf):
        surf.flush()
        self.p.stdin.write(bytes(surf.get_data()))

    def close(self):
        self.p.stdin.close()
        self.p.wait()


def cell(c, ch, clip, t, x0, y0, w, h, label=None):
    """draw one moment of a clip in a box: ground with world-fixed ticks, camera following the root"""
    H = ch.look["height"] * ch.scale
    pose, root = M.sample(clip, t, body=ch.look.get("prop"))
    gy = y0 + h - 34
    wx = root["x"] * H                                  # body position in the world (pixels)
    cam = wx if "speed" in clip.get("root", {}) else 0.0
    c.save()
    c.rectangle(x0, y0, w, h)
    c.clip()
    c.set_source_rgb(*T.BG)
    c.paint()
    c.set_source_rgb(0.5, 0.5, 0.48)
    c.rectangle(x0, gy, w, h)
    c.fill()
    c.set_source_rgb(0.35, 0.35, 0.33)
    c.set_line_width(2)
    step = 0.1 * H
    k0 = math.floor((cam - w) / step)
    for k in range(k0, k0 + int(2 * w / step) + 3):
        sx = x0 + w / 2 + k * step - cam
        c.move_to(sx, gy)
        c.line_to(sx - 6, gy + 10)
    c.stroke()
    lift = 0.0 if clip.get("lock_feet") is False else root["y"] * H
    gone = {k: ch.props.pop(k) for k in M.thrown(clip, t) if k in ch.props}   # a thrown item leaves the hand
    bx = x0 + w / 2 + wx - cam - math.sin(root["rot"]) * H * 0.45
    T.draw_set(c, T.set_piece(ch, clip), ch, bx, gy - lift, t)                 # a chair under sit_chair
    ch.draw(c, bx, gy - lift, t, pose, 1.15,
            rot=root["rot"], squash=root["squash"])
    ch.props.update(gone)
    if label:
        T.text(c, x0 + 8, y0 + 18, label, 13, bold=True)
    c.restore()


def span(clip):
    d = clip["duration"]
    return d * max(2, math.ceil(2.4 / d)) if clip["loop"] else d + 0.6


def one(name, out, fps):
    clip = M.clip("biped", name)
    ch = T.motion_person(name, scale=260)
    w, h = 480, 400
    path = os.path.join(out, f"{name}.mp4")
    v = Video(path, w, h, fps)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(s)
    n = int(span(clip) * fps)
    for f in range(n):
        cell(c, ch, clip, f / fps, 0, 0, w, h, name)
        v.add(s)
    v.close()
    return path


def grid(out, fps, names=None):
    names = names or M.names("biped")
    cols = 7
    rows = math.ceil(len(names) / cols)
    w, h = 270, 250
    W, Hh = cols * w, rows * h
    W, Hh = W + W % 2, Hh + Hh % 2
    people = {n: T.motion_person(n, scale=165) for n in names}
    clips = {n: M.clip("biped", n) for n in names}
    path = os.path.join(out, "moves_all.mp4")
    v = Video(path, W, Hh, fps)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, Hh)
    c = cairo.Context(s)
    total = 6.0
    for f in range(int(total * fps)):
        t = f / fps
        for i, n in enumerate(names):
            cl = clips[n]
            tt = t % span(cl)
            cell(c, people[n], cl, tt, (i % cols) * w, (i // cols) * h, w - 2, h - 2, n)
        v.add(s)
    v.close()
    return path


def vehicles(out, fps, rows=None):
    """vehicles with riders in one grid video (vehicles.mp4): (vehicle, clip) pairs from the test sheet's list"""
    rows = rows or [(v, cl, who) for v, cls, who, an in T.VEHICLE_SHOW if not an for cl in cls]
    cols = 2
    w, h = 520, 330
    W, Hh = cols * w, math.ceil(len(rows) / cols) * h
    path = os.path.join(out, "vehicles.mp4")
    v = Video(path, W, Hh, fps)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, Hh)
    c = cairo.Context(s)
    cast = []
    for vname, cname, who in rows:
        spec = T.LIB.raw("vehicles", vname)
        clip = M.clip("vehicle", cname)
        sc = min(120.0, (w - 60) / spec.get("size", [2.5])[0], (h - 70) / (spec.get("size", [2.5, 1.2])[1] + 0.3))
        seats = list(spec.get("attach", {}).get("seats", {}))
        riders = {n: T.person(T.G.look(*who[:2], who[2] + i), {}, sc) for i, n in enumerate(seats)}
        cast.append((vname, cname, spec, clip, sc, riders))
    for f in range(int(6.0 * fps)):
        t = f / fps
        for i, (vname, cname, spec, clip, sc, riders) in enumerate(cast):
            x0, y0 = (i % cols) * w, (i // cols) * h
            c.save()
            c.rectangle(x0, y0, w - 2, h - 2)
            c.clip()
            c.set_source_rgb(*T.BG)
            c.paint()
            st, root = T.VH.sample(clip, t, spec)
            gy = y0 + h - 40
            c.set_source_rgb(0.35, 0.35, 0.33)        # world-fixed ticks slide back as the vehicle moves
            c.set_line_width(2)
            step = 0.4 * sc
            off = (root["x"] * sc) % step
            for k in range(int(w / step) + 3):
                sx = x0 + k * step - off
                c.move_to(sx, gy + 2)
                c.line_to(sx - 6, gy + 12)
            c.stroke()
            if spec.get("water"):
                c.rectangle(x0, gy - 0.3 * sc, w, h)
                c.set_source_rgba(0.35, 0.5, 0.62, 0.55)
                c.fill()
            T.draw_vehicle_scene(c, spec, clip, t, x0 + w / 2, gy - min(root["y"] * sc, 60), sc, riders)
            T.text(c, x0 + 8, y0 + 18, f"{vname} {cname}", 13, bold=True)
            c.restore()
        v.add(s)
    v.close()
    return path


def main(argv):
    out = os.path.join(HERE, "previews")
    fps = 24
    if "--out" in argv:
        i = argv.index("--out")
        out = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    if "--fps" in argv:
        i = argv.index("--fps")
        fps = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    os.makedirs(out, exist_ok=True)
    if "--vehicles" in argv:
        print(vehicles(out, fps))
        return
    if "--grid" in argv:
        argv.remove("--grid")
        print(grid(out, fps, argv or None))
        return
    for n in argv or M.names("biped"):
        print(one(n, out, fps))


if __name__ == "__main__":
    main(sys.argv[1:])
