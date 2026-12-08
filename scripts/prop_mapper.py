#!/home/azureuser/yt-studio/.venv/bin/python
"""Prop Mapper & Auto-Prop Generator for ~/yt-studio.

Given a script markdown file and a word-timestamp vo.json:
1. Extracts drawable noun phrases (prioritizing *marked* nouns and concrete nouns) and aligns each
   to its exact wordIndex & start time in vo.json.
2. Scores each noun phrase against assets/library/props.json (id, nouns, tags, stems, synonyms).
3. If no existing prop fits (score < threshold), generates the missing prop in the house Style Bible
   (#221B24 Espresso Ink, 4px/3px rounded strokes, flat cel-shadow + highlight stripe), appends it to
   remotion/src/kit/props/generated_props.tsx and assets/library/props.json, and renders a check sheet
   to out/props_generated_check.png!
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = PROJECT / "assets" / "library" / "props.json"
GEN_TSX_PATH = PROJECT / "remotion" / "src" / "kit" / "props" / "generated_props.tsx"
CHECK_SHEET_OUT = PROJECT / "out" / "props_generated_check.png"

STOPWORDS = {
    "a", "an", "the", "in", "on", "at", "by", "to", "for", "of", "with", "and", "or", "but",
    "this", "that", "these", "those", "every", "all", "one", "two", "three", "built", "crossed",
    "lit", "sparked", "unlocked", "guarded", "into", "from", "over", "under", "deep", "down",
    "up", "out", "is", "are", "was", "were", "be", "has", "have", "it", "they", "we", "you",
    "rome", "greece", "egypt", "empire", "castle", "dunes", "idea", "ideas", "still", "more",
    "fast", "strong", "ancient", "modern", "how", "why", "what", "when", "where", "who",
    "can", "crumble", "yet", "nearly", "thousand", "later", "look", "massive", "zero",
    "centuries", "scientists", "saw", "tiny", "white", "chunks", "inside", "blamed", "sloppy",
    "mixing", "bad", "then", "team", "overturned", "myth", "found", "romans", "likely", "used",
    "hot", "mix", "dry", "volcanic", "intense", "trapped", "reactive", "pockets", "right",
    "so", "forms", "rush", "researchers", "believe", "dissolves", "forming", "fresh", "seals",
    "shut", "lab", "tests", "method", "healed", "half", "gap", "using", "just", "instead",
    "breaking", "turned", "its", "own", "stands", "roman", "romes", "mit", "2023",
}

# Lightweight synonyms to bridge natural speech nouns to existing prop library IDs
SYNONYMS: dict[str, list[str]] = {
    "bolt": ["lightning", "lightning_bolt"],
    "lightning": ["lightning_bolt"],
    "gold": ["gold_coin", "coin"],
    "coins": ["gold_coin", "coin"],
    "ship": ["trireme_ship", "boat"],
    "waves": ["ocean_wave", "wave"],
    "wave": ["ocean_wave"],
    "palm": ["palm_tree"],
    "trees": ["oak_tree", "pine_tree", "palm_tree"],
    "rock": ["boulder_rock"],
    "rocks": ["boulder_rock"],
    "crystals": ["crystal_cluster", "crystal"],
    "columns": ["roman_column", "column"],
    "scrolls": ["parchment_scroll", "scroll"],
    "shields": ["tower_shield", "shield"],
    "swords": ["gladius_sword", "sword"],
    "lanterns": ["oil_lantern", "lantern"],
    "crowns": ["royal_crown", "crown"],
    "flasks": ["erlenmeyer_flask", "flask"],
    "fossils": ["fossil_ammonite", "fossil"],
    "dna": ["dna_helix"],
    "volcano": ["mini_volcano"],
    "lightbulb": ["lightbulb"],
    "bulb": ["lightbulb"],
    "decades": ["hourglass"],
    "years": ["hourglass"],
    "time": ["hourglass"],
    "fire": ["campfire"],
    "heat": ["thermometer"],
    "rain": ["storm_cloud"],
    "ash": ["mini_volcano"],
    "pantheon": ["pantheon_dome"],
    "dome": ["pantheon_dome"],
    "steel": ["steel_rebar"],
    "rebar": ["steel_rebar"],
    "lime": ["lime_clast"],
    "quicklime": ["lime_clast"],
    "wall": ["roman_wall"],
    "water": ["water_drop"],
    "crack": ["cracked_concrete"],
    "calcium": ["calcite_crystal"],
    "calcite": ["calcite_crystal"],
    "millimeter": ["caliper_gauge"],
}

# House-style SVG templates for common missing nouns (Style Bible: #221B24 ink, 4px/3px, cel-shadow + highlight!)
HOUSE_STYLE_TEMPLATES: dict[str, dict] = {
    "concrete": {
        "label": "Roman Concrete Block",
        "category": "history",
        "tags": ["rome", "concrete", "building", "construction"],
        "nouns": ["concrete", "cement", "block", "mortar"],
        "size": 0.34,
        "anchor": "bottom",
        "idle": ["pulse", "wobble"],
        "enter": ["drop-bounce", "pop", "slide-in"],
        "svg": """(
    <g>
      {/* Isometric stone-concrete slab with Style Bible cel-shading */}
      <polygon points="-54,-18 0,-44 54,-18 0,8" fill={S.cream} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <polygon points="-54,-18 0,8 0,52 -54,26" fill={S.sand} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <polygon points="0,8 54,-18 54,26 0,52" fill={S.sandShadow} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      {/* Reactive white lime clasts & healing crack highlight */}
      <circle cx={-26} cy={12} r={6} fill={S.white} stroke={S.ink} strokeWidth={2.5} />
      <circle cx={-12} cy={30} r={4.5} fill={S.white} stroke={S.ink} strokeWidth={2.5} />
      <circle cx={24} cy={14} r={5.5} fill={S.cream} stroke={S.ink} strokeWidth={2.5} />
      <path d="M -14 -24 L -4 -8 L 8 -14 L 18 0" fill="none" stroke={S.tealSlate} strokeWidth={3.5} strokeLinecap="round" strokeLinejoin="round" />
      <line x1={-38} y1={-16} x2={-8} y2={-30} stroke={S.white} strokeWidth={4} strokeLinecap="round" opacity={0.7} />
    </g>
  )""",
    },
    "bridge": {
        "label": "Stone Arch Bridge",
        "category": "vehicles_buildings",
        "tags": ["bridge", "arch", "rome", "architecture", "river", "road"],
        "nouns": ["bridge", "viaduct", "aqueduct", "arch", "crossing"],
        "size": 0.56,
        "anchor": "bottom",
        "idle": ["pulse", "bob"],
        "enter": ["slide-in", "drop-bounce", "pop"],
        "svg": """(
    <g>
      {/* Sparkling teal river beneath arches */}
      <rect x={-64} y={32} width={128} height={24} rx={8} fill={S.tealSlate} stroke={S.ink} strokeWidth={K.prop} />
      <line x1={-46} y1={44} x2={-16} y2={44} stroke={S.cream} strokeWidth={3.5} strokeLinecap="round" opacity={0.75} />
      <line x1={12} y1={44} x2={44} y2={44} stroke={S.cream} strokeWidth={3.5} strokeLinecap="round" opacity={0.75} />
      {/* Twin-arch sandstone stone bridge */}
      <path
        d="M -64 40 L -64 -16 Q 0 -34 64 -16 L 64 40 L 42 40 L 42 18 A 14 16 0 0 0 14 18 L 14 40 L -14 40 L -14 18 A 14 16 0 0 0 -42 18 L -42 40 Z"
        fill={S.sand}
        stroke={S.ink}
        strokeWidth={K.prop}
        strokeLinejoin="round"
      />
      <path d="M 14 -24 Q 40 -22 64 -16 L 64 40 L 42 40 L 42 16 A 14 16 0 0 0 14 16 Z" fill={S.sandShadow} />
      {/* Parapet top rail & keystone accents */}
      <path d="M -66 -16 Q 0 -34 66 -16 L 66 -4 Q 0 -22 -66 -4 Z" fill={S.terracotta} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <rect x={-32} y={-8} width={8} height={10} rx={2} fill={S.saffron} stroke={S.ink} strokeWidth={2.5} />
      <rect x={24} y={-8} width={8} height={10} rx={2} fill={S.saffron} stroke={S.ink} strokeWidth={2.5} />
    </g>
  )""",
    },
    "clock": {
        "label": "Pocket Clock",
        "category": "tech_ui",
        "tags": ["time", "clock", "schedule", "watch", "history"],
        "nouns": ["clock", "watch", "time", "hour", "minute"],
        "size": 0.28,
        "anchor": "center",
        "idle": ["wobble", "pulse"],
        "enter": ["pop", "spin-in", "drop-bounce"],
        "svg": """(
    <g>
      <circle cx={0} cy={-54} r={10} fill="none" stroke={S.ink} strokeWidth={4.5} />
      <circle cx={0} cy={4} r={50} fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} />
      <circle cx={0} cy={4} r={39} fill={S.cream} stroke={S.ink} strokeWidth={K.prop} />
      <line x1={0} y1={4} x2={0} y2={-22} stroke={S.ink} strokeWidth={5} strokeLinecap="round" />
      <line x1={0} y1={4} x2={20} y2={14} stroke={S.terracotta} strokeWidth={4.5} strokeLinecap="round" />
      <circle cx={0} cy={4} r={6} fill={S.cobalt} stroke={S.ink} strokeWidth={3} />
    </g>
  )""",
    },
    "trophy": {
        "label": "Golden Trophy",
        "category": "tech_ui",
        "tags": ["award", "win", "success", "gold", "champion"],
        "nouns": ["trophy", "cup", "award", "prize", "medal"],
        "size": 0.34,
        "anchor": "bottom",
        "idle": ["bob", "pulse"],
        "enter": ["pop", "drop-bounce", "spin-in"],
        "svg": """(
    <g>
      <path d="M -32 -36 C -54 -36 -54 0 -24 4 M 32 -36 C 54 -36 54 0 24 4" fill="none" stroke={S.ink} strokeWidth={8} strokeLinecap="round" />
      <path d="M -32 -36 C -54 -36 -54 0 -24 4 M 32 -36 C 54 -36 54 0 24 4" fill="none" stroke={S.saffron} strokeWidth={3.5} strokeLinecap="round" />
      <path d="M -34 -46 L 34 -46 L 26 2 C 22 20 -22 20 -26 2 Z" fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 6 -46 L 34 -46 L 26 2 C 22 16 6 18 2 18 Z" fill={S.saffronShadow} />
      <rect x={-10} y={16} width={20} height={26} fill={S.saffronShadow} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={-32} y={40} width={64} height={18} rx={5} fill={S.terracotta} stroke={S.ink} strokeWidth={K.prop} />
      <line x1={-22} y1={-34} x2={-18} y2={-6} stroke={S.white} strokeWidth={4.5} strokeLinecap="round" opacity={0.65} />
    </g>
  )""",
    },
    "key": {
        "label": "Brass Key",
        "category": "tech_ui",
        "tags": ["unlock", "secret", "brass", "security"],
        "nouns": ["key", "unlock", "secret", "pass"],
        "size": 0.24,
        "anchor": "center",
        "idle": ["wobble", "spin"],
        "enter": ["spin-in", "pop", "slide-in"],
        "svg": """(
    <g transform="rotate(-35)">
      <circle cx={-32} cy={0} r={24} fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} />
      <circle cx={-32} cy={0} r={9} fill={S.cream} stroke={S.ink} strokeWidth={3.5} />
      <path d="M -8 -7 L 54 -7 L 54 7 L 42 7 L 42 20 L 28 20 L 28 7 L 18 7 L 18 16 L 8 16 L 8 7 L -8 7 Z" fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
    </g>
  )""",
    },
    "pantheon_dome": {
        "label": "Pantheon Dome",
        "category": "history",
        "tags": ["rome", "pantheon", "dome", "temple", "architecture"],
        "nouns": ["pantheon", "dome", "rotunda", "oculus"],
        "size": 0.56,
        "anchor": "bottom",
        "idle": ["pulse", "bob"],
        "enter": ["slide-in", "drop-bounce", "pop"],
        "svg": """(
    <g>
      {/* Stepped concrete dome with open oculus */}
      <path d="M -54 -6 C -54 -56 54 -56 54 -6 Z" fill={S.sand} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 8 -52 C 42 -44 54 -24 54 -6 L 10 -6 Z" fill={S.sandShadow} />
      <ellipse cx={0} cy={-48} rx={12} ry={5} fill={S.saffron} stroke={S.ink} strokeWidth={3} />
      {/* Portico pediment & 4 mini columns */}
      <polygon points="-58,-4 0,-28 58,-4" fill={S.terracotta} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <rect x={-52} y={-4} width={104} height={54} fill={S.cream} stroke={S.ink} strokeWidth={K.prop} />
      {[-36, -12, 12, 36].map((x) => (
        <rect key={x} x={x - 5} y={-2} width={10} height={50} fill={S.creamShadow} stroke={S.ink} strokeWidth={3} />
      ))}
      <rect x={-60} y={48} width={120} height={12} rx={4} fill={S.sandShadow} stroke={S.ink} strokeWidth={K.prop} />
    </g>
  )""",
    },
    "steel_rebar": {
        "label": "Rusted Steel Rebar",
        "category": "science",
        "tags": ["steel", "rebar", "rust", "metal", "modern"],
        "nouns": ["steel", "rebar", "iron", "rod", "bar"],
        "size": 0.34,
        "anchor": "center",
        "idle": ["wobble", "pulse"],
        "enter": ["spin-in", "slide-in", "pop"],
        "svg": """(
    <g transform="rotate(-32)">
      {/* Crossed steel rebar rods with rust spots */}
      <rect x={-60} y={-10} width={120} height={16} rx={6} fill={S.tealSlateShadow} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={-56} y={14} width={112} height={14} rx={5} transform="rotate(24 0 20)" fill={S.terracottaShadow} stroke={S.ink} strokeWidth={K.prop} />
      {[-40, -20, 0, 20, 40].map((x) => (
        <line key={x} x1={x} y1={-10} x2={x + 6} y2={6} stroke={S.ink} strokeWidth={3} />
      ))}
      {/* Red cancel badge highlighting "no steel" */}
      <circle cx={34} cy={-26} r={16} fill={S.terracotta} stroke={S.ink} strokeWidth={3.5} />
      <path d="M 26 -34 L 42 -18 M 42 -34 L 26 -18" stroke={S.cream} strokeWidth={4.5} strokeLinecap="round" />
    </g>
  )""",
    },
    "lime_clast": {
        "label": "Reactive Lime Clast",
        "category": "science",
        "tags": ["lime", "quicklime", "clast", "mineral", "roman", "chemistry"],
        "nouns": ["lime", "quicklime", "clast", "clasts", "nodule"],
        "size": 0.30,
        "anchor": "center",
        "idle": ["pulse", "flicker"],
        "enter": ["pop", "spin-in", "drop-bounce"],
        "svg": """(
    <g>
      {/* Glowing saffron reactivity halo */}
      <circle cx={0} cy={0} r={54} fill={S.saffron} opacity={0.22} />
      {/* Chalky faceted white quicklime mineral clast */}
      <path d="M -44 10 L -38 -26 L -4 -48 L 36 -30 L 48 8 L 24 44 L -26 42 Z" fill={S.cream} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 10 -42 L 36 -30 L 48 8 L 24 44 L 4 42 L 16 4 Z" fill={S.creamShadow} />
      <path d="M -44 10 L -38 -26 L -4 -48 L 36 -30 L 48 8 L 24 44 L -26 42 Z" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      {/* Mineral spark facets */}
      <circle cx={-12} cy={-10} r={9} fill={S.white} stroke={S.ink} strokeWidth={2.5} />
      <circle cx={12} cy={14} r={6} fill={S.saffron} stroke={S.ink} strokeWidth={2.5} />
      <path d="M -28 -18 L -8 -34" stroke={S.white} strokeWidth={5} strokeLinecap="round" opacity={0.85} />
    </g>
  )""",
    },
    "roman_wall": {
        "label": "Roman Masonry Wall",
        "category": "history",
        "tags": ["wall", "masonry", "rome", "brick", "ancient"],
        "nouns": ["wall", "masonry", "bricks", "fortress"],
        "size": 0.48,
        "anchor": "bottom",
        "idle": ["pulse", "bob"],
        "enter": ["drop-bounce", "slide-in", "pop"],
        "svg": """(
    <g>
      <rect x={-56} y={-34} width={112} height={86} rx={8} fill={S.sand} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={22} y={-34} width={34} height={86} rx={6} fill={S.sandShadow} />
      {/* Brick courses */}
      <line x1={-56} y1={-6} x2={56} y2={-6} stroke={S.ink} strokeWidth={3.5} />
      <line x1={-56} y1={22} x2={56} y2={22} stroke={S.ink} strokeWidth={3.5} />
      <line x1={-16} y1={-34} x2={-16} y2={-6} stroke={S.ink} strokeWidth={3.5} />
      <line x1={22} y1={-34} x2={22} y2={-6} stroke={S.ink} strokeWidth={3.5} />
      <line x1={4} y1={-6} x2={4} y2={22} stroke={S.ink} strokeWidth={3.5} />
      <line x1={-24} y1={22} x2={-24} y2={52} stroke={S.ink} strokeWidth={3.5} />
      {/* Embedded white lime clasts */}
      <circle cx={-34} cy={8} r={5} fill={S.white} stroke={S.ink} strokeWidth={2.5} />
      <circle cx={34} cy={36} r={5} fill={S.white} stroke={S.ink} strokeWidth={2.5} />
      <rect x={-62} y={-44} width={124} height={14} rx={5} fill={S.terracotta} stroke={S.ink} strokeWidth={K.prop} />
    </g>
  )""",
    },
    "water_drop": {
        "label": "Water Droplet",
        "category": "nature",
        "tags": ["water", "drop", "rain", "liquid", "heal"],
        "nouns": ["water", "droplet", "drop", "moisture", "liquid"],
        "size": 0.28,
        "anchor": "center",
        "idle": ["bob", "pulse"],
        "enter": ["drop-bounce", "pop", "slide-in"],
        "svg": """(
    <g>
      <path d="M 0 -58 C 28 -18 44 4 44 22 A 44 42 0 1 1 -44 22 C -44 4 -28 -18 0 -58 Z" fill={S.tealSlate} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 10 -40 C 32 -8 44 8 44 22 A 44 42 0 0 1 2 64 Q 26 36 10 -40 Z" fill={S.cobalt} />
      <path d="M 0 -58 C 28 -18 44 4 44 22 A 44 42 0 1 1 -44 22 C -44 4 -28 -18 0 -58 Z" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M -24 14 Q -24 34 -10 42" fill="none" stroke={S.white} strokeWidth={6} strokeLinecap="round" opacity={0.75} />
      <circle cx={-16} cy={-4} r={5} fill={S.white} opacity={0.75} />
    </g>
  )""",
    },
    "cracked_concrete": {
        "label": "Cracked Concrete",
        "category": "science",
        "tags": ["crack", "fracture", "concrete", "damage", "repair"],
        "nouns": ["crack", "cracks", "fracture", "gap", "fissure"],
        "size": 0.36,
        "anchor": "center",
        "idle": ["wobble", "flicker"],
        "enter": ["drop-bounce", "pop", "slide-in"],
        "svg": """(
    <g>
      <rect x={-52} y={-48} width={104} height={96} rx={14} fill={S.sand} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={18} y={-48} width={34} height={96} rx={10} fill={S.sandShadow} />
      {/* Jagged fracture crack down center with glowing teal water/heal line */}
      <path d="M -6 -48 L 10 -18 L -12 8 L 8 30 L -4 48" fill="none" stroke={S.ink} strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" />
      <path d="M -6 -48 L 10 -18 L -12 8 L 8 30 L -4 48" fill="none" stroke={S.tealSlate} strokeWidth={4} strokeLinecap="round" strokeLinejoin="round" />
      <circle cx={10} cy={-18} r={7} fill={S.white} stroke={S.ink} strokeWidth={2.5} />
      <rect x={-52} y={-48} width={104} height={96} rx={14} fill="none" stroke={S.ink} strokeWidth={K.prop} />
    </g>
  )""",
    },
    "calcite_crystal": {
        "label": "Calcite Crystal Seal",
        "category": "science",
        "tags": ["calcium", "calcite", "carbonate", "crystal", "heal"],
        "nouns": ["calcium", "calcite", "carbonate", "seal"],
        "size": 0.32,
        "anchor": "bottom",
        "idle": ["flicker", "pulse"],
        "enter": ["pop", "spin-in", "drop-bounce"],
        "svg": """(
    <g>
      {/* Sparkling golden-white calcite rhomb crystals */}
      <polygon points="-44,44 -32,-12 -8,-28 0,44" fill={S.cream} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <polygon points="8,44 20,-18 46,-2 48,44" fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <polygon points="-22,48 -14,-34 6,-60 26,-32 22,48" fill={S.white} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <polygon points="6,-60 26,-32 22,48 6,48" fill={S.creamShadow} />
      <polygon points="-22,48 -14,-34 6,-60 26,-32 22,48" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <circle cx={-34} cy={-42} r={5} fill={S.saffron} stroke={S.ink} strokeWidth={2.5} />
      <circle cx={38} cy={-38} r={6} fill={S.saffron} stroke={S.ink} strokeWidth={2.5} />
    </g>
  )""",
    },
    "caliper_gauge": {
        "label": "0.5 mm Gauge",
        "category": "science",
        "tags": ["millimeter", "measure", "ruler", "scale", "lab"],
        "nouns": ["millimeter", "gauge", "ruler", "measure", "width"],
        "size": 0.34,
        "anchor": "center",
        "idle": ["pulse", "bob"],
        "enter": ["slide-in", "pop", "spin-in"],
        "svg": """(
    <g>
      {/* Brass ruler bar */}
      <rect x={-60} y={-24} width={120} height={42} rx={8} fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={-60} y={2} width={120} height={16} rx={6} fill={S.saffronShadow} />
      <rect x={-60} y={-24} width={120} height={42} rx={8} fill="none" stroke={S.ink} strokeWidth={K.prop} />
      {[-42, -28, -14, 0, 14, 28, 42].map((x, i) => (
        <line key={x} x1={x} y1={-24} x2={x} y2={i % 2 === 0 ? -4 : -12} stroke={S.ink} strokeWidth={3.5} strokeLinecap="round" />
      ))}
      {/* Crisp 0.5mm callout badge */}
      <rect x={-36} y={24} width={72} height={28} rx={10} fill={S.cobalt} stroke={S.ink} strokeWidth={3.5} />
      <text x={0} y={44} textAnchor="middle" fill={S.cream} fontSize={18} fontWeight={800} fontFamily="sans-serif">0.5 mm</text>
    </g>
  )""",
    },
}


def stem(word: str) -> str:
    w = re.sub(r"[^a-z0-9]", "", word.lower())
    if len(w) > 4 and w.endswith("es"):
        return w[:-2]
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        return w[:-1]
    return w


def clean_word(w: str) -> str:
    return re.sub(r"[^a-z0-9]", "", w.lower())


def extract_script_nouns(script_text: str, vo_words: list[dict]) -> list[dict]:
    """Extract drawable nouns from script markdown (prioritizing *starred* nouns + content nouns),
    aligned to exact wordIndex & start time in vo.json."""
    # Find *starred* tokens in script text
    starred_words: set[str] = set()
    for m in re.finditer(r"\*([A-Za-z0-9'\- ]+?)\*", script_text):
        for tok in m.group(1).split():
            cw = clean_word(tok)
            if cw:
                starred_words.add(cw)

    # Also build ordered list of aligned vo words
    extracted: list[dict] = []
    seen_ids: set[int] = set()

    for idx, entry in enumerate(vo_words):
        raw = entry.get("word", "")
        cw = clean_word(raw)
        if not cw or cw in STOPWORDS or idx in seen_ids:
            continue

        is_starred = cw in starred_words or stem(cw) in {stem(s) for s in starred_words}
        # Only pull starred nouns when script uses *noun* markers, plus any exact library noun hit!
        if is_starred:
            # Check bigram with next word if both starred & forms a known compound (e.g. "gold coin", "lightning bolt")
            phrase = cw
            if idx + 1 < len(vo_words):
                nxt = clean_word(vo_words[idx + 1].get("word", ""))
                if f"{cw}_{nxt}" in {"gold_coin", "lightning_bolt", "wax_candle", "oil_lantern", "roman_column"}:
                    phrase = f"{cw} {nxt}"
                    seen_ids.add(idx + 1)
            extracted.append({
                "wordIndex": idx,
                "timeSec": float(entry.get("start", 0.0)),
                "word": raw,
                "noun": phrase,
                "starred": True,
            })
            seen_ids.add(idx)

    return extracted


def score_prop_match(noun_phrase: str, prop: dict) -> tuple[int, str]:
    """Score a candidate prop entry against a spoken noun phrase."""
    np_clean = noun_phrase.lower().strip()
    np_id = np_clean.replace(" ", "_")
    np_stem = stem(np_clean.split()[-1])
    pid = prop["id"].lower()
    nouns = [n.lower() for n in prop.get("nouns", [])]
    tags = [t.lower() for t in prop.get("tags", [])]

    if np_id == pid:
        return 100, "exact_id"
    if np_clean in nouns:
        return 92, "exact_noun"
    if np_stem in [stem(n) for n in nouns]:
        return 84, "stem_noun"

    # Synonym lookup
    for syn_target in SYNONYMS.get(np_clean, []) + SYNONYMS.get(np_stem, []):
        if syn_target == pid or syn_target in nouns:
            return 80, "synonym"

    if np_clean in tags or np_stem in [stem(t) for t in tags]:
        return 62, "tag"

    # Substring match on compound id (e.g. "coin" in "gold_coin")
    pid_parts = pid.split("_")
    if np_stem in [stem(p) for p in pid_parts]:
        return 74, "id_part"

    return 0, "none"


def build_generic_house_prop(noun: str) -> dict:
    """Fallback house-style SVG badge prop for any unseen concrete noun."""
    prop_id = re.sub(r"[^a-z0-9]+", "_", noun.lower()).strip("_") or "custom_prop"
    label = " ".join(w.capitalize() for w in prop_id.split("_"))
    glyph = label[:3].upper()
    return {
        "id": prop_id,
        "label": label,
        "category": "tech_ui",
        "batch": 99,
        "tags": [prop_id, "generated", "custom"],
        "nouns": [noun.lower(), prop_id],
        "size": 0.30,
        "anchor": "center",
        "idle": ["bob", "pulse"],
        "enter": ["pop", "spin-in", "slide-in"],
        "svg": f"""(
    <g>
      <rect x={{-48}} y={{-48}} width={{96}} height={{96}} rx={{20}} fill={{S.saffron}} stroke={{S.ink}} strokeWidth={{K.prop}} />
      <rect x={{14}} y={{-48}} width={{34}} height={{96}} rx={{14}} fill={{S.saffronShadow}} />
      <rect x={{-48}} y={{-48}} width={{96}} height={{96}} rx={{20}} fill="none" stroke={{S.ink}} strokeWidth={{K.prop}} />
      <circle cx={{0}} cy={{0}} r={{30}} fill={{S.cream}} stroke={{S.ink}} strokeWidth={{K.prop}} />
      <text x={{0}} y={{8}} textAnchor="middle" fill={{S.ink}} fontSize={{22}} fontWeight={{800}} fontFamily="sans-serif">{glyph}</text>
      <line x1={{-34}} y1={{-34}} x2={{-10}} y2={{-34}} stroke={{S.white}} strokeWidth={{4.5}} strokeLinecap="round" opacity={{0.7}} />
    </g>
  )""",
    }


def generate_missing_props(missing_nouns: list[str], manifest_data: dict) -> list[dict]:
    """Generate house-style SVG TSX + manifest entries for missing nouns and persist them."""
    existing_ids = {p["id"] for p in manifest_data["props"]}
    existing_gen_tsx = GEN_TSX_PATH.read_text(encoding="utf-8") if GEN_TSX_PATH.exists() else ""

    # Parse any already-generated props from manifest (batch == 99) so we regenerate TSX cleanly
    new_entries: list[dict] = []
    svg_blocks: dict[str, str] = {}

    # Preserve existing generated SVG blocks if any exist in HOUSE_STYLE_TEMPLATES
    for p in manifest_data["props"]:
        if p.get("batch") == 99:
            tpl = HOUSE_STYLE_TEMPLATES.get(p["id"])
            svg_blocks[p["id"]] = tpl["svg"] if tpl else build_generic_house_prop(p["id"])["svg"]

    for noun in missing_nouns:
        key = stem(noun)
        # Check synonym mapping into HOUSE_STYLE_TEMPLATES first!
        syn_hits = SYNONYMS.get(noun.lower(), []) + SYNONYMS.get(key, [])
        tpl_key = next((s for s in syn_hits if s in HOUSE_STYLE_TEMPLATES), None)
        if not tpl_key:
            if noun.lower() in HOUSE_STYLE_TEMPLATES:
                tpl_key = noun.lower()
            elif key in HOUSE_STYLE_TEMPLATES:
                tpl_key = key

        tpl = HOUSE_STYLE_TEMPLATES.get(tpl_key) if tpl_key else None
        if tpl and tpl_key:
            prop_id = tpl_key
            if prop_id in existing_ids:
                continue
            entry = {
                "id": prop_id,
                "label": tpl["label"],
                "category": tpl["category"],
                "batch": 99,
                "tags": tpl["tags"],
                "nouns": tpl["nouns"],
                "size": tpl["size"],
                "anchor": tpl["anchor"],
                "idle": tpl["idle"],
                "enter": tpl["enter"],
            }
            svg_blocks[prop_id] = tpl["svg"]
        else:
            gen = build_generic_house_prop(noun)
            prop_id = gen["id"]
            if prop_id in existing_ids:
                continue
            entry = {k: v for k, v in gen.items() if k != "svg"}
            svg_blocks[prop_id] = gen["svg"]

        manifest_data["props"].append(entry)
        existing_ids.add(prop_id)
        new_entries.append(entry)

    manifest_data["completed"] = len(manifest_data["props"])
    MANIFEST_PATH.write_text(json.dumps(manifest_data, indent=2) + "\n", encoding="utf-8")

    # Emit clean TypeScript generated_props.tsx
    gen_manifest_entries = [p for p in manifest_data["props"] if p.get("batch") == 99]
    manifest_json = json.dumps(gen_manifest_entries, indent=2)
    renderers_src = "\n".join(
        f"  {pid}: () => {svg},"
        for pid, svg in svg_blocks.items()
    )

    tsx_src = f"""import React from 'react';
