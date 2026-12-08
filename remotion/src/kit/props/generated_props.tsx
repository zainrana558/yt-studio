import React from 'react';
import {STYLE as S, STROKE as K} from '../v2/palette';
import {PropManifestEntry} from './types';

/**
 * Auto-generated house-style props maintained by scripts/prop_mapper.py.
 * Style Bible: Espresso Ink #221B24, 4px outer / 3px detail, flat cel-shadow + highlight stripe.
 */
export const GENERATED_PROP_MANIFEST: PropManifestEntry[] = [
  {
    "id": "concrete",
    "label": "Roman Concrete Block",
    "category": "history",
    "batch": 99,
    "tags": [
      "rome",
      "concrete",
      "building",
      "construction"
    ],
    "nouns": [
      "concrete",
      "cement",
      "block",
      "mortar"
    ],
    "size": 0.34,
    "anchor": "bottom",
    "idle": [
      "pulse",
      "wobble"
    ],
    "enter": [
      "drop-bounce",
      "pop",
      "slide-in"
    ]
  },
  {
    "id": "bridge",
    "label": "Stone Arch Bridge",
    "category": "vehicles_buildings",
    "batch": 99,
    "tags": [
      "bridge",
      "arch",
      "rome",
      "architecture",
      "river",
      "road"
    ],
    "nouns": [
      "bridge",
      "viaduct",
      "aqueduct",
      "arch",
      "crossing"
    ],
    "size": 0.56,
    "anchor": "bottom",
    "idle": [
      "pulse",
      "bob"
    ],
    "enter": [
      "slide-in",
      "drop-bounce",
      "pop"
    ]
  },
  {
    "id": "pantheon_dome",
    "label": "Pantheon Dome",
    "category": "history",
    "batch": 99,
    "tags": [
      "rome",
      "pantheon",
      "dome",
      "temple",
      "architecture"
    ],
    "nouns": [
      "pantheon",
      "dome",
      "rotunda",
      "oculus"
    ],
    "size": 0.56,
    "anchor": "bottom",
    "idle": [
      "pulse",
      "bob"
    ],
    "enter": [
      "slide-in",
      "drop-bounce",
      "pop"
    ]
  },
  {
    "id": "steel_rebar",
    "label": "Rusted Steel Rebar",
    "category": "science",
    "batch": 99,
    "tags": [
      "steel",
      "rebar",
      "rust",
      "metal",
      "modern"
    ],
    "nouns": [
      "steel",
      "rebar",
      "iron",
      "rod",
      "bar"
    ],
    "size": 0.34,
    "anchor": "center",
    "idle": [
      "wobble",
      "pulse"
    ],
    "enter": [
      "spin-in",
      "slide-in",
      "pop"
    ]
  },
  {
    "id": "roman_wall",
    "label": "Roman Masonry Wall",
    "category": "history",
    "batch": 99,
    "tags": [
      "wall",
      "masonry",
      "rome",
      "brick",
      "ancient"
    ],
    "nouns": [
      "wall",
      "masonry",
      "bricks",
      "fortress"
    ],
    "size": 0.48,
    "anchor": "bottom",
    "idle": [
      "pulse",
      "bob"
    ],
    "enter": [
      "drop-bounce",
      "slide-in",
      "pop"
    ]
  },
  {
    "id": "cracked_concrete",
    "label": "Cracked Concrete",
    "category": "science",
    "batch": 99,
    "tags": [
      "crack",
      "fracture",
      "concrete",
      "damage",
      "repair"
    ],
    "nouns": [
      "crack",
      "cracks",
      "fracture",
      "gap",
      "fissure"
    ],
    "size": 0.36,
    "anchor": "center",
    "idle": [
      "wobble",
      "flicker"
    ],
    "enter": [
      "drop-bounce",
      "pop",
      "slide-in"
    ]
  },
  {
    "id": "calcite_crystal",
    "label": "Calcite Crystal Seal",
    "category": "science",
    "batch": 99,
    "tags": [
      "calcium",
      "calcite",
      "carbonate",
      "crystal",
      "heal"
    ],
    "nouns": [
      "calcium",
      "calcite",
      "carbonate",
      "seal"
    ],
    "size": 0.32,
    "anchor": "bottom",
    "idle": [
      "flicker",
      "pulse"
    ],
    "enter": [
      "pop",
      "spin-in",
      "drop-bounce"
    ]
  },
  {
    "id": "caliper_gauge",
    "label": "0.5 mm Gauge",
    "category": "science",
    "batch": 99,
    "tags": [
      "millimeter",
      "measure",
      "ruler",
      "scale",
      "lab"
    ],
    "nouns": [
      "millimeter",
      "gauge",
      "ruler",
      "measure",
      "width"
    ],
    "size": 0.34,
    "anchor": "center",
    "idle": [
      "pulse",
      "bob"
    ],
    "enter": [
      "slide-in",
      "pop",
      "spin-in"
    ]
  },
  {
    "id": "lime_clast",
    "label": "Reactive Lime Clast",
    "category": "science",
    "batch": 99,
    "tags": [
      "lime",
      "quicklime",
      "clast",
      "mineral",
      "roman",
      "chemistry"
    ],
    "nouns": [
      "lime",
      "quicklime",
      "clast",
      "clasts",
      "nodule"
    ],
    "size": 0.3,
    "anchor": "center",
    "idle": [
      "pulse",
      "flicker"
    ],
    "enter": [
      "pop",
      "spin-in",
      "drop-bounce"
    ]
  },
  {
    "id": "water_drop",
    "label": "Water Droplet",
    "category": "nature",
    "batch": 99,
    "tags": [
      "water",
      "drop",
      "rain",
      "liquid",
      "heal"
    ],
    "nouns": [
      "water",
      "droplet",
      "drop",
      "moisture",
      "liquid"
    ],
    "size": 0.28,
    "anchor": "center",
    "idle": [
      "bob",
      "pulse"
    ],
    "enter": [
      "drop-bounce",
      "pop",
      "slide-in"
    ]
  }
];

