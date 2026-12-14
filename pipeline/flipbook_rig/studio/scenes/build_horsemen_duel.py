"""
Writes scenes/horsemen_duel.json. The shot list is plain data; this script only exists so the
choreography can be written in frame numbers (what an editor thinks in) and converted to story seconds
(what the tracks use) through the time warp. Edit the numbers here, re-run, then render with scene.py.
"""
import json
import os

FPS, N = 24, 360
WARP = [([141, 146], 0.35), ([146, 149], 0.0), ([149, 156], 0.4),      # first clash: slow, hold, slow
        ([266, 269], 0.0), ([269, 276], 0.4)]                           # final hit: hold, slow


def rate(f):
    for (a, b), r in WARP:
        if a <= f < b:
            return r
    return 1.0


CLOCK = [0.0]
for _f in range(N + 1):
    CLOCK.append(CLOCK[-1] + rate(_f) / FPS)


def S(f):
    """story seconds at frame f (fractional frames allowed)"""
    i = int(f)
    return round(CLOCK[i] + (f - i) * rate(i) / FPS, 4)


def seg(f0, f1, **kw):
    d = {"t": [S(f0), S(f1)]}
    d.update(kw)
    return d


def sseg(s0, s1, **kw):
    d = {"t": [round(s0, 4), round(s1, 4)]}
    d.update(kw)
    return d


def strike_seg(do, f_hit, dur, at_u, **kw):
    """a move whose key moment (at_u of its length) lands on frame f_hit"""
    a = S(f_hit) - at_u * dur
    return sseg(a, a + dur, do=do, **kw)


# ------------------------------------------------------------------ horses
X0 = 2.6         # starting distance from the centre
xa_c, xb_c = -0.7, 0.7          # positions at the clash (gap 1.4)
V = 2 * (X0 - 0.7) / (S(146) - S(96))   # ease-in charge: speed at contact is twice the average
s_after = S(172) - S(146)
bay = [
    seg(0, 48, gait="stand", x=-X0, facing=1),
    seg(48, 72, gait="stand", x=-X0, facing=1, toss=0.25, toss_n=2, ears=-0.4),
    seg(72, 96, gait="trot", x=-X0, facing=1, step_speed=0.5, cadence=0.8),
    seg(96, 146, gait="gallop", x=[-X0, xa_c], ease="in", facing=1),
    seg(146, 172, gait="gallop", x=[xa_c, xa_c + V * s_after], facing=1),
    seg(172, 186, gait="gallop", x=[xa_c + V * s_after, 3.0], ease="out", facing=1),
    seg(186, 204, gait="trot", x=3.0, facing=1, step_speed=0.6, turn=True, rear=0.55, rear_t=[0.1, 0.8]),
    seg(204, 214, gait="trot", x=[3.0, 1.1], ease="inout", facing=-1),
    seg(214, 300, gait="trot", x=1.1, facing=-1, step_speed=0.35, cadence=0.6),
    seg(300, 322, gait="walk", x=[1.1, 0.35], ease="inout", facing=-1),
    seg(322, 336, gait="stand", x=0.35, facing=-1, toss=0.15),
    seg(336, 360, gait="stand", x=0.35, facing=-1, rear=0.85, rear_t=[0.05, 0.95], toss=0.2),
]
grey = [
    seg(0, 48, gait="stand", x=X0, facing=-1),
    seg(48, 72, gait="trot", x=X0, facing=-1, step_speed=0.45, cadence=0.8),
    seg(72, 96, gait="stand", x=X0, facing=-1, toss=0.3, toss_n=1),
    seg(96, 146, gait="gallop", x=[X0, xb_c], ease="in", facing=-1),
    seg(146, 172, gait="gallop", x=[xb_c, xb_c - V * s_after], facing=-1),
    seg(172, 186, gait="gallop", x=[xb_c - V * s_after, -3.0], ease="out", facing=-1),
    seg(186, 204, gait="trot", x=-3.0, facing=-1, step_speed=0.6, turn=True, rear=0.5, rear_t=[0.15, 0.85]),
    seg(204, 214, gait="trot", x=[-3.0, -1.1], ease="inout", facing=1),
    seg(214, 266, gait="trot", x=-1.1, facing=1, step_speed=0.35, cadence=0.65),
    seg(266, 300, gait="trot", x=-1.1, facing=1, step_speed=0.7, turn=True, rear=0.95, rear_t=[0.0, 0.7],
        ears=-1.0),
    seg(300, 340, gait="gallop", x=[-1.1, -10.0], ease="linear", facing=-1, ears=-1.0),
]

