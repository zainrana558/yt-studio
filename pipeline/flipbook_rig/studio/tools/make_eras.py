"""
make_eras.py: writes library/bodies/*.json and library/eras/*.json (the character generator's data).

An era lists, per role, a pool for every slot. Pool syntax (used by generate.py):
    "x"                         always x
    {"pick": [a, b, c]}         one of them (a list item may itself be a dict part spec)
    {"pick": [...], "w": [3,1]} weighted pick
    {"chance": 0.4, "pick": [...]}   only sometimes (otherwise nothing)
Colours: a role maps a look colour key to a palette group of the era ("shirt": "cloth"); the shade key
(shirt_sh) is worked out automatically. Body names refer to library/bodies.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "..", "library")


def pick(*xs, chance=None, w=None):
    d = {"pick": list(xs)}
    if chance is not None:
        d["chance"] = chance
    if w:
        d["w"] = w
    return d


# --------------------------------------------------------------------------------------- bodies
BODIES = {
    "average": {},
    "slim": {"belly": 0.88, "prop": {"sh_w": 0.06, "hip_w": 0.039, "upper": 0.168, "fore": 0.16}},
    "heavy": {"belly": 1.22, "head_w": 1.06, "prop": {"sh_w": 0.08, "hip_w": 0.05, "spine": 0.26}},
    "stocky": {"belly": 1.12, "head_w": 1.05, "prop": {"thigh": 0.175, "shin": 0.17, "sh_w": 0.078, "hip_w": 0.047}},
    "tall": {"belly": 0.95, "prop": {"thigh": 0.21, "shin": 0.21, "spine": 0.27, "upper": 0.175, "fore": 0.168}},
    "muscular": {"belly": 1.05, "prop": {"sh_w": 0.088, "hip_w": 0.045, "upper": 0.17, "fore": 0.162}},
    "elder": {"belly": 1.05, "head_w": 1.0, "prop": {"spine": 0.245, "sh_w": 0.062, "head_follow": 0.5}},
    "woman": {"belly": 0.9, "head_w": 0.95, "head_h": 1.0,
              "prop": {"sh_w": 0.056, "hip_w": 0.046, "upper": 0.158, "fore": 0.15, "thigh": 0.185, "shin": 0.185,
                       "spine": 0.245, "head_r": 0.135}},
    "woman_tall": {"belly": 0.88, "head_w": 0.94,
                   "prop": {"sh_w": 0.058, "hip_w": 0.046, "upper": 0.165, "fore": 0.156, "thigh": 0.2, "shin": 0.2,
                            "spine": 0.255, "head_r": 0.134}},
    "youth": {"belly": 0.9, "head_w": 1.0, "head_h": 1.02,
              "prop": {"thigh": 0.165, "shin": 0.165, "spine": 0.225, "upper": 0.145, "fore": 0.14, "sh_w": 0.055,
                       "hip_w": 0.038, "head_r": 0.145}},
    "child": {"belly": 0.95, "head_w": 1.02, "head_h": 1.0,
              "prop": {"thigh": 0.14, "shin": 0.14, "spine": 0.19, "upper": 0.12, "fore": 0.115, "sh_w": 0.045,
                       "hip_w": 0.034, "head_r": 0.16}},
}

SKIN = {
    "light": ["#F2D3BC", "#E8C2A4", "#EBC9AE"],
    "medium": ["#D9A982", "#C99A72", "#D4A27A"],
    "tan": ["#B9825A", "#A9764E", "#BC8A60"],
    "brown": ["#8E5A3A", "#7A4C30", "#94603E"],
    "dark": ["#5E3A26", "#4E301F", "#664028"],
}
HAIR = {
    "dark": ["#2A1E18", "#1E1814", "#3A2A20"],
    "brown": ["#5A3E2A", "#6E4A30", "#4A3526"],
    "fair": ["#CDAE6E", "#B8924E", "#D8BC80"],
    "red": ["#8E4A26", "#A2562E"],
    "grey": ["#9A948C", "#BEB8B0", "#DCD8D2"],
}

MALE = ["average", "slim", "heavy", "stocky", "tall", "muscular"]
FEMALE = ["woman", "woman_tall"]

# common pools
BEARDS = pick("full_beard", "short_beard", "stubble", "goatee", "chinstrap", "long_beard", "bushy_mustache",
              "curled_mustache", chance=0.65)
SHORT_HAIR = pick("crop", "short", "swept", "curly", "fringe", "balding", "spiky")
LONG_HAIR = pick("long", "bob", "curly", "swept")
F_BACK = pick("bun", "braid", "ponytail", "long_back")


def role(bodies, parts, colors, hands=None, worn=None, skirt=None, skin=None, hair=None, note=""):
    d = {"bodies": bodies, "parts": parts, "colors": colors}
    if hands:
        d["hands"] = hands
    if worn:
        d["worn"] = worn
    if skirt:
        d["skirt_len"] = skirt
    if skin:
        d["skin"] = skin
    if hair:
        d["hair_tone"] = hair
    if note:
        d["note"] = note
    return d


ERAS = {}

# ------------------------------------------------------------------ ancient Rome
ERAS["roman"] = {
    "name": "Ancient Rome",
    "skin": ["light", "medium", "tan"], "hair_tone": ["dark", "brown"],
    "palette": {"cloth": ["#A8302A", "#B8402E", "#8E2B26"], "light": ["#E6DCC6", "#D8CDB2", "#EFE6D2"],
                "dark": ["#5A4632", "#4A3A2A"], "metal": ["#C9A54E", "#B5BBC0"], "leather": ["#7A5D42", "#8A6A48"],
                "trim": ["#C9A54E", "#6E3A8E"]},
    "roles": {
        "legionary": role(MALE, {
            "helmet": {"kind": "galea", "plume": True},
            "hair": "crop", "facial_hair": pick("stubble", chance=0.4),
            "armour": pick("breastplate", {"kind": "breastplate", "muscle": True}, "mail"),
            "coat": "plain", "waist": "belt_buckle", "legwear": "sandals", "bracer": "leather",
            "back": pick("cape", chance=0.4)},
            {"shirt": "cloth", "pants": "cloth", "steel": "metal", "leather": "leather", "plume": "cloth",
             "cloak": "cloth", "hat_col": "metal"},
            hands={"r": pick("gladius", "pilum", w=[3, 1]), "l": "scutum"}, worn={"hip_r": pick("dagger", chance=0.5)},
            skirt=0.1),
        "senator": role(["average", "heavy", "elder"], {
            "hair": pick("crop", "balding", "swept"), "helmet": pick("wreath", chance=0.3),
            "coat": {"kind": "robe_trim", "wrap": True}, "legwear": "sandals"},
            {"shirt": "light", "trim": "trim", "pants": "light", "hair": None},
            hands={"r": pick("scroll", chance=0.5)}, skirt=0.3),
        "citizen": role(MALE + FEMALE, {
            "hair": SHORT_HAIR, "facial_hair": pick("short_beard", "stubble", chance=0.4),
            "coat": pick("plain", "robe_trim"), "waist": pick("rope_belt", "belt_buckle"), "legwear": "sandals"},
            {"shirt": "light", "pants": "light", "trim": "cloth"}, hands={"r": pick("cup", "basket", "bottle", chance=0.5)},
            skirt=0.18),
    },
}

# ------------------------------------------------------------------ medieval Europe
ERAS["medieval"] = {
    "name": "Medieval Europe",
    "skin": ["light", "medium"], "hair_tone": ["dark", "brown", "fair", "red"],
    "palette": {"cloth": ["#5B6E8C", "#8E2B26", "#3E6A42", "#7A5A2E", "#6E4A6E"], "light": ["#D8CFB8", "#C8BC9C"],
                "dark": ["#4B3A2C", "#3A3630", "#5E5C45"], "metal": ["#9AA0A4", "#B5BBC0"],
                "leather": ["#6E4A2E", "#7A5D42"], "trim": ["#C9A54E", "#E6DCC6"]},
    "roles": {
        "knight": role(["average", "muscular", "tall", "heavy"], {
            "helmet": pick({"kind": "spangenhelm", "nasal": True}, "pot_helm", {"kind": "spangenhelm", "plume": True}),
            "hair": SHORT_HAIR, "facial_hair": BEARDS, "hair_back": pick("mail_aventail", chance=0.5),
            "armour": "mail", "coat": pick({"kind": "tabard", "emblem": "cross"}, {"kind": "tabard", "emblem": "band"},
                                            {"kind": "tabard", "emblem": "disc"}),
            "waist": "belt_buckle", "legwear": pick("tall_boots", "greaves"), "bracer": "steel",
            "shoulder": pick("plate_pauldron", chance=0.5), "back": pick("cape", chance=0.3)},
            {"shirt": "cloth", "trim": "trim", "pants": "dark", "steel": "metal", "hat_col": "metal", "cloak": "cloth",
             "boots": "dark"},
            hands={"r": pick("sword_arming", "sword_long", "mace", "axe_battle", "war_hammer"),
                   "l": pick("shield_heater", "shield_kite", chance=0.75)},
            worn={"hip_l": pick("dagger", chance=0.4)}, skirt=0.14),
        "archer": role(MALE, {
            "helmet": pick("hood", "pot_helm", "flat_cap", chance=0.7), "hair": SHORT_HAIR, "facial_hair": BEARDS,
            "coat": pick("plain", "vest"), "armour": pick("cross_belt", chance=0.5), "waist": "belt_buckle",
            "legwear": "tall_boots", "bracer": "leather", "back": {"kind": "quiver"}},
            {"shirt": "cloth", "pants": "dark", "hat_col": "cloth", "leather": "leather"},
            hands={"l": "bow_long"}, worn={"hip_r": pick("knife", chance=0.5)}, skirt=0.12),
        "peasant": role(MALE + FEMALE + ["elder", "child"], {
            "helmet": pick("straw_hat", "hood", "headscarf", chance=0.45), "hair": SHORT_HAIR, "facial_hair": BEARDS,
            "coat": pick("plain", "apron", "vest"), "waist": pick("rope_belt", "sash_knot"),
            "legwear": pick("trousers", "puttees", "bare"), "bracer": pick("bare_forearm", chance=0.5)},
            {"shirt": "light", "pants": "dark", "hat_col": "light", "apron": "light", "leather": "leather"},
            hands={"r": pick("pitchfork", "sickle", "scythe", "basket", "bucket", "shovel", "broom", "hammer")},
            skirt=0.16),
        "lady": role(FEMALE, {
            "hair": LONG_HAIR, "hair_back": F_BACK, "helmet": pick("crown", "headscarf", chance=0.35),
            "coat": pick({"kind": "robe_trim"}, "plain", {"kind": "buttons", "n": 5}), "waist": "sash_knot",
            "legwear": "trousers", "shoulder": pick("puff", chance=0.5), "back": pick("cape", chance=0.3)},
            {"shirt": "cloth", "trim": "trim", "sash": "trim", "pants": "cloth", "cloak": "cloth", "hat_col": "light"},
            hands={"r": pick("book", "cup", "lantern", chance=0.5)}, skirt=0.42),
        "monk": role(["average", "heavy", "elder", "slim"], {
            "hair": pick("balding", "shaved", "crop"), "facial_hair": pick("long_beard", "short_beard", chance=0.4),
            "helmet": pick("hood", chance=0.4), "coat": "plain", "waist": "rope_belt", "legwear": "sandals"},
            {"shirt": "dark", "pants": "dark", "hat_col": "dark"}, hands={"r": pick("book", "lantern", "staff")},
            skirt=0.45),
    },
}

# ------------------------------------------------------------------ Viking
ERAS["viking"] = {
    "name": "Viking age",
    "skin": ["light"], "hair_tone": ["fair", "red", "brown"],
    "palette": {"cloth": ["#5B6E8C", "#7A5A2E", "#3E6A42", "#8E2B26"], "dark": ["#4B3A2C", "#3A3630"],
                "metal": ["#9AA0A4"], "leather": ["#6E4A2E", "#5A3E2A"], "fur": ["#8A6E4E", "#4A3A2E", "#B8A088"],
                "light": ["#C8BC9C"]},
    "roles": {
        "raider": role(["muscular", "heavy", "tall", "stocky"], {
            "helmet": pick({"kind": "spangenhelm", "nasal": True}, "pot_helm", chance=0.7),
            "hair": pick("long", "swept", "shaved", "topknot"), "hair_back": pick("braid", "long_back", chance=0.6),
            "facial_hair": pick("full_beard", "long_beard", "short_beard", "bushy_mustache"),
            "armour": pick("mail", "cross_belt", chance=0.7), "coat": "plain", "collar": pick("fur", chance=0.6),
            "waist": "belt_buckle", "legwear": pick("puttees", "trousers"), "bracer": "leather",
            "back": pick("shield_on_back", "cape", chance=0.4)},
            {"shirt": "cloth", "pants": "dark", "fur": "fur", "puttee": "light", "steel": "metal", "hat_col": "metal",
             "cloak": "cloth"},
            hands={"r": pick("axe_dane", "axe_battle", "sword_arming", "spear_simple"), "l": "dhal"}, skirt=0.14),
        "shieldmaiden": role(FEMALE, {
            "helmet": pick({"kind": "spangenhelm", "nasal": True}, chance=0.4), "hair": pick("long", "swept"),
            "hair_back": pick("braid", "ponytail"), "armour": pick("mail", "cross_belt"), "coat": "plain",
            "collar": pick("fur", chance=0.5), "waist": "belt_buckle", "legwear": "puttees", "bracer": "leather"},
            {"shirt": "cloth", "pants": "dark", "fur": "fur", "puttee": "light", "steel": "metal", "hat_col": "metal"},
            hands={"r": pick("spear_simple", "axe_battle", "sword_arming"), "l": "dhal"}, skirt=0.18),
    },
}

# ------------------------------------------------------------------ steppe / Mongol
ERAS["steppe"] = {
    "name": "Steppe horsemen",
    "skin": ["medium", "tan"], "hair_tone": ["dark"],
    "palette": {"cloth": ["#3E5A8E", "#8E2B26", "#C99A3B", "#3E6A42"], "dark": ["#3A2A20", "#4B3A2C"],
                "metal": ["#9AA0A4"], "leather": ["#6E4A2E"], "fur": ["#4A3A2E", "#8A6E4E"], "trim": ["#C9A54E"]},
    "roles": {
        "horse_archer": role(["average", "stocky", "slim"], {
            "helmet": pick("spiked_wrap", {"kind": "pot_helm"}, "fez"), "hair": "crop",
            "hair_back": pick("braid", chance=0.6), "facial_hair": pick("curled_mustache", "goatee", "chinstrap", chance=0.7),
            "coat": "split_hem", "armour": pick("lamellar", chance=0.5), "collar": pick("fur", "high_collar"),
            "waist": "sash_knot", "legwear": {"kind": "riding_boots", "upturned_toe": True}, "bracer": "leather",
            "back": "quiver"},
            {"shirt": "cloth", "trim": "trim", "pants": "dark", "fur": "fur", "wrap": "cloth", "sash": "trim",
             "hat_col": "fur", "steel": "metal"},
            hands={"l": "bow_recurve"}, worn={"hip_r": pick("sabre", chance=0.6)}, skirt=0.18),
    },
}

# ------------------------------------------------------------------ feudal Japan
ERAS["japan"] = {
    "name": "Feudal Japan",
    "skin": ["light", "medium"], "hair_tone": ["dark"],
    "palette": {"cloth": ["#3E4A6E", "#8E2B26", "#2E2A2A", "#5B6E8C", "#7A5A2E"], "light": ["#E6DCC6", "#D8CFB8"],
                "dark": ["#2A2424", "#3A3630"], "lacquer": ["#3A2A2A", "#8E2B26", "#1E1E2A"],
                "metal": ["#9AA0A4"], "trim": ["#C9A54E"]},
    "roles": {
        "samurai": role(["average", "muscular", "slim"], {
            "helmet": pick("kabuto", chance=0.6), "hair": "topknot",
            "facial_hair": pick("curled_mustache", "goatee", "stubble", chance=0.5),
            "armour": pick("lamellar", chance=0.7), "coat": pick({"kind": "robe_trim", "wrap": True}, "split_hem"),
            "waist": "sash_knot", "legwear": pick("trousers", {"kind": "trousers", "wide": True}),
            "shoulder": pick("cloth_wrap", chance=0.5)},
            {"shirt": "cloth", "pants": "dark", "lacquer": "lacquer", "sash": "trim", "trim": "trim",
             "hat_col": "lacquer"},
            hands={"r": pick("katana", "naginata", w=[3, 1])}, worn={"hip_l": "katana"}, skirt=0.16),
        "farmer": role(MALE + FEMALE, {
            "helmet": pick("coolie_hat", "headscarf", chance=0.6), "hair": pick("topknot", "crop", "swept"),
            "coat": pick({"kind": "robe_trim", "wrap": True}, "plain"), "waist": "rope_belt",
            "legwear": pick("bare", "trousers")},
            {"shirt": "light", "pants": "dark", "straw": None, "trim": "cloth"},
            hands={"r": pick("sickle", "basket", "bucket", "hammer", "staff")}, skirt=0.16),
    },
}

# ------------------------------------------------------------------ Mughal / South Asia
ERAS["mughal"] = {
    "name": "Mughal India",
    "skin": ["tan", "brown", "medium"], "hair_tone": ["dark"],
    "palette": {"cloth": ["#E6DCC6", "#C99A3B", "#8E2B26", "#3E6A42", "#C8642E", "#6E3A8E"],
                "light": ["#EFE6D2", "#E6DCC6"], "dark": ["#3A2A20", "#4B3A2C"], "metal": ["#9AA0A4", "#C9A54E"],
                "trim": ["#C9A54E", "#8E2B26"], "leather": ["#6E4A2E"]},
    "roles": {
        "soldier": role(MALE, {
            "helmet": pick("turban", "spiked_wrap", {"kind": "pot_helm"}), "hair": "crop",
            "facial_hair": pick("full_beard", "curled_mustache", "bushy_mustache", "short_beard"),
            "coat": pick({"kind": "robe_trim", "wrap": True}, "split_hem", "plain"),
            "armour": pick("mail", "breastplate", chance=0.5), "waist": "sash_knot",
            "legwear": pick("trousers", {"kind": "riding_boots", "upturned_toe": True}), "bracer": pick("steel", "cuff")},
            {"shirt": "cloth", "trim": "trim", "sash": "trim", "pants": "light", "wrap": "cloth", "steel": "metal",
             "hat_col": "cloth"},
            hands={"r": pick("talwar", "spear_simple", "musket", "lathi"), "l": pick("dhal", chance=0.6)},
            worn={"hip_l": pick("dagger", chance=0.5)}, skirt=0.3),
        "noble": role(["average", "heavy", "elder"], {
            "helmet": "turban", "hair": "crop", "facial_hair": pick("full_beard", "long_beard", "curled_mustache"),
            "coat": {"kind": "buttons", "n": 6}, "waist": "sash_knot", "legwear": "trousers",
            "collar": pick("high_collar", chance=0.5)},
            {"shirt": "cloth", "trim": "trim", "sash": "trim", "pants": "light", "wrap": "cloth"},
            hands={"r": pick("book", "cup", chance=0.4)}, worn={"hip_l": "talwar"}, skirt=0.42),
        "villager": role(MALE + FEMALE + ["elder"], {
            "helmet": pick("headscarf", "turban", chance=0.6), "hair": pick("crop", "swept", "long"),
            "facial_hair": pick("bushy_mustache", "short_beard", chance=0.5),
            "coat": pick("plain", {"kind": "robe_trim", "wrap": True}), "waist": pick("sash_knot", "rope_belt"),
            "legwear": pick("bare", "sandals", "trousers")},
            {"shirt": "light", "trim": "cloth", "sash": "cloth", "pants": "light", "wrap": "cloth"},
            hands={"r": pick("lathi", "basket", "bucket", "sickle", "bottle", chance=0.7)}, skirt=0.3),
    },
}

# ------------------------------------------------------------------ Ottoman / Persian
ERAS["ottoman"] = {
    "name": "Ottoman and Persian",
    "skin": ["medium", "tan"], "hair_tone": ["dark", "brown"],
    "palette": {"cloth": ["#8E2B26", "#3E6A42", "#3E4A8E", "#C99A3B"], "light": ["#E6DCC6"],
                "dark": ["#3A2A20", "#2A2424"], "metal": ["#B5BBC0"], "trim": ["#C9A54E"]},
    "roles": {
        "janissary": role(MALE, {
            "helmet": pick("fez", "turban", "spiked_wrap"), "hair": "crop",
            "facial_hair": pick("bushy_mustache", "curled_mustache", "full_beard"),
            "coat": pick({"kind": "buttons", "n": 6}, "split_hem"), "waist": "sash_knot",
            "legwear": pick({"kind": "trousers", "wide": True}, {"kind": "riding_boots", "upturned_toe": True})},
            {"shirt": "cloth", "trim": "trim", "sash": "trim", "pants": "cloth", "hat_col": "cloth", "wrap": "light"},
            hands={"r": pick("scimitar", "musket", "axe_battle"), "l": pick("dhal", chance=0.4)}, skirt=0.3),
    },
}

# ------------------------------------------------------------------ pirates 1700s
ERAS["pirate"] = {
    "name": "Age of sail",
    "skin": ["light", "medium", "tan", "brown", "dark"], "hair_tone": ["dark", "brown", "red", "grey"],
    "palette": {"cloth": ["#8E2B26", "#3E4A6E", "#2A2424", "#5B6E8C", "#7A5A2E"], "light": ["#E6DCC6", "#D8CFB8"],
                "dark": ["#2A2424", "#3A3630", "#4B3A2C"], "metal": ["#B5BBC0"], "trim": ["#C9A54E"],
                "leather": ["#6E4A2E", "#3E3029"]},
    "roles": {
        "captain": role(MALE, {
            "helmet": "tricorne", "hair": pick("long", "swept", "curly"), "hair_back": pick("ponytail", chance=0.5),
            "facial_hair": pick("goatee", "curled_mustache", "full_beard", "chinstrap"),
            "coat": {"kind": "buttons", "n": 6, "lapels": True}, "waist": pick("sash_knot", "belt_buckle"),
            "armour": pick("cross_belt", chance=0.5), "legwear": "tall_boots", "bracer": "cuff"},
            {"shirt": "cloth", "trim": "trim", "sash": "cloth", "pants": "dark", "hat_col": "dark", "boots": "leather"},
            hands={"r": pick("sabre", "pistol", "telescope")}, worn={"hip_l": pick("sabre", "pistol", chance=0.6)},
            skirt=0.26),
        "sailor": role(MALE + FEMALE, {
            "helmet": pick("bandana", "beanie", "tricorne", chance=0.7), "hair": SHORT_HAIR, "facial_hair": BEARDS,
            "coat": pick("stripes", "vest", "plain"), "waist": pick("sash_knot", "rope_belt"),
            "legwear": pick("trousers", "bare")},
            {"shirt": "light", "pants": "dark", "sash": "cloth", "hat_col": "cloth", "trim": "cloth"},
            hands={"r": pick("knife", "sabre", "bottle", "bucket", "map", "pistol")}, skirt=0.1),
    },
}

# ------------------------------------------------------------------ Napoleonic
ERAS["napoleonic"] = {
    "name": "Napoleonic wars",
    "skin": ["light", "medium"], "hair_tone": ["dark", "brown", "fair"],
    "palette": {"coat": ["#3E4A8E", "#A8302A", "#3E5A3A"], "light": ["#EFE6D2", "#E6DCC6"], "dark": ["#2A2424"],
                "metal": ["#B5BBC0"], "trim": ["#C9A54E", "#EFE6D2"], "leather": ["#2A2424", "#EFE6D2"]},
    "roles": {
        "infantry": role(MALE, {
            "helmet": pick("kepi", "bowler", {"kind": "tricorne"}, w=[3, 1, 1]), "hair": "crop",
            "facial_hair": pick("bushy_mustache", "chinstrap", chance=0.5),
            "coat": {"kind": "buttons", "n": 6, "lapels": True}, "armour": {"kind": "cross_belt"},
            "waist": "belt_buckle", "legwear": pick("tall_boots", "puttees"), "shoulder": pick("epaulette", chance=0.4),
            "back": pick("pack", chance=0.5)},
            {"shirt": "coat", "trim": "trim", "pants": "light", "hat_col": "dark", "leather": "leather",
             "puttee": "light"},
            hands={"r": pick("rifle_bayonet", "musket")}, skirt=0.2),
        "officer": role(["average", "tall", "heavy"], {
            "helmet": pick("tricorne", "kepi"), "hair": pick("swept", "crop"),
            "facial_hair": pick("curled_mustache", "chinstrap", chance=0.6),
            "coat": {"kind": "buttons", "n": 6, "lapels": True}, "waist": "sash_knot", "legwear": "tall_boots",
            "shoulder": "epaulette", "back": pick("cape", chance=0.3)},
            {"shirt": "coat", "trim": "trim", "sash": "trim", "pants": "light", "hat_col": "dark", "cloak": "coat"},
            hands={"r": pick("sabre", "telescope", "pistol")}, worn={"hip_l": "sabre"}, skirt=0.26),
    },
}

# ------------------------------------------------------------------ Wild West
ERAS["wild_west"] = {
    "name": "Wild West",
    "skin": ["light", "medium", "tan", "brown", "dark"], "hair_tone": ["dark", "brown", "fair", "grey"],
    "palette": {"cloth": ["#8E5A3A", "#5B6E8C", "#C8BC9C", "#8E2B26"], "light": ["#E6DCC6"],
                "dark": ["#3A3630", "#2A2424", "#4B3A2C"], "leather": ["#7A5D42", "#5A3E2A"], "hat": ["#6E4A2E", "#3A3630", "#C8BC9C"]},
    "roles": {
        "cowboy": role(MALE + FEMALE, {
            "helmet": "wide_brim", "hair": SHORT_HAIR, "facial_hair": BEARDS,
            "coat": pick("vest", "plain", {"kind": "buttons", "n": 4}), "waist": "belt_buckle",
            "legwear": pick("tall_boots", "trousers"), "collar": pick("high_collar", chance=0.2),
            "bracer": pick("cuff", chance=0.4)},
            {"shirt": "cloth", "pants": "dark", "hat_col": "hat", "leather": "leather", "boots": "leather"},
            hands={"r": pick("pistol", "rifle", "lantern", "bottle", chance=0.7)},
            worn={"hip_r": pick("pistol", chance=0.7)}, skirt=0.08),
        "townsfolk": role(MALE + FEMALE + ["elder"], {
            "helmet": pick("bowler", "top_hat", "flat_cap", chance=0.6), "hair": pick("swept", "crop", "bob", "balding"),
            "facial_hair": pick("chinstrap", "bushy_mustache", "goatee", chance=0.5),
            "coat": pick({"kind": "buttons", "n": 4, "lapels": True}, "vest", "apron"), "legwear": "trousers"},
            {"shirt": "cloth", "pants": "dark", "hat_col": "dark", "apron": "light"},
            hands={"r": pick("book", "bottle", "broom", "bucket", "lantern", chance=0.6)}, skirt=0.14),
    },
}

# ------------------------------------------------------------------ Victorian
ERAS["victorian"] = {
    "name": "Victorian",
    "skin": ["light", "medium"], "hair_tone": ["dark", "brown", "fair", "grey"],
    "palette": {"cloth": ["#2A2424", "#3E4A6E", "#4A3A2E", "#5E3A4A", "#3E5A3A"], "light": ["#E6DCC6", "#EFE6D2"],
                "dark": ["#2A2424", "#3A3630"], "trim": ["#C9A54E", "#E6DCC6"]},
    "roles": {
        "gentleman": role(["average", "slim", "heavy", "tall", "elder"], {
            "helmet": pick("top_hat", "bowler"), "hair": pick("swept", "crop", "balding"),
            "facial_hair": pick("chinstrap", "curled_mustache", "bushy_mustache", "full_beard", chance=0.7),
            "coat": {"kind": "buttons", "n": 5, "lapels": True}, "collar": "high_collar", "legwear": "trousers"},
            {"shirt": "cloth", "pants": "dark", "hat_col": "dark", "trim": "trim"},
            hands={"r": pick("book", "telescope", "lantern", chance=0.4)}, skirt=0.26),
        "lady": role(FEMALE, {
            "hair": pick("bob", "swept", "curly"), "hair_back": pick("bun", "braid"),
            "helmet": pick("bowler", "straw_hat", chance=0.3), "coat": {"kind": "buttons", "n": 6},
            "collar": "high_collar", "shoulder": pick("puff", chance=0.6), "waist": "sash_knot",
            "legwear": "trousers"},
            {"shirt": "cloth", "pants": "cloth", "sash": "trim", "hat_col": "light"},
            hands={"r": pick("book", "cup", "basket", chance=0.5)}, skirt=0.46),
        "worker": role(MALE + ["elder"], {
            "helmet": pick("flat_cap", "beanie"), "hair": SHORT_HAIR, "facial_hair": BEARDS,
            "coat": pick("vest", "apron", "plain"), "legwear": pick("trousers", "puttees"),
            "bracer": pick("bare_forearm", chance=0.5)},
            {"shirt": "light", "pants": "dark", "hat_col": "dark", "apron": "light"},
            hands={"r": pick("shovel", "hammer", "pickaxe", "bucket", "lantern")}, skirt=0.1),
    },
}

# ------------------------------------------------------------------ WW1
ERAS["ww1"] = {
    "name": "First World War",
    "skin": ["light", "medium", "tan", "brown"], "hair_tone": ["dark", "brown", "fair"],
    "palette": {"khaki": ["#9C9273", "#8A8264", "#A59C7C"], "field_grey": ["#7A7E6E", "#6E7262"],
                "horizon": ["#7E8EA2", "#8C9AAC"], "dark": ["#5E5C45", "#4B3A2C"], "web": ["#5D5C47", "#77705A"],
                "steel": ["#5E5D45", "#6A6E62"], "leather": ["#7A5D42"]},
    "roles": {
        "tommy": role(MALE, {
            "helmet": pick({"kind": "pot_helm"}, "flat_cap", "kepi", w=[4, 1, 1]), "hair": "crop",
            "facial_hair": pick("bushy_mustache", "stubble", chance=0.4),
            "coat": {"kind": "buttons", "n": 4}, "armour": "cross_belt", "waist": "belt_buckle",
            "legwear": "puttees", "back": pick("pack", chance=0.7)},
            {"shirt": "khaki", "pants": "khaki", "puttee": "web", "hat_col": "steel", "leather": "leather"},
            hands={"r": pick("rifle_bayonet", "rifle", "shovel", "pistol", w=[4, 3, 1, 1])},
            worn={"hip_l": pick("canteen", chance=0.5)}, skirt=0.1),
        "german": role(MALE, {
            "helmet": pick({"kind": "pot_helm"}, "kepi", w=[3, 1]), "hair": "crop",
            "facial_hair": pick("bushy_mustache", "curled_mustache", chance=0.4),
            "coat": {"kind": "buttons", "n": 6}, "armour": "cross_belt", "waist": "belt_buckle",
            "legwear": "tall_boots", "back": pick("pack", chance=0.6)},
            {"shirt": "field_grey", "pants": "field_grey", "hat_col": "steel", "boots": "dark", "leather": "leather"},
            hands={"r": pick("rifle_bayonet", "rifle")}, skirt=0.12),
        "poilu": role(MALE, {
            "helmet": {"kind": "pot_helm"}, "hair": "crop", "facial_hair": pick("bushy_mustache", "full_beard", "stubble"),
            "coat": {"kind": "buttons", "n": 6}, "armour": "cross_belt", "legwear": "puttees",
            "back": pick("pack", chance=0.6)},
            {"shirt": "horizon", "pants": "horizon", "puttee": "horizon", "hat_col": "horizon", "leather": "leather"},
            hands={"r": "rifle_bayonet"}, skirt=0.22),
    },
}
# ------------------------------------------------------------------ batch 2: ancient Egypt
ERAS["egypt"] = {
    "name": "Ancient Egypt",
    "skin": ["tan", "brown", "medium"], "hair_tone": ["dark"],
    "palette": {"linen": ["#EFE6D2", "#E6DCC6", "#F4EEDD"], "gold": ["#D2A93E", "#C99A3B"],
                "blue": ["#2E5A9E", "#3A6AAE"], "dark": ["#3A2A20", "#2A1E18"], "leather": ["#8A6A48", "#7A5D42"],
                "metal": ["#B87A3E", "#C9A54E"]},
    "roles": {
        "pharaoh": role(["average", "tall", "slim"], {
            "helmet": {"kind": "nemes"}, "hair": "shaved", "collar": "high_collar",
            "coat": {"kind": "robe_trim"}, "waist": "sash_knot", "legwear": "sandals", "bracer": "leather"},
            {"shirt": "linen", "trim": "gold", "sash": "blue", "pants": "linen", "hat_col": "gold", "leather": "gold"},
            hands={"r": pick("staff", "khopesh", "scroll")}, skirt=0.24),
        "soldier": role(MALE, {
            "helmet": pick("headscarf", chance=0.5), "hair": pick("crop", "shaved"),
            "armour": pick("scale_vest", "cross_belt", chance=0.6), "coat": "plain", "waist": "belt_buckle",
            "legwear": "sandals", "bracer": "leather"},
            {"shirt": "linen", "pants": "linen", "hat_col": "linen", "wrap": "linen", "leather": "leather", "steel": "metal"},
            hands={"r": pick("khopesh", "spear_leaf", "bow_recurve", "axe_battle"), "l": pick("dhal", chance=0.5)},
            skirt=0.14),
        "worker": role(MALE + ["child", "elder"], {
            "helmet": pick("headscarf", chance=0.3), "hair": pick("crop", "shaved", "short"), "coat": "plain",
            "waist": "rope_belt", "legwear": pick("sandals", "bare"), "bracer": pick("bare_forearm", chance=0.6)},
            {"shirt": "linen", "pants": "linen", "hat_col": "linen", "wrap": "linen"},
            hands={"r": pick("amphora", "basket", "hammer", "shovel", "bowl", "gourd")}, skirt=0.14),
        "priest": role(["average", "heavy", "elder"], {
            "hair": "shaved", "coat": {"kind": "robe_trim", "wrap": True}, "collar": "high_collar",
            "waist": "sash_knot", "legwear": "sandals"},
            {"shirt": "linen", "trim": "gold", "sash": "gold", "pants": "linen"},
            hands={"r": pick("scroll", "oil_lamp", "prayer_beads", "staff")}, skirt=0.4),
        "noblewoman": role(FEMALE, {
            "hair": pick("long", "bob"), "helmet": pick("crown", chance=0.3), "collar": "high_collar",
            "coat": {"kind": "robe_trim"}, "waist": "sash_knot", "legwear": "sandals"},
            {"shirt": "linen", "trim": "gold", "sash": "blue", "pants": "linen", "hat_col": "gold"},
            hands={"r": pick("cup", "bowl", chance=0.4)}, skirt=0.45),
    },
}

# ------------------------------------------------------------------ batch 2: ancient Greece
ERAS["greek"] = {
    "name": "Ancient Greece",
    "skin": ["light", "medium", "tan"], "hair_tone": ["dark", "brown"],
    "palette": {"cloth": ["#A8302A", "#2E5A9E", "#8E2B26"], "light": ["#EFE6D2", "#E6DCC6"],
                "bronze": ["#C08A3E", "#B87A3E", "#C99A4E"], "leather": ["#7A5D42", "#8A6A48"], "dark": ["#4B3A2C"],
                "plume": ["#A8302A", "#2A2424", "#E6DCC6"]},
    "roles": {
        "hoplite": role(["muscular", "average", "tall"], {
            "helmet": {"kind": "corinthian"}, "hair": "short", "facial_hair": pick("full_beard", "short_beard"),
            "armour": pick({"kind": "breastplate", "muscle": True}, "breastplate"), "coat": "plain",
            "waist": "belt_buckle", "legwear": pick("greaves", "sandals"), "back": pick("cape", chance=0.4)},
            {"shirt": "cloth", "pants": "cloth", "steel": "bronze", "brass": "bronze", "plume": "plume",
             "hat_col": "bronze", "leather": "leather", "cloak": "cloth"},
            hands={"r": pick("spear_leaf", "xiphos", w=[3, 1]), "l": "shield_round"}, skirt=0.12),
        "philosopher": role(["elder", "average", "heavy"], {
            "hair": pick("balding", "curly", "short"), "facial_hair": pick("long_beard", "full_beard"),
            "coat": {"kind": "robe_trim", "wrap": True}, "legwear": "sandals"},
            {"shirt": "light", "trim": "cloth", "pants": "light"}, hands={"r": pick("scroll", "staff", "book")},
            skirt=0.4),
        "citizen": role(MALE + FEMALE + ["child"], {
            "hair": pick("curly", "short", "bob", "long"), "helmet": pick("wreath", chance=0.15),
            "facial_hair": pick("short_beard", "stubble", chance=0.4), "coat": pick("plain", "robe_trim"),
            "waist": pick("rope_belt", "sash_knot"), "legwear": "sandals"},
            {"shirt": "cloth", "pants": "light", "trim": "light", "sash": "light"},
            hands={"r": pick("amphora", "cup", "bowl", "basket", chance=0.5)}, skirt=0.3),
    },
}

# ------------------------------------------------------------------ batch 2: Arabia
ERAS["arabia"] = {
    "name": "Arabian desert",
    "skin": ["tan", "medium", "brown"], "hair_tone": ["dark"],
    "palette": {"white": ["#EFE9DC", "#E6DCC6"], "sand": ["#C8AE80", "#B89A6E", "#D4BC90"],
                "red": ["#A8302A", "#B84030"], "dark": ["#3A2A20", "#2A2424"], "leather": ["#7A5D42"],
                "metal": ["#B5BBC0", "#C9A54E"]},
    "roles": {
        "bedouin": role(MALE + ["elder"], {
            "helmet": {"kind": "keffiyeh"}, "hair": "short",
            "facial_hair": pick("full_beard", "short_beard", "goatee"), "coat": {"kind": "robe_trim", "wrap": True},
            "waist": pick("sash_knot", "belt_buckle"), "legwear": "sandals"},
            {"shirt": "white", "trim": "sand", "sash": "red", "pants": "white", "hat_col": "red", "leather": "leather"},
            hands={"r": pick("scimitar", "staff", "musket", "waterskin", "spear_simple")},
            worn={"hip_l": pick("dagger", "waterskin", chance=0.6)}, skirt=0.45),
        "merchant": role(["average", "heavy", "elder"], {
            "helmet": pick("turban", "keffiyeh"), "hair": "short", "facial_hair": pick("full_beard", "long_beard"),
            "coat": {"kind": "robe_trim"}, "waist": "sash_knot", "legwear": "sandals"},
            {"shirt": "sand", "trim": "red", "sash": "red", "pants": "sand", "hat_col": "white"},
            hands={"r": pick("coin_pouch", "oil_lamp", "basket", "prayer_beads", "scroll")}, skirt=0.42),
    },
}


# ------------------------------------------------------------------ WW2
ERAS["ww2"] = {
    "name": "Second World War",
    "skin": ["light", "medium", "tan", "brown", "dark"], "hair_tone": ["dark", "brown", "fair"],
    "palette": {"olive": ["#6E7048", "#7A7A52"], "khaki": ["#A59C7C", "#9C9273"], "field_grey": ["#6E7262"],
                "steel": ["#5E6448", "#6A6E62"], "leather": ["#5A3E2A"], "dark": ["#3A3630"]},
    "roles": {
        "gi": role(MALE, {
            "helmet": {"kind": "pot_helm"}, "hair": "crop", "facial_hair": pick("stubble", chance=0.4),
            "coat": {"kind": "buttons", "n": 4}, "armour": pick("cross_belt", chance=0.6), "waist": "belt_buckle",
            "legwear": pick("puttees", "tall_boots"), "back": pick("pack", chance=0.6)},
            {"shirt": "olive", "pants": "olive", "puttee": "khaki", "hat_col": "steel", "boots": "leather"},
            hands={"r": pick("rifle", "rifle_bayonet", "pistol")}, worn={"hip_l": pick("canteen", chance=0.6)},
            skirt=0.08),
        "british": role(MALE, {
            "helmet": pick({"kind": "combat_helmet", "flare": True}, "beret", w=[3, 1]), "hair": "crop",
            "facial_hair": pick("bushy_mustache", "stubble", chance=0.35),
            "coat": {"kind": "buttons", "n": 4}, "armour": "cross_belt", "waist": "belt_buckle",
            "legwear": "puttees", "back": pick("pack", chance=0.6)},
            {"shirt": "khaki", "pants": "khaki", "puttee": "khaki", "hat_col": "steel", "steel": "steel",
             "leather": "leather"},
            hands={"r": pick("rifle", "rifle_bayonet", "smg", "binoculars", w=[3, 2, 2, 1])},
            worn={"hip_l": pick("canteen", "grenade", chance=0.5)}, skirt=0.08),
        "german": role(MALE, {
            "helmet": pick({"kind": "combat_helmet"}, "peaked_cap", w=[3, 1]), "hair": "crop",
            "coat": {"kind": "buttons", "n": 5}, "armour": pick("cross_belt", chance=0.7), "waist": "belt_buckle",
            "legwear": "tall_boots", "back": pick("pack", chance=0.5)},
            {"shirt": "field_grey", "pants": "field_grey", "hat_col": "field_grey", "steel": "steel",
             "boots": "dark", "leather": "leather"},
            hands={"r": pick("rifle", "smg", "stick_grenade", "machine_gun", w=[3, 2, 1, 1])}, skirt=0.1),
        "officer": role(["average", "tall", "slim"], {
            "helmet": {"kind": "peaked_cap"}, "hair": pick("crop", "swept"),
            "facial_hair": pick("bushy_mustache", chance=0.3), "coat": {"kind": "buttons", "n": 4},
            "armour": "cross_belt", "waist": "belt_buckle", "legwear": "riding_boots"},
            {"shirt": "olive", "pants": "khaki", "hat_col": "olive", "boots": "leather", "leather": "leather"},
            hands={"r": pick("pistol", "binoculars", "map", "radio")}, skirt=0.08),
    },
}

# ------------------------------------------------------------------ batch 3: Aztec (Mexica)
ERAS["aztec"] = {
    "name": "Aztec empire (1400s to 1500s)",
    "skin": ["tan", "brown", "medium"], "hair_tone": ["dark"],
    "palette": {"cotton": ["#EFE6D2", "#E6DCC6"], "red": ["#A8302A", "#B84030"], "teal": ["#2E8A82", "#3A7A8E"],
                "gold": ["#D2A93E", "#C99A3B"], "jaguar": ["#D8AA5C", "#C99A4E"], "dark": ["#2A2424"],
                "leather": ["#7A5D42", "#8A6A48"]},
    "roles": {
        "eagle_warrior": role(["muscular", "average", "tall"], {
            "helmet": {"kind": "feather_crown"}, "hair": "short", "armour": pick("lamellar", chance=0.3),
            "coat": {"kind": "quilted"}, "waist": "sash_knot", "legwear": "sandals", "bracer": "cuff",
            "shoulder": pick("cloth_wrap", chance=0.4)},
            {"shirt": "cotton", "pants": "cotton", "sash": "red", "trim": "teal", "leather": "leather",
             "steel": "gold"},
            hands={"r": pick("macuahuitl", "atlatl_dart", "spear_leaf", w=[3, 1, 1]), "l": pick("buckler", "dhal")},
            skirt=0.16, note="quilted cotton armour (ichcahuipilli), obsidian club"),
        "priest": role(["average", "heavy", "elder"], {
            "helmet": pick({"kind": "feather_crown"}, chance=0.5), "hair": pick("long", "topknot"),
            "coat": {"kind": "robe_trim", "wrap": True}, "waist": "sash_knot", "legwear": "sandals"},
            {"shirt": "dark", "trim": "red", "sash": "gold", "pants": "dark"},
            hands={"r": pick("staff", "oil_lamp", "scroll", "hand_drum")}, skirt=0.4),
        "farmer": role(MALE + FEMALE + ["child", "elder"], {
            "hair": pick("short", "crop", "long", "bob"), "coat": pick("plain", "sash_diag"),
            "waist": "rope_belt", "legwear": pick("sandals", "bare")},
            {"shirt": "cotton", "pants": "cotton", "sash": "teal"},
            hands={"r": pick("basket", "gourd", "pickaxe", "sack", "bowl")}, skirt=0.2),
    },
}

# ------------------------------------------------------------------ batch 3: imperial China
ERAS["china"] = {
    "name": "Imperial China (Han to Ming)",
    "skin": ["light", "medium", "tan"], "hair_tone": ["dark"],
    "palette": {"red": ["#A8302A", "#8E2B26"], "black": ["#2A2424", "#3A3432"], "blue": ["#2E4A7E", "#3E5A8E"],
                "silk": ["#D8B45A", "#E6CC8A"], "hemp": ["#B8A888", "#A89878", "#C8B898"],
                "steel": ["#8A8E92", "#7C8186"], "jade": ["#4E8A6A", "#3E7A5A"], "leather": ["#6B4A2E"]},
    "roles": {
        "soldier": role(MALE, {
            "helmet": pick("headscarf", {"kind": "spangenhelm"}, w=[2, 1]), "hair": pick("topknot", "short"),
            "facial_hair": pick("goatee", "curled_mustache", chance=0.4), "armour": "lamellar", "coat": "plain",
            "waist": "sash_knot", "legwear": pick("tall_boots", "riding_boots"), "bracer": "leather"},
            {"shirt": "red", "pants": "black", "sash": "black", "hat_col": "red", "wrap": "red", "steel": "steel",
             "leather": "leather"},
            hands={"r": pick("dao", "guandao", "spear_simple", "crossbow", w=[3, 2, 2, 1])}, skirt=0.2),
        "general": role(["muscular", "heavy", "tall"], {
            "helmet": {"kind": "spangenhelm"}, "hair": "topknot", "facial_hair": pick("long_beard", "full_beard"),
            "armour": "lamellar", "coat": {"kind": "robe_trim"}, "shoulder": "plate_pauldron", "waist": "belt_buckle",
            "legwear": "tall_boots", "back": pick("cape", chance=0.6)},
            {"shirt": "red", "trim": "silk", "pants": "black", "steel": "silk", "cloak": "red", "leather": "leather"},
            hands={"r": pick("guandao", "dao", "flag")}, skirt=0.3),
        "scholar": role(["slim", "average", "elder"], {
            "helmet": {"kind": "futou"}, "hair": "topknot", "facial_hair": pick("long_beard", "goatee", "curled_mustache"),
            "coat": {"kind": "robe_trim", "wrap": True}, "waist": "sash_knot", "legwear": "trousers"},
            {"shirt": "blue", "trim": "black", "sash": "silk", "pants": "blue", "hat_col": "black"},
            hands={"r": pick("scroll", "hand_fan", "book", "quill")}, skirt=0.45),
        "peasant": role(MALE + FEMALE + ["child", "elder"], {
            "helmet": pick("coolie_hat", chance=0.6), "hair": pick("topknot", "short", "long"),
            "hair_back": pick("bun", "braid", chance=0.3),
            "coat": pick("plain", "sash_diag"), "waist": "rope_belt", "legwear": pick("trousers", "bare")},
            {"shirt": "hemp", "pants": "hemp", "hat_col": "hemp", "sash": "jade"},
            hands={"r": pick("sickle", "basket", "bucket", "teapot", "fishing_rod", "hand_fan")}, skirt=0.1),
    },
}

# ------------------------------------------------------------------ batch 3: Achaemenid Persia
ERAS["persia"] = {
    "name": "Ancient Persia (Achaemenid)",
    "skin": ["medium", "tan", "light"], "hair_tone": ["dark"],
    "palette": {"purple": ["#5A2E6E", "#4E2A5E"], "saffron": ["#D8A040", "#C98E3A"], "white": ["#EFE9DC"],
                "blue": ["#2E4A8E", "#3A5A9E"], "gold": ["#D2A93E", "#E0B84A"], "leather": ["#7A5D42"],
                "bronze": ["#B9853F", "#C08A3E"]},
    "roles": {
        "immortal": role(["muscular", "average", "tall"], {
            "helmet": pick("headscarf", "turban"), "hair": "short", "facial_hair": pick("full_beard", "long_beard"),
            "armour": pick("scale_vest", chance=0.6), "coat": {"kind": "robe_trim"}, "waist": "sash_knot",
            "legwear": "trousers", "back": pick("quiver", chance=0.4)},
            {"shirt": "saffron", "trim": "blue", "sash": "blue", "pants": "purple", "hat_col": "white",
             "wrap": "white", "steel": "bronze", "leather": "leather"},
            hands={"r": pick("spear_leaf", "bow_recurve", w=[3, 1]), "l": pick("dhal", chance=0.5)},
            worn={"hip_l": "akinakes"}, skirt=0.3),
        "king": role(["average", "tall", "heavy"], {
            "helmet": {"kind": "tall_crown"}, "hair": "long", "facial_hair": "long_beard",
            "coat": {"kind": "robe_trim", "wrap": True}, "collar": "high_collar", "waist": "sash_knot",
            "legwear": "sandals", "back": "cape"},
            {"shirt": "purple", "trim": "gold", "sash": "gold", "pants": "purple", "cloak": "purple", "brass": "gold"},
            hands={"r": pick("staff", "scroll")}, skirt=0.5),
        "archer": role(MALE, {
            "helmet": pick("turban", "headscarf"), "hair": "short", "facial_hair": pick("full_beard", "short_beard"),
            "coat": "plain", "waist": "belt_buckle", "legwear": "trousers", "back": "quiver"},
            {"shirt": "blue", "pants": "saffron", "hat_col": "white", "wrap": "white", "leather": "leather"},
            hands={"r": pick("bow_recurve", "sling")}, worn={"hip_l": "akinakes"}, skirt=0.16),
    },
}

# ------------------------------------------------------------------ modern
ERAS["modern"] = {
    "name": "Modern day",
    "skin": ["light", "medium", "tan", "brown", "dark"], "hair_tone": ["dark", "brown", "fair", "red", "grey"],
    "palette": {"cloth": ["#3E4A6E", "#8E2B26", "#3E6A42", "#C99A3B", "#5B6E8C", "#2A2424", "#D8CFB8"],
                "denim": ["#3E4A6E", "#4A5A7E", "#2E3A5A"],
                "camo": ["#5E6340", "#686446", "#545A3C"], "gear": ["#4E4C3A", "#5A5440", "#3E4236"], "navy": ["#26324A", "#2E3A5A"], "light": ["#EFE6D2", "#E6DCC6"], "dark": ["#2A2424"],
                "white": ["#F2EFE8", "#E8EEF0"], "scrubs": ["#4E8A9E", "#5A7AA8", "#4E8A6A"],
                "hivis": ["#E8C82E", "#E0782A"], "hard": ["#E8B82E", "#F2EFE8", "#E0782A"], "fire": ["#2A2A2C", "#3A3632"],
                "firehat": ["#B3322B", "#E8B82E", "#2A2A2C"]},
    "roles": {
        "civilian": role(MALE + FEMALE + ["elder", "youth", "child"], {
            "helmet": pick("beanie", "flat_cap", chance=0.25),
            "hair": pick("crop", "short", "swept", "curly", "afro", "bob", "long", "spiky", "fringe", "balding"),
            "hair_back": pick("ponytail", "bun", chance=0.2),
            "facial_hair": pick("stubble", "short_beard", "goatee", chance=0.35),
            "coat": pick("plain", "stripes", {"kind": "buttons", "n": 4}, "vest"), "legwear": "trousers",
            "collar": pick("high_collar", chance=0.15)},
            {"shirt": "cloth", "pants": "denim", "hat_col": "cloth"},
            hands={"r": pick("book", "cup", "bottle", "bucket", "broom", "map", "phone", "camera", chance=0.45)},
            skirt=0.06),
        "soldier": role(MALE + FEMALE, {
            "helmet": pick({"kind": "combat_helmet"}, "beret", "beanie", w=[4, 1, 1]), "hair": "crop",
            "hair_back": pick("bun", chance=0.15), "facial_hair": pick("stubble", chance=0.3),
            "armour": "plate_carrier", "coat": "plain", "waist": "belt_buckle", "legwear": "tall_boots",
            "back": pick("pack", chance=0.6)},
            {"shirt": "camo", "pants": "camo", "hat_col": "camo", "steel": "gear", "boots": "dark"},
            hands={"r": pick("assault_rifle", "smg", "machine_gun", "rocket_launcher", "radio", w=[5, 2, 1, 1, 1])},
            worn={"hip_l": pick("grenade", "flashlight", chance=0.5)}, skirt=0.06, hair=["dark", "brown", "fair"]),
        "police": role(MALE + FEMALE, {
            "helmet": pick({"kind": "peaked_cap"}, chance=0.7), "hair": pick("crop", "short", "bob"),
            "hair_back": pick("bun", chance=0.2), "coat": {"kind": "buttons", "n": 5}, "waist": "belt_buckle",
            "legwear": "trousers"},
            {"shirt": "navy", "pants": "navy", "hat_col": "navy", "boots": "dark"},
            hands={"r": pick("flashlight", "radio", "pistol", chance=0.6)}, skirt=0.06),
        "doctor": role(MALE + FEMALE + ["elder"], {
            "hair": pick("short", "swept", "bob", "crop", "balding", "curly"), "hair_back": pick("bun", "ponytail", chance=0.3),
            "facial_hair": pick("short_beard", "stubble", chance=0.25), "coat": {"kind": "buttons", "n": 4},
            "collar": "high_collar", "legwear": "trousers"},
            {"shirt": "white", "pants": "scrubs"},
            hands={"r": pick("clipboard", "briefcase", "phone", chance=0.6)}, skirt=0.24),
        "firefighter": role(MALE + FEMALE, {
            "helmet": {"kind": "fire_helmet"}, "hair": "crop", "coat": "stripes", "waist": "belt_buckle",
            "legwear": "tall_boots", "back": pick("pack", chance=0.3)},
            {"shirt": "fire", "pants": "fire", "hat_col": "firehat", "boots": "dark", "cloth2": "hivis"},
            hands={"r": pick("fire_extinguisher", "axe_wood", "flashlight", "megaphone")}, skirt=0.12),
        "builder": role(MALE + FEMALE, {
            "helmet": {"kind": "hard_hat"}, "hair": pick("crop", "short"),
            "facial_hair": pick("stubble", "short_beard", "bushy_mustache", chance=0.4), "coat": "vest",
            "waist": "belt_buckle", "legwear": "tall_boots"},
            {"shirt": "cloth", "pants": "denim", "hat_col": "hard", "boots": "dark", "cloth2": "hivis"},
            hands={"r": pick("hammer", "shovel", "pickaxe", "bucket", "clipboard")}, skirt=0.06),
        "reporter": role(MALE + FEMALE, {
            "helmet": pick("flat_cap", chance=0.2), "hair": pick("short", "swept", "bob", "long", "curly"),
            "hair_back": pick("ponytail", chance=0.2), "coat": pick("vest", "plain"), "legwear": "trousers"},
            {"shirt": "cloth", "pants": "denim", "hat_col": "cloth"},
            hands={"r": pick("camera", "phone", "book")}, worn={"hip_l": pick("satchel", chance=0.4)}, skirt=0.06),
    },
}


def main():
    for folder, data in (("bodies", BODIES), ("eras", ERAS)):
        d = os.path.join(LIB, folder)
        os.makedirs(d, exist_ok=True)
        for name, v in data.items():
            v = dict(v)
            if folder == "bodies":
                v["skeleton"] = "biped"
            with open(os.path.join(d, name + ".json"), "w") as f:
                json.dump(v, f, indent=1)
    with open(os.path.join(LIB, "eras", "_tones.json"), "w") as f:
        json.dump({"skin": SKIN, "hair": HAIR}, f, indent=1)
    print(len(BODIES), "bodies,", len(ERAS), "eras,", sum(len(e["roles"]) for e in ERAS.values()), "roles")


if __name__ == "__main__":
    main()
