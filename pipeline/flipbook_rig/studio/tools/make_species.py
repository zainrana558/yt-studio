"""
make_species.py: writes the starter animals (beast and bird skeletons) to library/species/*.json.
Plain JSON: edit the files directly afterwards; rerun only to reset the starter set.
"""
import json
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "library", "species")

BEASTS = {
    "dog": {"name": "Dog", "size": 0.55,
            "body": {"len": 0.55, "chest_r": 0.19, "hip_r": 0.15, "height": 0.8, "hip_height": 0.78, "belly": -0.02},
            "legs": {"fore": [0.26, 0.24, 0.1], "hind": [0.27, 0.25, 0.15], "w": 0.07, "foot": "paw"},
            "neck": {"len": 0.26, "angle": 48, "w": 0.11},
            "head": {"r": 0.13, "snout_len": 0.13, "snout_r": 0.06, "snout_drop": 0.02, "ears": "floppy", "ear_size": 1.0},
            "tail": {"type": "thin", "len": 0.35, "lift": 0.75, "w": 0.045},
            "coat": {"base": "#B58450", "shade": "#6E4A2A", "belly": "#E8D2AE", "socks": "#E8D2AE"}},
    "wolf": {"name": "Wolf", "size": 0.65,
             "body": {"len": 0.62, "chest_r": 0.2, "hip_r": 0.15, "height": 0.8, "hip_height": 0.77, "belly": -0.03},
             "legs": {"fore": [0.27, 0.27, 0.11], "hind": [0.28, 0.27, 0.16], "w": 0.07, "foot": "paw"},
             "neck": {"len": 0.25, "angle": 35, "w": 0.14},
             "head": {"r": 0.13, "snout_len": 0.17, "snout_r": 0.055, "snout_drop": 0.03, "ears": "pointy", "ear_size": 1.0, "lid": 0.45},
             "tail": {"type": "bushy", "len": 0.4, "lift": 0.15, "w": 0.06},
             "coat": {"base": "#8A8580", "shade": "#4E4A46", "belly": "#D6D0C6"}},
    "cat": {"name": "Cat", "size": 0.3,
            "body": {"len": 0.6, "chest_r": 0.18, "hip_r": 0.17, "height": 0.78, "hip_height": 0.8, "belly": 0.0},
            "legs": {"fore": [0.26, 0.24, 0.1], "hind": [0.28, 0.25, 0.17], "w": 0.065, "foot": "paw"},
            "neck": {"len": 0.18, "angle": 50, "w": 0.12},
            "head": {"r": 0.16, "snout_len": 0.05, "snout_r": 0.06, "snout_drop": 0.03, "ears": "pointy", "ear_size": 0.9, "eye": 1.2},
            "tail": {"type": "thin", "len": 0.6, "lift": 0.95, "w": 0.045},
            "coat": {"base": "#D08A3E", "shade": "#8A5420", "belly": "#F2DDB8", "pattern": "stripes", "pattern_col": "#A0612A"}},
    "lion": {"name": "Lion", "size": 1.0,
             "body": {"len": 0.75, "chest_r": 0.24, "hip_r": 0.19, "height": 0.8, "hip_height": 0.76, "belly": 0.0},
             "legs": {"fore": [0.27, 0.26, 0.1], "hind": [0.28, 0.26, 0.16], "w": 0.095, "foot": "paw"},
             "neck": {"len": 0.22, "angle": 30, "w": 0.18},
             "head": {"r": 0.16, "snout_len": 0.1, "snout_r": 0.08, "snout_drop": 0.03, "ears": "round", "ear_size": 0.8, "mane": 1.0, "lid": 0.4},
             "tail": {"type": "tuft", "len": 0.55, "lift": 0.2, "w": 0.04},
             "coat": {"base": "#D2A45C", "shade": "#8E6A30", "belly": "#EED6A6", "mane": "#8A4E22"}},
    "cow": {"name": "Cow", "size": 1.0,
            "body": {"len": 0.85, "chest_r": 0.27, "hip_r": 0.25, "height": 0.75, "hip_height": 0.76, "belly": 0.05},
            "legs": {"fore": [0.22, 0.22, 0.12], "hind": [0.24, 0.22, 0.16], "w": 0.09, "foot": "cloven", "hind_hock": 0.6},
            "neck": {"len": 0.2, "angle": 15, "w": 0.18},
            "head": {"r": 0.15, "snout_len": 0.15, "snout_r": 0.09, "snout_drop": 0.06, "ears": "side", "horns": "cow", "angle": -30, "nose_size": 1.3, "lid": 0.35},
            "tail": {"type": "tuft", "len": 0.55, "lift": -0.1, "w": 0.03},
            "coat": {"base": "#F0ECE4", "shade": "#A9A296", "nose": "#D8A49A", "pattern": "patches", "pattern_col": "#2E2A28"}},
    "ox": {"name": "Ox / water buffalo", "size": 1.05,
           "body": {"len": 0.85, "chest_r": 0.29, "hip_r": 0.25, "height": 0.76, "hip_height": 0.74, "belly": 0.04, "hump": 0.08, "hump_pos": 0.82},
           "legs": {"fore": [0.22, 0.22, 0.12], "hind": [0.24, 0.22, 0.16], "w": 0.1, "foot": "cloven", "hind_hock": 0.6},
           "neck": {"len": 0.16, "angle": 10, "w": 0.2},
           "head": {"r": 0.16, "snout_len": 0.13, "snout_r": 0.09, "snout_drop": 0.06, "ears": "side", "horns": "ox", "horn_size": 1.2, "angle": -35, "lid": 0.45},
           "tail": {"type": "tuft", "len": 0.5, "lift": -0.1, "w": 0.03},
           "coat": {"base": "#4E4642", "shade": "#2A2522", "nose": "#3A3330", "horn": "#D9CFB8"}},
    "goat": {"name": "Goat", "size": 0.55,
             "body": {"len": 0.6, "chest_r": 0.19, "hip_r": 0.17, "height": 0.8, "hip_height": 0.82, "belly": 0.02},
             "legs": {"fore": [0.26, 0.25, 0.12], "hind": [0.27, 0.25, 0.17], "w": 0.06, "foot": "cloven"},
             "neck": {"len": 0.24, "angle": 55, "w": 0.1},
             "head": {"r": 0.12, "snout_len": 0.13, "snout_r": 0.055, "snout_drop": 0.04, "ears": "side", "horns": "goat", "beard": True, "angle": -25},
             "tail": {"type": "stub", "len": 0.1, "lift": 0.9, "w": 0.04},
             "coat": {"base": "#E8E2D6", "shade": "#A49C8C", "mane": "#C8BFAE", "nose": "#5A4A44"}},
    "sheep": {"name": "Sheep", "size": 0.55,
              "body": {"len": 0.6, "chest_r": 0.25, "hip_r": 0.24, "height": 0.78, "hip_height": 0.78, "belly": 0.03},
              "legs": {"fore": [0.24, 0.24, 0.12], "hind": [0.25, 0.24, 0.16], "w": 0.055, "foot": "cloven"},
              "neck": {"len": 0.18, "angle": 40, "w": 0.13},
              "head": {"r": 0.11, "snout_len": 0.1, "snout_r": 0.055, "snout_drop": 0.03, "ears": "side", "ear_size": 0.8, "angle": -25, "muzzle": False},
              "tail": {"type": "stub", "len": 0.08, "lift": 0.1, "w": 0.06},
              "coat": {"base": "#F2EEE4", "shade": "#B8B0A2", "pattern": "wool", "nose": "#3A3230"}},
    "pig": {"name": "Pig", "size": 0.55,
            "body": {"len": 0.7, "chest_r": 0.25, "hip_r": 0.24, "height": 0.66, "hip_height": 0.66, "belly": 0.06},
            "legs": {"fore": [0.16, 0.16, 0.08], "hind": [0.17, 0.16, 0.1], "w": 0.07, "foot": "cloven", "hind_hock": 0.4},
            "neck": {"len": 0.12, "angle": 15, "w": 0.2},
            "head": {"r": 0.15, "snout_len": 0.1, "snout_r": 0.07, "snout_drop": 0.0, "ears": "floppy", "ear_size": 0.8, "nose_size": 1.6, "angle": -15},
            "tail": {"type": "curl", "len": 0.12, "w": 0.025},
            "coat": {"base": "#E8B0A8", "shade": "#B07068", "nose": "#D88E86"}},
    "deer": {"name": "Deer (stag)", "size": 0.95,
             "body": {"len": 0.62, "chest_r": 0.2, "hip_r": 0.17, "height": 0.86, "hip_height": 0.88, "belly": -0.02},
             "legs": {"fore": [0.3, 0.3, 0.14], "hind": [0.31, 0.3, 0.2], "w": 0.055, "foot": "cloven"},
             "neck": {"len": 0.32, "angle": 60, "w": 0.1},
             "head": {"r": 0.11, "snout_len": 0.14, "snout_r": 0.05, "snout_drop": 0.03, "ears": "pointy", "ear_size": 1.1, "horns": "antlers", "angle": -25},
             "tail": {"type": "stub", "len": 0.1, "lift": 0.7, "w": 0.05},
             "coat": {"base": "#A8703E", "shade": "#62401F", "belly": "#EAD7B8", "pattern": "spots", "pattern_col": "#F0E2C6", "horn": "#D8C8A4"}},
    "camel": {"name": "Camel (dromedary)", "size": 1.15,
              "body": {"len": 0.66, "chest_r": 0.2, "hip_r": 0.17, "height": 0.95, "hip_height": 0.92, "belly": 0.02, "hump": 0.2, "hump_pos": 0.45},
              "legs": {"fore": [0.35, 0.36, 0.12], "hind": [0.36, 0.35, 0.18], "w": 0.065, "foot": "pad"},
              "neck": {"len": 0.5, "angle": 25, "w": 0.09, "s_curve": True},
              "head": {"r": 0.1, "snout_len": 0.16, "snout_r": 0.055, "snout_drop": 0.02, "ears": "small", "ear_size": 0.7, "angle": -5, "lid": 0.55},
              "tail": {"type": "tuft", "len": 0.35, "lift": -0.1, "w": 0.03},
              "coat": {"base": "#C9A26A", "shade": "#8A6A3C", "mane": "#9C7A48"}},
    "donkey": {"name": "Donkey", "size": 0.8,
               "body": {"len": 0.62, "chest_r": 0.21, "hip_r": 0.2, "height": 0.8, "hip_height": 0.8, "belly": 0.04},
               "legs": {"fore": [0.24, 0.26, 0.12], "hind": [0.26, 0.25, 0.17], "w": 0.065, "foot": "hoof"},
               "neck": {"len": 0.28, "angle": 42, "w": 0.13, "mane_neck": 0.6},
               "head": {"r": 0.12, "snout_len": 0.2, "snout_r": 0.07, "snout_drop": 0.05, "ears": "long", "ear_size": 1.0, "angle": -35, "mane_neck": 0.6},
               "tail": {"type": "tuft", "len": 0.45, "lift": -0.05, "w": 0.03},
               "coat": {"base": "#8E8680", "shade": "#56504C", "belly": "#D9D2C8", "mane": "#3A3432"}},
    "elephant": {"name": "Elephant", "size": 1.9,
                 "body": {"len": 0.75, "chest_r": 0.34, "hip_r": 0.3, "height": 0.72, "hip_height": 0.7, "belly": 0.03},
                 "legs": {"fore": [0.22, 0.22, 0.06], "hind": [0.22, 0.22, 0.07], "w": 0.16, "foot": "pad", "taper": 0.95, "hind_hock": 0.0},
                 "neck": {"len": 0.12, "angle": 25, "w": 0.24},
                 "head": {"r": 0.22, "snout_len": 0.06, "snout_r": 0.1, "snout_drop": 0.06, "ears": "elephant", "ear_size": 1.2, "trunk": 0.5, "tusks": True, "angle": -10, "lid": 0.45, "muzzle": False},
                 "tail": {"type": "tuft", "len": 0.4, "lift": -0.2, "w": 0.025},
                 "coat": {"base": "#9C9894", "shade": "#5E5A56", "horn": "#F0E8D6"}},
    "bear": {"name": "Bear", "size": 0.95,
             "body": {"len": 0.62, "chest_r": 0.29, "hip_r": 0.27, "height": 0.72, "hip_height": 0.74, "belly": 0.03, "hump": 0.07, "hump_pos": 0.9},
             "legs": {"fore": [0.22, 0.22, 0.08], "hind": [0.24, 0.22, 0.1], "w": 0.12, "foot": "paw", "taper": 0.9, "hind_hock": 0.3},
             "neck": {"len": 0.14, "angle": 10, "w": 0.2},
             "head": {"r": 0.15, "snout_len": 0.1, "snout_r": 0.07, "snout_drop": 0.03, "ears": "round", "ear_size": 0.8, "angle": -15, "lid": 0.35},
             "tail": {"type": "stub", "len": 0.06, "lift": 0.3, "w": 0.06},
             "coat": {"base": "#5E4230", "shade": "#33231A", "nose": "#1E1816"}},
}