# ------------------------------------------------------------------ riders (moves)
heavy = [
    seg(0, 48, do="spear_up"),
    seg(48, 72, do="raise"),
    seg(72, 100, do="spear_up"),
    seg(100, 136, do="couch"),
    strike_seg("thrust", 146, 0.45, 0.42, aim=0.05, reach=0.36),
]
heavy.append(sseg(heavy[-1]["t"][1], S(186), do="ride"))
heavy += [
    seg(186, 204, do="spear_up", ang=1.2),
    seg(204, 206, do="ready"),
    strike_seg("thrust", 211, 0.5, 0.4, aim=0.1, reach=0.34),
]
heavy.append(sseg(heavy[-1]["t"][1], S(216), do="ready"))
heavy += [
    sseg(S(216), S(226), do="block", jolt_at=(S(221.4) - S(216)) / (S(226) - S(216))),
    seg(226, 234, do="dodge"),
    sseg(S(234), S(234) + 1.2, do="overhead", aim=-0.35),
]
heavy[-1]["t"][1] = round(S(234) + (S(253) - S(234)) / 0.65, 4)   # impact of the overhead on frame 253
heavy.append(strike_seg("thrust", 266, 0.5, 0.42, aim=0.0, reach=0.42))
heavy[-2]["t"][1] = heavy[-1]["t"][0]
heavy += [
    sseg(heavy[-1]["t"][1], S(304), do="ride"),
    seg(304, 336, do="point_down", aim=-0.4, arrive=0.6),
    seg(336, 360, do="raise"),
]

quick = [
    seg(0, 48, do="ready", ang=0.9),
    seg(48, 72, do="ready", ang=0.9),
    seg(72, 96, do="twirl", ang=0.9, turns=1),
    seg(96, 100, do="ready"),
    seg(100, 136, do="couch"),
    strike_seg("thrust", 146, 0.45, 0.42, aim=-0.05, reach=0.34),
]
quick.append(sseg(quick[-1]["t"][1], S(186), do="ride"))
quick += [
    seg(186, 204, do="spear_up", ang=1.25),
    sseg(S(204), S(211) - 0.3 * 0.5, do="ready"),
    strike_seg("parry", 211, 0.5, 0.3, **{"from": 0.2, "to": 1.15}),
]
quick += [
    sseg(quick[-1]["t"][1], S(219), do="ready"),
    seg(219, 235, do="jab", n=2, aim=0.05, reach=0.3),
    sseg(S(235), S(266), do="block", jolt_at=(S(253) - S(235)) / (S(266) - S(235))),
    seg(266, 300, do="knocked"),
    seg(300, 360, do="ride"),
]

