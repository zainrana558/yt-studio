"""
make_items.py: writes the starter catalogue of shape items to library/props/*.json.

Every file it writes is plain JSON that can be edited by hand afterwards; run this again only to reset the
starter set (it overwrites the files it makes and leaves every other file alone).
    python3 tools/make_items.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "library", "props")


def hilt(grip=0.07, guard=0.09, pommel=0.016, guard_col="brass", grip_col="leather", pommel_col="brass",
         guard_style="bar"):
    ps = [{"type": "haft", "x0": -grip, "x1": 0.012, "w": 0.022, "color": grip_col, "hilt": True},
          {"type": "bands", "x0": -grip, "x1": 0.0, "n": 4, "w": 0.022, "color": grip_col, "hilt": True}]
    if guard_style == "bar":
        ps.append({"type": "rect", "x": 0.02, "y": 0, "w": 0.016, "h": guard, "r": 0.006, "color": guard_col,
                   "hilt": True})
    elif guard_style == "disc":
        ps.append({"type": "ellipse", "x": 0.02, "y": 0, "rx": 0.008, "ry": guard / 2, "color": guard_col,
                   "hilt": True})
    elif guard_style == "basket":
        ps.append({"type": "poly", "pts": [[0.02, -guard / 2], [0.03, -guard / 2], [0.01, guard * 0.3],
                                           [-grip - 0.005, guard * 0.45], [-grip - 0.01, guard * 0.3],
                                           [0.0, guard * 0.15]], "color": guard_col, "hilt": True})
        ps.append({"type": "rect", "x": 0.02, "y": 0, "w": 0.014, "h": guard, "r": 0.006, "color": guard_col,
                   "hilt": True})
    if pommel:
        ps.append({"type": "circle", "x": -grip - pommel * 0.6, "y": 0, "r": pommel, "color": pommel_col,
                   "hilt": True})
    return ps


def sheath(x0, x1, w, col="leather", tip_col="brass", curve=0.0):
    return [{"type": "blade", "x0": x0, "x1": x1, "w": w, "tip": "round", "curve": curve, "color": col},
            {"type": "rect", "x": x0 + 0.02, "y": 0, "w": 0.03, "h": w * 1.1, "r": 0.004, "color": tip_col},
            {"type": "rect", "x": x1 - 0.02, "y": curve * 0.02, "w": 0.03, "h": w * 0.9, "r": 0.006,
             "color": tip_col}]


def blade_weapon(name, title, L, w, tip="point", curve=0.0, edge="both", fuller=True, grip=0.07, guard=0.09,
                 guard_style="bar", cat="weapon/blade", colors=None, mount="hip", extra=None, pommel=0.016):
    parts = [{"type": "blade", "x0": 0.025, "x1": 0.025 + L, "w": w, "tip": tip, "curve": curve, "edge": edge,
              "fuller": fuller, "color": "steel"}] + hilt(grip, guard, pommel, guard_style=guard_style)
    return dict(name=title, kind="shape", category=cat, hold=90, colors=colors or {},
                attach={"grip": [0, 0], "grip2": [-grip * 0.8, 0], "tip": [0.025 + L, 0], "mount": mount},
                parts=parts + (extra or []), sheath=sheath(0.02, 0.03 + L, w * 1.3, curve=curve),
                size=L + grip)


def pole(name, title, L, head, cat="weapon/pole", butt=0.18, w=0.018, colors=None, hold=90, mount="back",
         grip2=0.25):
    parts = [{"type": "haft", "x0": -butt, "x1": L, "w": w, "color": "wood"}] + head
    return dict(name=title, kind="shape", category=cat, hold=hold, colors=colors or {},
                attach={"grip": [0, 0], "grip2": [-grip2 if butt > grip2 else -butt * 0.8, 0], "tip": [L + 0.1, 0],
                        "mount": mount},
                parts=parts, size=L + butt)


ITEMS = {}

# ----------------------------------------------------------------------------- blades
ITEMS["sword_arming"] = blade_weapon("sword_arming", "Arming sword (medieval)", 0.42, 0.034)
ITEMS["sword_long"] = blade_weapon("sword_long", "Longsword (two hands)", 0.52, 0.034, grip=0.12, guard=0.11,
                                   mount="back")
ITEMS["gladius"] = blade_weapon("gladius", "Gladius (Roman short sword)", 0.27, 0.042, guard=0.06,
                                guard_style="disc", pommel=0.02, colors={"leather": "#6B4A2E"})
ITEMS["sabre"] = blade_weapon("sabre", "Cavalry sabre (1700s to WW1)", 0.44, 0.03, curve=0.35, edge="one",
                              guard_style="basket", guard=0.08, fuller=True)
ITEMS["scimitar"] = blade_weapon("scimitar", "Scimitar / shamshir", 0.42, 0.038, curve=0.75, edge="one",
                                 fuller=False, guard=0.1)
ITEMS["talwar"] = blade_weapon("talwar", "Talwar (Mughal and Sikh sword)", 0.42, 0.036, curve=0.5, edge="one",
                               guard=0.1, guard_style="disc", pommel=0.024, colors={"brass": "#C9A54E"})
ITEMS["katana"] = blade_weapon("katana", "Katana", 0.46, 0.028, curve=0.22, edge="one", fuller=False,
                               grip=0.13, guard=0.05, guard_style="disc", pommel=0.0,
                               colors={"leather": "#2E2A28", "brass": "#3A3632"})
ITEMS["dagger"] = blade_weapon("dagger", "Dagger", 0.15, 0.03, guard=0.06, grip=0.06, mount="belt")
ITEMS["knife"] = blade_weapon("knife", "Knife (work or kitchen)", 0.11, 0.024, tip="clip", edge="one",
                              fuller=False, guard=0.0, guard_style="none", grip=0.06, pommel=0.0, mount="belt",
                              cat="tool")
ITEMS["machete"] = blade_weapon("machete", "Machete", 0.3, 0.05, tip="round", edge="one", fuller=False,
                                guard=0.0, guard_style="none", grip=0.08, pommel=0.0, cat="tool")
ITEMS["bayonet"] = blade_weapon("bayonet", "Bayonet (sheathed at the belt)", 0.24, 0.024, guard=0.05,
                                grip=0.06, mount="belt")

# ----------------------------------------------------------------------------- axes, maces, clubs
ITEMS["axe_battle"] = pole("axe_battle", "Battle axe", 0.42, [
    {"type": "poly", "smooth": True, "pts": [[0.34, -0.012], [0.42, -0.012], [0.47, -0.06], [0.44, 0.08],
                                              [0.4, 0.1], [0.37, 0.05]], "color": "steel"},
    {"type": "rect", "x": 0.395, "y": 0, "w": 0.06, "h": 0.026, "r": 0.004, "color": "iron"}],
    butt=0.12, cat="weapon/axe", mount="hip")
ITEMS["axe_dane"] = pole("axe_dane", "Dane axe (long Viking axe)", 0.85, [
    {"type": "poly", "smooth": True, "pts": [[0.78, -0.012], [0.86, -0.012], [0.92, -0.08], [0.88, 0.11],
                                              [0.82, 0.13], [0.8, 0.05]], "color": "steel"}], butt=0.25,
    cat="weapon/axe")
ITEMS["axe_wood"] = pole("axe_wood", "Woodcutter's axe", 0.5, [
    {"type": "poly", "pts": [[0.44, -0.02], [0.53, -0.02], [0.54, 0.0], [0.56, 0.085], [0.47, 0.085],
                             [0.47, 0.02], [0.44, 0.02]], "color": "iron"}], butt=0.12, cat="tool", mount="back")
ITEMS["mace"] = pole("mace", "Flanged mace", 0.34, [
    {"type": "poly", "pts": [[0.3, -0.03], [0.34, -0.05], [0.4, -0.03], [0.42, 0], [0.4, 0.03], [0.34, 0.05],
                             [0.3, 0.03]], "color": "iron"},
    {"type": "circle", "x": 0.43, "y": 0, "r": 0.012, "color": "iron"}], butt=0.08, cat="weapon/blunt",
    mount="hip", w=0.02)
ITEMS["war_hammer"] = pole("war_hammer", "War hammer", 0.5, [
    {"type": "rect", "x": 0.48, "y": -0.02, "w": 0.04, "h": 0.06, "r": 0.004, "color": "iron"},
    {"type": "poly", "pts": [[0.47, 0.01], [0.49, 0.01], [0.48, 0.1]], "color": "iron"},
    {"type": "poly", "pts": [[0.5, -0.008], [0.58, 0], [0.5, 0.008]], "color": "iron"}], butt=0.1,
    cat="weapon/blunt")
ITEMS["club"] = pole("club", "Wooden club", 0.36, [
    {"type": "poly", "smooth": True, "pts": [[0.15, -0.016], [0.38, -0.03], [0.44, 0], [0.38, 0.032],
                                              [0.15, 0.016]], "color": "wood"}], butt=0.06, cat="weapon/blunt",
    mount="hip", w=0.022)
ITEMS["lathi"] = pole("lathi", "Lathi (long bamboo staff)", 0.9, [
    {"type": "bands", "x0": 0.1, "x1": 0.85, "n": 5, "w": 0.02, "color": "wood"}], butt=0.45, cat="weapon/staff",
    colors={"wood": "#B89A5E"}, hold=90)
ITEMS["staff"] = pole("staff", "Walking staff", 0.75, [
    {"type": "circle", "x": 0.76, "y": 0, "r": 0.018, "color": "wood"}], butt=0.5, cat="tool", hold=180)

# ----------------------------------------------------------------------------- pole arms
ITEMS["spear_simple"] = pole("spear_simple", "Simple spear", 0.85, [
    {"type": "blade", "x0": 0.82, "x1": 0.98, "w": 0.04, "tip": "point", "color": "steel"}], butt=0.4)
ITEMS["pilum"] = pole("pilum", "Pilum (Roman javelin)", 0.6, [
    {"type": "haft", "x0": 0.6, "x1": 0.85, "w": 0.008, "color": "iron"},
    {"type": "poly", "pts": [[0.85, -0.012], [0.9, 0], [0.85, 0.012]], "color": "iron"}], butt=0.3)
ITEMS["pike"] = pole("pike", "Pike", 1.3, [
    {"type": "blade", "x0": 1.28, "x1": 1.38, "w": 0.026, "color": "steel"}], butt=0.5)
ITEMS["halberd"] = pole("halberd", "Halberd", 0.95, [
    {"type": "blade", "x0": 0.95, "x1": 1.1, "w": 0.024, "color": "steel"},
    {"type": "poly", "pts": [[0.86, 0.0], [0.95, 0.0], [0.96, 0.1], [0.88, 0.11]], "color": "steel"},
    {"type": "poly", "pts": [[0.89, 0.0], [0.93, 0.0], [0.92, -0.06]], "color": "steel"}], butt=0.4)
ITEMS["trident"] = pole("trident", "Trident", 0.9, [
    {"type": "rect", "x": 0.92, "y": 0, "w": 0.016, "h": 0.1, "color": "steel"},
    {"type": "blade", "x0": 0.91, "x1": 1.05, "w": 0.016, "color": "steel"},
    {"type": "poly", "pts": [[0.92, -0.05], [1.0, -0.05], [0.92, -0.035]], "color": "steel"},
    {"type": "poly", "pts": [[0.92, 0.05], [1.0, 0.05], [0.92, 0.035]], "color": "steel"}], butt=0.4)
ITEMS["naginata"] = pole("naginata", "Naginata", 0.8, [
    {"type": "blade", "x0": 0.8, "x1": 1.05, "w": 0.04, "curve": 0.4, "edge": "one", "color": "steel"}],
    butt=0.4, colors={"wood": "#3A2A2A"})
ITEMS["flag"] = pole("flag", "Flag on a pole", 1.0, [
    {"type": "cloth", "x0": 0.5, "x1": 1.0, "h": 0.34, "len": 0.5, "color": "cloth"},
    {"type": "circle", "x": 1.0, "y": 0, "r": 0.018, "color": "brass"}], butt=0.3, cat="prop/sign", hold=180)

# ----------------------------------------------------------------------------- ranged
ITEMS["bow_long"] = dict(name="Longbow", kind="shape", category="weapon/ranged", hold=0,
                         attach={"grip": [0, 0], "tip": [0.3, 0], "mount": "back"},
                         parts=[{"type": "bow", "len": 0.9, "depth": 0.07, "w": 0.014, "color": "wood",
                                 "pull": 0.3}], size=0.9)
ITEMS["bow_recurve"] = dict(name="Composite recurve bow (steppe, Mughal)", kind="shape", category="weapon/ranged",
                            hold=0, attach={"grip": [0, 0], "tip": [0.3, 0], "mount": "hip"},
                            parts=[{"type": "bow", "len": 0.55, "depth": 0.09, "w": 0.016, "color": "wood",
                                    "pull": 0.26},
                                   {"type": "rect", "x": 0.0, "y": 0, "w": 0.02, "h": 0.06, "r": 0.005,
                                    "color": "leather"}], colors={"wood": "#6B3A26"}, size=0.55)
ITEMS["crossbow"] = dict(name="Crossbow", kind="shape", category="weapon/ranged", hold=0,
                         attach={"grip": [0, 0], "grip2": [0.16, 0], "tip": [0.34, 0], "mount": "back"},
                         parts=[{"type": "haft", "x0": -0.14, "x1": 0.34, "w": 0.03, "color": "wood"},
                                {"type": "line", "pts": [[0.31, -0.17], [0.12, 0], [0.31, 0.17]], "w": 0.003,
                                 "color": "white"},
                                {"type": "line", "pts": [[0.31, -0.17], [0.34, 0], [0.31, 0.17]], "w": 0.012,
                                 "color": "iron"}], size=0.5)
ITEMS["musket"] = dict(name="Musket (1600s to 1850s)", kind="shape", category="weapon/firearm", hold=180,
                       attach={"grip": [0, 0], "grip2": [0.28, 0], "tip": [0.86, -0.01], "mount": "back"},
                       parts=[{"type": "poly", "pts": [[-0.24, -0.02], [-0.02, -0.014], [0.0, 0.03], [-0.22, 0.07]],
                               "color": "wood"},
                              {"type": "haft", "x0": -0.02, "x1": 0.7, "w": 0.026, "color": "wood"},
                              {"type": "haft", "x0": 0.02, "x1": 0.86, "w": 0.012, "color": "iron"},
                              {"type": "rect", "x": 0.03, "y": -0.012, "w": 0.05, "h": 0.016, "color": "iron"}],
                       size=1.1)
ITEMS["rifle"] = dict(name="Bolt-action rifle (WW1, WW2)", kind="shape", category="weapon/firearm", hold=180,
                      attach={"grip": [0, 0], "grip2": [0.22, 0], "tip": [0.7, -0.008], "mount": "back"},
                      parts=[{"type": "poly", "pts": [[-0.22, -0.016], [-0.01, -0.012], [0.01, 0.028],
                                                      [-0.2, 0.06]], "color": "wood"},
                             {"type": "haft", "x0": -0.01, "x1": 0.6, "w": 0.026, "color": "wood"},
                             {"type": "haft", "x0": 0.0, "x1": 0.7, "w": 0.012, "color": "iron"},
                             {"type": "line", "pts": [[0.06, -0.012], [0.07, -0.03]], "w": 0.006, "color": "iron"},
                             {"type": "rect", "x": 0.69, "y": -0.012, "w": 0.008, "h": 0.012, "color": "iron"}],
                      size=0.95)
ITEMS["rifle_bayonet"] = dict(ITEMS["rifle"], name="Rifle with fixed bayonet",
                              attach={"grip": [0, 0], "grip2": [0.22, 0], "tip": [0.92, 0], "mount": "back"},
                              parts=ITEMS["rifle"]["parts"] + [
                                  {"type": "blade", "x0": 0.66, "x1": 0.92, "w": 0.018, "color": "steel"}],
                              size=1.15)
ITEMS["pistol"] = dict(name="Pistol / revolver", kind="shape", category="weapon/firearm", hold=0,
                       attach={"grip": [0, 0], "tip": [0.16, -0.035], "mount": "belt"},
                       parts=[{"type": "poly", "pts": [[-0.012, -0.03], [0.022, -0.03], [0.01, 0.04],
                                                       [-0.022, 0.04]], "color": "wood"},
                              {"type": "rect", "x": 0.08, "y": -0.035, "w": 0.16, "h": 0.02, "r": 0.004,
                               "color": "iron"},
                              {"type": "rect", "x": 0.02, "y": -0.03, "w": 0.04, "h": 0.03, "r": 0.008,
                               "color": "iron"}], size=0.2)
ITEMS["sling"] = dict(name="Sling", kind="shape", category="weapon/ranged", hold=90,
                      attach={"grip": [0, 0], "tip": [0.3, 0], "mount": "belt"},
                      parts=[{"type": "line", "pts": [[0, 0], [0.14, -0.01], [0.28, 0]], "w": 0.006,
                              "color": "rope"},
                             {"type": "circle", "x": 0.3, "y": 0, "r": 0.016, "color": "stone"}], size=0.3)

# ----------------------------------------------------------------------------- shields (held flat to the arm)
ITEMS["shield_kite"] = dict(name="Kite shield (Norman)", kind="shape", category="armour/shield", hold=0,
                            over_hand=False, attach={"grip": [0, 0], "mount": "back"},
                            parts=[{"type": "poly", "smooth": False,
                                    "pts": [[-0.06, -0.12], [0.0, -0.135], [0.06, -0.12], [0.07, 0.0],
                                            [0.0, 0.28], [-0.07, 0.0]], "color": "cloth"},
                                   {"type": "line", "pts": [[0.0, -0.13], [0.0, 0.26]], "w": 0.012,
                                    "color": "brass"}], size=0.42, colors={"cloth": "#3E5A7A"})
ITEMS["shield_heater"] = dict(name="Heater shield (knight)", kind="shape", category="armour/shield", hold=0,
                              over_hand=False, attach={"grip": [0, 0], "mount": "back"},
                              parts=[{"type": "poly", "pts": [[-0.1, -0.11], [0.1, -0.11], [0.1, 0.02],
                                                              [0.0, 0.17], [-0.1, 0.02]], "color": "cloth"},
                                     {"type": "rect", "x": 0, "y": -0.04, "w": 0.2, "h": 0.03, "color": "gold"}],
                              size=0.3)
ITEMS["scutum"] = dict(name="Scutum (Roman tower shield)", kind="shape", category="armour/shield", hold=0,
                       over_hand=False, attach={"grip": [0, 0], "mount": "back"},
                       parts=[{"type": "rect", "x": 0, "y": 0.02, "w": 0.24, "h": 0.42, "r": 0.03,
                               "color": "cloth"},
                              {"type": "circle", "x": 0, "y": 0.02, "r": 0.035, "color": "brass"},
                              {"type": "line", "pts": [[-0.1, -0.15], [0.1, -0.15]], "w": 0.008, "color": "gold"},
                              {"type": "line", "pts": [[-0.1, 0.19], [0.1, 0.19]], "w": 0.008, "color": "gold"}],
                       size=0.45)
ITEMS["dhal"] = dict(name="Dhal (round hide shield, Mughal)", kind="shape", category="armour/shield", hold=0,
                     over_hand=False, attach={"grip": [0, 0], "mount": "back"},
                     parts=[{"type": "circle", "x": 0, "y": 0, "r": 0.12, "color": "leather"},
                            {"type": "circle", "x": 0.04, "y": -0.04, "r": 0.012, "color": "brass"},
                            {"type": "circle", "x": -0.04, "y": -0.04, "r": 0.012, "color": "brass"},
                            {"type": "circle", "x": 0.04, "y": 0.04, "r": 0.012, "color": "brass"},
                            {"type": "circle", "x": -0.04, "y": 0.04, "r": 0.012, "color": "brass"}],
                     colors={"leather": "#4A3424"}, size=0.25)

# ----------------------------------------------------------------------------- tools and props
ITEMS["torch"] = dict(name="Torch", kind="shape", category="prop/light", hold=90,
                      attach={"grip": [0, 0], "tip": [0.3, 0], "mount": "belt"},
                      parts=[{"type": "haft", "x0": -0.08, "x1": 0.22, "w": 0.022, "taper": 1.3, "color": "wood"},
                             {"type": "bands", "x0": 0.17, "x1": 0.22, "n": 3, "w": 0.03, "color": "rope"},
                             {"type": "flame", "x": 0.23, "y": 0, "r": 0.03}], size=0.35)
ITEMS["lantern"] = dict(name="Lantern", kind="shape", category="prop/light", hold=90,
                        attach={"grip": [0, 0], "mount": "belt"},
                        parts=[{"type": "line", "pts": [[0, 0], [0.04, 0]], "w": 0.004, "color": "iron"},
                               {"type": "rect", "x": 0.1, "y": 0, "w": 0.11, "h": 0.07, "r": 0.01,
                                "color": "glass"},
                               {"type": "flame", "x": 0.08, "y": 0, "r": 0.012},
                               {"type": "rect", "x": 0.04, "y": 0, "w": 0.02, "h": 0.08, "r": 0.004,
                                "color": "iron"},
                               {"type": "rect", "x": 0.16, "y": 0, "w": 0.02, "h": 0.08, "r": 0.004,
                                "color": "iron"}], size=0.2)
ITEMS["shovel"] = pole("shovel", "Shovel (trench spade)", 0.5, [
    {"type": "poly", "smooth": True, "pts": [[0.48, -0.05], [0.62, -0.055], [0.7, 0.0], [0.62, 0.055],
                                              [0.48, 0.05]], "color": "iron"}], butt=0.15, cat="tool")
ITEMS["pickaxe"] = pole("pickaxe", "Pickaxe", 0.5, [
    {"type": "poly", "smooth": True, "pts": [[0.5, -0.2], [0.54, -0.05], [0.56, 0.05], [0.5, 0.2],
                                              [0.49, 0.03], [0.49, -0.03]], "color": "iron"}], butt=0.1,
    cat="tool")
ITEMS["hammer"] = pole("hammer", "Hammer", 0.2, [
    {"type": "rect", "x": 0.21, "y": -0.01, "w": 0.04, "h": 0.09, "r": 0.004, "color": "iron"}], butt=0.06,
    cat="tool", mount="belt", w=0.016)
ITEMS["sickle"] = dict(name="Sickle", kind="shape", category="tool", hold=90,
                       attach={"grip": [0, 0], "tip": [0.14, 0.12], "mount": "belt"},
                       parts=[{"type": "haft", "x0": -0.08, "x1": 0.03, "w": 0.022, "color": "wood"},
                              {"type": "poly", "smooth": True,
                               "pts": [[0.03, -0.01], [0.16, -0.08], [0.25, 0.02], [0.18, 0.14], [0.16, 0.12],
                                       [0.2, 0.02], [0.14, -0.04], [0.03, 0.01]], "color": "steel"}], size=0.3)
ITEMS["scythe"] = pole("scythe", "Scythe", 0.95, [
    {"type": "poly", "smooth": True, "pts": [[0.92, -0.01], [0.96, 0.0], [0.86, 0.2], [0.66, 0.36],
                                              [0.82, 0.18]], "color": "steel"}], butt=0.1, cat="tool")
ITEMS["pitchfork"] = pole("pitchfork", "Pitchfork", 0.85, [
    {"type": "rect", "x": 0.86, "y": 0, "w": 0.014, "h": 0.07, "color": "iron"},
    {"type": "line", "pts": [[0.86, -0.03], [1.0, -0.035]], "w": 0.008, "color": "iron"},
    {"type": "line", "pts": [[0.86, 0.0], [1.0, 0.0]], "w": 0.008, "color": "iron"},
    {"type": "line", "pts": [[0.86, 0.03], [1.0, 0.035]], "w": 0.008, "color": "iron"}], butt=0.3, cat="tool")
ITEMS["broom"] = pole("broom", "Broom", 0.5, [      # batch 3: shorter, a broom reaches about the chest
    {"type": "poly", "smooth": True, "pts": [[0.48, -0.02], [0.66, -0.065], [0.7, 0.0], [0.66, 0.065],
                                              [0.48, 0.02]], "color": "straw"},
    {"type": "bands", "x0": 0.48, "x1": 0.53, "n": 2, "w": 0.04, "color": "rope"}], butt=0.14, cat="tool")
ITEMS["bucket"] = dict(name="Bucket", kind="shape", category="prop/container", hold=90, over_hand=True,
                       attach={"grip": [0, 0], "mount": "belt"},
                       parts=[{"type": "line", "pts": [[0, -0.05], [0, 0.0], [0, 0.05]], "w": 0.004,
                               "color": "iron", "ink": 0.5},
                              {"type": "poly", "pts": [[0.06, -0.07], [0.06, 0.07], [0.18, 0.055], [0.18, -0.055]],
                               "color": "wood"},
                              {"type": "bands", "x0": 0.08, "x1": 0.17, "n": 2, "w": 0.13, "color": "iron"}],
                       size=0.2)
ITEMS["basket"] = dict(name="Basket", kind="shape", category="prop/container", hold=90,
                       attach={"grip": [0, 0], "mount": "belt"},
                       parts=[{"type": "line", "pts": [[0.0, -0.06], [-0.02, 0.0], [0.0, 0.06]], "w": 0.006,
                               "color": "straw"},
                              {"type": "poly", "smooth": True,
                               "pts": [[0.03, -0.09], [0.03, 0.09], [0.13, 0.07], [0.14, 0.0], [0.13, -0.07]],
                               "color": "straw"}], size=0.2)
ITEMS["book"] = dict(name="Book", kind="shape", category="prop/paper", hold=0,
                     attach={"grip": [0, 0], "mount": "belt"},
                     parts=[{"type": "rect", "x": 0.04, "y": 0, "w": 0.1, "h": 0.13, "r": 0.008, "color": "cloth"},
                            {"type": "rect", "x": 0.05, "y": 0.0, "w": 0.08, "h": 0.12, "r": 0.004,
                             "color": "paper", "shade": False}], size=0.15)
ITEMS["scroll"] = dict(name="Scroll / letter", kind="shape", category="prop/paper", hold=0,
                       attach={"grip": [0, 0], "mount": "belt"},
                       parts=[{"type": "rect", "x": 0.06, "y": 0, "w": 0.1, "h": 0.14, "color": "paper"},
                              {"type": "rect", "x": 0.06, "y": -0.07, "w": 0.12, "h": 0.024, "r": 0.012,
                               "color": "wood"},
                              {"type": "rect", "x": 0.06, "y": 0.07, "w": 0.12, "h": 0.024, "r": 0.012,
                               "color": "wood"}], size=0.16)
ITEMS["cup"] = dict(name="Cup / tankard", kind="shape", category="prop/food", hold=0,
                    attach={"grip": [0, 0], "mount": "belt"},
                    parts=[{"type": "rect", "x": 0.03, "y": -0.03, "w": 0.06, "h": 0.08, "r": 0.008,
                            "color": "wood"}],
                    size=0.1)
ITEMS["bottle"] = dict(name="Bottle", kind="shape", category="prop/food", hold=0,
                       attach={"grip": [0, 0], "mount": "belt"},
                       parts=[{"type": "rect", "x": 0.0, "y": 0.0, "w": 0.045, "h": 0.1, "r": 0.012,
                               "color": "green"},
                              {"type": "rect", "x": 0.0, "y": -0.07, "w": 0.018, "h": 0.05, "r": 0.004,
                               "color": "green"}], size=0.16, hold_note="upright in the fist")
ITEMS["sack"] = dict(name="Sack", kind="shape", category="prop/container", hold=90,
                     attach={"grip": [0, 0], "mount": "back"},
                     parts=[{"type": "poly", "smooth": True,
                             "pts": [[0.0, -0.02], [0.08, -0.1], [0.24, -0.09], [0.28, 0.0], [0.24, 0.09],
                                     [0.08, 0.1], [0.0, 0.02]], "color": "rope"}],
                     colors={"rope": "#B89C6E"}, size=0.28)
ITEMS["telescope"] = dict(name="Telescope", kind="shape", category="prop/tool", hold=0,
                          attach={"grip": [0, 0], "tip": [0.26, 0], "mount": "belt"},
                          parts=[{"type": "haft", "x0": -0.04, "x1": 0.1, "w": 0.03, "color": "brass"},
                                 {"type": "haft", "x0": 0.1, "x1": 0.2, "w": 0.024, "color": "brass"},
                                 {"type": "haft", "x0": 0.2, "x1": 0.26, "w": 0.018, "color": "brass"}],
                          size=0.3)
ITEMS["map"] = dict(name="Map (open)", kind="shape", category="prop/paper", hold=0,
                    attach={"grip": [0, 0], "mount": "belt"},
                    parts=[{"type": "rect", "x": 0.1, "y": 0.0, "w": 0.24, "h": 0.17, "color": "paper"},
                           {"type": "line", "pts": [[0.02, 0.02], [0.08, -0.03], [0.14, 0.02], [0.2, -0.02]],
                            "w": 0.004, "color": "red", "ink": 0}], size=0.25)
ITEMS["canteen"] = dict(name="Canteen / water flask", kind="shape", category="prop/food", hold=90,
                        attach={"grip": [0, 0], "mount": "hip"},
                        parts=[{"type": "line", "pts": [[0, 0], [0.04, 0]], "w": 0.006, "color": "leather"},
                               {"type": "ellipse", "x": 0.1, "y": 0, "rx": 0.06, "ry": 0.05, "color": "canvas"}],
                        size=0.16)
ITEMS["drum"] = dict(name="Drum (marching)", kind="shape", category="prop/music", hold=0,
                     attach={"grip": [0, 0], "mount": "hip"},
                     parts=[{"type": "rect", "x": 0.0, "y": 0.06, "w": 0.18, "h": 0.12, "r": 0.01, "color": "cloth"},
                            {"type": "line", "pts": [[-0.09, 0.0], [-0.03, 0.12], [0.03, 0.0], [0.09, 0.12]],
                             "w": 0.004, "color": "white"},
                            {"type": "ellipse", "x": 0.0, "y": 0.0, "rx": 0.09, "ry": 0.02, "color": "paper"}],
                     size=0.2)
ITEMS["horn"] = dict(name="War horn", kind="shape", category="prop/music", hold=0,
                     attach={"grip": [0, 0], "mount": "hip"},
                     parts=[{"type": "poly", "smooth": True,
                             "pts": [[-0.05, -0.008], [0.1, -0.02], [0.2, -0.06], [0.22, 0.0], [0.1, 0.02],
                                     [-0.05, 0.008]], "color": "bone"}], size=0.25)


# ------------------------------------------------------------------ batch 2: modern kit
def gun(name, title, L, parts, hold=180, mount="back", grip2=0.18, size=None, cat="weapon/firearm", colors=None):
    d = dict(name=title, kind="shape", category=cat, hold=hold,
             attach={"grip": [0, 0], "grip2": [grip2, 0], "tip": [L, -0.01], "mount": mount}, parts=parts,
             size=size or L + 0.25)
    if colors:
        d["colors"] = colors
    return d


ITEMS["smg"] = gun("smg", "Submachine gun (1920s to WW2)", 0.42, [
    {"type": "poly", "pts": [[-0.24, -0.01], [-0.02, -0.014], [-0.02, 0.02], [-0.22, 0.05]], "color": "wood"},
    {"type": "rect", "x": 0.08, "y": -0.016, "w": 0.22, "h": 0.04, "r": 0.006, "color": "iron"},
    {"type": "haft", "x0": 0.18, "x1": 0.42, "w": 0.016, "color": "iron"},
    {"type": "bands", "x0": 0.24, "x1": 0.36, "n": 6, "w": 0.022, "color": "iron"},
    {"type": "rect", "x": 0.02, "y": 0.025, "w": 0.03, "h": 0.06, "r": 0.006, "ang": -12, "color": "wood"},
    {"type": "circle", "x": 0.12, "y": 0.05, "r": 0.045, "color": "iron"}], grip2=0.22)
ITEMS["assault_rifle"] = gun("assault_rifle", "Modern assault rifle", 0.62, [
    {"type": "poly", "pts": [[-0.26, -0.02], [-0.04, -0.016], [-0.04, 0.02], [-0.26, 0.05]], "color": "black"},
    {"type": "rect", "x": 0.12, "y": -0.016, "w": 0.32, "h": 0.045, "r": 0.008, "color": "black"},
    {"type": "rect", "x": 0.06, "y": -0.05, "w": 0.16, "h": 0.022, "r": 0.004, "color": "dark"},
    {"type": "haft", "x0": 0.28, "x1": 0.62, "w": 0.014, "color": "black"},
    {"type": "rect", "x": 0.0, "y": 0.035, "w": 0.028, "h": 0.07, "r": 0.006, "ang": -14, "color": "black"},
    {"type": "poly", "pts": [[0.1, 0.01], [0.15, 0.01], [0.17, 0.11], [0.12, 0.11]], "color": "dark"}],
    grip2=0.3, colors={"black": "#3A3A38", "dark": "#55534E"})
ITEMS["machine_gun"] = gun("machine_gun", "Light machine gun (WW1 to WW2)", 0.78, [
    {"type": "poly", "pts": [[-0.26, -0.02], [-0.02, -0.016], [-0.02, 0.02], [-0.24, 0.06]], "color": "wood"},
    {"type": "rect", "x": 0.14, "y": -0.016, "w": 0.32, "h": 0.05, "r": 0.008, "color": "iron"},
    {"type": "haft", "x0": 0.28, "x1": 0.78, "w": 0.032, "color": "iron"},
    {"type": "bands", "x0": 0.32, "x1": 0.66, "n": 10, "w": 0.04, "color": "iron"},
    {"type": "ellipse", "x": 0.16, "y": -0.07, "rx": 0.07, "ry": 0.018, "color": "iron"},
    {"type": "line", "pts": [[0.62, 0.02], [0.58, 0.15]], "w": 0.008, "color": "iron"},
    {"type": "line", "pts": [[0.62, 0.02], [0.68, 0.15]], "w": 0.008, "color": "iron"}], grip2=0.34)
ITEMS["rocket_launcher"] = gun("rocket_launcher", "Rocket launcher tube (WW2 bazooka style)", 0.75, [
    {"type": "haft", "x0": -0.4, "x1": 0.75, "w": 0.06, "color": "olive"},
    {"type": "bands", "x0": -0.38, "x1": -0.32, "n": 1, "w": 0.07, "color": "iron"},
    {"type": "bands", "x0": 0.7, "x1": 0.75, "n": 1, "w": 0.075, "color": "iron"},
    {"type": "rect", "x": 0.0, "y": 0.05, "w": 0.026, "h": 0.06, "r": 0.006, "color": "wood"},
    {"type": "rect", "x": 0.2, "y": -0.06, "w": 0.05, "h": 0.03, "r": 0.004, "color": "iron"}],
    grip2=0.2, colors={"olive": "#5E6448"})
ITEMS["grenade"] = dict(name="Hand grenade (pineapple)", kind="shape", category="weapon/thrown", hold=0,
                        attach={"grip": [0, 0], "mount": "belt"},
                        parts=[{"type": "ellipse", "x": 0.0, "y": 0.0, "rx": 0.034, "ry": 0.042, "color": "olive"},
                               {"type": "line", "pts": [[-0.03, 0.0], [0.03, 0.0]], "w": 0.003, "color": "dark", "ink": 0},
                               {"type": "line", "pts": [[0.0, -0.04], [0.0, 0.04]], "w": 0.003, "color": "dark", "ink": 0},
                               {"type": "rect", "x": 0.0, "y": -0.05, "w": 0.02, "h": 0.02, "r": 0.003, "color": "iron"},
                               {"type": "line", "pts": [[0.01, -0.05], [0.04, -0.02]], "w": 0.006, "color": "iron"}],
                        colors={"olive": "#5E6448"}, size=0.1)
ITEMS["stick_grenade"] = dict(name="Stick grenade (WW1, WW2)", kind="shape", category="weapon/thrown", hold=90,
                              attach={"grip": [0, 0], "tip": [0.22, 0], "mount": "belt"},
                              parts=[{"type": "haft", "x0": -0.05, "x1": 0.14, "w": 0.018, "color": "wood"},
                                     {"type": "rect", "x": 0.18, "y": 0.0, "w": 0.08, "h": 0.05, "r": 0.008,
                                      "color": "olive"}], colors={"olive": "#5E6448"}, size=0.26)
ITEMS["binoculars"] = dict(name="Binoculars", kind="shape", category="prop/tool", hold=0,
                           attach={"grip": [0, 0], "mount": "belt"},
                           parts=[{"type": "rect", "x": 0.04, "y": -0.022, "w": 0.1, "h": 0.04, "r": 0.012, "color": "black"},
                                  {"type": "rect", "x": 0.04, "y": 0.022, "w": 0.1, "h": 0.04, "r": 0.012, "color": "black"},
                                  {"type": "rect", "x": 0.04, "y": 0.0, "w": 0.04, "h": 0.03, "color": "dark"}],
                           colors={"black": "#3A3A38", "dark": "#55534E"}, size=0.15)
ITEMS["radio"] = dict(name="Field radio handset / walkie-talkie", kind="shape", category="prop/tool", hold=90,
                      attach={"grip": [0, 0], "tip": [0.22, 0], "mount": "belt"},
                      parts=[{"type": "rect", "x": 0.08, "y": 0.0, "w": 0.2, "h": 0.07, "r": 0.012, "color": "olive"},
                             {"type": "rect", "x": 0.12, "y": 0.0, "w": 0.06, "h": 0.04, "r": 0.004, "color": "dark"},
                             {"type": "line", "pts": [[0.18, -0.02], [0.32, -0.03]], "w": 0.006, "color": "black"}],
                      colors={"olive": "#5E6448", "black": "#3A3A38", "dark": "#55534E"}, size=0.3)
ITEMS["phone"] = dict(name="Smartphone", kind="shape", category="prop/tool", hold=0,
                      attach={"grip": [0, 0], "mount": "belt"},
                      parts=[{"type": "rect", "x": 0.0, "y": -0.03, "w": 0.05, "h": 0.1, "r": 0.01, "color": "black"},
                             {"type": "rect", "x": 0.0, "y": -0.03, "w": 0.04, "h": 0.085, "r": 0.006,
                              "color": "glass", "ink": 0}],
                      colors={"black": "#2A2A2A", "glass": "#8FB4C8"}, size=0.12, hold_note="upright in the fist")
ITEMS["camera"] = dict(name="Camera (press / modern)", kind="shape", category="prop/tool", hold=0,
                       attach={"grip": [0, 0], "mount": "belt"},
                       parts=[{"type": "rect", "x": 0.02, "y": -0.02, "w": 0.12, "h": 0.08, "r": 0.01, "color": "black"},
                              {"type": "circle", "x": 0.06, "y": -0.02, "r": 0.03, "color": "dark"},
                              {"type": "circle", "x": 0.06, "y": -0.02, "r": 0.015, "color": "glass"}],
                       colors={"black": "#3A3A38", "dark": "#55534E"}, size=0.15)
ITEMS["flashlight"] = dict(name="Flashlight / torch (electric)", kind="shape", category="prop/light", hold=90,
                           attach={"grip": [0, 0], "tip": [0.16, 0], "mount": "belt"},
                           parts=[{"type": "haft", "x0": -0.05, "x1": 0.1, "w": 0.026, "color": "black"},
                                  {"type": "poly", "pts": [[0.1, -0.015], [0.16, -0.026], [0.16, 0.026], [0.1, 0.015]],
                                   "color": "black"},
                                  {"type": "rect", "x": 0.162, "y": 0.0, "w": 0.006, "h": 0.05, "color": "glass"}],
                           colors={"black": "#3A3A38", "glass": "#F2EBB4"}, size=0.2)
ITEMS["satchel"] = dict(name="Satchel / shoulder bag", kind="shape", category="prop/container", hold=90,
                        attach={"grip": [0, 0], "mount": "hip"},
                        parts=[{"type": "line", "pts": [[0, 0], [0.05, 0]], "w": 0.008, "color": "leather"},
                               {"type": "rect", "x": 0.12, "y": 0.0, "w": 0.14, "h": 0.12, "r": 0.016, "color": "canvas"},
                               {"type": "rect", "x": 0.08, "y": 0.0, "w": 0.05, "h": 0.12, "r": 0.012, "color": "leather"}],
                        size=0.2)

# ------------------------------------------------------------------ batch 2: ancient and everyday old things
ITEMS["gourd"] = dict(name="Water gourd", kind="shape", category="prop/food", hold=90,
                      attach={"grip": [0, 0], "mount": "hip"},
                      parts=[{"type": "line", "pts": [[0, 0], [0.04, 0]], "w": 0.006, "color": "rope"},
                             {"type": "circle", "x": 0.065, "y": 0.0, "r": 0.03, "color": "gourd"},
                             {"type": "circle", "x": 0.14, "y": 0.0, "r": 0.055, "color": "gourd"},
                             {"type": "rect", "x": 0.03, "y": 0.0, "w": 0.016, "h": 0.016, "r": 0.004, "color": "wood"}],
                      colors={"gourd": "#C9A15A"}, size=0.2)
ITEMS["waterskin"] = dict(name="Waterskin", kind="shape", category="prop/food", hold=90,
                          attach={"grip": [0, 0], "mount": "hip"},
                          parts=[{"type": "line", "pts": [[0, 0], [0.04, 0]], "w": 0.008, "color": "leather"},
                                 {"type": "poly", "smooth": True,
                                  "pts": [[0.04, -0.015], [0.1, -0.06], [0.2, -0.05], [0.23, 0.0], [0.2, 0.05],
                                          [0.1, 0.06], [0.04, 0.015]], "color": "hide"}],
                          colors={"hide": "#8E6A46"}, size=0.24)
ITEMS["oil_lamp"] = dict(name="Clay oil lamp", kind="shape", category="prop/light", hold=0,
                         attach={"grip": [0, 0], "mount": "belt"},
                         parts=[{"type": "poly", "smooth": True,
                                 "pts": [[-0.06, -0.01], [0.0, -0.03], [0.07, -0.02], [0.1, -0.012], [0.07, 0.015],
                                         [0.0, 0.02], [-0.06, 0.01]], "color": "clay"},
                                {"type": "flame", "x": 0.1, "y": -0.03, "r": 0.012}],
                         colors={"clay": "#B4704A"}, size=0.14)
ITEMS["amphora"] = dict(name="Amphora (clay jar)", kind="shape", category="prop/container", hold=90,
                        attach={"grip": [0, 0], "mount": "back"},
                        parts=[{"type": "poly", "smooth": True,
                                "pts": [[0.0, -0.02], [0.05, -0.03], [0.1, -0.08], [0.25, -0.07], [0.33, 0.0],
                                        [0.25, 0.07], [0.1, 0.08], [0.05, 0.03], [0.0, 0.02]], "color": "clay"},
                                {"type": "line", "pts": [[0.02, -0.03], [0.04, -0.06], [0.09, -0.07]], "w": 0.008,
                                 "color": "clay"},
                                {"type": "line", "pts": [[0.14, -0.075], [0.14, 0.075]], "w": 0.004,
                                 "color": "dark", "ink": 0}],
                        colors={"clay": "#B4704A"}, size=0.34)
ITEMS["khopesh"] = blade_weapon("khopesh", "Khopesh (Egyptian sickle sword)", 0.34, 0.05, curve=1.4, edge="one",
                                fuller=False, guard=0.04, tip="round")
ITEMS["xiphos"] = blade_weapon("xiphos", "Xiphos (Greek short sword)", 0.3, 0.05, guard=0.08, fuller=True)
ITEMS["coin_pouch"] = dict(name="Coin pouch / purse", kind="shape", category="prop/container", hold=90,
                           attach={"grip": [0, 0], "mount": "belt"},
                           parts=[{"type": "line", "pts": [[0, 0], [0.03, 0]], "w": 0.006, "color": "rope"},
                                  {"type": "poly", "smooth": True,
                                   "pts": [[0.03, -0.01], [0.07, -0.04], [0.12, -0.035], [0.13, 0.0], [0.12, 0.035],
                                           [0.07, 0.04], [0.03, 0.01]], "color": "leather"}], size=0.14)
ITEMS["bowl"] = dict(name="Wooden bowl / begging bowl", kind="shape", category="prop/food", hold=0,
                     attach={"grip": [0, 0], "mount": "belt"},
                     parts=[{"type": "poly", "smooth": True,
                             "pts": [[-0.07, -0.02], [0.07, -0.02], [0.05, 0.025], [-0.05, 0.025]], "color": "wood"}],
                     size=0.14)
ITEMS["hand_drum"] = dict(name="Frame drum / daf", kind="shape", category="prop/music", hold=0,
                          attach={"grip": [0, 0], "mount": "hip"},
                          parts=[{"type": "ellipse", "x": 0.0, "y": -0.05, "rx": 0.025, "ry": 0.1, "color": "wood"},
                                 {"type": "ellipse", "x": 0.006, "y": -0.05, "rx": 0.016, "ry": 0.088, "color": "hide"}],
                          colors={"hide": "#E6D4AE"}, size=0.2)
ITEMS["prayer_beads"] = dict(name="Prayer beads (tasbih, rosary)", kind="shape", category="prop/everyday", hold=90,
                             attach={"grip": [0, 0], "mount": "belt"},
                             parts=[{"type": "line", "pts": [[0, 0], [0.04, -0.02], [0.08, 0.0], [0.04, 0.02], [0, 0]],
                                     "w": 0.008, "color": "beads"},
                                    {"type": "line", "pts": [[0.0, 0.0], [-0.04, 0.0]], "w": 0.004, "color": "red"}],
                             colors={"beads": "#6E3A26"}, size=0.1)

# ------------------------------------------------------------------ batch 3: set pieces (furniture and stores)
# Set pieces stand on the ground. Item space for them: the origin is on the ground under the middle (under the
# seat for a chair), x runs right and y runs DOWN, so the piece draws upright with angle 0. "seat" is where the
# hips go (sit_chair puts the hips about 0.27 above the ground).
def setpiece(title, parts, size, seat=None, colors=None, cat="set/furniture"):
    att = {"grip": [0, 0]}
    if seat:
        att["seat"] = seat
    d = dict(name=title, kind="shape", category=cat, hold=0, set=True, attach=att, parts=parts, size=size)
    if colors:
        d["colors"] = colors
    return d


ITEMS["chair"] = setpiece("Wooden chair", [
    {"type": "line", "pts": [[-0.13, 0.0], [-0.13, -0.27], [-0.16, -0.62]], "w": 0.026, "color": "wood_dark"},
    {"type": "line", "pts": [[0.13, 0.0], [0.13, -0.26]], "w": 0.024, "color": "wood_dark"},
    {"type": "line", "pts": [[-0.11, -0.12], [0.12, -0.12]], "w": 0.012, "color": "wood_dark"},
    {"type": "rect", "x": 0.0, "y": -0.27, "w": 0.32, "h": 0.04, "r": 0.01, "color": "wood"},
    {"type": "line", "pts": [[-0.135, -0.42], [-0.155, -0.58]], "w": 0.05, "color": "wood"},
    {"type": "line", "pts": [[-0.06, 0.0], [-0.06, -0.25]], "w": 0.02, "color": "wood"},
    {"type": "line", "pts": [[0.07, 0.0], [0.07, -0.25]], "w": 0.02, "color": "wood"}], 0.65, seat=[0.0, -0.27])
ITEMS["stool"] = setpiece("Three-leg stool", [
    {"type": "line", "pts": [[-0.12, 0.0], [-0.05, -0.25]], "w": 0.022, "color": "wood_dark"},
    {"type": "line", "pts": [[0.12, 0.0], [0.05, -0.25]], "w": 0.022, "color": "wood_dark"},
    {"type": "line", "pts": [[0.0, 0.0], [0.0, -0.25]], "w": 0.02, "color": "wood"},
    {"type": "ellipse", "x": 0.0, "y": -0.265, "rx": 0.13, "ry": 0.03, "color": "wood"}], 0.3, seat=[0.0, -0.27])
ITEMS["table"] = setpiece("Table", [
    {"type": "line", "pts": [[-0.38, 0.0], [-0.38, -0.4]], "w": 0.03, "color": "wood_dark"},
    {"type": "line", "pts": [[0.38, 0.0], [0.38, -0.4]], "w": 0.03, "color": "wood_dark"},
    {"type": "line", "pts": [[-0.3, 0.0], [-0.3, -0.38]], "w": 0.024, "color": "wood"},
    {"type": "rect", "x": 0.0, "y": -0.42, "w": 0.9, "h": 0.05, "r": 0.012, "color": "wood"}], 0.9)
ITEMS["crate"] = setpiece("Wooden crate (supplies, cargo)", [
    {"type": "rect", "x": 0.0, "y": -0.15, "w": 0.34, "h": 0.3, "r": 0.01, "color": "wood"},
    {"type": "line", "pts": [[-0.14, -0.04], [0.14, -0.26]], "w": 0.03, "color": "wood_dark"},
    {"type": "rect", "x": 0.0, "y": -0.28, "w": 0.34, "h": 0.04, "color": "wood_dark", "ink": 0.6},
    {"type": "rect", "x": 0.0, "y": -0.02, "w": 0.34, "h": 0.04, "color": "wood_dark", "ink": 0.6}], 0.35,
    cat="set/container")
ITEMS["barrel"] = setpiece("Barrel (water, wine, powder)", [
    {"type": "poly", "smooth": True, "pts": [[-0.12, 0.0], [-0.15, -0.18], [-0.12, -0.36], [0.12, -0.36],
                                             [0.15, -0.18], [0.12, 0.0]], "color": "wood"},
    {"type": "line", "pts": [[-0.135, -0.07], [0.135, -0.07]], "w": 0.02, "color": "iron"},
    {"type": "line", "pts": [[-0.135, -0.29], [0.135, -0.29]], "w": 0.02, "color": "iron"},
    {"type": "line", "pts": [[0.0, -0.01], [0.0, -0.35]], "w": 0.004, "color": "wood_dark", "ink": 0},
    {"type": "line", "pts": [[-0.07, -0.01], [-0.08, -0.35]], "w": 0.004, "color": "wood_dark", "ink": 0},
    {"type": "line", "pts": [[0.07, -0.01], [0.08, -0.35]], "w": 0.004, "color": "wood_dark", "ink": 0}], 0.37,
    cat="set/container")

# ------------------------------------------------------------------ batch 3: weapons of new eras
ITEMS["macuahuitl"] = dict(name="Macuahuitl (Aztec obsidian-edged club)", kind="shape", category="weapon/blunt",
                           hold=90, attach={"grip": [0, 0], "grip2": [-0.06, 0], "tip": [0.5, 0], "mount": "back"},
                           parts=[{"type": "haft", "x0": -0.1, "x1": 0.5, "w": 0.05, "taper": 0.85, "color": "wood"},
                                  {"type": "bands", "x0": -0.1, "x1": 0.0, "n": 3, "w": 0.04, "color": "leather"}] +
                           [{"type": "poly", "pts": [[x, s * 0.024], [x + 0.025, s * 0.052], [x + 0.05, s * 0.024]],
                             "color": "obsidian"} for x in (0.06, 0.13, 0.2, 0.27, 0.34, 0.41) for s in (-1, 1)],
                           colors={"obsidian": "#2A2630"}, size=0.62)
ITEMS["dao"] = blade_weapon("dao", "Dao (Chinese sabre)", 0.38, 0.042, curve=0.3, edge="one", fuller=False,
                            guard=0.07, guard_style="disc", tip="clip")
ITEMS["guandao"] = pole("guandao", "Guandao (Chinese glaive)", 0.9, [
    {"type": "blade", "x0": 0.78, "x1": 1.08, "w": 0.075, "curve": 0.6, "edge": "one", "tip": "point",
     "color": "steel"},
    {"type": "rect", "x": 0.78, "y": 0.0, "w": 0.03, "h": 0.06, "r": 0.008, "color": "brass"},
    {"type": "cloth", "x0": 0.74, "x1": 0.78, "h": 0.07, "color": "red"}], butt=0.2)
ITEMS["akinakes"] = blade_weapon("akinakes", "Akinakes (Persian short sword)", 0.24, 0.04, guard=0.075,
                                 grip=0.07, mount="hip", pommel=0.02)
ITEMS["atlatl_dart"] = pole("atlatl_dart", "Throwing dart / javelin (Aztec, Greek)", 0.75, [
    {"type": "blade", "x0": 0.75, "x1": 0.84, "w": 0.03, "tip": "point", "color": "obsidian"},
    {"type": "poly", "pts": [[-0.16, 0.0], [-0.06, -0.025], [-0.04, 0.0], [-0.06, 0.025]], "color": "red"}],
    butt=0.17, w=0.012, colors={"obsidian": "#2A2630"})

# ------------------------------------------------------------------ batch 3: everyday things, old and new
ITEMS["briefcase"] = dict(name="Briefcase (1900s to today)", kind="shape", category="prop/container", hold=90,
                          over_hand=True, attach={"grip": [0, 0], "mount": "hand"},
                          parts=[{"type": "line", "pts": [[0.012, -0.035], [-0.012, -0.028], [-0.012, 0.028], [0.012, 0.035]],
                                  "w": 0.01, "color": "dark"},
                                 {"type": "rect", "x": 0.1, "y": 0.0, "w": 0.18, "h": 0.24, "r": 0.012,
                                  "color": "leather"},
                                 {"type": "rect", "x": 0.03, "y": 0.0, "w": 0.012, "h": 0.05, "color": "brass"}],
                          size=0.24)
ITEMS["clipboard"] = dict(name="Clipboard", kind="shape", category="prop/paper", hold=0,
                          attach={"grip": [0, 0], "mount": "belt"},
                          parts=[{"type": "rect", "x": 0.05, "y": -0.02, "w": 0.11, "h": 0.15, "r": 0.006,
                                  "color": "board"},
                                 {"type": "rect", "x": 0.05, "y": -0.015, "w": 0.09, "h": 0.12, "color": "paper",
                                  "shade": False},
                                 {"type": "rect", "x": 0.05, "y": -0.09, "w": 0.04, "h": 0.02, "r": 0.004,
                                  "color": "steel"}], colors={"board": "#9A7A4E"}, size=0.16)
ITEMS["megaphone"] = dict(name="Megaphone / loud hailer", kind="shape", category="prop/tool", hold=0,
                          attach={"grip": [0, 0], "mount": "belt"},
                          parts=[{"type": "poly", "pts": [[0.0, -0.02], [0.2, -0.07], [0.2, 0.07], [0.0, 0.02]],
                                  "color": "white"},
                                 {"type": "rect", "x": 0.205, "y": 0.0, "w": 0.015, "h": 0.15, "r": 0.006,
                                  "color": "red"},
                                 {"type": "rect", "x": 0.02, "y": 0.035, "w": 0.024, "h": 0.06, "r": 0.006,
                                  "color": "dark"}], size=0.22)
ITEMS["fire_extinguisher"] = dict(name="Fire extinguisher", kind="shape", category="prop/tool", hold=90,
                                  over_hand=True, attach={"grip": [0, 0], "mount": "hand"},
                                  parts=[{"type": "rect", "x": 0.15, "y": 0.0, "w": 0.24, "h": 0.09, "r": 0.04,
                                          "color": "red"},
                                         {"type": "rect", "x": 0.02, "y": 0.0, "w": 0.05, "h": 0.04, "r": 0.006,
                                          "color": "dark"},
                                         {"type": "line", "pts": [[0.03, 0.02], [0.08, 0.07], [0.2, 0.07]],
                                          "w": 0.01, "color": "dark"}], size=0.28)
ITEMS["umbrella"] = pole("umbrella", "Umbrella (closed; 1700s to today)", 0.6, [
    {"type": "poly", "pts": [[0.12, -0.012], [0.6, -0.004], [0.62, 0.0], [0.6, 0.004], [0.12, 0.012],
                             [0.2, 0.0]], "color": "black"},
    {"type": "line", "pts": [[-0.12, 0.0], [-0.16, 0.03], [-0.13, 0.05]], "w": 0.014, "color": "wood"}],
    cat="prop/everyday", butt=0.12, w=0.01, mount="hand")
ITEMS["hand_fan"] = dict(name="Folding fan (China, Japan, Spain)", kind="shape", category="prop/everyday", hold=90,
                         attach={"grip": [0, 0], "mount": "belt"},
                         parts=[{"type": "poly", "pts": [[0.0, 0.0]] + [[0.16 * __import__('math').cos(a),
                                 0.16 * __import__('math').sin(a)] for a in [k * 0.13 - 0.65 for k in range(11)]],
                                 "color": "paper"},
                                {"type": "line", "pts": [[0.0, 0.0], [0.15, 0.0]], "w": 0.004, "color": "wood",
                                 "ink": 0},
                                {"type": "line", "pts": [[0.0, 0.0], [0.13, -0.08]], "w": 0.004, "color": "wood",
                                 "ink": 0},
                                {"type": "line", "pts": [[0.0, 0.0], [0.13, 0.08]], "w": 0.004, "color": "wood",
                                 "ink": 0}], size=0.17)
ITEMS["fishing_rod"] = pole("fishing_rod", "Fishing rod", 1.0, [
    {"type": "line", "pts": [[1.0, 0.0], [0.98, 0.3]], "w": 0.002, "color": "dark", "ink": 0},
    {"type": "circle", "x": 0.06, "y": 0.025, "r": 0.02, "color": "iron"}], cat="tool", butt=0.15, w=0.01,
    mount="back")
ITEMS["whip"] = dict(name="Whip (drover, lion tamer)", kind="shape", category="tool", hold=90,
                     attach={"grip": [0, 0], "tip": [0.5, 0.1], "mount": "belt"},
                     parts=[{"type": "haft", "x0": -0.06, "x1": 0.1, "w": 0.018, "color": "leather"},
                            {"type": "line", "pts": [[0.1, 0.0], [0.25, 0.04], [0.38, 0.12], [0.48, 0.1],
                                                     [0.55, 0.05]], "w": 0.007, "color": "leather"}], size=0.55)
ITEMS["lyre"] = dict(name="Lyre (Greek, Egyptian)", kind="shape", category="prop/music", hold=0,
                     attach={"grip": [0, 0], "mount": "hip"},
                     parts=[{"type": "line", "pts": [[0.0, -0.03], [0.1, -0.06], [0.22, -0.05]], "w": 0.016,
                             "color": "wood"},
                            {"type": "line", "pts": [[0.0, 0.03], [0.1, 0.06], [0.22, 0.05]], "w": 0.016,
                             "color": "wood"},
                            {"type": "line", "pts": [[0.21, -0.06], [0.21, 0.06]], "w": 0.014, "color": "wood"},
                            {"type": "ellipse", "x": 0.0, "y": 0.0, "rx": 0.03, "ry": 0.045, "color": "wood"}] +
                           [{"type": "line", "pts": [[0.02, y], [0.21, y]], "w": 0.002, "color": "paper", "ink": 0}
                            for y in (-0.03, -0.01, 0.01, 0.03)], size=0.24)
ITEMS["quill"] = dict(name="Quill pen", kind="shape", category="prop/paper", hold=60,
                      attach={"grip": [0, 0], "tip": [-0.03, 0], "mount": "belt"},
                      parts=[{"type": "line", "pts": [[-0.03, 0.0], [0.04, 0.0]], "w": 0.004, "color": "dark"},
                             {"type": "poly", "smooth": True, "pts": [[0.02, 0.0], [0.08, -0.018], [0.16, -0.012],
                                                                      [0.17, 0.0], [0.08, 0.008]], "color": "white"}],
                      size=0.18)
ITEMS["teapot"] = dict(name="Teapot / kettle", kind="shape", category="prop/food", hold=90, over_hand=True,
                       attach={"grip": [0, 0], "mount": "hand"},
                       parts=[{"type": "line", "pts": [[0.035, -0.04], [-0.012, -0.03], [-0.012, 0.03], [0.035, 0.04]],
                               "w": 0.01, "color": "dark"},
                              {"type": "ellipse", "x": 0.09, "y": 0.0, "rx": 0.06, "ry": 0.07, "color": "teal"},
                              {"type": "line", "pts": [[0.1, 0.06], [0.06, 0.1], [0.04, 0.13]], "w": 0.012,
                               "color": "teal"}], colors={"teal": "#3E7A7A"}, size=0.16)


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, spec in ITEMS.items():
        spec = dict(spec)
        spec.setdefault("skeleton", "item")
        with open(os.path.join(OUT, name + ".json"), "w") as f:
            json.dump(spec, f, indent=1)
    print(f"wrote {len(ITEMS)} items to {os.path.normpath(OUT)}")


if __name__ == "__main__":
    main()
