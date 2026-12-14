"""
Writes scenes/last_courier.json — "The Last Courier" (60 s, 1440 frames @ 24 fps, 1080x1920).
A 3-act mounted chase, ambush, and duel with 3 custom riders on 3 custom horses across 24 shots.
"""
import json
import os

FPS, N = 24, 1440

# 3 dramatic time-warp moments:
# 1) Clash #1 vs Outrider (f=568): slow-mo approach, 3-frame hit-stop, slow-mo follow-through
# 2) Outrider unhorsing smash (f=760): 3-frame hit-stop, slow-mo launch
# 3) Climax vs Captain (f=1192 block + f=1216 disarming counter-thrust): double hit-stop + slow-mo
WARP = [
    ([563, 568], 0.35), ([568, 571], 0.0), ([571, 578], 0.40),
    ([757, 760], 0.40), ([760, 763], 0.0), ([763, 770], 0.40),
    ([1188, 1192], 0.40), ([1192, 1195], 0.0), ([1195, 1201], 0.45),
    ([1212, 1216], 0.35), ([1216, 1220], 0.0), ([1220, 1228], 0.40),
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


# ==================================================================
# HORSES (continuous x positions across all 1440 frames)
# Lanes: 0 = Captain (near), 1 = Courier (mid), 2 = Outrider (far)
# ==================================================================

# --- Courier's golden palomino (lane 1) ---
palomino = [
    # Act I: Full gallop left->right escaping pursuit (f=0..356)
    seg(0, 280, gait="gallop", x=[-14.0, 2.0], ease="linear", facing=1),
    seg(280, 356, gait="gallop", x=[2.0, 4.6], ease="out", facing=1),
    # Slams on the brakes as Outrider blocks road ahead (x=6.8)
    seg(356, 392, gait="trot", x=4.6, facing=1, step_speed=0.6, rear=0.75, rear_t=[0.08, 0.78], ears=-0.5),
    seg(392, 480, gait="trot", x=4.6, facing=1, step_speed=0.35, cadence=0.65, toss=0.2, toss_n=2),
    # Act II: Charges straight at the Outrider (clash #1 at f=568 around x=6.3 vs Outrider at 7.6)
    seg(480, 568, gait="gallop", x=[4.6, 6.3], ease="in", facing=1),
    seg(568, 624, gait="gallop", x=[6.3, 9.6], ease="out", facing=1),
    # Wheels around to face left toward Outrider (who is at x=5.6)
    seg(624, 650, gait="trot", x=9.6, facing=1, step_speed=0.65, turn=True, rear=0.55, rear_t=[0.1, 0.8]),
    seg(650, 708, gait="gallop", x=[9.6, 6.9], ease="inout", facing=-1),
    # Close-quarters exchange with Outrider (f=708..776, Courier at x=6.9 facing left, Outrider at 5.6 facing right)
    seg(708, 776, gait="trot", x=6.9, facing=-1, step_speed=0.4, cadence=0.7),
    # Watches Outrider fall, catches breath, faces Captain (Captain arrives at x=2.6 facing right)
    seg(776, 888, gait="walk", x=[6.9, 6.6], ease="inout", facing=-1),
    seg(888, 960, gait="stand", x=6.6, facing=-1, toss=0.18, toss_n=1),
    seg(960, 1012, gait="trot", x=6.6, facing=-1, step_speed=0.45, cadence=0.75),
    # Act III: Final charge vs Captain (Courier x=6.6 -> 4.9 facing -1; Captain x=2.6 -> 3.6 facing +1; gap=1.3!)
    seg(1012, 1136, gait="gallop", x=[6.6, 5.2], ease="in", facing=-1),
    seg(1136, 1192, gait="gallop", x=[5.2, 4.9], ease="out", facing=-1),
    # Climax clash at x=4.9 (f=1192 block, f=1216 disarming counter-thrust)
    seg(1192, 1248, gait="trot", x=4.9, facing=-1, step_speed=0.45, cadence=0.75),
    # Holds briefly to watch stunned Captain, turns right, salutes, and bolts away!
    seg(1248, 1312, gait="stand", x=4.9, facing=-1, toss=0.15),
    seg(1312, 1338, gait="trot", x=4.9, facing=-1, step_speed=0.6, turn=True, rear=0.65, rear_t=[0.1, 0.82]),
    seg(1338, 1368, gait="stand", x=4.9, facing=1, rear=0.5, rear_t=[0.1, 0.75]),
    seg(1368, 1440, gait="gallop", x=[4.9, 13.5], ease="in", facing=1),
]

# --- Iron Captain's massive black warhorse (lane 0) ---
black = [
    # Act I: Thunders in behind Courier from the left
    seg(0, 112, gait="gallop", x=[-18.5, -10.5], ease="linear", facing=1),
    seg(112, 280, gait="gallop", x=[-10.5, -2.5], ease="linear", facing=1),
    seg(280, 432, gait="gallop", x=[-2.5, 0.8], ease="out", facing=1),
    # Holds back slightly during the Outrider's ambush, then closes in to x=2.1 (clear of fallen Outrider at 4.25)
    seg(432, 600, gait="trot", x=[0.8, 1.7], ease="inout", facing=1),
    seg(600, 832, gait="walk", x=[1.7, 2.1], ease="inout", facing=1),
    # Fury roar & huge rear after Outrider is unhorsed (f=832..888)
    seg(832, 888, gait="stand", x=2.1, facing=1, rear=0.9, rear_t=[0.1, 0.85], toss=0.25, ears=-0.6),
    # Act III Standoff at x=2.1 vs Courier at x=6.2 (4.1 units apart)
    seg(888, 960, gait="stand", x=2.1, facing=1, toss=0.18, toss_n=1),
    seg(960, 1012, gait="trot", x=2.1, facing=1, step_speed=0.5, cadence=0.75),
    # Final charge to x=3.6 (gap 1.3 vs Courier at 4.9)
    seg(1012, 1136, gait="gallop", x=[2.1, 3.45], ease="in", facing=1),
    seg(1136, 1192, gait="gallop", x=[3.45, 3.6], ease="out", facing=1),
    # Climax clash at x=3.6, then staggered back by Courier's counter-thrust
    seg(1192, 1216, gait="trot", x=3.6, facing=1, step_speed=0.45, cadence=0.75),
    seg(1216, 1264, gait="trot", x=[3.6, 3.0], ease="out", facing=1, step_speed=0.7, rear=0.85,
        rear_t=[0.05, 0.78], ears=-0.9),
    seg(1264, 1376, gait="stand", x=3.0, facing=1, toss=0.25, toss_n=2, ears=-0.7),
    seg(1376, 1440, gait="stand", x=3.0, facing=1, rear=0.75, rear_t=[0.15, 0.88], ears=-0.8),
]

# --- Hound Outrider's dappled blue-roan (lane 2) ---
# Stays cleanly behind Courier during Shot 04 (f=176..224), then overtakes in Shot 06 (f=280..326)!
roan = [
    seg(0, 112, gait="gallop", x=[-17.5, -10.2], ease="linear", facing=1),
    seg(112, 224, gait="gallop", x=[-10.2, -4.2], ease="linear", facing=1),
    seg(224, 326, gait="gallop", x=[-4.2, 8.6], ease="in", facing=1),
    # Spins around at x=8.6 to block the road ahead of Courier (Courier stops at 4.6 -> clean 4.0 gap)
    seg(326, 356, gait="trot", x=8.6, facing=1, step_speed=0.7, turn=True, rear=0.72, rear_t=[0.08, 0.8]),
    seg(356, 480, gait="trot", x=8.6, facing=-1, step_speed=0.4, cadence=0.75, toss=0.2),
    # Act II: Charges Courier (Clash #1 at f=568: Outrider 8.6 -> 7.6, Courier 4.6 -> 6.3, gap = 1.3!)
    seg(480, 568, gait="gallop", x=[8.6, 7.6], ease="in", facing=-1),
    seg(568, 624, gait="gallop", x=[7.6, 5.2], ease="out", facing=-1),
    # Wheels around in panic at x=5.2 to face Courier coming back from x=9.6
    seg(624, 656, gait="trot", x=5.2, facing=-1, step_speed=0.65, turn=True, rear=0.6, rear_t=[0.1, 0.82], ears=-0.7),
    seg(656, 708, gait="trot", x=[5.2, 5.6], ease="inout", facing=1),
    # Close-quarters exchange (f=708..760 at x=5.6 facing +1 vs Courier at 6.9 facing -1, gap = 1.3!)
    seg(708, 760, gait="trot", x=5.6, facing=1, step_speed=0.45, cadence=0.75),
    # Unhorsed at f=760! Roan rears in terror and bolts off-screen left so it never covers fallen rider!
    seg(760, 796, gait="trot", x=5.6, facing=1, step_speed=0.75, turn=True, rear=0.95, rear_t=[0.0, 0.72], ears=-1.0),
    seg(796, 860, gait="gallop", x=[5.6, -12.0], ease="linear", facing=-1, ears=-1.0),
    seg(860, 1440, gait="stand", x=-12.0, facing=-1),
]

# ==================================================================
# RIDERS (moves)
# ==================================================================

# --- Courier moves ---
courier = [
    seg(0, 280, do="ride"),
    seg(280, 356, do="ready", ang=0.85),
    seg(356, 392, do="spear_up", ang=1.15),
    seg(392, 480, do="ready", ang=0.95),
    seg(480, 544, do="couch"),
    # Clash #1 at f=568: quick duck/dodge then sabre counter-thrust right on f=568
    seg(544, 558, do="dodge"),
    strike_seg("thrust", 568, 0.45, 0.42, aim=0.04, reach=0.38),
]
courier.append(sseg(courier[-1]["t"][1], S(624), do="ride"))
courier += [
    seg(624, 650, do="spear_up", ang=1.2),
    seg(650, 708, do="couch"),
    # Exchange vs Outrider (f=708..760): parry -> double jab -> overhead knockout on f=760!
    strike_seg("parry", 716, 0.45, 0.30, **{"from": 0.15, "to": 1.1}),
]
courier.append(sseg(courier[-1]["t"][1], S(726), do="ready"))
courier += [
    seg(726, 744, do="jab", n=2, aim=0.05, reach=0.32),
    sseg(S(744), S(744) + (S(760) - S(744)) / 0.65, do="overhead", aim=-0.35),
]
courier.append(sseg(courier[-1]["t"][1], S(832), do="ready"))
courier += [
    seg(832, 960, do="spear_up", ang=1.05),
    seg(960, 1012, do="ready", ang=0.85),
    seg(1012, 1136, do="couch"),
    seg(1136, 1168, do="ready", ang=0.65),
    # Climax vs Captain: block Captain's brutal overhead at f=1192, then counter-thrust at f=1216!
    sseg(S(1168), S(1204), do="block", jolt_at=(S(1192) - S(1168)) / (S(1204) - S(1168))),
    strike_seg("thrust", 1216, 0.50, 0.42, aim=0.02, reach=0.42),
]
courier.append(sseg(courier[-1]["t"][1], S(1312), do="ready"))
courier += [
    seg(1312, 1338, do="spear_up", ang=1.2),
    seg(1338, 1368, do="raise"),
    seg(1368, 1440, do="ride"),
]

# --- Iron Captain moves ---
captain = [
    seg(0, 224, do="spear_up", ang=1.1),
    # Raises spear to signal Outrider's flanking trap (f=224..280)
    seg(224, 280, do="raise"),
    seg(280, 432, do="spear_up", ang=1.05),
    seg(432, 832, do="ready", ang=0.9),
    # Fury roar after Outrider falls
    seg(832, 888, do="raise"),
    seg(888, 960, do="spear_up", ang=1.0),
    seg(960, 1012, do="ready", ang=0.85),
    seg(1012, 1084, do="couch"),
    # Huge overhead wind-up (f=1084..1192 impact!)
    sseg(S(1084), S(1084) + (S(1192) - S(1084)) / 0.65, do="overhead", aim=-0.38),
]
# Trim overhead cleanly into disarming hit at f=1216
captain[-1]["t"][1] = round(S(1206), 4)
captain += [
    seg(1206, 1216, do="ready", ang=0.4),
    seg(1216, 1272, do="knocked"),
    seg(1272, 1376, do="ready", ang=0.5),
    seg(1376, 1440, do="raise"),
]

# --- Hound Outrider moves ---
outrider = [
    seg(0, 176, do="ride"),
    # Cocky lance twirl while galloping!
    seg(176, 224, do="twirl", ang=0.9, turns=2),
    seg(224, 326, do="couch"),
    seg(326, 356, do="spear_up", ang=1.25),
    seg(356, 480, do="twirl", ang=0.9, turns=1),
    seg(480, 544, do="couch"),
    # Angled down toward Courier's shield/chest (never crossing face!)
    strike_seg("thrust", 568, 0.48, 0.42, aim=-0.24, reach=0.34),
]
outrider.append(sseg(outrider[-1]["t"][1], S(624), do="ride"))
outrider += [
    seg(624, 656, do="spear_up", ang=1.2),
    seg(656, 708, do="ready"),
    strike_seg("thrust", 716, 0.45, 0.40, aim=-0.12, reach=0.34),
]
outrider.append(sseg(outrider[-1]["t"][1], S(726), do="ready"))
outrider += [
    sseg(S(726), S(760), do="block", jolt_at=(S(738) - S(726)) / (S(760) - S(726))),
    seg(760, 800, do="knocked"),
    seg(800, 1440, do="ride"),
]

# Outrider falls off horse at f=770 (horse is at x=5.6) and lands propped on ground at x=4.6
XO = 5.6
out_land_s = S(770) + 0.55
outrider_body = [
    sseg(S(770), out_land_s, do="fall", **{"from": [XO - 0.05, 1.12], "to": [XO - 1.0, 0.2]},
         arc=0.55, spin=1.45, facing=1),
    sseg(out_land_s, S(1440), do="propped", at=[XO - 1.0, 0.2], rot=1.25, facing=1),
]

# ==================================================================
# FACES (expressive acting on every single beat!)
# ==================================================================
courier_face = [
    seg(0, 60, brow=0.4, viseme="rest", eyes_open=1.05, pupil_x=-0.5),
    seg(60, 90, brow=0.75, viseme="E", eyes_open=1.15, pupil_x=-0.7),       # worried glance back
    seg(90, 112, brow=0.6, viseme="O", eyes_open=1.2, pupil_x=0.5),         # eyes snap forward
    seg(112, 280, brow=-0.4, viseme="E", eyes_open=0.95, pupil_x=0.6),
    seg(280, 360, brow=0.85, viseme="O", eyes_open=1.35, pupil_x=0.7),      # sees Outrider cut him off!
    seg(360, 404, brow=0.7, viseme="small", eyes_open=1.25, pupil_x=-0.6),  # glances back at Captain
    seg(404, 432, brow=0.8, viseme="small", eyes_open=1.25, pupil_x=0.6),   # glances back at Outrider
    seg(432, 456, brow=0.5, viseme="O", eyes_open=1.1, pupil_x=0.4),        # deep breath
    seg(456, 480, brow=-0.95, viseme="E", eyes_open=0.8, pupil_x=0.7),      # steely resolve!
    seg(480, 558, brow=-0.9, viseme="E", eyes_open=0.85, pupil_x=0.7),      # fierce charge
    seg(558, 596, brow=-1.0, viseme="A", eyes_open=1.0, pupil_x=0.6),       # counter-thrust shout
    seg(596, 650, brow=-0.6, viseme="rest", eyes_open=0.9, pupil_x=-0.6),
    seg(650, 744, brow=-0.85, viseme="E", eyes_open=0.85, pupil_x=0.6),
    seg(744, 776, brow=-1.0, viseme="A", eyes_open=0.95, pupil_x=0.5),      # overhead smash roar
    seg(776, 888, brow=0.2, viseme="small", eyes_open=0.9, pupil_x=0.4),    # catching breath
    seg(888, 960, brow=-0.6, viseme="rest", eyes_open=0.85, pupil_x=0.5),   # sizing up Captain
    seg(960, 1012, brow=-0.9, viseme="E", eyes_open=0.78, pupil_x=0.65),    # eyes narrow
    seg(1012, 1136, brow=-0.95, viseme="E", eyes_open=0.85, pupil_x=0.7),   # full charge
    seg(1136, 1152, brow=0.85, viseme="O", eyes_open=1.35, pupil_y=0.45),   # ECU: sees overhead coming!
    seg(1152, 1168, brow=-0.95, viseme="E", eyes_open=0.75, pupil_y=0.25),  # locks in for the block!
    seg(1168, 1204, brow=-0.85, viseme="E", eyes_open=0.65, pupil_y=0.2),   # bracing under impact
    seg(1204, 1248, brow=-1.0, viseme="A", eyes_open=1.0, pupil_x=0.6),     # disarming strike yell
    seg(1248, 1312, brow=-0.45, viseme="rest", eyes_open=0.8, pupil_x=0.5), # calm watch
    seg(1312, 1368, brow=-0.4, viseme="E", eyes_open=0.72, pupil_x=-0.5),   # triumphant smirk & salute
    seg(1368, 1440, brow=-0.6, viseme="A", eyes_open=0.95, pupil_x=0.6),    # victory gallop!
]

captain_face = [
    seg(0, 224, brow=-0.65, viseme="rest", eyes_open=0.75, pupil_x=0.6),
    seg(224, 256, brow=-0.85, viseme="E", eyes_open=0.72, pupil_x=0.65),    # cold command
    seg(256, 280, brow=-1.0, viseme="A", eyes_open=0.85, pupil_x=0.6),      # barked order
    seg(280, 832, brow=-0.7, viseme="rest", eyes_open=0.75, pupil_x=0.5),
    seg(832, 846, brow=-0.9, viseme="E", eyes_open=0.8, pupil_x=0.5),
    seg(846, 882, brow=-1.0, viseme="A", eyes_open=0.95, pupil_y=0.15),     # fury war cry!
    seg(882, 1012, brow=-0.8, viseme="rest", eyes_open=0.72, pupil_x=0.6),  # cold standoff stare
    seg(1012, 1084, brow=-0.9, viseme="E", eyes_open=0.8, pupil_x=0.7),
    seg(1084, 1196, brow=-1.0, viseme="A", eyes_open=0.92, pupil_y=-0.15),  # roaring overhead swing
    seg(1196, 1216, brow=0.4, viseme="small", eyes_open=1.05, pupil_x=0.5), # caught off guard by block
    seg(1216, 1264, brow=0.9, viseme="O", eyes_open=1.25, pupil_y=0.2),     # stunned & disarmed!
    seg(1264, 1340, brow=0.6, viseme="small", eyes_open=1.0, pupil_x=0.6),  # disbelief
    seg(1340, 1440, brow=-1.0, viseme="A", eyes_open=0.95, pupil_x=0.7),    # furious roar as Courier escapes
]

outrider_face = [
    seg(0, 176, brow=-0.3, viseme="rest", eyes_open=0.85, pupil_x=0.5),
    seg(176, 224, brow=-0.5, viseme="E", eyes_open=0.65, pupil_x=0.4),      # smug grin while twirling
    seg(224, 356, brow=-0.75, viseme="E", eyes_open=0.85, pupil_x=0.6),
    seg(356, 480, brow=-0.5, viseme="E", eyes_open=0.68, pupil_x=0.5),      # cocky roadblock grin
    seg(480, 560, brow=-0.9, viseme="E", eyes_open=0.85, pupil_x=0.6),
    seg(560, 596, brow=0.85, viseme="O", eyes_open=1.3, pupil_x=0.4),       # shocked by Courier's dodge!
    seg(596, 656, brow=0.7, viseme="small", eyes_open=1.15, pupil_x=-0.5),
    seg(656, 708, brow=0.9, viseme="O", eyes_open=1.35, pupil_x=0.5),       # alarmed close-up
    seg(708, 744, brow=-0.85, viseme="A", eyes_open=0.95, pupil_x=0.6),     # desperate exchange
    seg(744, 770, brow=1.0, viseme="O", eyes_open=1.4, pupil_y=0.4),        # terror before unhorsing
    seg(770, 832, brow=0.55, viseme="E", eyes_open=0.45, pupil_y=0.2),      # wince / dazed on ground
    seg(832, 1440, brow=0.4, viseme="small", eyes_open=0.55, pupil_x=0.3),  # dazed
]

# ==================================================================
# 24 CINEMATIC SHOTS (alternating scales, bold mobile-readable framing)
# ==================================================================
shots = [
    # ACT I — THE CHASE & THE TRAP (0..432)
    {"name": "01 wide: dawn pursuit", "f": [0, 60],
     "cam": [{"f": 0, "x": 0.3, "y": 1.9, "zoom": 195, "follow": "palomino"},
             {"f": 59, "x": 0.4, "y": 1.9, "zoom": 220, "follow": "palomino"}]},
    {"name": "02 close: courier glances back", "f": [60, 112],
     "cam": [{"f": 60, "x": -0.05, "y": 2.1, "zoom": 540, "follow": "palomino"},
             {"f": 111, "x": 0.0, "y": 2.12, "zoom": 590, "follow": "palomino"}]},
    {"name": "03 wide: hunters thunder in", "f": [112, 176],
     "cam": [{"f": 112, "x": 0.2, "y": 1.95, "zoom": 195, "follow": ["black", "roan"]},
             {"f": 175, "x": 0.3, "y": 1.92, "zoom": 225, "follow": ["black", "roan"]}]},
    {"name": "04 close: outrider twirls lance", "f": [176, 224],
     "cam": [{"f": 176, "x": 0.05, "y": 2.38, "zoom": 500, "follow": "roan"},
             {"f": 223, "x": 0.05, "y": 2.38, "zoom": 540, "follow": "roan"}]},
    {"name": "05 close: captain signals the trap", "f": [224, 280],
     "cam": [{"f": 224, "x": 0.1, "y": 2.1, "zoom": 560, "follow": "black"},
             {"f": 279, "x": 0.1, "y": 2.15, "zoom": 620, "follow": "black"}]},
    {"name": "06 wide: outrider cuts off the road", "f": [280, 360],
     "cam": [{"f": 280, "x": 0.0, "y": 2.0, "zoom": 180, "follow": ["palomino", "roan"]},
             {"f": 359, "x": 0.0, "y": 2.0, "zoom": 200, "follow": ["palomino", "roan"]}]},
    {"name": "07 medium: courier brakes and rears", "f": [360, 432],
     "cam": [{"f": 360, "x": 0.1, "y": 1.95, "zoom": 275, "follow": "palomino"},
             {"f": 431, "x": 0.1, "y": 1.9, "zoom": 305, "follow": "palomino"}]},

    # ACT II — THE AMBUSH & FIRST CLASH (432..960)
    {"name": "08 close: fear turns to resolve", "f": [432, 480],
     "cam": [{"f": 432, "x": 0.05, "y": 2.15, "zoom": 560, "follow": "palomino"},
             {"f": 479, "x": 0.05, "y": 2.15, "zoom": 640, "follow": "palomino"}]},
    {"name": "09 wide: courier charges the roadblock", "f": [480, 544],
     "cam": [{"f": 480, "x": 0.0, "y": 1.98, "zoom": 195, "follow": ["palomino", "roan"]},
             {"f": 543, "x": 0.0, "y": 1.95, "zoom": 260, "follow": ["palomino", "roan"]}]},
    {"name": "10 med-close: clash #1 slow-mo", "f": [544, 596],
     "cam": [{"f": 544, "x": 0.0, "y": 2.0, "zoom": 325, "follow": ["palomino", "roan"]},
             {"f": 595, "x": 0.0, "y": 2.0, "zoom": 300, "follow": ["palomino", "roan"]}]},
    {"name": "11 wide: pass and wheel around", "f": [596, 656],
     "cam": [{"f": 596, "x": 7.4, "y": 1.98, "zoom": 190},
             {"f": 655, "x": 7.4, "y": 1.98, "zoom": 185}]},
    {"name": "12 close: outrider panics", "f": [656, 708],
     "cam": [{"f": 656, "x": 0.05, "y": 2.42, "zoom": 540, "follow": "roan"},
             {"f": 707, "x": 0.05, "y": 2.42, "zoom": 600, "follow": "roan"}]},
    {"name": "13 medium: rapid exchange and unhorsing", "f": [708, 776],
     "cam": [{"f": 708, "x": 6.25, "y": 1.9, "zoom": 255},
             {"f": 760, "x": 6.2, "y": 1.9, "zoom": 285},
             {"f": 775, "x": 5.9, "y": 1.85, "zoom": 265}]},
    {"name": "14 low-medium: outrider hits the dirt", "f": [776, 832],
     "cam": [{"f": 776, "x": 4.9, "y": 1.65, "zoom": 265},
             {"f": 831, "x": 4.65, "y": 1.55, "zoom": 295}]},
    {"name": "15 close: captain's fury roar", "f": [832, 888],
     "cam": [{"f": 832, "x": 0.05, "y": 2.15, "zoom": 520, "follow": "black"},
             {"f": 887, "x": 0.05, "y": 2.25, "zoom": 610, "follow": "black"}]},
    {"name": "16 wide: one-on-one standoff", "f": [888, 960],
     "cam": [{"f": 888, "x": 4.35, "y": 1.95, "zoom": 190},
             {"f": 959, "x": 4.35, "y": 1.92, "zoom": 205}]},

    # ACT III — THE FINAL DUEL & ESCAPE (960..1440)
    {"name": "17 close: courier grips his sabre", "f": [960, 1012],
     "cam": [{"f": 960, "x": -0.05, "y": 2.15, "zoom": 540, "follow": "palomino"},
             {"f": 1011, "x": -0.05, "y": 2.15, "zoom": 610, "follow": "palomino"}]},
    {"name": "18 wide: final charge", "f": [1012, 1084],
     "cam": [{"f": 1012, "x": 0.0, "y": 1.95, "zoom": 195, "follow": ["black", "palomino"]},
             {"f": 1083, "x": 0.0, "y": 1.92, "zoom": 265, "follow": ["black", "palomino"]}]},
    {"name": "19 close: captain's overhead wind-up", "f": [1084, 1136],
     "cam": [{"f": 1084, "x": 0.05, "y": 2.15, "zoom": 470, "follow": "black"},
             {"f": 1135, "x": 0.05, "y": 2.2, "zoom": 530, "follow": "black"}]},
    {"name": "20 ecu: courier reads the strike", "f": [1136, 1168],
     "cam": [{"f": 1136, "x": -0.05, "y": 2.18, "zoom": 650, "follow": "palomino"},
             {"f": 1167, "x": -0.05, "y": 2.18, "zoom": 710, "follow": "palomino"}]},
    {"name": "21 medium: climax block and disarm", "f": [1168, 1248],
     "cam": [{"f": 1168, "x": 4.25, "y": 1.85, "zoom": 265},
             {"f": 1192, "x": 4.25, "y": 1.85, "zoom": 295},
             {"f": 1216, "x": 4.15, "y": 1.85, "zoom": 310},
             {"f": 1247, "x": 4.0, "y": 1.82, "zoom": 270}]},
    {"name": "22 close: captain stunned and disarmed", "f": [1248, 1312],
     "cam": [{"f": 1248, "x": 0.05, "y": 2.12, "zoom": 520, "follow": "black"},
             {"f": 1311, "x": 0.05, "y": 2.1, "zoom": 470, "follow": "black"}]},
    {"name": "23 medium: courier salutes and spurs", "f": [1312, 1376],
     "cam": [{"f": 1312, "x": 0.0, "y": 2.0, "zoom": 275, "follow": "palomino"},
             {"f": 1375, "x": 0.15, "y": 2.0, "zoom": 255, "follow": "palomino"}]},
    {"name": "24 wide: escape across the plain", "f": [1376, 1440],
     "cam": [{"f": 1376, "x": 5.2, "y": 1.95, "zoom": 195},
             {"f": 1439, "x": 7.6, "y": 1.95, "zoom": 175}]},
]

# ==================================================================
# FX (impacts, sparks, flying props, dust bursts, camera shake)
# ==================================================================
fx = [
    # Act I brake dust
    {"t": S(358), "do": "dust_burst", "at": [4.9, 0.0], "lane": 1, "size": 1.0, "n": 14, "shake": 0.35},
    {"t": S(334), "do": "dust_burst", "at": [8.6, 0.0], "lane": 2, "size": 0.9, "n": 12, "shake": 0.25},
    # Act II Clash #1 (f=568)
    {"t": S(568), "do": "impact", "at": "outrider.shield", "size": 1.25, "frames": 10, "flash": 4, "shake": 1.25},
    {"t": S(569), "do": "spark", "at": "courier.tip", "size": 0.9, "frames": 9},
    # Act II Exchange vs Outrider (f=716 parry, f=738 jab, f=760 knockout + lance flies + crash dust)
    {"t": S(716), "do": "spark", "at": "courier.tip", "size": 0.8, "frames": 7, "shake": 0.4},
    {"t": S(738), "do": "spark", "at": "outrider.shield", "size": 0.75, "frames": 6, "shake": 0.35},
    {"t": S(760), "do": "impact", "at": "outrider.shield", "size": 1.3, "frames": 12, "flash": 4, "shake": 1.5},
    {"t": [S(768), S(768) + 0.9], "do": "prop_fly", "who": "outrider", "from": [XO + 0.15, 1.7],
     "to": [XO - 1.8, 0.05], "arc": 1.15, "spin": 1.35, "ang0": -0.9, "rest": 3.05, "lane": 2},
    {"t": out_land_s, "do": "dust_burst", "at": [XO - 1.0, 0.0], "lane": 2, "size": 1.25, "n": 18, "shake": 0.95},
    # Captain fury rear dust
    {"t": S(844), "do": "dust_burst", "at": [2.2, 0.0], "lane": 0, "size": 0.9, "n": 12, "shake": 0.3},
    # Act III Climax (f=1192 brutal block + f=1216 disarming counter-thrust + Captain's spear flies!)
    {"t": S(1192), "do": "impact", "at": "courier.shield", "size": 1.25, "frames": 10, "flash": 3, "shake": 1.35},
    {"t": S(1193), "do": "spark", "at": "captain.tip", "size": 0.9, "frames": 8},
    {"t": S(1216), "do": "impact", "at": "captain.shield", "size": 1.45, "frames": 13, "flash": 4, "shake": 1.7},
    {"t": [S(1222), S(1222) + 0.95], "do": "prop_fly", "who": "captain", "from": [3.6, 1.75],
     "to": [1.5, 0.05], "arc": 1.25, "spin": 1.4, "ang0": -1.1, "rest": 3.1, "lane": 0},
    {"t": S(1238), "do": "dust_burst", "at": [3.0, 0.0], "lane": 0, "size": 1.1, "n": 16, "shake": 0.5},
    # Finale escape dust
    {"t": S(1372), "do": "dust_burst", "at": [5.1, 0.0], "lane": 1, "size": 1.15, "n": 16, "shake": 0.3},
]

scene = {
    "title": "The Last Courier (60s)",
    "format": {"w": 1080, "h": 1920, "fps": FPS, "frames": N},
    "timewarp": [{"f": f, "rate": r} for f, r in WARP],
    "lanes": [
        {"scale": 1.0, "lift": 0.0},
        {"scale": 0.92, "lift": 0.26},
        {"scale": 0.84, "lift": 0.50},
    ],
    "cast": {
        "black": {"animal": "horse_black", "lane": 0, "seed": 11},
        "palomino": {"animal": "horse_palomino", "lane": 1, "seed": 22},
        "roan": {"animal": "horse_roan", "lane": 2, "seed": 33},
        "captain": {"character": "iron_captain", "mount": "black", "seed": 12},
        "courier": {"character": "courier_scout", "mount": "palomino", "seed": 23},
        "outrider": {"character": "hound_outrider", "mount": "roan", "seed": 34},
    },
    "tracks": {
        "black": black,
        "palomino": palomino,
        "roan": roan,
        "captain": captain,
        "courier": courier,
        "outrider": outrider,
        "captain.face": captain_face,
        "courier.face": courier_face,
        "outrider.face": outrider_face,
        "outrider.body": outrider_body,
    },
    "shots": shots,
    "fx": fx,
}

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "last_courier.json")
with open(out, "w") as fh:
    json.dump(scene, fh, indent=1)
print("wrote", out, "frames", N, "shots", len(shots), "story length", round(S(N), 3), "s")