# ------------------------------------------------------------------ faces
heavy_face = [
    seg(0, 48, brow=-0.4, eyes_open=0.9, pupil_x=0.3),
    seg(48, 54, brow=-0.8, viseme="E"),
    seg(54, 70, brow=-1.0, viseme="A", eyes_open=0.85),          # war cry
    seg(70, 96, brow=-0.6, viseme="rest"),
    seg(96, 138, brow=-0.9, viseme="E", eyes_open=0.8, pupil_x=0.6),   # gritted teeth on the charge
    seg(138, 160, brow=-1.0, viseme="A", eyes_open=1.0),
    seg(160, 202, brow=-0.5, viseme="rest", pupil_x=-0.5),        # glance back over the shoulder
    seg(202, 228, brow=-0.8, viseme="E", pupil_x=0.5),
    seg(228, 236, brow=0.3, viseme="O", eyes_open=1.0),           # surprise on the dodge
    seg(236, 250, brow=-1.0, viseme="A", eyes_open=0.9),          # overhead war cry
    seg(250, 266, brow=-0.9, viseme="E"),
    seg(266, 300, brow=-0.7, viseme="A", pupil_y=-0.4),
    seg(300, 336, brow=-0.5, viseme="rest", pupil_y=-0.6, eyes_open=0.75),   # cold stare down
    seg(336, 360, brow=-1.0, viseme="A", eyes_open=1.0, pupil_y=0.2),        # victory roar
]
quick_face = [
    seg(0, 48, brow=-0.2, eyes_open=0.85, pupil_x=0.3),
    seg(48, 72, brow=-0.3, viseme="rest", eyes_open=0.7),
    seg(72, 96, brow=-0.5, viseme="E", eyes_open=0.65, pupil_x=0.4),   # smug grin while twirling
    seg(96, 138, brow=-0.8, viseme="E", eyes_open=0.85, pupil_x=0.6),
    seg(138, 160, brow=-1.0, viseme="A"),
    seg(160, 202, brow=-0.4, viseme="rest", pupil_x=-0.5),
    seg(202, 218, brow=-0.7, viseme="E"),
    seg(218, 236, brow=-0.9, viseme="A", eyes_open=0.9),
    seg(236, 266, brow=0.8, viseme="small", eyes_open=1.0, pupil_y=0.3),    # sees the overhead coming
    seg(266, 300, brow=1.0, viseme="O", eyes_open=1.0),
    seg(300, 336, brow=1.0, viseme="O", eyes_open=1.0, pupil_y=0.5, pupil_x=0.4),   # looks up at the spear
    seg(336, 360, brow=0.9, viseme="small", eyes_open=0.9, pupil_y=0.4),
]

# where the grey is when its rider is thrown (it holds x = -1.1 from frame 214 until 300)
XB = -1.1
land_s = S(276) + 0.55
quick_body = [
    sseg(S(276), land_s, do="fall", **{"from": [XB - 0.05, 1.12], "to": [XB - 1.35, 0.2]}, arc=0.55, spin=1.4,
         facing=1),
    sseg(land_s, S(360), do="propped", at=[XB - 1.35, 0.2], rot=1.2, facing=1),
]

# ------------------------------------------------------------------ shots
shots = [
    {"name": "01 wide: the standoff", "f": [0, 48], "cam": [{"f": 0, "x": 0, "y": 2.0, "zoom": 142},
                                                              {"f": 47, "x": 0, "y": 1.95, "zoom": 152}]},
    {"name": "02 close: heavy rider's war cry", "f": [48, 72],
     "cam": [{"f": 48, "x": 0.15, "y": 2.05, "zoom": 600, "follow": "bay"},
             {"f": 71, "x": 0.15, "y": 2.08, "zoom": 650, "follow": "bay"}]},
    {"name": "03 close: quick rider's twirl", "f": [72, 96],
     "cam": [{"f": 72, "x": -0.2, "y": 2.3, "zoom": 520, "follow": "grey"},
             {"f": 95, "x": -0.2, "y": 2.3, "zoom": 470, "follow": "grey"}]},
    {"name": "04 tracking: the charge", "f": [96, 140],
     "cam": [{"f": 96, "x": 0, "y": 1.95, "zoom": 150, "follow": ["bay", "grey"]},
             {"f": 139, "x": 0, "y": 1.9, "zoom": 230, "follow": ["bay", "grey"]}]},
    {"name": "05 clash in slow motion", "f": [140, 162],
     "cam": [{"f": 140, "x": 0, "y": 1.95, "zoom": 330, "follow": ["bay", "grey"]},
             {"f": 161, "x": 0, "y": 1.95, "zoom": 300, "follow": ["bay", "grey"]}]},
    {"name": "06 wide: past each other and the turn", "f": [162, 204],
     "cam": [{"f": 162, "x": 0, "y": 1.95, "zoom": 150}, {"f": 203, "x": 0, "y": 1.95, "zoom": 140}]},
    {"name": "07 medium: the exchange", "f": [204, 236],
     "cam": [{"f": 204, "x": 0, "y": 1.75, "zoom": 175}, {"f": 214, "x": 0, "y": 1.7, "zoom": 225},
             {"f": 235, "x": 0, "y": 1.7, "zoom": 240}]},
    {"name": "08 close: the overhead wind-up", "f": [236, 246],
     "cam": [{"f": 236, "x": -0.05, "y": 2.15, "zoom": 430, "follow": "bay"},
             {"f": 245, "x": -0.05, "y": 2.2, "zoom": 470, "follow": "bay"}]},
    {"name": "09 close: the quick rider sees it coming", "f": [246, 252],
     "cam": [{"f": 246, "x": 0.1, "y": 2.35, "zoom": 560, "follow": "grey"},
             {"f": 251, "x": 0.1, "y": 2.35, "zoom": 600, "follow": "grey"}]},
    {"name": "10 medium: strike, final hit, unhorsed", "f": [252, 300],
     "cam": [{"f": 252, "x": -0.2, "y": 1.7, "zoom": 235}, {"f": 266, "x": -0.3, "y": 1.7, "zoom": 260},
             {"f": 276, "x": -0.5, "y": 1.6, "zoom": 250}, {"f": 299, "x": -0.9, "y": 1.45, "zoom": 215}]},
    {"name": "11 low: down on the ground", "f": [300, 336],
     "cam": [{"f": 300, "x": -1.2, "y": 1.5, "zoom": 225}, {"f": 335, "x": -1.3, "y": 1.45, "zoom": 260}]},
    {"name": "12 wide: victory", "f": [336, 360],
     "cam": [{"f": 336, "x": -0.9, "y": 1.75, "zoom": 185}, {"f": 359, "x": -0.8, "y": 1.85, "zoom": 215}]},
]

