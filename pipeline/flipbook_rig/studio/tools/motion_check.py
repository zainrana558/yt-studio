"""
motion_check.py: measures how good each biped motion looks, not only whether it loads.

    python3 tools/motion_check.py                 # every biped clip, prints a table
    python3 tools/motion_check.py walk run        # only these
    python3 tools/motion_check.py --json out.json # also save the numbers

For each clip it samples 60 frames a second on a side view and reports:
  slide   longest distance a planted foot moves along the ground (% of body height). Over 3 % reads as
          skating. A planted foot is one within 1.2 % of the ground.
  pop     biggest sudden change of joint speed between two frames (body heights per second, per frame).
          Spikes mean a joint jumps instead of easing; intended snaps (impacts) are allowed up to the limit.
  seam    loops only: how far the joints are between the last and the first frame (% of height).
  arc     how straight the hand path is through the swing (0 = straight line, higher = a curved arc);
          weapon swings below 0.08 read as stiff pokes.
  impact  hand speed at the impact event as a share of the clip's top hand speed (should be near 1:
          the hit lands while the hand is fastest, not after it has stopped).
Each row ends with OK or the problems found.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, os.path.join(HERE, "rig")]

from generate import Generator  # noqa: E402
from motionlib import Motions  # noqa: E402

G = Generator()
M = Motions()
FPS = 60
LIMITS = {"slide": 3.0, "pop": 0.6, "seam": 1.5, "arc": 0.08, "impact": 0.55}
JOINTS = ("l_ankle", "r_ankle", "l_toe", "r_toe", "l_wrist", "r_wrist", "l_elbow", "r_elbow", "l_knee", "r_knee",
          "head", "neck", "hip")
SWINGS = {"sword_slash", "overhead_strike", "throw", "dig", "wave"}


def frames(ch, clip):
    """world positions of the joints per frame, in body heights, side view, feet grounded like draw()"""
    H = ch.look["height"]
    d = clip["duration"]
    n = max(2, int(round(d * FPS)))
    out = []
    for f in range(n + 1):
        t = d * f / n
        pose, root = M.sample(clip, t, body=ch.look.get("prop"))
        S, _, _ = ch.solve(pose, math.pi / 2)
        low = min(S[k][1] for k in ("l_ankle", "r_ankle", "l_toe", "r_toe"))
        rx = root["x"] if "speed" in clip.get("root", {}) else root["x"]
        ry = 0.0 if clip.get("lock_feet") is False else root["y"]
        out.append((t, {k: ((S[k][0]) / H + rx, (S[k][1] - low) / H + ry) for k in JOINTS}))
    return out


def slide(fr):
    worst = 0.0
    for foot in ("l", "r"):
        span = None
        for t, J in fr:
            planted = min(J[foot + "_ankle"][1], J[foot + "_toe"][1]) < 0.012    # at ground level (same test as the foot lock)
            x = (J[foot + "_ankle"][0] + J[foot + "_toe"][0]) / 2
            if planted:
                span = (x, x) if span is None else (min(span[0], x), max(span[1], x))
                worst = max(worst, span[1] - span[0])
            else:
                span = None
    return worst * 100


def pop(fr):
    dt = 1 / FPS
    worst, at = 0.0, 0.0
    for i in range(1, len(fr) - 1):
        for k in JOINTS:
            a, b, c = fr[i - 1][1][k], fr[i][1][k], fr[i + 1][1][k]
            acc = math.hypot(c[0] - 2 * b[0] + a[0], c[1] - 2 * b[1] + a[1]) / dt
            if acc > worst:
                worst, at = acc, fr[i][0]
    return worst, at


def seam(fr):
    a, b = fr[0][1], fr[-1][1]
    dx = b["hip"][0] - a["hip"][0]        # a loop that walks forward may end further on
    return max(math.hypot(b[k][0] - dx - a[k][0], b[k][1] - a[k][1]) for k in JOINTS) * 100


def hand_speed(fr, side):
    v = []
    for i in range(1, len(fr)):
        a, b = fr[i - 1][1][side + "_wrist"], fr[i][1][side + "_wrist"]
        v.append((fr[i][0], math.hypot(b[0] - a[0], b[1] - a[1]) * FPS))
    return v


def arc(fr, side):
    """bow of the fastest stretch of the hand path: max distance from the chord / chord length"""
    v = hand_speed(fr, side)
    top = max(s for _, s in v)
    pts = [fr[i + 1][1][side + "_wrist"] for i, (_, s) in enumerate(v) if s > top * 0.35]
    if len(pts) < 3:
        return 0.0
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 1e-4:
        return 0.0
    return max(abs((x1 - x0) * (y0 - y) - (x0 - x) * (y1 - y0)) / L for x, y in pts) / L


def impact(fr, clip):
    ev = [e for e in clip.get("events", []) if e["type"] == "impact" and e.get("part", "").endswith("_wrist")]
    if not ev:
        return None
    side = ev[0]["part"][0]
    v = hand_speed(fr, side)
    top = max(s for _, s in v) or 1.0
    t0 = ev[0]["t"]
    near = [s for t, s in v if abs(t - t0) <= 1.5 / FPS]
    return max(near) / top if near else None


def check(ch, name):
    clip = M.clip("biped", name)
    fr = frames(ch, clip)
    rolls = "rot" in clip.get("root", {}) or clip.get("lock_feet") is False
    res = {"slide": 0.0 if rolls else slide(fr), "pop": pop(fr)[0], "pop_at": pop(fr)[1]}
    if rolls:
        res["note"] = "body rolls or climbs: slide not measured"
    if clip["loop"]:
        res["seam"] = seam(fr)
    ev = [e for e in clip.get("events", []) if e.get("part", "").endswith("_wrist")]
    side = ev[0]["part"][0] if ev else "r"
    if name in SWINGS:
        res["arc"] = arc(fr, side)
    imp = impact(fr, clip) if "attack" in clip.get("tags", []) else None
    if imp is not None:
        res["impact"] = imp
    bad = []
    if res["slide"] > LIMITS["slide"]:
        bad.append(f"feet skate {res['slide']:.1f}%")
    if res["pop"] > LIMITS["pop"] * 60:
        bad.append(f"joint pops at {res['pop_at']:.2f}s")
    if res.get("seam", 0) > LIMITS["seam"]:
        bad.append(f"loop seam {res['seam']:.1f}%")
    if "arc" in res and res["arc"] < LIMITS["arc"]:
        bad.append("swing is a straight poke")
    if "impact" in res and res["impact"] < LIMITS["impact"]:
        bad.append("hit lands after the hand slows")
    res["ok"] = not bad
    res["problems"] = bad
    return res


def main(argv):
    out_json = None
    if "--json" in argv:
        i = argv.index("--json")
        out_json = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    names = argv or M.names("biped")
    ch = G.lib.character(G.look("ww1", "tommy", 4), scale=1.0)
    rows, allres = [], {}
    for n in names:
        r = check(ch, n)
        allres[n] = r
        rows.append(f"{n:16s} slide {r['slide']:5.1f}%  pop {r['pop'] / 60:5.2f}  "
                    f"seam {r.get('seam', 0):4.1f}%  arc {r.get('arc', float('nan')):4.2f}  "
                    f"impact {r.get('impact', float('nan')):4.2f}  " + ("OK" if r["ok"] else "; ".join(r["problems"])))
    print("\n".join(rows))
    bad = [n for n, r in allres.items() if not r["ok"]]
    print(f"\n{len(names) - len(bad)} of {len(names)} clips pass" + (f"; to fix: {', '.join(bad)}" if bad else ""))
    if out_json:
        with open(out_json, "w") as f:
            json.dump(allres, f, indent=1)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
