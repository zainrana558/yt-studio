"""
motions.py: moves written once per skeleton, so every character on that skeleton can use them.

Quadruped moves turn a track segment into a gait state for quadruped.pose():
    stand, walk, trot, gallop (moving from x0 to x1), plus overlays: rear, turn (flip facing while rearing),
    toss (head toss), dance (stepping in place).
Biped moves return "channels" in the character's own frame (forward = the way it faces, up = up):
    lean, head_pitch, sp_hand / sh_hand (hand offsets from the shoulder, in body units),
    sp_ang (spear angle, 0 = level forward, + = tip up), sh_k (shield turned to camera), sh_ang.
Mounted moves: ride, ready, spear_up, couch, thrust, jab, parry, block, dodge, overhead, knocked, raise,
point_down, twirl. Dismounted: fall, propped, lie.
Consecutive moves blend over BLEND seconds, so a shot list only has to name the moves and their times.
"""
import math

from rig2d import clamp, lerp

BLEND = 0.12


def ss(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def ease(u, kind):
    u = clamp(u)
    if kind == "in":
        return u * u
    if kind == "out":
        return 1 - (1 - u) ** 2
    if kind == "inout":
        return ss(u)
    return u


# =============================================================== quadruped
PERIOD = {"walk": 1.1, "trot": 0.7, "gallop": 0.5, "stand": 1.0}


def seg_at(track, s):
    """the segment active at story time s (clamped to the first/last)"""
    for i, sg in enumerate(track):
        if s < sg["t"][1] or i == len(track) - 1:
            return i, sg
    return len(track) - 1, track[-1]


def quad_x(sg, s):
    a, b = sg["t"]
    x = sg["x"]
    if isinstance(x, (int, float)):
        return float(x)
    u = (s - a) / max(1e-6, b - a)
    return lerp(x[0], x[1], ease(u, sg.get("ease", "linear")))


def quad_state(track, s):
    """position, facing (continuous -1..1 through a turn) and pose inputs for a quadruped at story time s"""
    i, sg = seg_at(track, s)
    a, b = sg["t"]
    u = clamp((s - a) / max(1e-6, b - a))
    x = quad_x(sg, s)
    dt = 1 / 48
    vx = (quad_x(sg, min(b, s + dt)) - quad_x(sg, max(a, s - dt))) / (min(b, s + dt) - max(a, s - dt) + 1e-9)
    gait = sg.get("gait", "stand")
    speed = max(abs(vx), sg.get("step_speed", 0.0))
    if gait != "stand" and speed < 0.15:
        speed = 0.15
    # phase: accumulated over all earlier segments so legs never jump inside a shot
    ph = 0.0
    for sg2 in track[:i]:
        g2 = sg2.get("gait", "stand")
        ph += (sg2["t"][1] - sg2["t"][0]) / PERIOD[g2] * sg2.get("cadence", 1.0)
    ph += (s - a) / PERIOD[gait] * sg.get("cadence", 1.0)
    facing = float(sg.get("facing", 1))
    extra = {}
    if sg.get("turn"):
        # flip facing through 0 (side-on squash) during the middle of the segment
        tu = clamp((u - sg.get("flip_at", 0.42)) / sg.get("flip_len", 0.16))
        facing = facing * math.cos(math.pi * ss(tu))
    if sg.get("rear"):
        r0, r1 = sg.get("rear_t", [0.0, 1.0])
        ru = clamp((u - r0) / max(1e-6, r1 - r0))
        extra["rear"] = sg["rear"] * math.sin(math.pi * ru) ** 0.8
    if sg.get("toss"):
        extra["head"] = sg["toss"] * math.sin(2 * math.pi * u * sg.get("toss_n", 1))
    if sg.get("ears"):
        extra["ear"] = sg["ears"]
    return dict(x=x, vx=vx, gait=gait, speed=speed, phase=ph % 1.0, facing=facing, extra=extra,
                lane=sg.get("lane"), u=u, seg=sg)


# =============================================================== biped (mounted)
BASE = dict(lean=0.06, head_pitch=0.0, sp_hand=(0.1, -0.16), sp_ang=0.55, sh_hand=(0.2, -0.06), sh_k=0.55,
            sh_ang=0.0, rein=1.0)


def _env(u, a, b):
    """0 -> 1 over [a, b] of u, smooth"""
    return ss((u - a) / max(1e-6, b - a))


def act_ride(u, p):
    return {}


def act_ready(u, p):
    return dict(sp_hand=(0.12, -0.12), sp_ang=p.get("ang", 0.5), sh_hand=(0.2, -0.04))


def act_spear_up(u, p):
    return dict(sp_hand=(0.06, -0.14), sp_ang=p.get("ang", 1.35), lean=0.02)


def act_couch(u, p):
    return dict(sp_hand=(0.08, -0.2), sp_ang=p.get("ang", 0.0), lean=0.28, sh_hand=(0.16, -0.02), head_pitch=0.15)


def act_thrust(u, p):
    """windup, strike, hold, recover. aim = spear angle at the strike; reach = how far the hand goes"""
    aim, reach = p.get("aim", 0.0), p.get("reach", 0.3)
    w = _env(u, 0.0, 0.3)
    k = _env(u, 0.3, 0.45)
    back = _env(u, 0.7, 1.0)
    hx = lerp(lerp(0.1, -0.06, w), reach, k)
    hy = lerp(-0.14, -0.06, k)
    hx, hy = lerp(hx, 0.12, back), lerp(hy, -0.12, back)
    return dict(sp_hand=(hx, hy), sp_ang=lerp(lerp(0.3, aim + 0.1, w), 0.45, back),
                lean=lerp(lerp(0.0, -0.08, w), 0.3, k) * (1 - back) + 0.06 * back, head_pitch=0.1 * k)


def act_jab(u, p):
    """n quick jabs"""
    n = p.get("n", 2)
    v = (u * n) % 1.0
    k = math.sin(math.pi * clamp(v / 0.6)) ** 2 if v < 0.6 else 0.0
    aim = p.get("aim", 0.0)
    return dict(sp_hand=(lerp(0.06, p.get("reach", 0.26), k), lerp(-0.14, -0.08, k)), sp_ang=aim,
                lean=0.05 + 0.2 * k)


def act_parry(u, p):
    """beat the other spear aside: spear swings up and across"""
    k = _env(u, 0.1, 0.35)
    r = _env(u, 0.6, 1.0)
    a = lerp(lerp(p.get("from", 0.2), p.get("to", 1.1), k), 0.5, r)
    return dict(sp_hand=(lerp(0.12, 0.22, k * (1 - r)), lerp(-0.12, -0.02, k * (1 - r))), sp_ang=a,
                lean=-0.05 * k)


def act_block(u, p):
    k = _env(u, 0.0, 0.25) * (1 - _env(u, 0.75, 1.0))
    jolt = p.get("jolt_at")
    j = 0.0
    if jolt is not None and u > jolt:
        j = math.exp(-(u - jolt) * 14) * math.sin((u - jolt) * 60)
    return dict(sh_hand=(lerp(0.2, 0.3, k) - 0.05 * j, lerp(-0.06, 0.08, k)), sh_k=lerp(0.55, 0.95, k),
                lean=-0.08 * k - 0.06 * abs(j), sh_ang=0.15 * j)


def act_dodge(u, p):
    k = math.sin(math.pi * clamp(u)) ** 0.7
    return dict(lean=-0.32 * k, head_pitch=0.25 * k, sp_hand=(0.04, -0.1))


def act_overhead(u, p):
    """wind the spear up over the head, then bring it down hard (impact near u = 0.65)"""
    w = _env(u, 0.0, 0.4)
    s_ = _env(u, 0.5, 0.65)
    r = _env(u, 0.8, 1.0)
    hx = lerp(lerp(0.1, 0.0, w), 0.3, s_)
    hy = lerp(lerp(-0.12, 0.22, w), 0.02, s_)
    a = lerp(lerp(0.5, 2.3, w), p.get("aim", -0.3), s_)
    return dict(sp_hand=(lerp(hx, 0.12, r), lerp(hy, -0.12, r)), sp_ang=lerp(a, 0.5, r),
                lean=lerp(lerp(0.0, -0.12, w), 0.32, s_) * (1 - r), head_pitch=-0.15 * w * (1 - s_))


def act_knocked(u, p):
    k = 1 - math.exp(-u * 10)
    return dict(lean=-0.5 * k, head_pitch=-0.35 * k, sp_hand=(-0.05, 0.12 * k), sp_ang=lerp(0.4, 2.0, k),
                sh_hand=(0.05, 0.22 * k), sh_k=0.4)


def act_raise(u, p):
    k = _env(u, 0.0, 0.35)
    return dict(sp_hand=(lerp(0.1, 0.32, k), lerp(-0.12, 0.2, k)), sp_ang=lerp(0.6, 1.5, k), lean=-0.1 * k,
                head_pitch=-0.2 * k, sh_hand=(0.2, -0.04))


def act_point_down(u, p):
    k = _env(u, 0.0, p.get("arrive", 0.5))
    return dict(sp_hand=(lerp(0.1, 0.22, k), lerp(-0.12, -0.1, k)), sp_ang=lerp(0.5, p.get("aim", -0.5), k),
                lean=0.15 * k, head_pitch=0.3 * k)


def act_twirl(u, p):
    return dict(sp_hand=(0.16, -0.02), sp_ang=p.get("ang", 0.6) + 2 * math.pi * ss(u) * p.get("turns", 1))


MOUNTED = dict(ride=act_ride, ready=act_ready, spear_up=act_spear_up, couch=act_couch, thrust=act_thrust,
               jab=act_jab, parry=act_parry, block=act_block, dodge=act_dodge, overhead=act_overhead,
               knocked=act_knocked, raise_=act_raise, point_down=act_point_down, twirl=act_twirl)
MOUNTED["raise"] = act_raise


def _mix(a, b, k):
    out = dict(a)
    for key, v in b.items():
        if key not in a:
            out[key] = v
        elif isinstance(v, tuple):
            out[key] = tuple(lerp(x, y, k) for x, y in zip(a[key], v))
        elif isinstance(v, (int, float)):
            out[key] = lerp(a[key], v, k)
        else:
            out[key] = v if k > 0.5 else a[key]
    return out


def _eval(sg, s, table):
    a, b = sg["t"]
    u = clamp((s - a) / max(1e-6, b - a))
    ch = dict(BASE)
    ch.update(table[sg["do"]](u, sg))
    return ch


def channels(track, s, table=MOUNTED):
    """blend the active move with the one before it"""
    if not track:
        return dict(BASE)
    i, sg = seg_at(track, s)
    cur = _eval(sg, s, table)
    if i > 0 and s - sg["t"][0] < BLEND:
        prev = _eval(track[i - 1], track[i - 1]["t"][1], table)
        cur = _mix(prev, cur, ss((s - sg["t"][0]) / BLEND))
    return cur


# =============================================================== face
FACE = dict(brow=0.0, eyes_open=1.0, viseme="rest", pupil_x=0.0, pupil_y=0.0)


def face(track, s):
    out = dict(FACE)
    if not track:
        return out
    i, sg = seg_at(track, s)
    if s < sg["t"][0]:
        return out
    cur = dict(FACE)
    cur.update({k: v for k, v in sg.items() if k in FACE})
    if i > 0 and s - sg["t"][0] < 0.15:
        prev = dict(FACE)
        prev.update({k: v for k, v in track[i - 1].items() if k in FACE})
        cur = _mix(prev, cur, ss((s - sg["t"][0]) / 0.15))
    return cur


# =============================================================== biped (dismounted)
def fall_pose(u, t):
    """flailing in the air, then limp on landing"""
    fl = 1 - _env(u, 0.7, 1.0)
    return {"lean": -0.3, "l_sh_sw": 2.4 + 0.5 * math.sin(t * 17) * fl, "r_sh_sw": 2.0 + 0.6 * math.sin(t * 15 + 1) * fl,
            "l_sh_ab": 0.6, "r_sh_ab": 0.7, "l_el": 0.6, "r_el": 0.8, "l_hip_sw": 1.2, "r_hip_sw": 0.6 + 0.4 * fl,
            "l_knee": 1.3, "r_knee": 0.9, "l_hip_ab": 0.3, "r_hip_ab": 0.25, "head_pitch": -0.3}


def propped_pose(t):
    """lying on the back, propped up on both elbows, knees bent"""
    return {"lean": -0.15, "l_sh_sw": -1.2, "r_sh_sw": -1.0, "l_el": -1.6, "r_el": -1.5, "l_sh_ab": 0.4,
            "r_sh_ab": 0.4, "l_hip_sw": 0.9, "r_hip_sw": 0.5, "l_knee": 1.5, "r_knee": 0.9, "head_pitch": 0.35,
            "bob": 0.0}


SEAT = {"lean": 0.06, "l_hip_sw": 1.05, "r_hip_sw": 1.05, "l_hip_ab": 0.32, "r_hip_ab": 0.32,
        "l_knee": 1.55, "r_knee": 1.55, "l_sh_sw": 0.35, "r_sh_sw": 0.35, "l_el": 0.9, "r_el": 0.9}
