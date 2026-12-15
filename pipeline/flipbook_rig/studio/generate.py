"""
generate.py: makes characters from data. A seed always gives the same person.

    from generate import Generator
    gen = Generator()
    look = gen.look("medieval", role="knight", seed=7)     # a look dict (save it as library/looks/*.json if you like it)
    ch = gen.character("medieval", role="knight", seed=7, scale=430)

    python3 generate.py medieval knight 7        # prints the look as JSON

Data: library/eras/<era>.json (roles with a pool per slot), library/bodies/<body>.json, library/eras/_tones.json.
Pool syntax: "x" | {"pick": [...], "w": [...]} | {"chance": p, "pick": [...]}  (see tools/make_eras.py).
"""
import copy
import json
import random
import sys

from library import Library


def _shade(hexcol, k=0.62):
    h = hexcol.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % (int(r * k), int(g * k), int(b * k))


SHADE_KEYS = {"shirt": "shirt_sh", "pants": "pants_sh", "hat_col": "hat_sh", "leather": "leather_sh",
              "steel": "steel_sh", "hair": "hair_sh", "wrap": "wrap_sh", "cloak": "cloak_sh", "apron": "apron_sh",
              "lacquer": "lacquer_sh", "web": "web_sh", "cloth2": "cloth2_sh", "straw": "straw_sh"}


class Generator:
    def __init__(self, lib=None):
        self.lib = lib or Library()
        self.tones = self.lib.raw("eras", "_tones")

    def eras(self):
        return [n for n in self.lib.names("eras") if not n.startswith("_")]

    def roles(self, era):
        return list(self.lib.raw("eras", era)["roles"])

    # ------------------------------------------------------------------ pools
    def resolve(self, pool, rng):
        if pool is None:
            return None
        if isinstance(pool, dict) and "pick" in pool:
            if "chance" in pool and rng.random() >= pool["chance"]:
                return None
            items = pool["pick"]
            w = pool.get("w")
            v = rng.choices(items, weights=w)[0] if w else rng.choice(items)
            return self.resolve(v, rng)
        return copy.deepcopy(pool)

    # ------------------------------------------------------------------ one look
    def look(self, era, role=None, seed=0, body=None):
        rng = random.Random(f"{era}/{role}/{seed}")
        E = self.lib.raw("eras", era)
        role = role or rng.choice(sorted(E["roles"]))
        R = E["roles"][role]
        bname = body or rng.choice(R["bodies"])
        B = self.lib.raw("bodies", bname)
        female = bname.startswith("woman")
        look = {"name": f"{E['name']} {role.replace('_', ' ')} {seed}", "skeleton": "biped",
                "generated": {"era": era, "role": role, "seed": seed, "body": bname},
                "build": {"belly": B.get("belly", 1.0), "head_w": B.get("head_w", 1.0), "head_h": B.get("head_h", 1.0),
                          "proportions": dict(B.get("prop", {}))},
                "face": {"style": "A", "lid": round(rng.uniform(0.22, 0.4), 2)},
                "colors": {}, "parts": {}, "hands": {}, "worn": {}}
        # skin and hair
        skin_group = rng.choice(R.get("skin") or E.get("skin") or ["medium"])
        skin = rng.choice(self.tones["skin"][skin_group])
        look["build"]["skin_tone"] = skin
        look["build"]["skin_tone_sh"] = _shade(skin, 0.72)
        hair_group = rng.choice(R.get("hair_tone") or E.get("hair_tone") or ["dark"])
        if bname == "elder":
            hair_group = "grey"
        hair = rng.choice(self.tones["hair"][hair_group])
        look["colors"]["hair"] = hair
        look["colors"]["hair_sh"] = _shade(hair, 0.62)
        look["colors"]["mustache_col"] = hair
        # small random build variation so two people with one body type still differ
        pr = look["build"]["proportions"]
        k = rng.uniform(0.96, 1.04)
        for key in ("thigh", "shin", "spine"):
            if key in pr:
                pr[key] = round(pr[key] * k, 4)
        look["build"]["head_w"] = round(look["build"]["head_w"] * rng.uniform(0.96, 1.05), 3)
        look["build"]["belly"] = round(look["build"]["belly"] * rng.uniform(0.96, 1.05), 3)
        # parts
        for slot, pool in R["parts"].items():
            if female and slot == "facial_hair":
                continue
            v = self.resolve(pool, rng)
            if v is None:
                continue
            look["parts"][slot] = v
        if female and "hair_back" not in look["parts"] and rng.random() < 0.6:
            look["parts"]["hair_back"] = rng.choice(["bun", "braid", "ponytail", "long_back"])
        if female and look["parts"].get("hair") in ("crop", "balding", "shaved", "spiky"):
            look["parts"]["hair"] = rng.choice(["long", "bob", "swept", "curly"])
        # colours from the era palette
        pal = E["palette"]
        for key, group in R.get("colors", {}).items():
            if group is None:                   # null = keep the default colour
                continue
            if isinstance(group, str) and group.startswith("#"):
                c = group                       # a fixed colour
            elif group in pal:
                c = rng.choice(pal[group])
            else:
                continue
            look["colors"][key] = c
            if key in SHADE_KEYS:
                look["colors"][SHADE_KEYS[key]] = _shade(c)
        # hands and worn items
        for side, pool in R.get("hands", {}).items():
            v = self.resolve(pool, rng)
            if v:
                look["hands"][side] = v
        for where, pool in R.get("worn", {}).items():
            v = self.resolve(pool, rng)
            if v and v not in look["hands"].values():
                look["worn"][where] = v
        sk = R.get("skirt_len")
        if sk is not None:
            if female:
                sk = max(sk, 0.3 if rng.random() < 0.7 else sk)
            look["build"]["skirt_len"] = round(sk * rng.uniform(0.9, 1.1), 3)
            if sk > 0.2:
                look["build"]["hem_flare"] = round(rng.uniform(1.15, 1.45), 2)
        return look

    def character(self, era, role=None, seed=0, scale=430.0, body=None):
        return self.lib.character(self.look(era, role, seed, body), scale=scale, seed=seed)


if __name__ == "__main__":
    era = sys.argv[1] if len(sys.argv) > 1 else "medieval"
    role = sys.argv[2] if len(sys.argv) > 2 else None
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    print(json.dumps(Generator().look(era, role, seed), indent=1))