import {{STYLE as S, STROKE as K}} from '../v2/palette';
import {{PropManifestEntry}} from './types';

/**
 * Auto-generated house-style props maintained by scripts/prop_mapper.py.
 * Style Bible: Espresso Ink #221B24, 4px outer / 3px detail, flat cel-shadow + highlight stripe.
 */
export const GENERATED_PROP_MANIFEST: PropManifestEntry[] = {manifest_json};

export const GENERATED_PROP_RENDERERS: Record<string, React.FC> = {{
{renderers_src}
}};
"""
    GEN_TSX_PATH.write_text(tsx_src, encoding="utf-8")
    return new_entries


def render_generated_check_sheet() -> None:
    cmd = (
        'export NVM_DIR="$HOME/.nvm"; [ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"; '
        f'cd "{PROJECT / "remotion"}" && '
        'nice -n 10 npx remotion still PropsBatchGenerated ../out/props_generated_check.png --concurrency=3'
    )
    subprocess.run(["bash", "-lc", cmd], check=True)


def main() -> int:
    ap = argparse.ArgumentParser(description="Map script nouns to library props & auto-generate missing props.")
    ap.add_argument("--script", required=True, help="Path to script markdown")
    ap.add_argument("--vo", required=True, help="Path to vo.json word timestamps")
    ap.add_argument("--out", default=str(PROJECT / "out" / "prop_map.json"), help="Output prop map JSON")
    ap.add_argument("--render-check", action="store_true", help="Render check sheet if new props are generated")
    args = ap.parse_args()

    script_text = Path(args.script).read_text(encoding="utf-8")
    vo_words = json.loads(Path(args.vo).read_text(encoding="utf-8"))
    manifest_data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    extracted = extract_script_nouns(script_text, vo_words)
    mapped = []
    missing_nouns: list[str] = []

    for item in extracted:
        best_prop = None
        best_score = -1
        best_by = "none"
        for prop in manifest_data["props"]:
            sc, by = score_prop_match(item["noun"], prop)
            if sc > best_score:
                best_score = sc
                best_prop = prop
                best_by = by

        if best_prop and best_score >= 55:
            mapped.append({
                "wordIndex": item["wordIndex"],
                "timeSec": item["timeSec"],
                "noun": item["noun"],
                "propId": best_prop["id"],
                "score": best_score,
                "matchedBy": best_by,
                "generated": False,
                "size": best_prop["size"],
                "anchor": best_prop["anchor"],
                "idle": best_prop["idle"][0],
                "enter": best_prop["enter"][0],
            })
        else:
            missing_nouns.append(item["noun"])
            mapped.append({
                "wordIndex": item["wordIndex"],
                "timeSec": item["timeSec"],
                "noun": item["noun"],
                "propId": None,
                "score": 0,
                "matchedBy": "auto_generate",
                "generated": True,
            })

    generated_entries: list[dict] = []
    if missing_nouns:
        print(f"[prop_mapper] Auto-generating {len(set(missing_nouns))} missing house-style prop(s): {sorted(set(missing_nouns))}")
        generated_entries = generate_missing_props(list(dict.fromkeys(missing_nouns)), manifest_data)
        # Re-resolve newly generated entries in mapped list
        for m in mapped:
            if m["propId"] is None:
                best_prop = max(
                    manifest_data["props"],
                    key=lambda p: score_prop_match(m["noun"], p)[0],
                )
                m["propId"] = best_prop["id"]
                m["score"] = 100
                m["size"] = best_prop["size"]
                m["anchor"] = best_prop["anchor"]
                m["idle"] = best_prop["idle"][0]
                m["enter"] = best_prop["enter"][0]

        if args.render_check:
            print("[prop_mapper] Rendering check sheet -> out/props_generated_check.png ...")
            render_generated_check_sheet()

    result = {
        "script": str(args.script),
        "vo": str(args.vo),
        "total_mapped": len(mapped),
        "newly_generated": [e["id"] for e in generated_entries],
        "mappings": mapped,
    }
    Path(args.out).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"[prop_mapper] Mapped {len(mapped)} drawable nouns ({len(generated_entries)} newly generated) -> {args.out}")
    for m in mapped:
        tag = "NEW!" if m["generated"] else m["matchedBy"]
        print(f"  w#{m['wordIndex']:02d} ({m['timeSec']:5.2f}s) '{m['noun']}' -> {m['propId']} [{tag}]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
