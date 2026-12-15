"""
library.py: loads characters, animals, species and props from library/*.json and builds them.

    lib = Library()                      # reads studio/library
    rider = lib.character("rider_heavy", scale=700)
    horse = lib.animal("horse_bay", scale=440)
    spear = lib.prop("spear_leaf")

A file may say "extends": "<other file in the same folder>" to start from another entry and change a few keys
(dicts are merged key by key, everything else is replaced).
"""
import copy
import json
import os

import rig_ww1 as W

HERE = os.path.dirname(os.path.abspath(__file__))


def _merge(a, b):
    out = copy.deepcopy(a)
    for k, v in b.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


# colours every part may read; a look only needs to set the ones it changes
DEFAULT_COLORS = {
    "shirt": "#9C9273", "shirt_sh": "#5F5844", "pants": "#5E5C45", "pants_sh": "#36352A",
    "boots": "#3E3029", "puttee": "#77705A", "leather": "#7A5D42", "leather_sh": "#4A3828",
    "brass": "#C9A54E", "steel": "#B5BBC0", "steel_sh": "#6A7176", "hair": "#4A3526", "hair_sh": "#2A1D15",
    "hat_col": "#5E5D45", "hat_sh": "#33322A", "wrap": "#8E3B2E", "wrap_sh": "#552219", "sash": "#C99A3B",
    "plume": "#B3322B", "fur": "#8A6E4E", "straw": "#D9B868", "straw_sh": "#9C7E3C", "lacquer": "#3A2A2A",
    "lacquer_sh": "#1C1414", "cloak": "#5B4A6E", "cloak_sh": "#332944", "leaf": "#5E7F3A", "lacing": "#8E2B26",
    "trim": "#C9A54E", "apron": "#D8CFB8", "apron_sh": "#A89E86", "cloth2": "#5B6E8C", "cloth2_sh": "#36445A",
    "web": "#5D5C47", "web_sh": "#3B3A2E",
}


class Library:
    def __init__(self, root=None):
        self.root = root or os.path.join(HERE, "library")

    def raw(self, folder, name):
        path = os.path.join(self.root, folder, name + ".json")
        with open(path) as f:
            data = json.load(f)
        base = data.pop("extends", None)
        if base:
            data = _merge(self.raw(folder, base), data)
        return data

    def names(self, folder):
        d = os.path.join(self.root, folder)
        return sorted(f[:-5] for f in os.listdir(d) if f.endswith(".json"))

    # ------------------------------------------------------------ characters (biped skeleton)
    def look(self, name):
        return self.look_from(self.raw("looks", name), name)

    def look_from(self, d, name="custom"):
        """build the rig's look dict from a look description (a file or the generator's output)"""
        lk = dict(W.PRIVATE)
        lk.update(DEFAULT_COLORS)
        lk.update({"mustache": False, "freckles": False, "rank": "kit"})
        b = d.get("build", {})
        prop = dict(W.WW1_PROP)
        prop.update(b.get("proportions", {}))
        lk.update(prop=prop, belly=b.get("belly", 1.0), head_w=b.get("head_w", 1.0), head_h=b.get("head_h", 1.0),
                  freckles=b.get("freckles", False))
        f = d.get("face", {})
        lk.update(face=f.get("style", "A"), lid=f.get("lid", 0.3), face_tweak=f.get("tweak", {}))
        lk.update(d.get("colors", {}))
        for k in ("skin_tone", "skin_tone_sh", "skirt_len", "hem_flare"):
            if k in d.get("build", {}):
                lk[k] = d["build"][k]
            if k in d:
                lk[k] = d[k]
        lk["height"] = b.get("height", 1.0)
        lk["parts"] = d.get("parts", {})
        lk["worn"] = d.get("worn", {})
        lk["hands"] = d.get("hands", {})
        lk["name"] = d.get("name", name)
        lk["scale_vs_horse"] = b.get("scale_vs_horse", 1.6)
        return lk

    def character(self, name, scale=430.0, seed=0, equip=True):
        import biped
        if isinstance(name, dict):
            lk = self.look_from(name, name.get("name", "generated"))
            name = lk["name"]
        else:
            lk = self.look(name)
        ch = biped.Biped(name, lk, scale=scale, seed=seed)
        if equip:
            for side, pname in lk["hands"].items():
                if pname:
                    ch.equip(side, self.prop(pname))
            for where, pname in lk.get("worn", {}).items():
                ch.worn[where] = self.prop(pname)
        return ch

    # ------------------------------------------------------------ animals (quadruped skeleton)
    def animal(self, name, scale=300.0, seed=0):
        import quadruped as Q
        d = self.raw("animals", name)
        sp = self.raw("species", d.get("species", "horse"))
        tack = d.get("tack", {})
        return Q.Quadruped(d.get("coat_name", name), scale=scale, seed=seed, coat=d.get("coat", {}),
                           species=sp.get("proportions", {}), blanket=tack.get("blanket", "#8E2B26"),
                           blanket2=tack.get("trim", "#C9A13B"))

    # ------------------------------------------------------------ props
    def prop(self, name):
        import props
        return props.Prop(self.raw("props", name))