BIRDS = {
    "crow": {"name": "Crow", "size": 0.16, "body": {"len": 0.5, "r": 0.2}, "head": {"r": 0.13, "beak": 0.17, "beak_w": 0.06, "beak_curve": 0.1},
             "legs": {"len": 0.28, "w": 0.025}, "tail": {"type": "fan", "len": 0.35}, "wing": {"len": 0.75, "w": 0.3},
             "coat": {"base": "#2E2C32", "shade": "#16151A", "beak": "#2A2828", "legs": "#2A2828", "belly": "#3A3840"}},
    "pigeon": {"name": "Pigeon", "size": 0.13, "body": {"len": 0.45, "r": 0.22}, "head": {"r": 0.12, "beak": 0.08, "beak_w": 0.04},
               "legs": {"len": 0.2, "w": 0.025}, "tail": {"type": "fan", "len": 0.3}, "wing": {"len": 0.7, "w": 0.3, "bars": "#4A4E5A"},
               "coat": {"base": "#9EA2AE", "shade": "#5E6270", "beak": "#3A3636", "legs": "#C9625A", "neck": "#5E8A7A"}},
    "chicken": {"name": "Chicken (hen)", "size": 0.2, "body": {"len": 0.5, "r": 0.27}, "head": {"r": 0.12, "beak": 0.08, "beak_w": 0.05, "comb": "small", "wattle": True},
                "legs": {"len": 0.3, "w": 0.035}, "tail": {"type": "up", "len": 0.25}, "wing": {"len": 0.5, "w": 0.3, "flightless": True},
                "coat": {"base": "#B8743E", "shade": "#7A4A22", "beak": "#E0B24A", "legs": "#E0B24A", "comb": "#C8322A"}},
    "rooster": {"name": "Rooster", "size": 0.24, "body": {"len": 0.5, "r": 0.26}, "head": {"r": 0.12, "beak": 0.09, "beak_w": 0.05, "comb": "big", "wattle": True},
                "legs": {"len": 0.36, "w": 0.035}, "tail": {"type": "sickle", "len": 0.5}, "wing": {"len": 0.5, "w": 0.3, "flightless": True},
                "coat": {"base": "#9A3A22", "shade": "#5A1E12", "beak": "#E0B24A", "legs": "#E0B24A", "comb": "#D8302A", "tail": "#1E3A2E", "neck": "#D89A3A"}},
    "eagle": {"name": "Eagle", "size": 0.32, "body": {"len": 0.55, "r": 0.22}, "head": {"r": 0.13, "beak": 0.14, "beak_w": 0.08, "beak_curve": 0.6, "brow": True},
              "legs": {"len": 0.25, "w": 0.04}, "tail": {"type": "fan", "len": 0.35}, "wing": {"len": 1.1, "w": 0.4, "fingers": True},
              "coat": {"base": "#5A3A22", "shade": "#2E1E12", "beak": "#E8B83A", "legs": "#E8B83A", "head": "#F2EEE4"}},
    "vulture": {"name": "Vulture", "size": 0.3, "body": {"len": 0.55, "r": 0.24}, "head": {"r": 0.1, "beak": 0.12, "beak_w": 0.07, "beak_curve": 0.6, "ruff": True},
                "legs": {"len": 0.25, "w": 0.04}, "tail": {"type": "fan", "len": 0.3}, "wing": {"len": 1.1, "w": 0.42, "fingers": True},
                "coat": {"base": "#3A322E", "shade": "#1E1816", "beak": "#C8C0B0", "legs": "#9A8E84", "head": "#D8A498", "ruff": "#E8E0D2"}},
    "duck": {"name": "Duck (mallard)", "size": 0.16, "body": {"len": 0.55, "r": 0.22}, "head": {"r": 0.12, "beak": 0.13, "beak_w": 0.06, "flat_beak": True},
             "legs": {"len": 0.16, "w": 0.03, "webbed": True}, "tail": {"type": "up", "len": 0.16}, "wing": {"len": 0.65, "w": 0.3, "bars": "#3A5AA8"},
             "coat": {"base": "#9A8268", "shade": "#5E4E3E", "beak": "#E0B83A", "legs": "#E0882A", "head": "#2E6A42", "neck": "#F2EEE4"}},
    "owl": {"name": "Owl", "size": 0.2, "body": {"len": 0.35, "r": 0.27, "upright": 1.0}, "head": {"r": 0.17, "beak": 0.05, "beak_w": 0.04, "beak_curve": 0.8, "disc": True, "tufts": True, "eye": 1.6},
            "legs": {"len": 0.12, "w": 0.04}, "tail": {"type": "fan", "len": 0.15}, "wing": {"len": 0.8, "w": 0.35},
            "coat": {"base": "#8A6A48", "shade": "#4E3A26", "beak": "#C8B070", "legs": "#C8B070", "belly": "#D8C4A0"}},
    "parrot": {"name": "Parrot", "size": 0.16, "body": {"len": 0.42, "r": 0.2, "upright": 0.6}, "head": {"r": 0.13, "beak": 0.09, "beak_w": 0.09, "beak_curve": 1.0},
               "legs": {"len": 0.12, "w": 0.03}, "tail": {"type": "long", "len": 0.6}, "wing": {"len": 0.6, "w": 0.28, "bars": "#2E5AB8"},
               "coat": {"base": "#3E9A4A", "shade": "#1E5A2A", "beak": "#E8E0D0", "legs": "#8A8A8A", "head": "#4EAA5A", "tail": "#2E5AB8"}},
    "sparrow": {"name": "Sparrow", "size": 0.08, "body": {"len": 0.42, "r": 0.22}, "head": {"r": 0.14, "beak": 0.07, "beak_w": 0.05},
                "legs": {"len": 0.18, "w": 0.025}, "tail": {"type": "fan", "len": 0.25}, "wing": {"len": 0.6, "w": 0.3, "bars": "#F0E2C6"},
                "coat": {"base": "#8A6A48", "shade": "#4E3A26", "beak": "#4A3E36", "legs": "#9A7A5A", "belly": "#D8CCB4"}},
}


