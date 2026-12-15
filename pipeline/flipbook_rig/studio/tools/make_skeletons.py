"""
make_skeletons.py: writes library/skeletons/*.json, the standard every asset and motion plugs into.

Each skeleton file lists its joints (fixed names), attach points, and what a motion may set:
  biped : pose channels with soft limits (degrees, or plain numbers for the unitless ones)
  beast : gaits and extras;   bird : actions and extras;   horse : its gaits;   item : grip points and mounts
check.py reads these files, so a motion, prop or species that names something a skeleton does not publish is
caught before anything renders. Run this again after a rig gains a joint or a channel.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "library", "skeletons")

ARM = {"sh_sw": [-200, 200], "sh_ab": [-30, 180], "el": [-5, 175], "el_ab": [-180, 180], "el_abw": [0, 1],
       "grip": [-180, 180], "aim": [-90, 90]}
LEG = {"hip_sw": [-90, 150], "hip_ab": [-30, 80], "knee": [-5, 170]}

biped_channels = {
    "lean": [-100, 100], "spine": [-60, 60], "twist": [-60, 60], "tilt": [-40, 40],
    "head_pitch": [-70, 70], "head_yaw": [-80, 80], "head_tilt": [-80, 80],
    "bob": [-0.6, 0.6], "brow": [-1, 1], "eyes_open": [0, 1], "pupil_x": [-1, 1], "pupil_y": [-1, 1],
    "hat_jig": [-1, 1], "hat_lift": [0, 1], "hem": [-1, 1],
}
for s in "lr":
    for k, v in ARM.items():
        biped_channels[f"{s}_{k}"] = v
    for k, v in LEG.items():
        biped_channels[f"{s}_{k}"] = v

SKELETONS = {
    "biped": {
        "about": "people of any era and build (rig2d -> biped.Biped). Side or 3/4 view; yaw +pi/2 faces right.",
        "joints": ["hip", "neck", "head", "l_hip", "r_hip", "l_knee", "r_knee", "l_ankle", "r_ankle", "l_toe",
                   "r_toe", "l_sh", "r_sh", "l_elbow", "r_elbow", "l_wrist", "r_wrist"],
        "attach": {"hand_r": "r_wrist", "hand_l": "l_wrist", "back": "neck", "hip_l": "hip", "hip_r": "hip",
                   "belt": "hip", "head_top": "head", "seat": "hip"},
        "channels": biped_channels,
        "unitless": ["bob", "brow", "eyes_open", "pupil_x", "pupil_y", "l_el_abw", "r_el_abw", "hat_jig",
                     "hat_lift", "hem"],
        "notes": {
            "sh_sw": "arm swing from the torso: 90 = straight out in front of the chest, 150 = overhead, - = behind",
            "twist": "+ turns the chest so the left shoulder leads, - so the right shoulder leads",
            "grip": "a held item's angle against the forearm (90 = fist grip, 0 = continues the forearm)",
            "aim": "a held item's own direction whatever the arm does (0 = forward, + = up)",
            "bob": "in body heights; the feet stay on the ground unless the clip moves the root",
        },
        "part_slots": ["helmet", "hair", "hair_back", "facial_hair", "coat", "armour", "collar", "waist", "legwear",
                       "bracer", "shoulder", "back"],
        "masks": ["full", "upper", "lower", "arms", "r_arm", "l_arm", "head"],
    },
    "beast": {
        "about": "every four-legged animal but the horse (rig/beast.py). Units: shoulder height.",
        "joints": ["hip", "chest", "neck_base", "head", "snout", "tail_base", "tail_tip"] +
                  [f"{leg}_{j}" for leg in ("fl", "fr", "hl", "hr") for j in ("top", "knee", "ankle", "foot")],
        "attach": {"saddle": "chest", "pack": "hip", "mouth": "snout", "head_top": "head"},
        "gaits": ["stand", "walk", "trot", "run"],
        "extras": {"sit": [0, 1], "lie": [0, 1], "rear": [0, 1], "graze": [0, 1], "head_pitch": [-1.5, 1.5],
                   "jaw": [0, 1], "ear": [-1, 1], "tail": [-1, 1], "pitch": [-0.6, 0.6], "bob": [-0.3, 0.3]},
        "species_enums": {
            "head.ears": ["pointy", "small", "round", "floppy", "long", "side", "elephant", "none"],
            "head.horns": ["none", "cow", "ox", "goat", "ram", "antlers"],
            "tail.type": ["thin", "bushy", "fluffy", "tuft", "curl", "stub", "none"],
            "legs.foot": ["paw", "hoof", "cloven", "pad"],
            "coat.pattern": ["none", "patches", "spots", "stripes", "wool"],
        },
    },
    "bird": {
        "about": "every bird (rig/bird.py). Side view, facing +1 right or -1 left.",
        "joints": ["body", "neck", "head", "beak_tip", "tail_base", "tail_tip", "wing_root", "wing_wrist",
                   "wing_tip", "l_hip", "l_knee", "l_foot", "r_hip", "r_knee", "r_foot"],
        "attach": {"talons": "l_foot", "beak": "beak_tip", "perch": "l_foot"},
        "actions": ["stand", "walk", "hop", "peck", "fly", "glide", "perch", "flap"],
        "extras": {"tilt": [-1.6, 1.6], "tilt_deg": [-90, 90], "head_pitch": [-1.5, 1.5], "head_dx": [-0.5, 0.5],
                   "head_dy": [-0.8, 0.5], "beak_open": [0, 1], "wing_open": [0, 1], "flap": [-1, 1],
                   "tail_up": [-1, 1], "lift": [0, 3], "crouch": [0, 1], "tuck": [0, 1]},
        "species_enums": {"tail.type": ["fan", "up", "sickle", "long"]},
    },
    "horse": {
        "about": "the detailed horse rig (rig/quadruped.py), used for riders. Its moves live in motions.py.",
        "joints": ["withers", "saddle", "head", "tail", "fl_hoof", "fr_hoof", "hl_hoof", "hr_hoof"],
        "attach": {"saddle": "saddle", "mouth": "head", "rein": "head"},
        "gaits": ["stand", "walk", "trot", "gallop"],
    },
    "item": {
        "about": "weapons, tools and hand props (props.py kinds spear, shield, shape; shapes drawn by items.py).",
        "points": {"grip": "where the hand holds (required)", "grip2": "second hand", "tip": "where it hits",
                   "mount": "where it hangs when worn"},
        "mounts": ["hip", "hip_l", "hip_r", "back", "belt", "hand"],
        "kinds": ["spear", "shield", "shape"],
        "shape_parts": ["haft", "blade", "rect", "circle", "ellipse", "poly", "line", "bands", "bow", "flame",
                        "cloth"],
    },
    "vehicle": {
        "about": "tanks, planes, cars, carts, chariots, cannons and boats (vehicles.py). Side view, facing right, "
                 "origin on the ground under the middle, y down, units = body heights (a person is about 1.0).",
        "layers": ["ground_back", "body", "ground", "front"],
        "part_types": ["wheel", "track", "propeller", "smoke", "flash", "group", "haft", "blade", "rect", "circle",
                       "ellipse", "poly", "line", "bands", "flame", "cloth"],
        "channels": ["roll", "bounce", "pitch", "prop", "fire", "elevation", "recoil", "oars", "flap", "wobble",
                     "smoke", "crank"],
        "seat_poses": ["sit", "stand", "hatch", "pedal", "ride"],
        "attach": {"seats": "name -> {at [x y] (rider hips), pose, facing, clip_below}",
                   "hitch": "[x y] where a horse's harness meets the shafts", "muzzle": "group name with a tip"},
        "clip_keys": ["duration", "loop", "root", "channels", "state", "shake", "bob", "tags", "note"],
    },
}


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, d in SKELETONS.items():
        with open(os.path.join(OUT, name + ".json"), "w") as f:
            json.dump(dict(d, name=name), f, indent=1)
    print("wrote", ", ".join(SKELETONS))


if __name__ == "__main__":
    main()
