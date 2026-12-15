"""
make_motions.py: writes the motion library (library/motions/<skeleton>/*.json).

Poses are written here in radians for convenience and saved in degrees (the file format). Edit the JSON files
directly or change this script and run it again; check.py validates every clip against its skeleton.
Biped sign conventions (side view, facing right):
    sh_sw  + swings the arm forward / up from the torso (90 deg = straight out in front of the chest), - behind;
           it is measured from the torso, so a forward lean adds to it
    twist  + turns the chest so the left shoulder leads, - so the right shoulder leads (a right jab is twist -)
    el     + bends the elbow;  hip_sw + leg forward;  knee + bends;  lean + forward;  spine + curls forward
    head_pitch + looks down;  bob in body heights (- crouches)
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "library", "motions")
UNITLESS = {"bob", "brow", "eyes_open", "pupil_x", "pupil_y", "l_el_abw", "r_el_abw", "hat_jig", "hat_lift", "hem"}
TAU = math.tau


def deg(p):
    return {k: (round(v, 3) if k in UNITLESS else round(math.degrees(v), 1)) for k, v in p.items()}


def mix(*ps):
    out = {}
    for p in ps:
        out.update(p)
    return out


# ------------------------------------------------------------------ biped poses (radians)
P = {}
P["stand"] = {"l_sh_sw": 0.08, "r_sh_sw": -0.02, "l_el": 0.3, "r_el": 0.18, "l_sh_ab": 0.16, "r_sh_ab": 0.1,
              "l_hip_sw": 0.04, "r_hip_sw": -0.03, "l_knee": 0.06, "r_knee": 0.02, "head_tilt": 0.03}
P["breathe"] = mix(P["stand"], {"l_sh_ab": 0.2, "r_sh_ab": 0.14, "head_pitch": -0.03, "lean": -0.02})
P["guard"] = {"lean": 0.12, "r_sh_sw": 0.75, "r_el": 2.1, "r_sh_ab": 0.2, "l_sh_sw": 1.05, "l_el": 1.95, "l_sh_ab": 0.25,
              "l_hip_sw": 0.3, "l_knee": 0.35, "r_hip_sw": -0.2, "r_knee": 0.3, "head_pitch": 0.1, "twist": 0.15,
              "brow": -0.5}
P["weapon_ready"] = {"lean": 0.1, "r_sh_sw": 0.6, "r_el": 1.3, "r_sh_ab": 0.15, "l_sh_sw": 0.7, "l_el": 1.4,
                     "l_sh_ab": 0.2, "l_hip_sw": 0.3, "l_knee": 0.3, "r_hip_sw": -0.2, "r_knee": 0.25,
                     "brow": -0.4}
P["crouch"] = {"l_hip_sw": 1.05, "l_knee": 1.95, "r_hip_sw": 0.82, "r_knee": 1.72, "lean": 0.5, "spine": 0.55,
               "l_sh_sw": -0.45, "r_sh_sw": -0.75, "l_el": 0.55, "r_el": 0.4, "head_pitch": 0.12, "head_tilt": -0.04}
P["tuck"] = {"l_hip_sw": 1.45, "l_knee": 2.2, "r_hip_sw": 0.65, "r_knee": 1.85, "lean": 0.3, "l_sh_sw": -0.85,
             "r_sh_sw": 1.2, "l_el": 0.65, "r_el": 0.6, "r_sh_ab": 0.3, "spine": 0.45}
P["launch"] = {"l_hip_sw": -0.35, "l_knee": 0.12, "r_hip_sw": 0.25, "r_knee": 0.5, "lean": 0.35, "spine": -0.35,
               "l_sh_sw": 1.35, "r_sh_sw": 0.95, "l_el": 0.55, "r_el": 0.75, "head_pitch": -0.18}
P["land"] = {"l_hip_sw": 1.15, "l_knee": 2.0, "r_hip_sw": 0.72, "r_knee": 1.7, "lean": 0.55, "spine": 0.6,
             "l_sh_sw": 0.95, "r_sh_sw": 0.55, "l_sh_ab": 0.72, "r_sh_ab": 0.5, "l_el": 0.42, "r_el": 0.3}
P["duck"] = mix(P["stand"], {"lean": 1.0, "spine": 0.85, "l_knee": 0.95, "r_knee": 0.85, "l_hip_sw": 0.62,
                             "r_hip_sw": 0.56, "head_pitch": -0.35, "l_sh_sw": 0.9, "r_sh_sw": 1.1, "l_el": 2.1,
                             "r_el": 2.2})
P["kneel"] = {"lean": 0.35, "spine": 0.5, "l_hip_sw": 1.5, "l_knee": 1.6, "r_hip_sw": -0.2, "r_knee": 1.75,
              "l_sh_sw": 0.6, "r_sh_sw": 0.2, "l_el": 0.6, "r_el": 0.5, "head_pitch": 0.15}
P["sit_ground"] = {"lean": -0.12, "spine": 0.25, "l_hip_sw": 1.5, "l_knee": 0.9, "r_hip_sw": 1.45, "r_knee": 0.35,
                   "l_sh_sw": -0.55, "r_sh_sw": -0.45, "l_el": 0.15, "r_el": 0.2, "l_sh_ab": 0.2, "r_sh_ab": 0.2,
                   "head_pitch": 0.0}
P["flat"] = {"lean": 0.0, "l_sh_sw": 2.6, "r_sh_sw": 1.7, "l_el": 0.9, "r_el": 1.4, "l_sh_ab": 0.7, "r_sh_ab": 0.2,
             "l_hip_sw": 0.25, "r_hip_sw": -0.05, "l_knee": 0.55, "r_knee": 0.15, "eyes_open": 0.0, "spine": -0.15}
P["falling"] = {"lean": 0.2, "l_sh_sw": 1.55, "r_sh_sw": 1.2, "l_el": 0.2, "r_el": 0.35, "l_sh_ab": 0.4,
                "r_sh_ab": 0.3, "l_hip_sw": -0.25, "r_hip_sw": 0.2, "l_knee": 0.5, "r_knee": 0.1, "brow": 0.8}
P["pushup"] = {"lean": 0.9, "spine": 0.4, "l_sh_sw": 1.1, "r_sh_sw": 1.25, "l_el": 0.25, "r_el": 0.15,
               "l_hip_sw": 1.3, "l_knee": 2.2, "r_hip_sw": 0.6, "r_knee": 1.8, "head_pitch": -0.3}
P["wave_up"] = mix(P["stand"], {"r_sh_ab": 2.0, "r_sh_sw": 0.15, "r_el": 0.0, "r_el_ab": 2.9, "r_el_abw": 1.0,
                                "brow": 0.7, "head_tilt": -0.12})
P["point"] = mix(P["stand"], {"r_sh_sw": 1.55, "r_el": 0.05, "r_sh_ab": 0.1, "lean": 0.08, "head_pitch": -0.05,
                              "brow": -0.2})
P["cheer"] = mix(P["stand"], {"r_sh_sw": 2.8, "l_sh_sw": 2.7, "r_el": 0.3, "l_el": 0.4, "r_sh_ab": 0.4,
                              "l_sh_ab": 0.45, "lean": -0.15, "head_pitch": -0.3, "brow": 0.9})
P["salute"] = mix(P["stand"], {"r_sh_sw": 1.15, "r_sh_ab": 0.9, "r_el": 2.45, "lean": -0.04, "head_pitch": -0.05,
                               "l_sh_sw": 0.0, "l_el": 0.05, "l_hip_sw": 0.0, "r_hip_sw": 0.0})
P["bow"] = mix(P["stand"], {"lean": 0.85, "spine": 0.4, "head_pitch": 0.3, "r_sh_sw": 0.9, "r_el": 1.9,
                            "l_sh_sw": -0.4, "l_el": 0.6, "l_hip_sw": 0.1})
P["shrug"] = mix(P["stand"], {"l_sh_ab": 0.75, "r_sh_ab": 0.7, "l_el": 1.8, "r_el": 1.7, "l_sh_sw": 0.3,
                              "r_sh_sw": 0.35, "head_tilt": 0.18, "brow": 0.8})
P["talk_a"] = mix(P["stand"], {"r_sh_sw": 0.6, "r_el": 1.6, "r_sh_ab": 0.3, "l_sh_sw": 0.25, "l_el": 0.9,
                               "brow": 0.3, "head_tilt": -0.05})
P["talk_b"] = mix(P["stand"], {"r_sh_sw": 0.8, "r_el": 1.2, "r_sh_ab": 0.5, "l_sh_sw": 0.5, "l_el": 1.5,
                               "brow": -0.1, "head_tilt": 0.06, "head_pitch": 0.05})
# punches and kicks
P["jab_out"] = mix(P["guard"], {"r_sh_sw": 1.5, "r_el": 0.12, "r_sh_ab": 0.05, "lean": 0.25, "twist": -0.45,
                                "l_hip_sw": 0.4, "r_hip_sw": -0.3})
P["cross_wind"] = mix(P["guard"], {"l_sh_sw": 0.5, "l_el": 2.3, "twist": -0.25, "lean": 0.05})
P["cross_out"] = mix(P["guard"], {"l_sh_sw": 1.55, "l_el": 0.1, "l_sh_ab": 0.05, "lean": 0.3, "twist": 0.5,
                                  "r_knee": 0.6, "r_hip_sw": -0.35})
P["kick_chamber"] = mix(P["guard"], {"r_hip_sw": 1.5, "r_knee": 2.0, "lean": -0.25, "l_knee": 0.25, "l_hip_sw": 0.0})
P["kick_out"] = mix(P["guard"], {"r_hip_sw": 1.55, "r_knee": 0.1, "lean": -0.4, "l_knee": 0.2, "l_hip_sw": -0.05,
                                 "l_sh_sw": 0.4, "l_el": 1.2})
# weapons (one-hand in the right hand)
P["slash_wind"] = mix(P["weapon_ready"], {"r_sh_sw": 2.5, "r_el": 1.8, "r_sh_ab": 0.35, "lean": -0.2, "spine": -0.25,
                                          "twist": 0.35, "l_sh_sw": 1.0, "l_el": 0.6})
P["slash_hit"] = mix(P["weapon_ready"], {"r_sh_sw": 0.9, "r_el": 0.15, "r_sh_ab": 0.1, "lean": 0.45, "spine": 0.35,
                                         "twist": -0.45, "l_sh_sw": -0.3, "l_el": 0.7, "l_hip_sw": 0.55,
                                         "l_knee": 0.6, "r_hip_sw": -0.35})
P["slash_follow"] = mix(P["slash_hit"], {"r_sh_sw": 0.2, "r_el": 0.4, "lean": 0.55, "twist": -0.55})
P["overhead_wind"] = mix(P["weapon_ready"], {"r_sh_sw": 3.0, "r_el": 1.4, "l_sh_sw": 2.8, "l_el": 1.4, "lean": -0.3,
                                             "spine": -0.35, "head_pitch": -0.1})
P["overhead_hit"] = mix(P["weapon_ready"], {"r_sh_sw": 0.6, "r_el": 0.2, "l_sh_sw": 0.55, "l_el": 0.3, "lean": 0.6,
                                            "spine": 0.45, "l_hip_sw": 0.6, "l_knee": 0.75, "r_hip_sw": -0.4,
                                            "r_knee": 0.3, "head_pitch": 0.25})
P["thrust_back"] = mix(P["weapon_ready"], {"r_sh_sw": 0.6, "r_el": 2.2, "lean": -0.05, "twist": 0.3,
                                           "l_sh_sw": 1.1, "l_el": 0.6})
P["thrust_out"] = mix(P["weapon_ready"], {"r_sh_sw": 1.1, "r_el": 0.05, "lean": 0.45, "twist": -0.4, "l_sh_sw": -0.2,
                                          "l_el": 0.5, "l_hip_sw": 0.75, "l_knee": 0.85, "r_hip_sw": -0.45,
                                          "r_knee": 0.1})
P["block_high"] = mix(P["weapon_ready"], {"r_sh_sw": 2.3, "r_el": 1.0, "r_sh_ab": 0.3, "l_sh_sw": 1.4, "l_el": 1.3,
                                          "lean": -0.05, "head_pitch": -0.15, "l_knee": 0.5, "r_knee": 0.4})
P["shield_up"] = mix(P["weapon_ready"], {"l_sh_sw": 1.45, "l_el": 1.2, "l_sh_ab": 0.2, "lean": 0.15,
                                         "r_sh_sw": 0.3, "r_el": 1.6, "l_knee": 0.45, "r_knee": 0.4})
# how the weapon sits in the fist through a swing (0 = it continues the forearm, 90 = a plain fist grip)
for _n, _g in (("slash_wind", 100), ("slash_hit", 30), ("slash_follow", 10), ("overhead_wind", -10),
               ("overhead_hit", 20), ("thrust_back", 8), ("thrust_out", 0)):
    P[_n]["r_grip"] = math.radians(_g)
# bow (held in the left hand), rifle, throw
P["bow_draw"] = mix(P["stand"], {"l_sh_sw": 1.55, "l_el": 0.05, "l_sh_ab": 0.05, "r_sh_sw": 1.45, "r_el": 2.6,
                                 "r_sh_ab": 0.25, "twist": 0.35, "lean": -0.05, "l_hip_sw": 0.35, "r_hip_sw": -0.3,
                                 "brow": -0.5})
P["bow_nock"] = mix(P["bow_draw"], {"r_sh_sw": 1.4, "r_el": 0.5, "twist": 0.1})
P["aim_rifle"] = mix(P["stand"], {"r_sh_sw": 1.1, "r_el": 2.0, "l_sh_sw": 1.45, "l_el": 0.5, "twist": 0.3,
                                  "head_pitch": 0.08, "head_tilt": 0.15, "lean": 0.12, "l_hip_sw": 0.35,
                                  "r_hip_sw": -0.3, "brow": -0.6})
P["recoil"] = mix(P["aim_rifle"], {"lean": -0.05, "r_sh_sw": 1.25, "l_sh_sw": 1.6, "head_pitch": -0.05})
P["throw_wind"] = {"lean": -0.3, "spine": -0.7, "r_sh_sw": -2.6, "r_el": 0.7, "r_sh_ab": 0.3, "l_sh_sw": 1.4,
                   "l_el": 0.25, "l_hip_sw": 0.55, "l_knee": 0.5, "r_hip_sw": -0.15, "r_knee": 0.18,
                   "head_pitch": -0.05}
P["throw_release"] = {"lean": 0.5, "spine": 0.55, "r_sh_sw": 1.3, "r_el": 0.1, "l_sh_sw": -0.95, "l_el": 0.55,
                      "l_hip_sw": 0.6, "l_knee": 0.15, "r_hip_sw": -0.45, "r_knee": 0.7}
P["throw_follow"] = {"lean": 0.65, "spine": 0.7, "r_sh_sw": 0.25, "r_el": 0.75, "l_sh_sw": -0.55, "l_el": 0.65,
                     "l_hip_sw": 0.55, "l_knee": 0.3, "r_hip_sw": -0.5, "r_knee": 1.1}
# the rifle and the thrown spear point along their aim, not along the forearm
for _n, _a in (("aim_rifle", 2), ("recoil", 9), ("throw_wind", 14), ("throw_release", 8)):
    P[_n]["r_aim"] = math.radians(_a)
# reactions
P["hit_head"] = mix(P["stand"], {"head_pitch": -0.55, "head_tilt": 0.3, "lean": -0.35, "spine": -0.3,
                                 "l_sh_sw": 0.9, "r_sh_sw": 0.6, "l_sh_ab": 0.7, "r_sh_ab": 0.6, "l_el": 0.6,
                                 "r_el": 0.5, "l_hip_sw": 0.35, "r_hip_sw": -0.1, "eyes_open": 0.2, "brow": 0.9})
P["hit_body"] = mix(P["stand"], {"lean": 0.75, "spine": 0.7, "head_pitch": 0.35, "l_sh_sw": 0.8, "r_sh_sw": 0.9,
                                 "l_el": 1.9, "r_el": 1.8, "l_knee": 0.6, "r_knee": 0.45, "l_hip_sw": 0.45,
                                 "r_hip_sw": 0.2, "eyes_open": 0.3, "brow": 0.9})
P["stagger"] = mix(P["stand"], {"lean": -0.15, "l_hip_sw": -0.35, "r_hip_sw": 0.4, "r_knee": 0.4, "l_sh_ab": 0.6,
                                "r_sh_ab": 0.55, "l_sh_sw": 0.6, "r_sh_sw": 0.3})
# work
P["dig_up"] = mix(P["stand"], {"r_sh_sw": 1.0, "r_el": 1.0, "l_sh_sw": 0.6, "l_el": 0.8, "lean": 0.2,
                               "l_hip_sw": 0.4, "l_knee": 0.4})
P["dig_down"] = mix(P["stand"], {"r_sh_sw": 0.55, "r_el": 0.3, "l_sh_sw": 0.25, "l_el": 0.3, "lean": 0.7,
                                 "spine": 0.5, "l_hip_sw": 0.6, "l_knee": 0.9, "r_knee": 0.5, "head_pitch": 0.3})
P["dig_up"]["r_grip"], P["dig_down"]["r_grip"] = math.radians(10), math.radians(-45)  # blade forward, then into the ground
P["carry"] = mix(P["stand"], {"r_sh_sw": 0.85, "l_sh_sw": 0.85, "r_el": 1.5, "l_el": 1.5, "r_sh_ab": 0.3,
                              "l_sh_ab": 0.3, "lean": -0.12})
P["push"] = {"lean": 0.75, "spine": 0.3, "r_sh_sw": 0.72, "l_sh_sw": 0.68, "r_el": 0.45, "l_el": 0.5,
             "l_hip_sw": 0.6, "l_knee": 0.7, "r_hip_sw": -0.55, "r_knee": 0.15, "head_pitch": -0.1, "brow": -0.6}
P["pull"] = {"lean": -0.45, "spine": -0.2, "r_sh_sw": 1.3, "l_sh_sw": 1.35, "r_el": 0.3, "l_el": 0.25,
             "l_hip_sw": 0.75, "l_knee": 0.2, "r_hip_sw": -0.2, "r_knee": 0.7, "head_pitch": 0.05, "brow": -0.6}
P["reach_up"] = {"lean": -0.1, "l_sh_sw": 2.2, "r_sh_sw": 2.3, "l_el": 0.12, "r_el": 0.05, "l_sh_ab": 0.08,
                 "r_sh_ab": 0.05, "l_hip_sw": 0.35, "l_knee": 0.7, "r_hip_sw": -0.1, "r_knee": 0.4,
                 "head_pitch": -0.35}
P["climb_pull"] = {"lean": 0.75, "l_sh_sw": 1.2, "r_sh_sw": 1.3, "l_el": 1.9, "r_el": 2.0, "l_hip_sw": 1.85,
                   "l_knee": 2.3, "r_hip_sw": -0.15, "r_knee": 0.55, "head_pitch": -0.05}

# ---- batch 2 poses
P["port_arms"] = mix(P["stand"], {"r_sh_sw": 0.35, "r_el": 1.55, "r_sh_ab": 0.2, "l_sh_sw": 0.95, "l_el": 1.35,
                                  "l_sh_ab": 0.25, "r_aim": math.radians(58)})
P["reload_low"] = mix(P["stand"], {"r_sh_sw": 0.5, "r_el": 1.7, "r_aim": math.radians(20), "l_sh_sw": 0.75,
                                   "l_el": 1.9, "l_sh_ab": 0.3, "head_pitch": 0.35, "lean": 0.12, "l_hip_sw": 0.3,
                                   "r_hip_sw": -0.25, "brow": -0.3})
P["reload_bolt"] = mix(P["reload_low"], {"l_sh_sw": 0.95, "l_el": 1.6, "twist": 0.12})
P["pistol_aim"] = mix(P["stand"], {"r_sh_sw": 1.55, "r_el": 0.08, "r_sh_ab": 0.05, "l_sh_sw": 1.35, "l_el": 0.55,
                                   "l_sh_ab": 0.12, "r_aim": 0.0, "twist": 0.05, "head_pitch": 0.04, "lean": 0.06,
                                   "l_hip_sw": 0.3, "r_hip_sw": -0.25, "brow": -0.6})
P["pistol_kick"] = mix(P["pistol_aim"], {"r_sh_sw": 1.75, "r_el": 0.3, "r_aim": math.radians(28), "lean": 0.0,
                                         "head_pitch": -0.04})
P["grenade_pull"] = mix(P["stand"], {"r_sh_sw": 0.9, "r_el": 1.9, "l_sh_sw": 0.85, "l_el": 1.8, "head_pitch": 0.25,
                                     "lean": 0.08, "brow": -0.4})
P["grenade_wind"] = {"lean": -0.25, "spine": -0.45, "r_sh_sw": 2.7, "r_el": 1.6, "r_sh_ab": 0.35, "l_sh_sw": 1.5,
                     "l_el": 0.3, "l_hip_sw": 0.5, "l_knee": 0.35, "r_hip_sw": -0.3, "r_knee": 0.3,
                     "head_pitch": -0.2, "brow": -0.5}
P["grenade_release"] = {"lean": 0.45, "spine": 0.4, "r_sh_sw": 1.9, "r_el": 0.15, "l_sh_sw": -0.6, "l_el": 0.6,
                        "l_hip_sw": 0.6, "l_knee": 0.35, "r_hip_sw": -0.5, "r_knee": 0.5, "head_pitch": -0.1}
P["stumble_a"] = mix(P["stand"], {"lean": -0.3, "spine": -0.2, "l_sh_sw": 1.2, "r_sh_sw": 0.9, "l_sh_ab": 0.9,
                                  "r_sh_ab": 0.8, "l_el": 0.5, "r_el": 0.6, "l_hip_sw": 0.3, "r_hip_sw": -0.2,
                                  "r_knee": 0.95, "l_knee": 0.1, "brow": 1.0, "eyes_open": 0.6})
P["stumble_b"] = mix(P["stumble_a"], {"lean": -0.15, "l_hip_sw": -0.2, "r_hip_sw": 0.3, "l_knee": 0.95,
                                      "r_knee": 0.1, "l_sh_sw": 0.7, "r_sh_sw": 1.3})
P["stumble_mid"] = mix(P["stumble_a"], {"lean": -0.22, "l_hip_sw": 0.1, "r_hip_sw": -0.1, "l_knee": 0.25,
                                        "r_knee": 0.25})
P["laugh_a"] = mix(P["stand"], {"lean": -0.2, "spine": -0.15, "head_pitch": -0.35, "l_sh_sw": 0.5, "r_sh_sw": 0.55,
                                "l_el": 1.9, "r_el": 1.9, "l_sh_ab": 0.15, "r_sh_ab": 0.15, "brow": 0.9,
                                "eyes_open": 0.15})
P["laugh_b"] = mix(P["laugh_a"], {"lean": 0.25, "spine": 0.35, "head_pitch": 0.15, "bob": -0.012})
P["fist_pump"] = mix(P["stand"], {"r_sh_sw": 2.9, "r_el": 0.15, "r_sh_ab": 0.15, "l_sh_sw": 0.5, "l_el": 1.8,
                                  "lean": -0.12, "head_pitch": -0.3, "brow": 0.9, "l_hip_sw": 0.15})
P["fist_down"] = mix(P["fist_pump"], {"r_sh_sw": 1.0, "r_el": 2.2, "lean": 0.15, "head_pitch": 0.0,
                                      "l_knee": 0.4, "r_knee": 0.35, "l_hip_sw": 0.35, "r_hip_sw": 0.1})
P["sit_chair"] = {"lean": 0.05, "spine": 0.1, "l_hip_sw": 1.5, "l_knee": 1.45, "r_hip_sw": 1.45, "r_knee": 1.5,
                  "l_sh_sw": 0.2, "r_sh_sw": 0.25, "l_el": 0.85, "r_el": 0.8, "l_sh_ab": 0.15, "r_sh_ab": 0.12,
                  "head_pitch": 0.02}
P["sit_lower"] = mix(P["crouch"], {"lean": 0.4, "spine": 0.3, "l_sh_sw": 0.6, "r_sh_sw": 0.6, "l_el": 0.6,
                                   "r_el": 0.6, "head_pitch": 0.0})
P["look_l"] = mix(P["stand"], {"head_yaw": 0.9, "twist": 0.12, "brow": 0.2})
P["look_r"] = mix(P["stand"], {"head_yaw": -0.9, "twist": -0.12, "brow": 0.2, "head_pitch": -0.05})
P["pick_reach"] = mix(P["crouch"], {"lean": 0.75, "spine": 0.6, "r_sh_sw": 0.25, "r_el": 0.15, "l_sh_sw": -0.2,
                                    "l_el": 0.5, "head_pitch": 0.4})
P["drink"] = mix(P["stand"], {"r_sh_sw": 1.2, "r_sh_ab": 0.0, "r_el": 1.7, "r_aim": math.radians(55),
                              "head_pitch": -0.45, "lean": -0.1})
P["prone_a"] = {"lean": -0.17, "spine": -0.52, "head_tilt": -1.13, "head_pitch": -0.17,
                "l_sh_sw": 2.62, "l_el": -0.05, "r_sh_sw": 2.09, "r_el": 1.05, "l_sh_ab": 0.15, "r_sh_ab": 0.15,
                "l_hip_sw": 0.44, "l_knee": 1.26, "r_hip_sw": -0.1, "r_knee": 0.24}
# head_tilt turns the head upright again while the body lies at about 74 degrees: the crawler looks ahead
P["prone_b"] = mix(P["prone_a"], {"l_sh_sw": 2.09, "l_el": 1.05, "r_sh_sw": 2.62, "r_el": -0.05,
                                  "l_hip_sw": -0.1, "l_knee": 0.24, "r_hip_sw": 0.44, "r_knee": 1.26})

# ------------------------------------------------------------------ batch 3 poses
P["sweep_a"] = mix(P["stand"], {"lean": 0.2, "spine": 0.15, "r_sh_sw": 0.75, "r_el": 1.25, "l_sh_sw": 0.7, "l_el": 0.6,
                                "l_sh_ab": 0.3, "twist": 0.15, "l_hip_sw": 0.25, "l_knee": 0.3, "head_pitch": 0.25})
P["sweep_b"] = mix(P["sweep_a"], {"r_sh_sw": 0.45, "r_el": 1.15, "l_sh_sw": 0.35, "l_el": 0.5, "twist": -0.15})
P["sweep_a"]["r_aim"], P["sweep_b"]["r_aim"] = math.radians(-52), math.radians(-58)   # bristles on the floor
P["hammer_up"] = mix(P["stand"], {"r_sh_sw": 2.5, "r_el": 1.5, "r_sh_ab": 0.25, "lean": -0.08, "l_sh_sw": 0.7,
                                  "l_el": 1.2, "l_hip_sw": 0.3, "l_knee": 0.3, "brow": -0.5})
P["hammer_down"] = mix(P["hammer_up"], {"r_sh_sw": 0.75, "r_el": 0.35, "lean": 0.35, "spine": 0.3,
                                        "head_pitch": 0.35, "l_knee": 0.45, "r_knee": 0.2})
P["hammer_down"]["r_grip"] = math.radians(-75)            # the head comes down onto the work, not up
P["cast_wind"] = mix(P["stand"], {"r_sh_sw": 2.5, "r_el": 1.4, "lean": -0.15, "l_sh_sw": 0.5, "l_el": 0.9,
                                  "r_hip_sw": -0.2, "l_hip_sw": 0.35, "l_knee": 0.3})
P["cast_out"] = mix(P["stand"], {"r_sh_sw": 1.1, "r_el": 0.25, "lean": 0.3, "spine": 0.15, "l_sh_sw": 0.6,
                                 "l_el": 1.0, "l_hip_sw": 0.45, "l_knee": 0.35, "r_hip_sw": -0.3, "r_knee": 0.4})
P["cast_hold"] = mix(P["stand"], {"r_sh_sw": 0.8, "r_el": 0.9, "l_sh_sw": 0.7, "l_el": 1.3, "lean": 0.05})
P["fan_a"] = mix(P["stand"], {"r_sh_sw": 0.9, "r_el": 2.0, "r_sh_ab": 0.35, "r_el_ab": 1.4, "head_tilt": 0.08,
                              "brow": 0.2})
P["fan_b"] = mix(P["fan_a"], {"r_el_ab": 2.2, "head_tilt": 0.02})
P["clap_open"] = mix(P["stand"], {"r_sh_sw": 1.25, "l_sh_sw": 0.6, "r_el": 1.75, "l_el": 0.95, "r_sh_ab": 0.3,
                                  "l_sh_ab": 0.3, "brow": 0.6, "head_pitch": -0.05})
P["clap_shut"] = mix(P["clap_open"], {"r_sh_sw": 0.95, "l_sh_sw": 0.95, "r_el": 1.3, "l_el": 1.3, "r_sh_ab": 0.08,
                                      "l_sh_ab": 0.08})
P["dance_a"] = mix(P["stand"], {"l_sh_sw": 2.5, "l_el": 0.7, "l_sh_ab": 0.4, "r_sh_sw": -0.35, "r_el": 1.0,
                                "l_hip_sw": 0.45, "l_knee": 0.8, "r_knee": 0.25, "tilt": 0.12, "lean": -0.05,
                                "head_tilt": 0.15, "brow": 0.8})
P["dance_b"] = mix(P["stand"], {"r_sh_sw": 2.5, "r_el": 0.7, "r_sh_ab": 0.4, "l_sh_sw": -0.35, "l_el": 1.0,
                                "r_hip_sw": 0.45, "r_knee": 0.8, "l_knee": 0.25, "tilt": -0.12, "lean": -0.05,
                                "head_tilt": -0.15, "brow": 0.8})
P["hands_up"] = mix(P["stand"], {"r_sh_sw": 2.6, "l_sh_sw": 2.55, "r_el": 1.0, "l_el": 1.05, "r_sh_ab": 0.6,
                                 "l_sh_ab": 0.6, "lean": -0.06, "brow": 1.0, "head_pitch": -0.05})
P["pray"] = mix(P["kneel"], {"lean": 0.15, "spine": 0.2, "l_sh_sw": 0.75, "r_sh_sw": 0.75, "l_el": 2.0, "r_el": 2.0,
                             "l_sh_ab": 0.05, "r_sh_ab": 0.05, "head_pitch": 0.35, "eyes_open": 0.15})
P["sleep_a"] = mix(P["stand"], {"lean": 0.0, "l_sh_sw": 0.9, "l_el": 1.9, "r_sh_sw": -0.1, "r_el": 0.3,
                                "r_sh_ab": 0.25, "l_hip_sw": 0.35, "l_knee": 0.7, "r_knee": 0.15,
                                "head_tilt": 0.25, "eyes_open": 0.0})
P["sleep_b"] = mix(P["sleep_a"], {"spine": -0.06, "l_sh_ab": 0.24, "head_tilt": 0.3})
P["stretch"] = mix(P["stand"], {"r_sh_sw": 2.95, "l_sh_sw": 2.95, "r_el": 0.1, "l_el": 0.1, "r_sh_ab": 0.15,
                                "l_sh_ab": 0.15, "lean": -0.22, "spine": -0.2, "head_pitch": -0.35, "eyes_open": 0.2,
                                "brow": 0.5})
P["beckon_a"] = mix(P["stand"], {"r_sh_sw": 1.25, "r_el": 0.5, "r_sh_ab": 0.15, "head_tilt": 0.1, "brow": 0.5,
                                 "lean": -0.04})
P["beckon_b"] = mix(P["beckon_a"], {"r_el": 1.35, "r_sh_sw": 1.15})
P["cower"] = mix(P["crouch"], {"l_sh_sw": 2.2, "l_el": 2.4, "r_sh_sw": 2.0, "r_el": 2.5, "l_sh_ab": 0.4,
                               "r_sh_ab": 0.4, "head_pitch": 0.45, "brow": 1.0, "eyes_open": 0.3})
P["pedal_a"] = {"lean": 0.4, "spine": 0.15, "r_sh_sw": 1.05, "l_sh_sw": 1.0, "r_el": 0.45, "l_el": 0.5,
                "l_hip_sw": 1.35, "l_knee": 1.7, "r_hip_sw": 0.75, "r_knee": 0.55, "head_pitch": -0.25}
P["pedal_b"] = mix(P["pedal_a"], {"l_hip_sw": 0.75, "l_knee": 0.55, "r_hip_sw": 1.35, "r_knee": 1.7})
P["ride_moto"] = mix(P["pedal_a"], {"lean": 0.3, "l_hip_sw": 1.15, "l_knee": 1.55, "r_hip_sw": 1.05,
                                    "r_knee": 1.5, "r_el": 0.55, "l_el": 0.6, "head_pitch": -0.15})


def K(t, pose, ease="inout"):
    return {"t": round(t, 3), "pose": pose, "ease": ease}


def U(name, **changes):
    """a named pose with a few channels changed (degrees for changes given in radians here)"""
    d = {"use": name}
    d.update(deg(changes))
    return d


B = {}      # biped clips
# cycles
B["walk"] = {"duration": 1.0, "loop": True, "proc": {"type": "walk"}, "root": {"speed": 0.53},
             "events": [{"t": 0.0, "type": "plant", "foot": "l"}, {"t": 0.5, "type": "plant", "foot": "r"}],
             "tags": ["locomotion", "cycle"]}
B["run"] = {"duration": 0.62, "loop": True, "proc": {"type": "run"}, "root": {"speed": 1.5},
            "events": [{"t": 0.0, "type": "plant", "foot": "l"}, {"t": 0.31, "type": "plant", "foot": "r"}],
            "tags": ["locomotion", "cycle"]}
B["sneak"] = {"duration": 1.4, "loop": True, "proc": {"type": "sneak", "intensity": 0.7}, "root": {"speed": 0.3},
              "events": [{"t": 0.0, "type": "plant", "foot": "l"}, {"t": 0.7, "type": "plant", "foot": "r"}],
              "tags": ["locomotion", "cycle"]}
B["march"] = {"duration": 0.9, "loop": True, "proc": {"type": "march", "asym": 0.3}, "root": {"speed": 0.56},
              "events": [{"t": 0.0, "type": "plant", "foot": "l"}, {"t": 0.45, "type": "plant", "foot": "r"}],
              "tags": ["locomotion", "cycle"]}
B["limp"] = {"duration": 1.3, "loop": True, "proc": {"type": "limp", "intensity": 0.8}, "root": {"speed": 0.3},
             "events": [{"t": 0.0, "type": "plant", "foot": "l"}, {"t": 0.65, "type": "plant", "foot": "r"}],
             "tags": ["locomotion", "cycle"]}
B["idle"] = {"duration": 3.0, "loop": True, "keys": [K(0, "stand"), K(1.5, "breathe"), K(3.0, "stand")],
             "tags": ["idle", "cycle"]}
B["idle_guard"] = {"duration": 1.6, "loop": True, "mask": "full",
                   "keys": [K(0, "guard"), K(0.8, U("guard", bob=-0.012, l_el=2.0, r_el=2.2)), K(1.6, "guard")],
                   "tags": ["idle", "fight", "cycle"]}
B["idle_weapon"] = {"duration": 1.8, "loop": True,
                    "keys": [K(0, "weapon_ready"), K(0.9, U("weapon_ready", bob=-0.01, r_sh_sw=0.66)),
                             K(1.8, "weapon_ready")], "tags": ["idle", "fight", "cycle"]}
# body moves
B["jump"] = {"duration": 1.1, "keys": [K(0, "stand"), K(0.22, "crouch", "inout"), K(0.34, "launch", "out"),
                                       K(0.55, "tuck"), K(0.78, "falling"), K(0.86, "land", "in"),
                                       K(1.1, "stand", "inout")],
             "root": {"y": [[0.0, 0.0], [0.3, 0.0], [0.56, 0.42], [0.84, 0.0], [1.1, 0.0]],
                      "squash": [[0.8, 1.0], [0.86, 1.12], [0.98, 1.0]]},
             "events": [{"t": 0.32, "type": "plant", "foot": "l"}, {"t": 0.86, "type": "plant", "foot": "l"}],
             "tags": ["body"]}
B["crouch"] = {"duration": 0.5, "keys": [K(0, "stand"), K(0.5, "crouch", "out")], "hold_end": True, "tags": ["body"]}
B["duck"] = {"duration": 0.9, "keys": [K(0, "stand"), K(0.15, "duck", "out"), K(0.6, "duck"), K(0.9, "stand")],
             "tags": ["body", "fight"]}
B["dodge_back"] = {"duration": 0.7, "keys": [K(0, "guard"), K(0.18, U("guard", lean=-0.55, spine=-0.4,
                                                                         head_pitch=-0.3, l_hip_sw=0.5)),
                                             K(0.7, "guard")],
                   "root": {"x": [[0, 0], [0.18, -0.12], [0.7, -0.14]]}, "tags": ["fight"]}
B["kneel"] = {"duration": 0.8, "keys": [K(0, "stand"), K(0.8, "kneel", "out")], "tags": ["body"]}
B["sit_ground"] = {"duration": 1.2, "keys": [K(0, "stand"), K(0.5, "crouch"), K(0.8, U("crouch", l_hip_sw=1.4,
                                                                                    r_hip_sw=1.3, lean=0.2)),
                                             K(1.2, "sit_ground", "out")],
                   "tags": ["body"]}
B["fall_back"] = {"duration": 1.2, "keys": [K(0, "stand"), K(0.25, "falling", "out"), K(0.7, "flat", "in"),
                                            K(1.2, "flat")],
                  "root": {"rot": [[0, 0], [0.2, -8], [0.7, -88], [0.8, -84], [1.2, -88]],
                           "y": [[0, 0], [0.7, 0.0], [0.8, 0.03], [0.9, 0.0]]},
                  "events": [{"t": 0.7, "type": "land"}], "tags": ["body", "fight"]}
B["get_up"] = {"duration": 1.5, "keys": [K(0, "flat"), K(0.5, U("sit_ground", eyes_open=1.0)), K(1.0, "kneel"),
                                         K(1.5, "stand")],
               "root": {"rot": [[0, -88], [0.5, 0], [1.5, 0]]}, "tags": ["body"],
               "note": "from lying on the back (the end of fall_back or knockdown)"}
B["knockdown"] = {"duration": 1.3, "keys": [K(0, "stand"), K(0.08, "hit_body", "back"), K(0.35, "falling"),
                                            K(0.8, "flat", "in"), K(1.3, "flat")],
                  "root": {"rot": [[0, 0], [0.25, -10], [0.8, -88], [0.9, -84], [1.3, -88]],
                           "x": [[0, 0], [0.8, -0.35]]},
                  "events": [{"t": 0.0, "type": "impact"}, {"t": 0.8, "type": "land"}], "tags": ["reaction"]}
# gestures
B["wave"] = {"duration": 1.6, "keys": [K(0, "stand"), K(0.3, "wave_up"),
                                       K(0.55, U("wave_up", r_el_ab=2.3)), K(0.8, "wave_up"),
                                       K(1.05, U("wave_up", r_el_ab=2.3)), K(1.3, "wave_up"), K(1.6, "stand")],
             "tags": ["gesture"]}
B["point"] = {"duration": 1.2, "keys": [K(0, "stand"), K(0.3, "point", "out"), K(0.9, "point"), K(1.2, "stand")],
              "tags": ["gesture"]}
B["cheer"] = {"duration": 1.2, "keys": [K(0, "stand"), K(0.25, "cheer", "out"),
                                        K(0.55, U("cheer", bob=0.02, r_el=0.1)), K(0.85, "cheer"),
                                        K(1.2, "stand")], "root": {"y": [[0, 0], [0.4, 0.06], [0.6, 0.0]]},
              "tags": ["gesture"]}
B["salute"] = {"duration": 1.4, "keys": [K(0, "stand"), K(0.3, "salute", "out"), K(1.1, "salute"), K(1.4, "stand")],
               "tags": ["gesture"]}
B["bow"] = {"duration": 1.6, "keys": [K(0, "stand"), K(0.5, "bow"), K(1.0, "bow"), K(1.6, "stand")],
            "tags": ["gesture"]}
B["shrug"] = {"duration": 1.0, "keys": [K(0, "stand"), K(0.3, "shrug", "out"), K(0.7, "shrug"), K(1.0, "stand")],
              "tags": ["gesture"]}
B["talk"] = {"duration": 2.4, "loop": True, "mask": "upper",
             "keys": [K(0, "stand"), K(0.5, "talk_a"), K(1.1, "talk_b"), K(1.7, "talk_a"), K(2.4, "stand")],
             "tags": ["gesture", "cycle"]}
# unarmed fighting
B["punch_jab"] = {"duration": 0.55, "base": "guard",
                  "keys": [K(0, "guard"), K(0.1, U("guard", r_el=2.3, twist=0.25)),
                           K(0.18, "jab_out", "in"), K(0.24, "jab_out"), K(0.55, "guard")],
                  "events": [{"t": 0.18, "type": "impact", "part": "r_wrist"}],
                  "root": {"x": [[0, 0], [0.18, 0.04], [0.55, 0.0]]}, "tags": ["fight", "attack"]}
B["punch_cross"] = {"duration": 0.7, "base": "guard",
                    "keys": [K(0, "guard"), K(0.16, "cross_wind"), K(0.26, "cross_out", "in"), K(0.32, "cross_out"), K(0.7, "guard")],
                    "events": [{"t": 0.26, "type": "impact", "part": "l_wrist"}],
                    "root": {"x": [[0, 0], [0.26, 0.06], [0.7, 0.02]]}, "tags": ["fight", "attack"]}
B["kick"] = {"duration": 0.9, "base": "guard",
             "keys": [K(0, "guard"), K(0.2, "kick_chamber"), K(0.32, "kick_out", "out"), K(0.5, "kick_chamber"),
                      K(0.9, "guard")],
             "events": [{"t": 0.32, "type": "impact", "part": "r_ankle"}], "tags": ["fight", "attack"]}
# weapons
B["sword_slash"] = {"duration": 0.85, "keys": [K(0, "weapon_ready"), K(0.28, "slash_wind", "inout"),
                                               K(0.4, "slash_hit", "in"), K(0.55, "slash_follow", "out"),
                                               K(0.85, "weapon_ready")],
                    "events": [{"t": 0.4, "type": "impact", "part": "r_wrist"}],
                    "root": {"x": [[0, 0], [0.4, 0.08], [0.85, 0.06]]}, "tags": ["fight", "attack", "weapon"]}
B["overhead_strike"] = {"duration": 1.0, "keys": [K(0, "weapon_ready"), K(0.38, "overhead_wind"),
                                                  K(0.52, "overhead_hit", "in"), K(0.7, "overhead_hit"),
                                                  K(1.0, "weapon_ready")],
                        "events": [{"t": 0.52, "type": "impact", "part": "r_wrist"}],
                        "root": {"x": [[0, 0], [0.52, 0.1], [1.0, 0.08]],
                                 "squash": [[0.5, 1.0], [0.56, 1.06], [0.7, 1.0]]},
                        "tags": ["fight", "attack", "weapon"]}
B["thrust"] = {"duration": 0.8, "keys": [K(0, U("weapon_ready", r_grip=0.52)), K(0.25, "thrust_back"),
                                         K(0.36, "thrust_out", "in"), K(0.5, "thrust_out"),
                                         K(0.8, U("weapon_ready", r_grip=0.52))],
               "events": [{"t": 0.36, "type": "impact", "part": "r_wrist"}],
               "root": {"x": [[0, 0], [0.36, 0.14], [0.8, 0.1]]}, "tags": ["fight", "attack", "weapon"]}
B["block"] = {"duration": 0.7, "keys": [K(0, "weapon_ready"), K(0.12, "block_high", "out"), K(0.18, U(
    "block_high", lean=-0.15, l_knee=0.6)), K(0.45, "block_high"), K(0.7, "weapon_ready")],
    "events": [{"t": 0.15, "type": "impact", "part": "r_wrist"}], "tags": ["fight", "defend"]}
B["shield_block"] = {"duration": 0.7, "keys": [K(0, "weapon_ready"), K(0.12, "shield_up", "out"),
                                               K(0.18, U("shield_up", lean=0.0)), K(0.45, "shield_up"),
                                               K(0.7, "weapon_ready")],
                     "events": [{"t": 0.15, "type": "impact", "part": "l_wrist"}],
                     "root": {"x": [[0, 0], [0.12, 0], [0.2, -0.04], [0.7, -0.04]]}, "tags": ["fight", "defend"]}
B["shoot_bow"] = {"duration": 1.6, "keys": [K(0, "stand"), K(0.35, "bow_nock"), K(0.8, "bow_draw"),
                                            K(1.05, "bow_draw"), K(1.1, U("bow_draw", r_el=1.9, r_sh_sw=1.3), "out"),
                                            K(1.6, "stand")],
                  "events": [{"t": 1.08, "type": "release", "part": "r_wrist"}], "tags": ["fight", "ranged"]}
B["aim_fire"] = {"duration": 1.4, "keys": [K(0, "stand"), K(0.4, "aim_rifle"), K(0.8, "aim_rifle"),
                                           K(0.86, "recoil", "out"), K(1.0, "aim_rifle"), K(1.4, "aim_rifle")],
                 "events": [{"t": 0.82, "type": "release", "part": "r_wrist"}], "tags": ["fight", "ranged"]}
B["throw"] = {"duration": 1.0, "keys": [K(0, "stand"), K(0.4, "throw_wind"), K(0.55, "throw_release", "in"),
                                        K(0.75, "throw_follow", "out"), K(1.0, "stand")],
              "events": [{"t": 0.52, "type": "release", "part": "r_wrist", "thrown": True}], "tags": ["fight", "ranged"]}
# reactions (impact at t = 0: they start on the attacker's impact frame)
B["hit_head"] = {"duration": 0.9, "keys": [K(0, "stand"), K(0.07, "hit_head", "back"), K(0.35, "stagger"),
                                           K(0.9, "stand")],
                 "events": [{"t": 0.0, "type": "impact"}], "root": {"x": [[0, 0], [0.12, -0.1], [0.5, -0.16]]},
                 "tags": ["reaction"]}
B["hit_body"] = {"duration": 1.0, "keys": [K(0, "stand"), K(0.07, "hit_body", "back"), K(0.45, "hit_body"),
                                           K(1.0, "stand")],
                 "events": [{"t": 0.0, "type": "impact"}], "root": {"x": [[0, 0], [0.12, -0.08], [0.5, -0.12]]},
                 "tags": ["reaction"]}
B["death"] = {"duration": 1.8, "keys": [K(0, "stand"), K(0.08, "hit_body", "back"), K(0.6, "kneel"),
                                        K(1.2, "flat", "in"), K(1.8, "flat")],
              "root": {"rot": [[0, 0], [0.6, 0], [1.2, 86], [1.3, 82], [1.8, 86]]},
              "events": [{"t": 0.0, "type": "impact"}, {"t": 1.2, "type": "land"}], "tags": ["reaction"]}
# work
B["dig"] = {"duration": 1.3, "loop": True, "keys": [K(0, "dig_up"), K(0.55, "dig_down", "in"), K(0.8, "dig_down"),
                                                    K(1.3, "dig_up")],
            "events": [{"t": 0.55, "type": "impact", "part": "r_wrist"}], "tags": ["work", "cycle"]}
B["carry"] = {"duration": 1.0, "loop": True, "mask": "upper", "keys": [K(0, "carry"), K(1.0, "carry")],
              "tags": ["work"], "note": "layer on walk with mask upper"}
B["push"] = {"duration": 1.2, "loop": True, "keys": [K(0, "push"), K(0.6, U("push", l_hip_sw=-0.3, r_hip_sw=0.5,
                                                                             l_knee=0.2, r_knee=0.7)),
                                                     K(1.2, "push")], "root": {"speed": 0.2},
             "gait": {"type": "push"},
             "events": [{"t": 0.0, "type": "plant", "foot": "l"}, {"t": 0.6, "type": "plant", "foot": "r"}],
             "tags": ["work", "cycle"]}
B["pull"] = {"duration": 1.2, "loop": True, "keys": [K(0, "pull"), K(0.6, U("pull", lean=-0.3, l_knee=0.4)),
                                                     K(1.2, "pull")], "root": {"speed": -0.18},
             "gait": {"type": "pull"}, "tags": ["work", "cycle"]}
B["climb"] = {"duration": 1.4, "loop": True, "keys": [K(0, "reach_up"), K(0.7, "climb_pull"), K(1.4, "reach_up")],
              "root": {"y": [[0, 0], [0.7, 0.25], [1.4, 0.5]]}, "tags": ["body", "cycle"],
              "lock_feet": False, "note": "root y climbs 0.5 heights per cycle; for a ladder or wall"}

# ---- batch 2 clips
B["run_rifle"] = {"duration": 0.62, "loop": True, "proc": {"type": "run", "hold": "port_arms"},
                  "root": {"speed": 1.4},
                  "events": [{"t": 0.0, "type": "plant", "foot": "l"}, {"t": 0.31, "type": "plant", "foot": "r"}],
                  "tags": ["locomotion", "cycle", "weapon"], "note": "a rifle or long gun at port arms"}
B["walk_rifle"] = {"duration": 1.0, "loop": True, "proc": {"type": "walk", "hold": "port_arms"},
                   "root": {"speed": 0.5},
                   "events": [{"t": 0.0, "type": "plant", "foot": "l"}, {"t": 0.5, "type": "plant", "foot": "r"}],
                   "tags": ["locomotion", "cycle", "weapon"]}
B["crawl"] = {"duration": 1.4, "loop": True, "lock_feet": False,
              "keys": [K(0, "prone_a"), K(0.7, "prone_b"), K(1.4, "prone_a")],
              "root": {"speed": 0.22, "rot": [[0, 74], [1.4, 74]]},
              "tags": ["locomotion", "cycle", "body"], "note": "on the belly; the body is rotated to lie flat"}
B["reload"] = {"duration": 1.6, "keys": [K(0, "aim_rifle"), K(0.3, "reload_low"), K(0.55, "reload_bolt"),
                                         K(0.7, "reload_low"), K(0.85, "reload_bolt"), K(1.05, "reload_low"),
                                         K(1.4, "aim_rifle", "out"), K(1.6, "aim_rifle")],
               "events": [{"t": 0.55, "type": "click", "part": "l_wrist"}], "tags": ["fight", "ranged", "weapon"]}
B["pistol_fire"] = {"duration": 1.2, "keys": [K(0, "stand"), K(0.35, "pistol_aim", "out"), K(0.6, "pistol_aim"),
                                              K(0.64, "pistol_kick", "out"), K(0.8, "pistol_aim"), K(1.2, "pistol_aim")],
                    "events": [{"t": 0.62, "type": "release", "part": "r_wrist"}], "tags": ["fight", "ranged"]}
B["grenade_throw"] = {"duration": 1.4, "keys": [K(0, "stand"), K(0.3, "grenade_pull"), K(0.45, "grenade_pull"),
                                                K(0.8, "grenade_wind"), K(0.95, "grenade_release", "in"),
                                                K(1.1, U("grenade_release", r_sh_sw=1.0, r_el=0.5), "out"),
                                                K(1.4, "stand")],
                      "events": [{"t": 0.4, "type": "click", "part": "l_wrist"},
                                 {"t": 0.93, "type": "release", "part": "r_wrist", "thrown": True}],
                      "root": {"x": [[0, 0], [0.8, -0.03], [1.0, 0.06], [1.4, 0.06]]},
                      "tags": ["fight", "ranged"]}
B["stagger"] = {"duration": 1.3, "keys": [K(0, "stand"), K(0.14, "stumble_a", "out"), K(0.3, "stumble_mid"),
                                          K(0.46, "stumble_b"), K(0.62, "stumble_mid"), K(0.78, "stumble_a"),
                                          K(0.95, "stumble_mid"), K(1.3, "stand")],
                "events": [{"t": 0.0, "type": "impact"}],
                "root": {"x": [[0, 0], [0.12, -0.07], [0.3, -0.09], [0.45, -0.17], [0.62, -0.19], [0.75, -0.25], [1.3, -0.27]]},
                "tags": ["reaction"]}
B["laugh"] = {"duration": 1.2, "loop": True,
              "keys": [K(0, "laugh_a"), K(0.15, "laugh_b"), K(0.3, "laugh_a"), K(0.45, "laugh_b"),
                       K(0.6, "laugh_a"), K(0.9, U("laugh_a", lean=-0.1)), K(1.2, "laugh_a")],
              "tags": ["gesture", "cycle"]}
B["celebrate"] = {"duration": 1.3, "keys": [K(0, "stand"), K(0.2, "fist_down"), K(0.42, "fist_pump", "out"),
                                            K(0.66, "fist_down", "in"), K(0.85, "fist_pump", "out"), K(1.3, "stand")],
                  "root": {"y": [[0, 0], [0.28, 0.0], [0.45, 0.14], [0.62, 0.0], [1.3, 0.0]],
                           "squash": [[0.6, 1.0], [0.66, 1.06], [0.75, 1.0]]},
                  "tags": ["gesture"]}
B["sit_chair"] = {"duration": 1.2, "keys": [K(0, "stand"), K(0.5, "sit_lower"), K(1.2, "sit_chair", "out")],
                  "hold_end": True, "lock_feet": False, "set": {"item": "chair", "under": "hip"},
                  "tags": ["body"], "note": "seat height about 0.27 body heights; 'set' names the chair drawn under "
                                            "the hips (a stool, crate or barrel works too)"}
B["look_around"] = {"duration": 3.2, "loop": True, "mask": "upper",
                    "keys": [K(0, "stand"), K(0.6, "look_l"), K(1.4, "look_l"), K(2.0, "look_r"), K(2.7, "look_r"),
                             K(3.2, "stand")], "tags": ["idle", "cycle"]}
B["pick_up"] = {"duration": 1.4, "keys": [K(0, "stand"), K(0.5, "pick_reach"), K(0.7, "pick_reach"),
                                          K(1.4, U("stand", r_sh_sw=0.6, r_el=1.4))],
                "events": [{"t": 0.6, "type": "grab", "part": "r_wrist"}], "tags": ["work"]}
B["drink"] = {"duration": 2.0, "keys": [K(0, "stand"), K(0.5, "drink"), K(1.4, U("drink", head_pitch=-0.6)),
                                        K(2.0, "stand")], "tags": ["gesture"]}

# ------------------------------------------------------------------ batch 3 clips
B["sweep"] = {"duration": 1.2, "loop": True, "keys": [K(0, "sweep_a"), K(0.6, "sweep_b"), K(1.2, "sweep_a")],
              "tags": ["work", "cycle"], "note": "with a broom in the right hand"}
B["hammer_forge"] = {"duration": 1.0, "loop": True,
                     "keys": [K(0, "hammer_up"), K(0.42, "hammer_down", "in"), K(0.55, U("hammer_down", r_sh_sw=0.85)),
                              K(1.0, "hammer_up")],
                     "events": [{"t": 0.42, "type": "impact", "part": "r_wrist"}], "tags": ["work", "cycle"]}
B["cast_fish"] = {"duration": 2.0, "keys": [K(0, "cast_hold"), K(0.5, "cast_wind"), K(0.75, "cast_out", "out"),
                                           K(1.3, "cast_hold"), K(2.0, "cast_hold")],
                  "events": [{"t": 0.72, "type": "release", "part": "r_wrist"}], "tags": ["work"]}
B["fan"] = {"duration": 0.8, "loop": True, "mask": "upper", "keys": [K(0, "fan_a"), K(0.4, "fan_b"), K(0.8, "fan_a")],
            "tags": ["gesture", "cycle"]}
B["clap"] = {"duration": 0.8, "loop": True, "mask": "upper",
             "keys": [K(0, "clap_open"), K(0.2, "clap_shut", "in"), K(0.4, "clap_open"), K(0.6, "clap_shut", "in"),
                      K(0.8, "clap_open")],
             "events": [{"t": 0.2, "type": "click"}, {"t": 0.6, "type": "click"}], "tags": ["gesture", "cycle"]}
B["dance"] = {"duration": 1.0, "loop": True, "keys": [K(0, "dance_a"), K(0.5, "dance_b"), K(1.0, "dance_a")],
              "root": {"y": [[0, 0.0], [0.25, 0.04], [0.5, 0.0], [0.75, 0.04], [1.0, 0.0]]},
              "tags": ["gesture", "cycle"]}
B["hands_up"] = {"duration": 1.4, "keys": [K(0, "stand"), K(0.35, "hands_up", "out"),
                                          K(0.9, U("hands_up", r_sh_ab=0.65, l_sh_ab=0.55)), K(1.4, "hands_up")],
                 "hold_end": True, "tags": ["gesture", "reaction"]}
B["pray"] = {"duration": 2.4, "keys": [K(0, "stand"), K(0.7, "kneel"), K(1.3, "pray"), K(2.4, U("pray", head_pitch=0.4))],
             "hold_end": True, "tags": ["body"]}
B["sleep"] = {"duration": 3.0, "loop": True, "lock_feet": False,
              "keys": [K(0, "sleep_a"), K(1.5, "sleep_b"), K(3.0, "sleep_a")],
              "root": {"rot": [[0, -86], [3.0, -86]]}, "tags": ["body", "idle", "cycle"],
              "note": "lying on the back, breathing"}
B["stretch"] = {"duration": 2.0, "keys": [K(0, "stand"), K(0.6, "stretch", "out"), K(1.3, U("stretch", lean=-0.28)),
                                         K(2.0, "stand")],
                "root": {"y": [[0, 0], [0.7, 0.02], [1.3, 0.02], [2.0, 0]]}, "tags": ["idle", "gesture"]}
B["beckon"] = {"duration": 1.2, "loop": True, "mask": "upper",
               "keys": [K(0, "beckon_a"), K(0.3, "beckon_b"), K(0.6, "beckon_a"), K(0.9, "beckon_b"),
                        K(1.2, "beckon_a")], "tags": ["gesture", "cycle"]}
B["cower"] = {"duration": 1.2, "keys": [K(0, "stand"), K(0.3, "cower", "out"),
                                       K(0.7, U("cower", head_pitch=0.5)), K(1.2, "cower")],
              "hold_end": True, "tags": ["reaction", "body"]}
B["pedal"] = {"duration": 0.8, "loop": True, "lock_feet": False,
              "keys": [K(0, "pedal_a"), K(0.4, "pedal_b"), K(0.8, "pedal_a")],
              "tags": ["vehicle", "cycle"], "note": "a bicycle rider: put the hips on the seat (vehicle seat pose pedal)"}

# ------------------------------------------------------------------ beast clips (gait + extras per key)
Q = {
    "stand": {"duration": 3.0, "loop": True, "keys": [{"t": 0, "gait": "stand"}, {"t": 3.0, "gait": "stand"}]},
    "walk": {"duration": 1.0, "loop": True, "proc": {"gait": "walk", "speed": 0.9}, "root": {"speed": 0.9},
             "events": [{"t": 0.0, "type": "plant", "foot": "hl"}, {"t": 0.5, "type": "plant", "foot": "hr"}]},
    "trot": {"duration": 0.62, "loop": True, "proc": {"gait": "trot", "speed": 1.8}, "root": {"speed": 1.8},
             "events": [{"t": 0.0, "type": "plant", "foot": "hl"}, {"t": 0.31, "type": "plant", "foot": "hr"}]},
    "run": {"duration": 0.45, "loop": True, "proc": {"gait": "run", "speed": 3.2}, "root": {"speed": 3.2},
            "events": [{"t": 0.0, "type": "plant", "foot": "hl"}]},
    "sit": {"duration": 1.0, "keys": [{"t": 0, "gait": "stand", "extra": {}},
                                      {"t": 1.0, "gait": "stand", "extra": {"sit": 1.0}}]},
    "lie_down": {"duration": 1.4, "keys": [{"t": 0, "gait": "stand", "extra": {}},
                                           {"t": 0.7, "gait": "stand", "extra": {"sit": 0.8}},
                                           {"t": 1.4, "gait": "stand", "extra": {"lie": 1.0}}]},
    "graze": {"duration": 3.0, "loop": True,
              "keys": [{"t": 0, "gait": "stand", "extra": {"graze": 0.0}},
                       {"t": 0.8, "gait": "stand", "extra": {"graze": 1.0}},
                       {"t": 1.4, "gait": "stand", "extra": {"graze": 0.9, "jaw": 0.6}},
                       {"t": 2.2, "gait": "stand", "extra": {"graze": 1.0, "jaw": 0.0}},
                       {"t": 3.0, "gait": "stand", "extra": {"graze": 0.0}}]},
    "rear": {"duration": 1.4, "keys": [{"t": 0, "gait": "stand", "extra": {}},
                                       {"t": 0.5, "gait": "stand", "extra": {"rear": 1.0, "head_pitch": -0.3}},
                                       {"t": 0.9, "gait": "stand", "extra": {"rear": 1.0, "head_pitch": -0.4}},
                                       {"t": 1.4, "gait": "stand", "extra": {}}],
             "events": [{"t": 1.4, "type": "plant", "foot": "fl"}]},
    "howl": {"duration": 2.0, "keys": [{"t": 0, "gait": "stand", "extra": {}},
                                       {"t": 0.5, "gait": "stand", "extra": {"sit": 0.6, "head_pitch": -0.9, "jaw": 0.8}},
                                       {"t": 1.5, "gait": "stand", "extra": {"sit": 0.6, "head_pitch": -1.0, "jaw": 1.0}},
                                       {"t": 2.0, "gait": "stand", "extra": {"sit": 0.6}}]},
    "bark": {"duration": 0.8, "loop": True,
             "keys": [{"t": 0, "gait": "stand", "extra": {"head_pitch": -0.1}},
                      {"t": 0.15, "gait": "stand", "extra": {"head_pitch": -0.3, "jaw": 1.0, "pitch": 0.05}},
                      {"t": 0.35, "gait": "stand", "extra": {"head_pitch": -0.1, "jaw": 0.0}},
                      {"t": 0.8, "gait": "stand", "extra": {"head_pitch": -0.1}}]},
}

# ------------------------------------------------------------------ bird clips
BD = {
    "stand": {"duration": 3.0, "loop": True, "proc": {"action": "stand"}},
    "walk": {"duration": 0.6, "loop": True, "proc": {"action": "walk"}, "root": {"speed": 0.35}},
    "hop": {"duration": 0.5, "loop": True, "proc": {"action": "hop"}, "root": {"speed": 0.5},
            "events": [{"t": 0.0, "type": "plant"}]},
    "peck": {"duration": 0.7, "loop": True, "proc": {"action": "peck"}},
    "fly": {"duration": 0.32, "loop": True, "proc": {"action": "fly"}, "root": {"speed": 3.0}},
    "glide": {"duration": 2.0, "loop": True, "proc": {"action": "glide"}, "root": {"speed": 2.4}},
    "flap": {"duration": 0.3, "loop": True, "proc": {"action": "flap"}},
    "perch": {"duration": 3.0, "loop": True, "proc": {"action": "perch"}},
    "caw": {"duration": 1.0, "keys": [{"t": 0, "action": "stand", "extra": {}},
                                      {"t": 0.2, "action": "stand", "extra": {"beak_open": 1.0, "head_pitch": -0.3}},
                                      {"t": 0.5, "action": "stand", "extra": {"beak_open": 0.0}},
                                      {"t": 1.0, "action": "stand", "extra": {}}]},
}


def main():
    for sk, poses, clips in (("biped", P, B), ("beast", None, Q), ("bird", None, BD)):
        d = os.path.join(OUT, sk)
        os.makedirs(d, exist_ok=True)
        for f in os.listdir(d):
            if f.endswith(".json"):
                os.remove(os.path.join(d, f))
        if poses:
            with open(os.path.join(d, "_poses.json"), "w") as f:
                json.dump({k: deg(v) for k, v in poses.items()}, f, indent=1)
        for name, c in clips.items():
            c = dict(c, skeleton=sk)
            with open(os.path.join(d, name + ".json"), "w") as f:
                json.dump(c, f, indent=1)
    print(len(P), "poses,", len(B), "biped clips,", len(Q), "beast clips,", len(BD), "bird clips")


if __name__ == "__main__":
    main()