fx = [
    {"t": S(146), "do": "impact", "at": "heavy.tip", "size": 1.1, "frames": 10, "flash": 4, "shake": 1.2},
    {"t": S(147), "do": "spark", "at": "quick.tip", "size": 0.8, "frames": 9},
    {"t": S(211), "do": "spark", "at": "quick.tip", "size": 0.8, "frames": 7, "shake": 0.4},
    {"t": S(221.4), "do": "spark", "at": "heavy.shield", "size": 0.7, "frames": 6, "shake": 0.3},
    {"t": S(253), "do": "impact", "at": "quick.shield", "size": 0.9, "frames": 8, "flash": 2, "shake": 0.8},
    {"t": S(266), "do": "impact", "at": "quick.shield", "size": 1.3, "frames": 12, "flash": 4, "shake": 1.6},
    {"t": [S(276), S(276) + 0.9], "do": "prop_fly", "who": "quick", "from": [XB + 0.2, 1.7],
     "to": [XB - 2.0, 0.05], "arc": 1.1, "spin": 1.3, "ang0": -1.0, "rest": 3.05, "lane": 1},
    {"t": land_s, "do": "dust_burst", "at": [XB - 1.35, 0], "lane": 1, "size": 1.2, "n": 18, "shake": 0.9},
    {"t": S(342), "do": "dust_burst", "at": [0.6, 0], "lane": 0, "size": 0.8, "n": 12},
]
for e in fx:
    if isinstance(e["t"], list):
        e["t"], e["t1"] = e["t"][0], e["t"][1]
for e in fx:                       # prop_fly keeps its [start, end]
    if e["do"] == "prop_fly":
        e["t"] = [e["t"], e.pop("t1")]

scene = {
    "title": "Horsemen duel",
    "format": {"w": 1080, "h": 1920, "fps": FPS, "frames": N},
    "timewarp": [{"f": f, "rate": r} for f, r in WARP],
    "lanes": [{"scale": 1.0, "lift": 0.0}, {"scale": 0.9, "lift": 0.32}],
    "cast": {
        "bay": {"animal": "horse_bay", "lane": 0, "seed": 3},
        "grey": {"animal": "horse_grey", "lane": 1, "seed": 5},
        "heavy": {"character": "rider_heavy", "mount": "bay", "seed": 2},
        "quick": {"character": "rider_quick", "mount": "grey", "seed": 4},
    },
    "tracks": {"bay": bay, "grey": grey, "heavy": heavy, "quick": quick, "heavy.face": heavy_face,
               "quick.face": quick_face, "quick.body": quick_body},
    "shots": shots,
    "fx": fx,
}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "horsemen_duel.json")
with open(out, "w") as fh:
    json.dump(scene, fh, indent=1)
print("wrote", out, "story length", round(S(N), 3), "s")