export const GENERATED_PROP_RENDERERS: Record<string, React.FC> = {
  concrete: () => (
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
  ),
  bridge: () => (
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
  ),
  pantheon_dome: () => (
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
  ),
  steel_rebar: () => (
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
  ),
  roman_wall: () => (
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
  ),
  cracked_concrete: () => (
    <g>
      <rect x={-52} y={-48} width={104} height={96} rx={14} fill={S.sand} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={18} y={-48} width={34} height={96} rx={10} fill={S.sandShadow} />
      {/* Jagged fracture crack down center with glowing teal water/heal line */}
      <path d="M -6 -48 L 10 -18 L -12 8 L 8 30 L -4 48" fill="none" stroke={S.ink} strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" />
      <path d="M -6 -48 L 10 -18 L -12 8 L 8 30 L -4 48" fill="none" stroke={S.tealSlate} strokeWidth={4} strokeLinecap="round" strokeLinejoin="round" />
      <circle cx={10} cy={-18} r={7} fill={S.white} stroke={S.ink} strokeWidth={2.5} />
      <rect x={-52} y={-48} width={104} height={96} rx={14} fill="none" stroke={S.ink} strokeWidth={K.prop} />
    </g>
  ),
  calcite_crystal: () => (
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
  ),
  caliper_gauge: () => (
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
  ),
  lime_clast: () => (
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
  ),
  water_drop: () => (
    <g>
      <path d="M 0 -58 C 28 -18 44 4 44 22 A 44 42 0 1 1 -44 22 C -44 4 -28 -18 0 -58 Z" fill={S.tealSlate} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 10 -40 C 32 -8 44 8 44 22 A 44 42 0 0 1 2 64 Q 26 36 10 -40 Z" fill={S.cobalt} />
      <path d="M 0 -58 C 28 -18 44 4 44 22 A 44 42 0 1 1 -44 22 C -44 4 -28 -18 0 -58 Z" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M -24 14 Q -24 34 -10 42" fill="none" stroke={S.white} strokeWidth={6} strokeLinecap="round" opacity={0.75} />
      <circle cx={-16} cy={-4} r={5} fill={S.white} opacity={0.75} />
    </g>
  ),
};
