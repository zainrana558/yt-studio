"""
make_vehicles.py: writes the starter vehicles (library/vehicles/*.json) and vehicle clips
(library/motions/vehicle/*.json). See vehicles.py for the format. Plain JSON: edit the files by hand afterwards
or change this script and run it again (it overwrites only the files it makes).
    python3 tools/make_vehicles.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "..", "library")


def rect(x, y, w, h, color, r=0.0, ang=0.0, **kw):
    d = {"type": "rect", "x": x, "y": y, "w": w, "h": h, "r": r, "color": color}
    if ang:
        d["ang"] = ang
    d.update(kw)
    return d


def poly(pts, color, smooth=False, **kw):
    d = {"type": "poly", "pts": pts, "color": color}
    if smooth:
        d["smooth"] = True
    d.update(kw)
    return d


def line(pts, w, color, **kw):
    d = {"type": "line", "pts": pts, "w": w, "color": color}
    d.update(kw)
    return d


def circle(x, y, r, color, **kw):
    d = {"type": "circle", "x": x, "y": y, "r": r, "color": color}
    d.update(kw)
    return d


def wheel(x, y, r, on="ground", **kw):
    d = {"type": "wheel", "x": x, "y": y, "r": r, "on": on}
    d.update(kw)
    return d


V = {}

# ------------------------------------------------------------------ WW2 medium tank
V["tank"] = {
    "name": "Tank (WW2 medium, turret and long gun)", "category": "vehicle/armour", "era": ["ww2"],
    "size": [3.9, 1.45], "colors": {"hull": "#5E6448", "hull2": "#4E5440", "dark": "#2E2C28", "mark": "#E6DCC6"},
    "body_pivot": [0.0, -0.5],
    "attach": {"seats": {"commander": {"at": [-0.15, -1.36], "pose": "hatch", "clip_below": -1.38}},
               "muzzle": "gun"},
    "clips": ["idle", "drive", "aim", "fire"],
    "parts": [
        poly([[-1.62, -0.48], [1.55, -0.48], [1.78, -0.66], [1.3, -0.9], [-1.5, -0.9], [-1.7, -0.7]], "hull"),
        rect(-0.2, -0.78, 2.6, 0.05, "hull2", ink=0.5),
        {"type": "smoke", "x": -1.72, "y": -0.8, "r": 0.06, "dir": 170},
        {"type": "group", "pivot": [0.0, -0.9], "parts": [
            poly([[-0.75, -0.9], [0.62, -0.9], [0.78, -1.12], [0.45, -1.34], [-0.6, -1.34], [-0.85, -1.12]], "hull"),
            rect(-0.15, -1.37, 0.42, 0.06, "hull2", r=0.02),
            circle(-0.3, -1.08, 0.09, "mark", shade=False, ink=0.6),
            {"type": "group", "pivot": [0.72, -1.12], "rot": "elevation", "shift": "recoil", "shift_len": 0.2,
             "name": "gun", "tip": [2.25, -1.12], "parts": [
                rect(1.45, -1.12, 1.55, 0.075, "hull2", r=0.02),
                rect(2.18, -1.12, 0.14, 0.11, "hull2", r=0.02),
                rect(0.8, -1.12, 0.16, 0.22, "hull", r=0.04),
                {"type": "flash", "x": 2.4, "y": -1.12, "r": 0.16}]}]},
        {"type": "track", "x0": -1.38, "x1": 1.38, "y": -0.28, "r": 0.28, "wheels": 6, "on": "ground",
         "color": "dark", "wheel_col": "hull"},
        rect(0.0, -0.58, 3.3, 0.07, "hull2", r=0.02, on="front"),
    ]}

# ------------------------------------------------------------------ WW1 biplane
V["biplane"] = {
    "name": "Biplane (WW1 fighter)", "category": "vehicle/air", "era": ["ww1"],
    "size": [3.3, 1.65], "colors": {"skin": "#8E8A5A", "wing": "#A89E6E", "dark": "#2E2C28", "wood": "#7A5535",
                                    "r1": "#B3322B", "r2": "#F2EFE8", "r3": "#3E4A8E"},
    "body_pivot": [0.55, -0.22],
    "attach": {"seats": {"pilot": {"at": [-0.05, -0.98], "pose": "sit", "clip_below": -1.02}}},
    "clips": ["taxi", "fly", "dive_climb"],
    "parts": [
        line([[0.4, -0.22], [0.35, -0.66]], 0.025, "dark", on="ground"),
        line([[0.4, -0.22], [0.75, -0.66]], 0.025, "dark", on="ground"),
        wheel(0.4, -0.22, 0.22, spokes=8, tire="dark", rim="wing", on="ground"),
        line([[-1.52, -0.72], [-1.6, -0.56]], 0.02, "dark"),
        rect(0.55, -1.52, 1.45, 0.075, "wing", r=0.03),
        line([[0.05, -1.48], [0.05, -0.7]], 0.02, "wood"),
        line([[1.05, -1.48], [1.05, -0.7]], 0.02, "wood"),
        line([[0.05, -1.48], [1.05, -0.7]], 0.006, "dark", ink=0),
        line([[0.35, -1.48], [0.55, -1.02]], 0.018, "wood"),
        line([[0.75, -1.48], [0.85, -1.02]], 0.018, "wood"),
        poly([[1.32, -0.68], [1.42, -0.85], [1.3, -1.03], [0.35, -1.08], [-0.2, -1.04], [-1.6, -0.88],
              [-1.68, -0.78], [-1.6, -0.7], [0.3, -0.62]], "skin", smooth=False),
        poly([[1.3, -0.68], [1.42, -0.85], [1.3, -1.03], [1.12, -1.04], [1.12, -0.66]], "dark"),
        poly([[-1.28, -0.95], [-1.52, -1.3], [-1.7, -1.27], [-1.66, -0.86]], "skin"),
        poly([[-1.52, -1.28], [-1.7, -1.27], [-1.68, -0.88], [-1.58, -0.9]], "r1", shade=False),
        rect(-1.4, -0.8, 0.5, 0.05, "wing", r=0.02),
        circle(-0.75, -0.86, 0.11, "r3", shade=False), circle(-0.75, -0.86, 0.07, "r2", shade=False, ink=0),
        circle(-0.75, -0.86, 0.035, "r1", shade=False, ink=0),
        poly([[0.3, -1.06], [0.42, -1.2], [0.5, -1.06]], "glass"),
        rect(0.55, -0.64, 1.45, 0.075, "wing", r=0.03),
        {"type": "propeller", "x": 1.48, "y": -0.85, "r": 0.48, "blades": 2, "color": "wood"},
    ]}

# ------------------------------------------------------------------ jeep
V["jeep"] = {
    "name": "Jeep / light utility car (1940s to today)", "category": "vehicle/car", "era": ["ww2", "modern"],
    "size": [2.1, 1.05], "colors": {"olive": "#5E6448", "olive2": "#4E5440", "dark": "#2E2C28", "mark": "#E6DCC6"},
    "body_pivot": [0.0, -0.3],
    "attach": {"seats": {"driver": {"at": [0.02, -0.5], "pose": "sit", "clip_below": -0.56},
                         "passenger": {"at": [-0.5, -0.5], "pose": "sit", "clip_below": -0.56}}},
    "clips": ["idle", "drive"],
    "parts": [
        wheel(-0.68, -0.2, 0.2, spokes=0, tire="dark", rim="olive2", on="ground_back", rim_k=0.6),
        poly([[-1.0, -0.28], [0.98, -0.28], [1.02, -0.56], [0.42, -0.6], [-1.0, -0.62]], "olive"),
        rect(0.72, -0.43, 0.08, 0.2, "olive2", ink=0.5),
        circle(-1.08, -0.42, 0.17, "dark", on="body"),
        line([[0.38, -0.6], [0.48, -0.98]], 0.03, "olive2"),
        rect(0.43, -0.8, 0.04, 0.32, "glass", ang=-14, ink=0.4),
        line([[0.25, -0.62], [0.33, -0.72]], 0.015, "dark"),
        circle(0.18, -0.44, 0.07, "mark", shade=False, ink=0.5),
        wheel(-0.68, -0.2, 0.2, spokes=0, tire="dark", rim="olive2", rim_k=0.6),
        wheel(0.68, -0.2, 0.2, spokes=0, tire="dark", rim="olive2", rim_k=0.6),
        poly([[0.95, -0.2], [0.934, -0.292], [0.887, -0.374], [0.815, -0.434], [0.727, -0.466], [0.633, -0.466], [0.545, -0.434], [0.473, -0.374], [0.426, -0.292], [0.41, -0.2], [0.47, -0.2], [0.483, -0.272], [0.519, -0.335], [0.575, -0.382], [0.644, -0.407], [0.716, -0.407], [0.785, -0.382], [0.841, -0.335], [0.877, -0.272], [0.89, -0.2]], "olive2", on="front"),
        poly([[-0.41, -0.2], [-0.426, -0.292], [-0.473, -0.374], [-0.545, -0.434], [-0.633, -0.466], [-0.727, -0.466], [-0.815, -0.434], [-0.887, -0.374], [-0.934, -0.292], [-0.95, -0.2], [-0.89, -0.2], [-0.877, -0.272], [-0.841, -0.335], [-0.785, -0.382], [-0.716, -0.407], [-0.644, -0.407], [-0.575, -0.382], [-0.519, -0.335], [-0.483, -0.272], [-0.47, -0.2]], "olive2", on="front"),
        {"type": "smoke", "x": -1.0, "y": -0.25, "r": 0.04, "dir": 175},
    ]}

# ------------------------------------------------------------------ farm cart (horse or ox drawn)
V["cart"] = {
    "name": "Two-wheel farm cart (horse or ox drawn)", "category": "vehicle/animal_drawn",
    "era": ["medieval", "mughal", "victorian", "wild_west", "ottoman", "steppe"],
    "size": [2.6, 1.2], "colors": {"wood": "#8A6340", "wood2": "#6B4A2E", "dark": "#2E2C28"},
    "body_pivot": [-0.2, -0.5],
    "attach": {"seats": {"driver": {"at": [0.45, -0.98], "pose": "sit"}}, "hitch": [1.85, -0.78]},
    "clips": ["roll", "idle_cart"],
    "parts": [
        poly([[-1.0, -0.72], [0.65, -0.72], [0.65, -0.96], [-1.0, -0.96]], "wood"),
        line([[-1.0, -0.84], [0.65, -0.84]], 0.008, "wood2", ink=0),
        line([[-0.95, -1.1], [0.6, -1.1]], 0.025, "wood2"),
        line([[-0.9, -0.96], [-0.9, -1.1]], 0.02, "wood2"),
        line([[-0.2, -0.96], [-0.2, -1.1]], 0.02, "wood2"),
        line([[0.55, -0.96], [0.55, -1.1]], 0.02, "wood2"),
        rect(0.45, -0.92, 0.3, 0.06, "wood2", r=0.02),
        line([[0.6, -0.74], [1.85, -0.78]], 0.035, "wood"),
        line([[-1.0, -0.72], [-1.25, -0.05]], 0.03, "wood2"),
        wheel(-0.2, -0.5, 0.5, spokes=10, tire="wood2", rim="wood", rim_k=0.86),
    ]}

# ------------------------------------------------------------------ chariot
V["chariot"] = {
    "name": "War chariot (Egyptian, Hittite, Roman racing)", "category": "vehicle/animal_drawn",
    "era": ["egypt", "greek", "roman"],
    "size": [2.2, 1.0], "colors": {"wood": "#B8864E", "gold": "#E0B84A", "dark": "#2E2C28", "cloth": "#8E2B26"},
    "body_pivot": [0.0, -0.34],
    "attach": {"seats": {"driver": {"at": [0.02, -0.86], "pose": "stand"}}, "hitch": [1.7, -0.95]},
    "clips": ["roll", "gallop_chariot"],
    "parts": [
        line([[0.35, -0.4], [1.0, -0.55], [1.7, -0.95]], 0.035, "wood"),
        poly([[-0.32, -0.36], [0.45, -0.36], [0.42, -0.82], [0.3, -0.98], [-0.28, -0.72]], "cloth"),
        line([[-0.28, -0.72], [0.3, -0.98], [0.42, -0.82]], 0.03, "gold"),
        line([[-0.34, -0.36], [0.47, -0.36]], 0.03, "wood"),
        poly([[0.05, -0.38], [0.42, -0.38], [0.38, -0.84], [0.08, -0.88]], "gold", shade=True, on="front"),
        wheel(0.0, -0.32, 0.32, spokes=6, tire="wood", rim="wood", rim_k=0.82),
    ]}

# ------------------------------------------------------------------ field cannon
V["cannon"] = {
    "name": "Field cannon (1600s to 1860s)", "category": "vehicle/artillery",
    "era": ["napoleonic", "pirate", "ottoman", "mughal", "wild_west"],
    "size": [2.6, 1.0], "colors": {"wood": "#6B4A2E", "wood2": "#8A6340", "bronze": "#B9853F", "dark": "#2E2C28"},
    "body_pivot": [0.0, -0.45],
    "attach": {"muzzle": "barrel"},
    "clips": ["aim", "fire_cannon"],
    "parts": [
        poly([[0.15, -0.5], [0.15, -0.68], [-0.3, -0.62], [-1.35, -0.06], [-1.4, 0.0], [-1.25, 0.0]], "wood"),
        {"type": "group", "pivot": [0.0, -0.66], "rot": "elevation", "shift": "recoil", "shift_len": 0.12,
         "name": "barrel", "tip": [1.15, -0.66], "parts": [
            poly([[-0.55, -0.58], [-0.55, -0.74], [1.1, -0.71], [1.1, -0.61]], "bronze"),
            circle(-0.6, -0.66, 0.07, "bronze"),
            rect(1.08, -0.66, 0.08, 0.14, "bronze", r=0.02),
            rect(0.1, -0.66, 0.05, 0.17, "bronze", r=0.01),
            {"type": "flash", "x": 1.32, "y": -0.66, "r": 0.18},
            {"type": "smoke", "x": 1.35, "y": -0.66, "r": 0.1, "dir": 10, "n": 6, "life": 1.4, "default": 0}]},
        wheel(0.0, -0.45, 0.45, spokes=12, tire="dark", rim="wood2", rim_k=0.88),
    ]}

# ------------------------------------------------------------------ rowing boat
V["rowboat"] = {
    "name": "Rowing boat (any era)", "category": "vehicle/water", "era": ["*"],
    "size": [2.6, 0.7], "colors": {"wood": "#8A6340", "wood2": "#6B4A2E", "paint": "#3E5A7A"},
    "body_pivot": [0.0, -0.1], "water": True,
    "attach": {"seats": {"rower": {"at": [0.15, -0.38], "pose": "sit", "facing": -1, "clip_below": -0.44},
                         "passenger": {"at": [-0.75, -0.38], "pose": "sit", "clip_below": -0.44}}},
    "clips": ["row", "drift"],
    "parts": [
        poly([[-1.25, -0.42], [1.3, -0.48], [1.12, -0.12], [0.7, 0.12], [-0.9, 0.12], [-1.2, -0.12]], "wood"),
        {"type": "group", "pivot": [0.05, -0.5], "rot": "oars", "parts": [
            line([[0.38, -0.66], [0.05, -0.5], [-0.95, 0.06]], 0.028, "wood2"),
            {"type": "ellipse", "x": -1.0, "y": 0.09, "rx": 0.16, "ry": 0.05, "color": "wood2"}]},
        poly([[-1.25, -0.42], [1.3, -0.48], [1.18, -0.3], [-1.2, -0.28]], "paint", on="front"),
        line([[-1.2, -0.28], [1.18, -0.3]], 0.012, "wood2", on="front"),
    ]}

# ------------------------------------------------------------------ bicycle (batch 3)
# the rider uses the biped clip "pedal"; seat pose "pedal" samples it so the feet follow the crank
V["bicycle"] = {
    "name": "Bicycle (1890s to today)", "category": "vehicle/cycle", "era": ["victorian", "ww1", "ww2", "modern"],
    "size": [1.4, 0.8], "colors": {"frame": "#2E5E8E", "dark": "#2E2C28", "metal": "#A9ADB0", "seat": "#4A3A2E"},
    "body_pivot": [0.0, -0.25],
    "attach": {"seats": {"rider": {"at": [-0.12, -0.49], "pose": "pedal"}}},
    "clips": ["cycle", "coast"],
    "parts": [
        wheel(-0.42, -0.21, 0.21, spokes=12, tire="dark", rim="metal", rim_k=0.9, hub=0.025, on="ground_back"),
        wheel(0.44, -0.21, 0.21, spokes=12, tire="dark", rim="metal", rim_k=0.9, hub=0.025, on="ground_back"),
        line([[0.0, -0.26], [-0.42, -0.21]], 0.02, "frame"),
        line([[-0.11, -0.45], [-0.42, -0.21]], 0.018, "frame"),
        line([[0.0, -0.26], [-0.13, -0.48]], 0.024, "frame"),
        line([[-0.11, -0.45], [0.3, -0.5]], 0.024, "frame"),
        line([[0.0, -0.26], [0.32, -0.47]], 0.026, "frame"),
        line([[0.31, -0.52], [0.44, -0.21]], 0.02, "metal"),
        line([[0.3, -0.5], [0.27, -0.7]], 0.018, "metal"),
        line([[0.21, -0.72], [0.3, -0.7]], 0.02, "dark"),
        circle(0.0, -0.26, 0.055, "metal", ink=0.6),
        {"type": "ellipse", "x": -0.14, "y": -0.495, "rx": 0.075, "ry": 0.022, "color": "seat"},
        {"type": "group", "pivot": [0.0, -0.26], "rot": "crank", "on": "front", "parts": [
            line([[0.0, -0.31], [0.0, -0.21]], 0.016, "dark"),
            rect(0.0, -0.31, 0.05, 0.014, "dark"), rect(0.0, -0.21, 0.05, 0.014, "dark")]},
    ]}

# ------------------------------------------------------------------ motorcycle (batch 3)
V["motorcycle"] = {
    "name": "Motorcycle (WW2 dispatch rider to today)", "category": "vehicle/cycle", "era": ["ww2", "modern"],
    "size": [1.75, 0.95], "colors": {"paint": "#5E6448", "paint2": "#4E5440", "dark": "#2E2C28", "metal": "#A9ADB0",
                                     "seat": "#3A2E26", "lamp": "#F2E6B8"},
    "body_pivot": [0.0, -0.35],
    "attach": {"seats": {"rider": {"at": [-0.2, -0.6], "pose": "ride"}}},
    "clips": ["idle", "drive"],
    "parts": [
        wheel(-0.6, -0.23, 0.23, spokes=14, tire="dark", rim="metal", rim_k=0.82, hub=0.04, on="ground_back"),
        wheel(0.62, -0.23, 0.23, spokes=14, tire="dark", rim="metal", rim_k=0.82, hub=0.04, on="ground_back"),
        line([[-0.6, -0.23], [-0.05, -0.36]], 0.03, "paint2"),
        line([[-0.6, -0.23], [-0.32, -0.56]], 0.025, "paint2"),
        poly([[-0.72, -0.42], [-0.5, -0.5], [-0.32, -0.44], [-0.4, -0.38], [-0.68, -0.36]], "paint"),
        rect(-0.08, -0.33, 0.32, 0.2, "metal", r=0.04),
        line([[-0.04, -0.43], [-0.04, -0.23]], 0.008, "dark", ink=0),
        line([[0.04, -0.43], [0.04, -0.23]], 0.008, "dark", ink=0),
        line([[0.1, -0.28], [-0.25, -0.22], [-0.78, -0.3]], 0.04, "metal"),
        {"type": "smoke", "x": -0.82, "y": -0.31, "r": 0.04, "dir": 175},
        line([[-0.3, -0.52], [0.38, -0.66]], 0.03, "paint2"),
        poly([[-0.08, -0.56], [0.05, -0.66], [0.3, -0.7], [0.4, -0.62], [0.34, -0.52], [0.0, -0.48]], "paint"),
        poly([[-0.42, -0.6], [-0.06, -0.62], [-0.06, -0.55], [-0.38, -0.54]], "seat", smooth=True),
        line([[0.62, -0.23], [0.36, -0.74]], 0.032, "metal"),
        poly([[0.48, -0.44], [0.62, -0.5], [0.8, -0.42], [0.86, -0.28], [0.8, -0.3], [0.7, -0.42]], "paint"),
        circle(0.42, -0.67, 0.06, "lamp", shade=False),
        line([[0.36, -0.74], [0.22, -0.82]], 0.022, "dark"),
    ]}

# ------------------------------------------------------------------ helicopter (batch 3)
V["helicopter"] = {
    "name": "Helicopter (utility, 1960s to today)", "category": "vehicle/air", "era": ["modern"],
    "size": [3.8, 1.55], "colors": {"paint": "#5E6448", "paint2": "#4E5440", "dark": "#2E2C28", "metal": "#8E9296",
                                    "mark": "#E6DCC6"},
    "body_pivot": [0.2, -0.65],
    "attach": {"seats": {"pilot": {"at": [0.72, -0.62], "pose": "sit", "clip_below": -0.66}}},
    "clips": ["hover", "heli_fly", "land"],
    "parts": [
        line([[-0.55, -0.02], [0.85, -0.02], [0.98, -0.1]], 0.03, "dark"),
        line([[-0.3, -0.02], [-0.25, -0.32]], 0.025, "dark"),
        line([[0.55, -0.02], [0.5, -0.32]], 0.025, "dark"),
        poly([[-0.55, -0.32], [0.9, -0.3], [1.22, -0.5], [1.15, -0.95], [0.6, -1.08], [-0.55, -1.05], [-0.7, -0.7]],
             "paint", smooth=False),
        poly([[-0.6, -0.85], [-2.45, -0.88], [-2.5, -0.78], [-0.65, -0.62]], "paint"),
        poly([[-2.25, -0.86], [-2.48, -1.28], [-2.6, -1.25], [-2.5, -0.8]], "paint2"),
        rect(-0.1, -0.68, 0.5, 0.42, "paint2", r=0.03, ink=0.6),
        circle(-0.3, -0.85, 0.08, "mark", shade=False, ink=0.5),
        rect(0.05, -1.13, 0.9, 0.12, "paint2", r=0.04),
        line([[0.1, -1.13], [0.1, -1.3]], 0.05, "metal"),
        {"type": "propeller", "x": 0.1, "y": -1.3, "r": 1.75, "blades": 2, "color": "dark", "flat": True},
        {"type": "propeller", "x": -2.5, "y": -1.0, "r": 0.28, "blades": 2, "color": "dark"},
        poly([[0.62, -0.6], [1.2, -0.52], [1.13, -0.93], [0.62, -1.04]], "glass", on="front", alpha=0.55),
        line([[0.62, -0.6], [0.62, -1.04]], 0.025, "paint2", on="front"),
        {"type": "smoke", "x": -0.5, "y": -1.12, "r": 0.04, "dir": 170},
    ]}

# ------------------------------------------------------------------ viking longship (batch 3)
_shields = []
for i, sx in enumerate([-1.5, -1.05, -0.6, -0.15, 0.3, 0.75, 1.2]):
    c = ["s1", "s2"][i % 2]
    _shields += [circle(sx, -0.5, 0.17, c, on="front"), circle(sx, -0.5, 0.05, "iron", on="front", ink=0.6)]
V["longship"] = {
    "name": "Longship (Viking, oars and square sail)", "category": "vehicle/water", "era": ["viking"],
    "size": [4.6, 2.6], "colors": {"wood": "#7A5535", "wood2": "#5E3F26", "sail": "#E4D7B8", "stripe": "#A8322B",
                                   "s1": "#B3322B", "s2": "#E0B84A", "iron": "#8E9296"},
    "body_pivot": [0.0, -0.1], "water": True,
    "attach": {"seats": {"rower": {"at": [-0.85, -0.42], "pose": "sit", "facing": -1, "clip_below": -0.5},
                         "rower2": {"at": [0.85, -0.42], "pose": "sit", "facing": -1, "clip_below": -0.5},
                         "lookout": {"at": [1.6, -0.55], "pose": "stand", "clip_below": -0.62}}},
    "clips": ["row", "sail"],
    "parts": [
        line([[0.0, -0.5], [0.0, -2.5]], 0.05, "wood2"),
        line([[-0.95, -2.35], [0.95, -2.35]], 0.035, "wood2"),
        {"type": "group", "pivot": [0.0, -2.35], "parts": [
            poly([[-0.92, -2.33], [0.92, -2.33], [0.98, -1.05], [-0.98, -1.05]], "sail"),
            poly([[-0.48, -2.33], [-0.16, -2.33], [-0.17, -1.05], [-0.51, -1.05]], "stripe", shade=False, ink=0.4),
            poly([[0.16, -2.33], [0.48, -2.33], [0.51, -1.05], [0.17, -1.05]], "stripe", shade=False, ink=0.4)]},
        line([[0.0, -2.5], [2.1, -0.9]], 0.008, "wood2", ink=0),
        line([[0.0, -2.5], [-2.15, -0.75]], 0.008, "wood2", ink=0),
        poly([[-2.3, -0.65], [-2.0, -0.45], [2.0, -0.45], [2.3, -0.75], [2.15, -0.05], [1.6, 0.15], [-1.6, 0.15],
              [-2.15, -0.05]], "wood"),
        {"type": "group", "pivot": [-0.85, -0.5], "rot": "oars", "parts": [
            line([[-0.65, -0.62], [-0.85, -0.5], [-1.9, 0.12]], 0.026, "wood2"),
            {"type": "ellipse", "x": -1.95, "y": 0.15, "rx": 0.16, "ry": 0.05, "color": "wood2"}]},
        {"type": "group", "pivot": [0.85, -0.5], "rot": "oars", "parts": [
            line([[1.05, -0.62], [0.85, -0.5], [-0.2, 0.12]], 0.026, "wood2"),
            {"type": "ellipse", "x": -0.25, "y": 0.15, "rx": 0.16, "ry": 0.05, "color": "wood2"}]},
        poly([[-2.0, -0.45], [2.0, -0.45], [2.15, -0.22], [-2.15, -0.22]], "wood2", on="front"),
        poly([[2.0, -0.45], [2.3, -0.75], [2.42, -1.15], [2.62, -1.28], [2.72, -1.2], [2.6, -1.18], [2.5, -1.05],
              [2.38, -0.62], [2.15, -0.22]], "wood", on="front"),
        circle(2.62, -1.22, 0.025, "iron", on="front", shade=False),
        poly([[-2.0, -0.45], [-2.3, -0.65], [-2.4, -1.0], [-2.25, -1.1], [-2.32, -0.95], [-2.22, -0.62], [-2.15, -0.22]],
             "wood", on="front"),
    ] + _shields}

# ------------------------------------------------------------------ clips
C = {
    "idle": {"duration": 2.0, "loop": True, "shake": 0.004, "state": {"smoke": 1.0}, "tags": ["idle"]},
    "drive": {"duration": 1.0, "loop": True, "shake": 0.006, "root": {"speed": 1.3}, "state": {"smoke": 1.0},
              "tags": ["move"]},
    "aim": {"duration": 2.0, "channels": {"elevation": [[0, 0], [0.8, 14], [1.4, 14], [2.0, 4]]}, "tags": ["fight"]},
    "fire": {"duration": 1.4, "state": {"elevation": 4},
             "channels": {"fire": [[0, 0], [0.3, 0], [0.32, 1], [0.48, 0]],
                          "recoil": [[0, 0], [0.3, 0], [0.33, 1], [1.0, 0]],
                          "pitch": [[0, 0], [0.3, 0], [0.36, -2.2], [0.55, 0.8], [0.8, 0]]},
             "events": [{"t": 0.32, "type": "release", "part": "muzzle"}], "tags": ["fight"]},
    "fire_cannon": {"duration": 2.0, "state": {"elevation": 6},
                    "channels": {"fire": [[0, 0], [0.4, 0], [0.42, 1], [0.6, 0]],
                                 "recoil": [[0, 0], [0.4, 0], [0.43, 1], [0.8, 0.6], [2.0, 0]],
                                 "smoke": [[0, 0], [0.42, 0], [0.5, 1], [1.6, 0.5], [2.0, 0]]},
                    "root": {"x": [[0, 0], [0.42, 0], [0.62, -0.28], [1.0, -0.32], [2.0, -0.32]]},
                    "events": [{"t": 0.42, "type": "release", "part": "muzzle"}], "tags": ["fight"]},
    "taxi": {"duration": 1.0, "loop": True, "shake": 0.006, "root": {"speed": 0.7}, "state": {"prop": 9},
             "channels": {"pitch": [[0, 14], [1.0, 14]]},
             "tags": ["move"], "note": "on the ground a tail-dragger sits nose up on its short tail skid"},
    "fly": {"duration": 2.0, "loop": True, "root": {"speed": 4.0, "y": [[0, 1.3], [2.0, 1.3]]}, "bob": [0.04, 2.0, 2.0],
            "state": {"prop": 25}, "tags": ["move", "air"]},
    "dive_climb": {"duration": 3.0, "loop": True, "root": {"speed": 4.0, "y": [[0, 1.6], [1.5, 0.9], [3.0, 1.6]]},
                   "channels": {"pitch": [[0, 0], [0.4, -18], [1.1, -18], [1.5, 0], [1.9, 16], [2.6, 16], [3.0, 0]]},
                   "state": {"prop": 25}, "tags": ["move", "air"]},
    "roll": {"duration": 1.0, "loop": True, "shake": 0.005, "root": {"speed": 1.1}, "tags": ["move"]},
    "idle_cart": {"duration": 2.0, "loop": True, "tags": ["idle"]},
    "gallop_chariot": {"duration": 0.5, "loop": True, "shake": 0.012, "root": {"speed": 3.0}, "tags": ["move"]},
    "row": {"duration": 1.6, "loop": True, "bob": [0.015, 3.0, 1.5], "root": {"speed": 0.45},
            "channels": {"oars": [[0, 28], [0.7, -26], [0.9, -26], [1.6, 28]]}, "tags": ["move", "water"]},
    "drift": {"duration": 3.0, "loop": True, "bob": [0.02, 3.0, 2.5], "state": {"oars": 20}, "tags": ["idle", "water"]},
    # batch 3
    "cycle": {"duration": 0.8, "loop": True, "root": {"speed": 1.6},
              "channels": {"crank": [[i * 0.1, 90 - 45 * i] for i in range(9)]},
              "rider_clip": "pedal", "tags": ["move"], "note": "the crank turns once per pedal cycle (0.8 s)"},
    "coast": {"duration": 1.0, "loop": True, "root": {"speed": 1.4}, "state": {"crank": 0}, "tags": ["move"]},
    "hover": {"duration": 2.0, "loop": True, "bob": [0.04, 2.0, 1.5], "root": {"y": [[0, 1.0], [2.0, 1.0]]},
              "state": {"prop": 20}, "tags": ["idle", "air"]},
    "heli_fly": {"duration": 2.0, "loop": True, "bob": [0.03, 2.0, 1.0], "root": {"speed": 3.0, "y": [[0, 1.3], [2.0, 1.3]]},
                 "state": {"prop": 20, "pitch": -9}, "tags": ["move", "air"], "note": "nose down to fly forward"},
    "land": {"duration": 2.4, "root": {"y": [[0, 1.2], [1.8, 0.0], [2.4, 0.0]]},
             "channels": {"prop": [[0, 20], [1.8, 20], [2.4, 6]], "pitch": [[0, 0], [1.2, 3], [1.8, 0]]},
             "tags": ["air"]},
    "sail": {"duration": 3.0, "loop": True, "bob": [0.03, 3.0, 2.0], "root": {"speed": 1.2}, "state": {"oars": -55},
             "tags": ["move", "water"], "note": "oars shipped up, the sail does the work"},
}


def main():
    for folder, data, sk in (("vehicles", V, "vehicle"), (os.path.join("motions", "vehicle"), C, "vehicle")):
        d = os.path.join(LIB, folder)
        os.makedirs(d, exist_ok=True)
        for name, v in data.items():
            v = dict(v, skeleton=sk)
            if folder == "vehicles":
                v["kind"] = "vehicle"
            with open(os.path.join(d, name + ".json"), "w") as f:
                json.dump(v, f, indent=1)
    print(len(V), "vehicles,", len(C), "vehicle clips")


if __name__ == "__main__":
    main()