# batch 3: big cats, wild pigs, a fox, a llama and a zebra; two more birds
BEASTS.update({
    "tiger": {"name": "Tiger", "size": 1.05,
              "body": {"len": 0.8, "chest_r": 0.23, "hip_r": 0.19, "height": 0.86, "hip_height": 0.84, "belly": 0.0},
              "legs": {"fore": [0.26, 0.25, 0.1], "hind": [0.27, 0.25, 0.16], "w": 0.095, "foot": "paw"},
              "neck": {"len": 0.2, "angle": 25, "w": 0.17},
              "head": {"r": 0.16, "snout_len": 0.09, "snout_r": 0.08, "snout_drop": 0.03, "ears": "round", "ear_size": 0.7, "lid": 0.4},
              "tail": {"type": "thin", "len": 0.65, "lift": 0.25, "w": 0.045},
              "coat": {"base": "#D9853A", "shade": "#8E4E1E", "belly": "#F2E6D2", "pattern": "stripes", "pattern_col": "#2A1E18"}},
    "leopard": {"name": "Leopard / jaguar", "size": 0.8,
                "body": {"len": 0.72, "chest_r": 0.2, "hip_r": 0.17, "height": 0.84, "hip_height": 0.84, "belly": 0.0},
                "legs": {"fore": [0.25, 0.24, 0.1], "hind": [0.26, 0.24, 0.16], "w": 0.08, "foot": "paw"},
                "neck": {"len": 0.2, "angle": 28, "w": 0.14},
                "head": {"r": 0.14, "snout_len": 0.08, "snout_r": 0.07, "snout_drop": 0.03, "ears": "round", "ear_size": 0.7, "lid": 0.4},
                "tail": {"type": "thin", "len": 0.7, "lift": 0.3, "w": 0.04},
                "coat": {"base": "#D8AA5C", "shade": "#8E6A2E", "belly": "#F2E6D2", "pattern": "spots", "pattern_col": "#2E241C"}},
    "fox": {"name": "Fox", "size": 0.4,
            "body": {"len": 0.58, "chest_r": 0.17, "hip_r": 0.14, "height": 0.62, "hip_height": 0.62, "belly": -0.02},
            "legs": {"fore": [0.22, 0.22, 0.09], "hind": [0.23, 0.22, 0.14], "w": 0.055, "foot": "paw"},
            "neck": {"len": 0.2, "angle": 40, "w": 0.11},
            "head": {"r": 0.12, "snout_len": 0.17, "snout_r": 0.045, "snout_drop": 0.03, "ears": "pointy", "ear_size": 1.2, "lid": 0.4},
            "tail": {"type": "bushy", "len": 0.42, "lift": 0.35, "w": 0.06},
            "coat": {"base": "#C8642A", "shade": "#7A3A16", "belly": "#F2EEE4", "socks": "#2E2420"}},
    "boar": {"name": "Wild boar", "size": 0.6,
             "body": {"len": 0.66, "chest_r": 0.26, "hip_r": 0.21, "height": 0.74, "hip_height": 0.72, "belly": 0.03, "hump": 0.06, "hump_pos": 0.85},
             "legs": {"fore": [0.16, 0.16, 0.08], "hind": [0.17, 0.16, 0.1], "w": 0.065, "foot": "cloven", "hind_hock": 0.4},
             "neck": {"len": 0.12, "angle": 10, "w": 0.2, "mane_neck": 0.5},
             "head": {"r": 0.14, "snout_len": 0.16, "snout_r": 0.06, "snout_drop": 0.03, "ears": "pointy", "ear_size": 0.7, "nose_size": 1.3, "tusks": True, "angle": -25, "lid": 0.4},
             "tail": {"type": "tuft", "len": 0.15, "lift": -0.1, "w": 0.02},
             "coat": {"base": "#4E3E32", "shade": "#2A201A", "nose": "#3A2E28", "mane": "#2A201A", "horn": "#F0E8D6"}},
    "llama": {"name": "Llama", "size": 0.9,
              "body": {"len": 0.55, "chest_r": 0.19, "hip_r": 0.18, "height": 0.82, "hip_height": 0.82, "belly": 0.02},
              "legs": {"fore": [0.3, 0.3, 0.1], "hind": [0.31, 0.3, 0.16], "w": 0.06, "foot": "pad"},
              "neck": {"len": 0.48, "angle": 75, "w": 0.1},
              "head": {"r": 0.1, "snout_len": 0.11, "snout_r": 0.05, "snout_drop": 0.02, "ears": "long", "ear_size": 0.8, "angle": -10, "lid": 0.5},
              "tail": {"type": "stub", "len": 0.1, "lift": 0.4, "w": 0.06},
              "coat": {"base": "#EDE4D2", "shade": "#B2A48C", "pattern": "wool", "nose": "#5A4A40"}},
    "zebra": {"name": "Zebra", "size": 0.95,
              "body": {"len": 0.66, "chest_r": 0.22, "hip_r": 0.21, "height": 0.85, "hip_height": 0.85, "belly": 0.03},
              "legs": {"fore": [0.27, 0.28, 0.12], "hind": [0.28, 0.27, 0.18], "w": 0.065, "foot": "hoof"},
              "neck": {"len": 0.32, "angle": 45, "w": 0.14, "mane_neck": 0.7},
              "head": {"r": 0.12, "snout_len": 0.22, "snout_r": 0.07, "snout_drop": 0.05, "ears": "pointy", "ear_size": 1.1, "angle": -35, "mane_neck": 0.7},
              "tail": {"type": "tuft", "len": 0.45, "lift": -0.05, "w": 0.03},
              "coat": {"base": "#F2EEE6", "shade": "#A8A29A", "pattern": "stripes", "pattern_col": "#1E1C1C", "mane": "#1E1C1C", "nose": "#2A2626"}},
})
BIRDS.update({
    "seagull": {"name": "Seagull", "size": 0.18, "body": {"len": 0.55, "r": 0.21}, "head": {"r": 0.12, "beak": 0.13, "beak_w": 0.05, "beak_curve": 0.25},
                "legs": {"len": 0.2, "w": 0.025, "webbed": True}, "tail": {"type": "fan", "len": 0.16}, "wing": {"len": 0.8, "w": 0.28},
                "coat": {"base": "#F2F0EA", "shade": "#A8AAB0", "beak": "#E8C23A", "legs": "#E0A060", "wing": "#9AA0AA"}},
    "goose": {"name": "Goose", "size": 0.3, "body": {"len": 0.6, "r": 0.25}, "head": {"r": 0.1, "beak": 0.12, "beak_w": 0.06, "flat_beak": True},
              "legs": {"len": 0.2, "w": 0.035, "webbed": True}, "tail": {"type": "up", "len": 0.15}, "wing": {"len": 0.8, "w": 0.32},
              "coat": {"base": "#F2EEE6", "shade": "#B4AEA4", "beak": "#E8902A", "legs": "#E8902A"}},
})


