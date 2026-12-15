"""
Writes scenes/hand_fight_10s.json — 10s (240 frames @ 24fps, 1920x1080) hand-to-hand duel
using pipeline/flipbook_rig/studio/ (crimson_brawler vs cobalt_striker).
Follows episodes/hand_fight_10s/shotlist.json (5 shots, reel_fast, hit-stops on rib hook & uppercut KO).
"""
import json
import os

FPS, N = 24, 240
# True 3-frame hit-stops on the rib hook (f126-129) and the KO uppercut (f163-166)!
WARP = [
    ([126, 129], 0.0), ([129, 134], 0.45),
    ([160, 163], 0.40), ([163, 166], 0.0), ([166, 173], 0.40),
]


def rate(f):
    for (a, b), r in WARP:
        if a <= f < b:
            return r
    return 1.0


CLOCK = [0.0]
for _f in range(N + 1):
    CLOCK.append(CLOCK[-1] + rate(_f) / FPS)


def S(f):
    i = int(f)
    return round(CLOCK[i] + (f - i) * rate(i) / FPS, 4)


def seg(f0, f1, **kw):
    d = {"t": [S(f0), S(f1)]}
    d.update(kw)
    return d


def face(f0, f1, **kw):
    return seg(f0, f1, **kw)


brawler = [
    seg(0, 44, do="fight_stance", x=[-1.10, -0.78], ease="inout", facing=1),
    seg(44, 94, do="jab_cross", x=[-0.78, -0.46], ease="inout", facing=1),
    seg(94, 146, do="body_hit", x=[-0.46, -0.62], ease="out", facing=1),
    seg(146, 190, do="stagger_ko", x=[-0.62, -1.18], ease="out", facing=1),
    seg(190, 240, do="ko_dazed", x=-1.18, facing=1),
]

striker = [
    seg(0, 44, do="fight_stance", x=[1.10, 0.78], ease="inout", facing=-1),
    seg(44, 94, do="fight_stance", x=[0.78, 0.64], ease="inout", facing=-1),
    seg(94, 146, do="slip_parry", x=[0.64, 0.34], ease="inout", facing=-1),
    seg(146, 190, do="uppercut_ko", x=[0.34, 0.06], ease="inout", facing=-1),
    seg(190, 240, do="victory", x=[0.06, 0.36], ease="out", facing=-1),
]

brawler_face = [
    face(0, 44, brow=-0.8, eyes_open=0.85, viseme="E", pupil_x=0.45, pupil_y=0.0),
    face(44, 94, brow=-1.0, eyes_open=0.95, viseme="A", pupil_x=0.55, pupil_y=0.0),
    face(94, 122, brow=-0.9, eyes_open=0.9, viseme="E", pupil_x=0.50, pupil_y=0.0),
    face(122, 146, brow=1.0, eyes_open=1.35, viseme="O", pupil_x=0.40, pupil_y=0.1),
    face(146, 160, brow=0.6, eyes_open=0.45, viseme="E", pupil_x=0.30, pupil_y=0.2),
    face(160, 190, brow=1.0, eyes_open=1.45, viseme="O", pupil_x=0.15, pupil_y=-0.3),
    face(190, 240, brow=0.5, eyes_open=0.55, viseme="small", pupil_x=-0.1, pupil_y=0.35),
]

striker_face = [
    face(0, 44, brow=-0.45, eyes_open=0.70, viseme="rest", pupil_x=-0.45, pupil_y=0.0),
    face(44, 94, brow=-0.50, eyes_open=0.65, viseme="E", pupil_x=-0.50, pupil_y=-0.05),
    face(94, 118, brow=-0.40, eyes_open=0.75, viseme="rest", pupil_x=-0.55, pupil_y=0.0),
    face(118, 146, brow=-0.95, eyes_open=0.88, viseme="A", pupil_x=-0.55, pupil_y=0.05),
    face(146, 176, brow=-1.0, eyes_open=0.95, viseme="A", pupil_x=-0.50, pupil_y=-0.15),
    face(176, 190, brow=-0.50, eyes_open=0.72, viseme="E", pupil_x=-0.45, pupil_y=0.0),
    face(190, 240, brow=-0.45, eyes_open=0.68, viseme="E", pupil_x=-0.40, pupil_y=0.15),
]

shots = [
    {"name": "01 standoff: rivals circle", "f": [0, 44], "board": 20,
     "cam": [{"f": 0, "x": 0.0, "y": 0.72, "zoom": 360}, {"f": 43, "x": 0.0, "y": 0.74, "zoom": 415}]},
    {"name": "02 brawler: jab-cross lunge", "f": [44, 94], "board": 76,
     "cam": [{"f": 44, "x": -0.25, "y": 0.86, "zoom": 540}, {"f": 93, "x": -0.10, "y": 0.88, "zoom": 610}]},
    {"name": "03 striker: slip, parry & rib hook", "f": [94, 146], "board": 127,
     "cam": [{"f": 94, "x": 0.05, "y": 0.76, "zoom": 450}, {"f": 145, "x": -0.08, "y": 0.78, "zoom": 520}]},
    {"name": "04 uppercut KO + hit-stop!", "f": [146, 190], "board": 164,
     "cam": [{"f": 146, "x": -0.12, "y": 0.84, "zoom": 580}, {"f": 189, "x": -0.28, "y": 0.90, "zoom": 650}]},
    {"name": "05 payoff: never blink first", "f": [190, 240], "board": 216,
     "cam": [{"f": 190, "x": -0.25, "y": 0.70, "zoom": 430}, {"f": 239, "x": -0.22, "y": 0.72, "zoom": 370}]},
]

fx = [
    {"t": S(112), "do": "spark", "at": "striker.l_fist", "size": 0.85, "shake": 0.4},
    {"t": S(126), "do": "impact", "at": "striker.r_fist", "size": 1.15, "shake": 1.0},
    {"t": S(126), "do": "dust_burst", "at": [-0.45, 0.05], "n": 10, "size": 0.75},
    {"t": S(163), "do": "impact", "at": "striker.r_fist", "size": 1.55, "shake": 1.6},
    {"t": S(163), "do": "spark", "at": "brawler.head", "size": 1.30},
    {"t": S(186), "do": "dust_burst", "at": [-1.15, 0.04], "n": 14, "size": 0.95, "shake": 0.5},
]

scene = {
    "format": {"w": 1920, "h": 1080, "fps": FPS, "frames": N},
    "timewarp": [{"f": a, "rate": r} for a, r in WARP],
    "lanes": [{"scale": 1.0, "lift": 0.0}],
    "cast": {
        "brawler": {"character": "crimson_brawler", "lane": 0, "seed": 2},
        "striker": {"character": "cobalt_striker", "lane": 0, "seed": 7},
    },
    "tracks": {
        "brawler": brawler,
        "striker": striker,
        "brawler.face": brawler_face,
        "striker.face": striker_face,
    },
    "shots": shots,
    "fx": fx,
}

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand_fight_10s.json")
with open(out, "w", encoding="utf-8", newline="\n") as f:
    json.dump(scene, f, indent=2)
print(f"wrote {out} ({N} frames, story {CLOCK[N]:.2f} s)")