# leg heights and heads adjusted by eye after the first contact sheet (they win over the values above)
TUNED = {
 "bear": {
  "body": {
   "height": 0.78,
   "hip_height": 0.8
  }
 },
 "cat": {
  "body": {
   "height": 0.55,
   "hip_height": 0.58
  }
 },
 "cow": {
  "body": {
   "height": 0.85,
   "hip_height": 0.86
  }
 },
 "deer": {
  "body": {
   "height": 0.9,
   "hip_height": 0.92
  }
 },
 "dog": {
  "body": {
   "height": 0.62,
   "hip_height": 0.6
  }
 },
 "donkey": {
  "body": {
   "height": 0.82,
   "hip_height": 0.82
  }
 },
 "elephant": {
  "body": {
   "height": 0.95,
   "hip_height": 0.92
  },
  "head": {
   "r": 0.27,
   "snout_r": 0.12,
   "trunk": 0.8
  }
 },
 "goat": {
  "body": {
   "height": 0.7,
   "hip_height": 0.72
  }
 },
 "lion": {
  "body": {
   "height": 0.78,
   "hip_height": 0.74
  }
 },
 "ox": {
  "body": {
   "height": 0.85,
   "hip_height": 0.82
  }
 },
 "pig": {
  "body": {
   "height": 0.6,
   "hip_height": 0.6
  }
 },
 "sheep": {
  "body": {
   "height": 0.72,
   "hip_height": 0.72
  },
  "coat": {
   "face": "#3A3230"
  }
 },
 "wolf": {
  "body": {
   "height": 0.7,
   "hip_height": 0.68
  }
 }
}


def _apply(spec, tune):
    out = dict(spec)
    for sec, vals in tune.items():
        out[sec] = dict(out.get(sec, {}), **vals)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    for k, v in BEASTS.items():
        with open(os.path.join(OUT, k + ".json"), "w") as f:
            json.dump(dict(skeleton="beast", **_apply(v, TUNED.get(k, {}))), f, indent=1)
    for k, v in BIRDS.items():
        with open(os.path.join(OUT, k + ".json"), "w") as f:
            json.dump(dict(skeleton="bird", **v), f, indent=1)
    print(f"wrote {len(BEASTS)} beasts and {len(BIRDS)} birds to {os.path.normpath(OUT)}")


if __name__ == "__main__":
    main()
