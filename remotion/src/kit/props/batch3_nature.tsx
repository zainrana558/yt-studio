import React from 'react';
import {STYLE as S, STROKE as K} from '../v2/palette';
import {PropManifestEntry} from './types';

const LEAF_LIT = '#568B7D';
const LEAF_MID = '#3B6F68';
const LEAF_DARK = '#284F4C';

/**
 * WORLD KIT 2 — PROP BATCH 3: NATURE (20 SVG Props)
 * Unified 160x160 coordinate system (-80..+80), Style Bible Ink #221B24, 4px outer / 3px detail.
 */
export const NATURE_PROP_MANIFEST: PropManifestEntry[] = [
  {id: 'oak_tree', label: 'Oak Tree', category: 'nature', batch: 3, tags: ['forest', 'park', 'nature', 'wood'], nouns: ['tree', 'oak', 'forest', 'leaves'], size: 0.78, anchor: 'bottom', idle: ['wobble', 'pulse'], enter: ['pop', 'slide-in', 'drop-bounce']},
  {id: 'pine_tree', label: 'Pine Tree', category: 'nature', batch: 3, tags: ['mountain', 'winter', 'forest', 'evergreen'], nouns: ['pine', 'spruce', 'evergreen', 'tree'], size: 0.76, anchor: 'bottom', idle: ['wobble', 'pulse'], enter: ['pop', 'drop-bounce', 'slide-in']},
  {id: 'palm_tree', label: 'Palm Tree', category: 'nature', batch: 3, tags: ['beach', 'desert', 'oasis', 'tropical'], nouns: ['palm', 'oasis', 'coconut', 'island'], size: 0.80, anchor: 'bottom', idle: ['wobble', 'bob'], enter: ['slide-in', 'pop', 'drop-bounce']},
  {id: 'cypress_tree', label: 'Cypress Tree', category: 'nature', batch: 3, tags: ['rome', 'italy', 'greece', 'mediterranean'], nouns: ['cypress', 'tree', 'garden', 'italy'], size: 0.74, anchor: 'bottom', idle: ['wobble', 'pulse'], enter: ['slide-in', 'pop', 'drop-bounce']},
  {id: 'boulder_rock', label: 'Cliff Boulder', category: 'nature', batch: 3, tags: ['stone', 'mountain', 'earth', 'geology'], nouns: ['rock', 'boulder', 'stone', 'cliff'], size: 0.36, anchor: 'bottom', idle: ['pulse', 'wobble'], enter: ['drop-bounce', 'pop', 'slide-in']},
  {id: 'crystal_cluster', label: 'Mineral Crystal', category: 'nature', batch: 3, tags: ['cave', 'gem', 'mineral', 'geology'], nouns: ['crystal', 'gem', 'quartz', 'mineral'], size: 0.30, anchor: 'bottom', idle: ['flicker', 'pulse'], enter: ['pop', 'spin-in', 'drop-bounce']},
  {id: 'daisy_flower', label: 'Daisy Flower', category: 'nature', batch: 3, tags: ['spring', 'meadow', 'botanical', 'bloom'], nouns: ['flower', 'daisy', 'bloom', 'petal'], size: 0.24, anchor: 'bottom', idle: ['wobble', 'bob'], enter: ['pop', 'spin-in', 'slide-in']},
  {id: 'coral_tulip', label: 'Coral Tulip', category: 'nature', batch: 3, tags: ['garden', 'spring', 'botanical', 'flower'], nouns: ['tulip', 'flower', 'plant', 'garden'], size: 0.24, anchor: 'bottom', idle: ['wobble', 'pulse'], enter: ['pop', 'slide-in', 'drop-bounce']},
  {id: 'spotted_mushroom', label: 'Mushroom', category: 'nature', batch: 3, tags: ['forest', 'fungi', 'woodland', 'nature'], nouns: ['mushroom', 'fungi', 'toadstool', 'forest'], size: 0.24, anchor: 'bottom', idle: ['wobble', 'pulse'], enter: ['pop', 'drop-bounce', 'slide-in']},
  {id: 'ocean_wave', label: 'Ocean Wave', category: 'nature', batch: 3, tags: ['sea', 'water', 'surf', 'tsunami'], nouns: ['wave', 'ocean', 'sea', 'water', 'tide'], size: 0.44, anchor: 'bottom', idle: ['bob', 'wobble'], enter: ['slide-in', 'pop', 'drop-bounce']},
  {id: 'fluffy_cloud', label: 'Fluffy Cloud', category: 'nature', batch: 3, tags: ['sky', 'weather', 'air', 'calm'], nouns: ['cloud', 'sky', 'weather', 'air'], size: 0.40, anchor: 'center', idle: ['bob', 'pulse'], enter: ['slide-in', 'pop', 'spin-in']},
  {id: 'storm_cloud', label: 'Storm Cloud', category: 'nature', batch: 3, tags: ['rain', 'weather', 'thunder', 'storm'], nouns: ['storm', 'rain', 'thunder', 'cloud'], size: 0.42, anchor: 'center', idle: ['wobble', 'flicker'], enter: ['slide-in', 'pop', 'drop-bounce']},
  {id: 'bright_sun', label: 'Bright Sun', category: 'nature', batch: 3, tags: ['day', 'summer', 'heat', 'energy'], nouns: ['sun', 'sunlight', 'solar', 'day'], size: 0.38, anchor: 'center', idle: ['spin', 'pulse'], enter: ['spin-in', 'pop', 'slide-in']},
  {id: 'crescent_moon', label: 'Crescent Moon', category: 'nature', batch: 3, tags: ['night', 'sleep', 'space', 'lunar'], nouns: ['moon', 'night', 'lunar', 'stars'], size: 0.34, anchor: 'center', idle: ['bob', 'wobble'], enter: ['spin-in', 'pop', 'slide-in']},
  {id: 'lightning_bolt', label: 'Lightning Bolt', category: 'nature', batch: 3, tags: ['electric', 'storm', 'fast', 'power'], nouns: ['lightning', 'bolt', 'thunder', 'shock', 'power'], size: 0.34, anchor: 'center', idle: ['flicker', 'pulse'], enter: ['drop-bounce', 'pop', 'slide-in']},
  {id: 'campfire', label: 'Campfire', category: 'nature', batch: 3, tags: ['fire', 'camp', 'night', 'warm'], nouns: ['fire', 'campfire', 'flame', 'warmth'], size: 0.36, anchor: 'bottom', idle: ['flicker', 'pulse'], enter: ['pop', 'drop-bounce', 'slide-in']},
  {id: 'cactus_saguaro', label: 'Desert Cactus', category: 'nature', batch: 3, tags: ['desert', 'dry', 'plant', 'heat'], nouns: ['cactus', 'desert', 'saguaro', 'dry'], size: 0.56, anchor: 'bottom', idle: ['wobble', 'pulse'], enter: ['pop', 'slide-in', 'drop-bounce']},
  {id: 'fern_frond', label: 'Jungle Fern', category: 'nature', batch: 3, tags: ['jungle', 'forest', 'foliage', 'leaf'], nouns: ['fern', 'leaf', 'foliage', 'jungle'], size: 0.30, anchor: 'bottom', idle: ['wobble', 'bob'], enter: ['pop', 'slide-in', 'spin-in']},
  {id: 'seashell_scallop', label: 'Seashell', category: 'nature', batch: 3, tags: ['beach', 'ocean', 'coast', 'shell'], nouns: ['shell', 'seashell', 'beach', 'ocean'], size: 0.24, anchor: 'bottom', idle: ['wobble', 'bob'], enter: ['pop', 'spin-in', 'drop-bounce']},
  {id: 'acorn_nut', label: 'Oak Acorn', category: 'nature', batch: 3, tags: ['autumn', 'forest', 'seed', 'growth'], nouns: ['acorn', 'seed', 'nut', 'oak'], size: 0.22, anchor: 'center', idle: ['wobble', 'bob'], enter: ['drop-bounce', 'pop', 'spin-in']},
];

export const NATURE_PROP_RENDERERS: Record<string, React.FC> = {
  oak_tree: () => (
    <g>
      <path d="M -14 62 L -10 4 L 10 4 L 16 62 Z" fill={S.sandShadow} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M -12 24 L -32 -4 M 10 18 L 28 -8" stroke={S.ink} strokeWidth={6} strokeLinecap="round" />
      <path d="M -46 6 C -64 -10 -54 -44 -28 -44 C -20 -68 20 -68 28 -44 C 54 -44 64 -10 46 6 C 32 18 -32 18 -46 6 Z" fill={LEAF_MID} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 10 -60 C 26 -56 28 -44 28 -44 C 54 -44 64 -10 46 6 C 34 16 4 16 -4 14 Q 26 -4 10 -60 Z" fill={LEAF_DARK} />
      <path d="M -46 6 C -64 -10 -54 -44 -28 -44 C -20 -68 20 -68 28 -44 C 54 -44 64 -10 46 6 C 32 18 -32 18 -46 6 Z" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M -38 -18 Q -32 -36 -14 -40" fill="none" stroke={S.white} strokeWidth={4.5} strokeLinecap="round" opacity={0.45} />
    </g>
  ),

  pine_tree: () => (
    <g>
      <rect x={-10} y={38} width={20} height={26} rx={3} fill={S.sandShadow} stroke={S.ink} strokeWidth={K.prop} />
      <polygon points="0,-24 -48,44 48,44" fill={LEAF_DARK} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <polygon points="0,-46 -40,14 40,14" fill={LEAF_MID} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <polygon points="0,-66 -30,-16 30,-16" fill={LEAF_LIT} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <polygon points="0,-66 30,-16 6,-16" fill={LEAF_MID} opacity={0.55} />
    </g>
  ),

  palm_tree: () => (
    <g>
      <path d="M -10 64 Q -24 14 4 -34 L 16 -30 Q -6 14 8 64 Z" fill={S.sandShadow} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <g transform="translate(10, -34)">
        {[-150, -108, -56, -12, 34].map((a, i) => (
          <path
            key={i}
            transform={`rotate(${a})`}
            d="M 0 0 Q 28 -22 56 4 Q 28 -4 0 8 Z"
            fill={i % 2 === 0 ? LEAF_MID : LEAF_LIT}
            stroke={S.ink}
            strokeWidth={3.5}
            strokeLinejoin="round"
          />
        ))}
        <circle cx={-8} cy={8} r={7.5} fill={S.terracottaShadow} stroke={S.ink} strokeWidth={3} />
        <circle cx={6} cy={10} r={7.5} fill={S.terracotta} stroke={S.ink} strokeWidth={3} />
      </g>
    </g>
  ),

  cypress_tree: () => (
    <g>
      <rect x={-7} y={40} width={14} height={24} rx={3} fill={S.sandShadow} stroke={S.ink} strokeWidth={K.prop} />
      <path d="M 0 -66 C -24 -28 -28 24 -16 46 L 16 46 C 28 24 24 -28 0 -66 Z" fill={LEAF_MID} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 2 -60 C 20 -24 24 24 14 44 L 0 44 Z" fill={LEAF_DARK} />
      <path d="M -10 -24 Q -14 4 -10 28" fill="none" stroke={S.white} strokeWidth={4} strokeLinecap="round" opacity={0.4} />
    </g>
  ),

  boulder_rock: () => (
    <g>
      <path d="M -56 44 L -48 -10 L -14 -42 L 26 -34 L 56 8 L 50 44 Z" fill={S.sand} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 10 -38 L 26 -34 L 56 8 L 50 44 L 8 44 L 16 4 Z" fill={S.sandShadow} />
      <path d="M -56 44 L -48 -10 L -14 -42 L 26 -34 L 56 8 L 50 44 Z" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M -38 -4 L -12 -28" stroke={S.white} strokeWidth={5} strokeLinecap="round" opacity={0.6} />
    </g>
  ),

  crystal_cluster: () => (
    <g>
      <polygon points="-46,48 -36,-18 -16,-34 -6,48" fill={S.tealSlate} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <polygon points="8,48 22,-22 44,-8 48,48" fill={S.tealSlateShadow} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <polygon points="-22,52 -16,-36 4,-62 24,-34 22,52" fill="#7BC4D1" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <polygon points="4,-62 24,-34 22,52 4,52" fill={S.tealSlate} />
      <polygon points="-22,52 -16,-36 4,-62 24,-34 22,52" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <line x1={-6} y1={-30} x2={-8} y2={24} stroke={S.white} strokeWidth={4.5} strokeLinecap="round" opacity={0.75} />
    </g>
  ),

  daisy_flower: () => (
    <g>
      <path d="M 0 64 Q -6 34 0 4" fill="none" stroke={LEAF_MID} strokeWidth={7} strokeLinecap="round" />
      <ellipse cx={-16} cy={38} rx={15} ry={7} transform="rotate(-24 -16 38)" fill={LEAF_LIT} stroke={S.ink} strokeWidth={3.2} />
      <ellipse cx={16} cy={44} rx={15} ry={7} transform="rotate(24 16 44)" fill={LEAF_MID} stroke={S.ink} strokeWidth={3.2} />
      <g transform="translate(0, -14)">
        {Array.from({length: 8}, (_, i) => (
          <ellipse
            key={i}
            cx={0}
            cy={-26}
            rx={11}
            ry={18}
            transform={`rotate(${i * 45})`}
            fill={S.cream}
            stroke={S.ink}
            strokeWidth={3.5}
          />
        ))}
        <circle cx={0} cy={0} r={16} fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} />
        <circle cx={-5} cy={-5} r={4.5} fill={S.white} opacity={0.65} />
      </g>
    </g>
  ),

  coral_tulip: () => (
    <g>
      <line x1={0} y1={62} x2={0} y2={2} stroke={LEAF_MID} strokeWidth={7} strokeLinecap="round" />
      <path d="M 0 56 Q -34 36 -30 8 Q -12 24 0 44 Z" fill={LEAF_LIT} stroke={S.ink} strokeWidth={3.5} strokeLinejoin="round" />
      <path d="M 0 56 Q 34 36 30 8 Q 12 24 0 44 Z" fill={LEAF_MID} stroke={S.ink} strokeWidth={3.5} strokeLinejoin="round" />
      <path d="M -28 -22 C -32 14 32 14 28 -22 L 22 -52 L 10 -34 L 0 -58 L -10 -34 L -22 -52 Z" fill={S.blush} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 0 -58 L 10 -34 L 22 -52 L 28 -22 C 30 6 8 10 0 8 Z" fill={S.blushShadow} />
      <path d="M -28 -22 C -32 14 32 14 28 -22 L 22 -52 L 10 -34 L 0 -58 L -10 -34 L -22 -52 Z" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
    </g>
  ),

  spotted_mushroom: () => (
    <g>
      {/* Cream stem */}
      <path d="M -18 6 L 18 6 L 24 56 Q 0 64 -24 56 Z" fill={S.cream} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 4 6 L 18 6 L 24 56 L 6 60 Z" fill={S.creamShadow} />
      {/* Terracotta cap with cream spots */}
      <path d="M -52 10 C -54 -48 54 -48 52 10 Q 0 22 -52 10 Z" fill={S.terracotta} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 14 -36 C 42 -28 52 -6 52 10 Q 26 16 12 16 Z" fill={S.terracottaShadow} />
      <circle cx={-22} cy={-16} r={9} fill={S.cream} stroke={S.ink} strokeWidth={3} />
      <circle cx={14} cy={-24} r={7.5} fill={S.cream} stroke={S.ink} strokeWidth={3} />
      <circle cx={26} cy={-4} r={6} fill={S.cream} stroke={S.ink} strokeWidth={3} />
      <path d="M -52 10 C -54 -48 54 -48 52 10 Q 0 22 -52 10 Z" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
    </g>
  ),

  ocean_wave: () => (
    <g>
      <path d="M -60 44 C -58 -14 -14 -54 32 -44 C 54 -38 58 -12 36 -4 C 18 2 14 -18 24 -22 C 6 -28 -6 -2 14 14 C 30 26 50 26 62 20 L 62 48 L -60 48 Z" fill={S.cobalt} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M -60 30 Q -12 12 24 30 Q 44 38 62 32 L 62 48 L -60 48 Z" fill={S.tealSlate} />
      {/* White foam crest dots */}
      <circle cx={42} cy={-26} r={7} fill={S.cream} stroke={S.ink} strokeWidth={3} />
      <circle cx={56} cy={-14} r={5} fill={S.cream} stroke={S.ink} strokeWidth={2.5} />
      <path d="M -42 22 C -38 -14 -10 -38 22 -36" fill="none" stroke={S.cream} strokeWidth={5} strokeLinecap="round" opacity={0.8} />
    </g>
  ),

  fluffy_cloud: () => (
    <g>
      <path d="M -52 24 C -68 24 -68 -4 -48 -8 C -44 -34 -12 -46 8 -28 C 22 -48 54 -38 56 -12 C 68 -8 68 24 50 24 Z" fill={S.cream} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M -56 12 Q 0 18 56 12 L 50 24 L -52 24 Z" fill={S.creamShadow} />
      <path d="M -52 24 C -68 24 -68 -4 -48 -8 C -44 -34 -12 -46 8 -28 C 22 -48 54 -38 56 -12 C 68 -8 68 24 50 24 Z" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M -36 -18 Q -22 -32 -4 -28" fill="none" stroke={S.white} strokeWidth={5} strokeLinecap="round" opacity={0.85} />
    </g>
  ),

  storm_cloud: () => (
    <g>
      {/* Raindrops & mini bolt */}
      <line x1={-30} y1={28} x2={-38} y2={48} stroke={S.cobalt} strokeWidth={5.5} strokeLinecap="round" />
      <line x1={28} y1={28} x2={20} y2={48} stroke={S.cobalt} strokeWidth={5.5} strokeLinecap="round" />
      <polygon points="4,16 -12,42 2,42 -8,64 16,34 2,34" fill={S.saffron} stroke={S.ink} strokeWidth={3.2} strokeLinejoin="round" />
      <path d="M -52 18 C -68 18 -68 -10 -48 -14 C -44 -40 -12 -52 8 -34 C 22 -54 54 -44 56 -18 C 68 -14 68 18 50 18 Z" fill={S.tealSlateShadow} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M -54 6 Q 0 12 54 6 L 50 18 L -52 18 Z" fill={S.cobaltShadow} />
      <path d="M -52 18 C -68 18 -68 -10 -48 -14 C -44 -40 -12 -52 8 -34 C 22 -54 54 -44 56 -18 C 68 -14 68 18 50 18 Z" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
    </g>
  ),

  bright_sun: () => (
    <g>
      {Array.from({length: 8}, (_, i) => (
        <polygon
          key={i}
          points="-9,-44 0,-64 9,-44"
          transform={`rotate(${i * 45})`}
          fill={S.saffron}
          stroke={S.ink}
          strokeWidth={3.5}
          strokeLinejoin="round"
        />
      ))}
      <circle cx={0} cy={0} r={36} fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} />
      <path d="M 10 -34 A 36 36 0 0 1 10 34 Q 28 16 28 -14 Z" fill={S.saffronShadow} />
      <circle cx={0} cy={0} r={36} fill="none" stroke={S.ink} strokeWidth={K.prop} />
      <path d="M -22 -14 A 26 26 0 0 1 -4 -24" fill="none" stroke={S.white} strokeWidth={5} strokeLinecap="round" opacity={0.75} />
    </g>
  ),

  crescent_moon: () => (
    <g>
      <path d="M 12 -52 A 52 52 0 1 0 50 28 A 40 40 0 1 1 12 -52 Z" fill={S.cream} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M -32 -14 A 40 40 0 0 1 -6 -40" fill="none" stroke={S.white} strokeWidth={4.5} strokeLinecap="round" opacity={0.8} />
      {/* Twin golden stars */}
      <polygon points="32,-34 36,-24 46,-24 38,-18 41,-8 32,-14 23,-8 26,-18 18,-24 28,-24" fill={S.saffron} stroke={S.ink} strokeWidth={2.8} strokeLinejoin="round" />
      <circle cx={46} cy={-44} r={5} fill={S.saffron} stroke={S.ink} strokeWidth={2.5} />
    </g>
  ),

  lightning_bolt: () => (
    <g>
      <polygon points="10,-64 -38,6 -4,6 -20,64 40,-12 4,-12" fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <polygon points="4,-12 40,-12 -20,64 0,6" fill={S.saffronShadow} opacity={0.55} />
      <polygon points="10,-64 -38,6 -4,6 -20,64 40,-12 4,-12" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <line x1={-2} y1={-40} x2={-22} y2={-4} stroke={S.white} strokeWidth={4.5} strokeLinecap="round" opacity={0.75} />
    </g>
  ),

  campfire: () => (
    <g>
      {/* Crossed logs */}
      <rect x={-52} y={32} width={104} height={16} rx={7} transform="rotate(14 0 40)" fill={S.sandShadow} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={-52} y={32} width={104} height={16} rx={7} transform="rotate(-14 0 40)" fill={S.sand} stroke={S.ink} strokeWidth={K.prop} />
      {/* Outer terracotta flame */}
      <path d="M -32 32 C -42 -2 -18 -24 -12 -40 C -4 -22 6 -48 16 -58 C 36 -30 42 4 30 32 Z" fill={S.terracotta} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      {/* Inner saffron flame */}
      <path d="M -18 32 C -24 8 -6 -8 4 -28 C 18 -6 22 14 16 32 Z" fill={S.saffron} stroke={S.ink} strokeWidth={3} strokeLinejoin="round" />
      <ellipse cx={0} cy={22} rx={8} ry={10} fill={S.cream} />
    </g>
  ),

  cactus_saguaro: () => (
    <g>
      {/* Left & right saguaro arms tucked cleanly behind central trunk */}
      <path d="M -8 14 L -38 14 Q -46 14 -46 4 L -46 -22 A 10 10 0 0 1 -26 -22 L -26 -4 L -8 -4 Z" fill={LEAF_MID} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 8 4 L 38 4 Q 46 4 46 -6 L 46 -28 A 10 10 0 0 0 26 -28 L 26 -14 L 8 -14 Z" fill={LEAF_DARK} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      {/* Central trunk over arm roots */}
      <path d="M -16 62 L -16 -42 A 16 16 0 0 1 16 -42 L 16 62 Z" fill={LEAF_MID} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <rect x={4} y={-42} width={12} height={104} rx={5} fill={LEAF_DARK} />
      <path d="M -16 62 L -16 -42 A 16 16 0 0 1 16 -42 L 16 62 Z" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <line x1={-4} y1={-38} x2={-4} y2={54} stroke={S.ink} strokeWidth={2.5} opacity={0.35} />
      {/* Crisp spine ticks */}
      <path d="M -22 -24 L -17 -22 M 22 -12 L 17 -10 M -22 30 L -17 30 M 22 36 L 17 36" stroke={S.ink} strokeWidth={2.8} strokeLinecap="round" />
      {/* Blush coral desert flower on crown */}
      <circle cx={2} cy={-56} r={10} fill={S.blush} stroke={S.ink} strokeWidth={3.2} />
      <circle cx={2} cy={-56} r={3.5} fill={S.saffron} />
    </g>
  ),

  fern_frond: () => (
    <g>
      <path d="M -26 60 Q -18 -8 32 -54" fill="none" stroke={S.ink} strokeWidth={6} strokeLinecap="round" />
      {/* Tapered pointed fern pinnae — wide at base, graceful taper toward tip */}
      {[
        {x: -18, y: 36, a: -14, len: 36},
        {x: -10, y: 14, a: -20, len: 32},
        {x: 0, y: -8, a: -28, len: 26},
        {x: 14, y: -28, a: -36, len: 20},
      ].map((lf, i) => (
        <g key={i} transform={`translate(${lf.x}, ${lf.y}) rotate(${lf.a})`}>
          <path d={`M 0 0 Q ${-lf.len * 0.55} -10 ${-lf.len} 0 Q ${-lf.len * 0.55} 10 0 0 Z`} fill={LEAF_LIT} stroke={S.ink} strokeWidth={3.2} strokeLinejoin="round" />
          <path d={`M 0 0 Q ${lf.len * 0.55} -10 ${lf.len} 2 Q ${lf.len * 0.55} 12 0 0 Z`} fill={LEAF_MID} stroke={S.ink} strokeWidth={3.2} strokeLinejoin="round" />
        </g>
      ))}
      <path d="M 28 -48 Q 44 -56 36 -40" fill="none" stroke={LEAF_LIT} strokeWidth={6} strokeLinecap="round" />
      <circle cx={34} cy={-46} r={6} fill={LEAF_LIT} stroke={S.ink} strokeWidth={3.2} />
    </g>
  ),

  seashell_scallop: () => (
    <g>
      <path d="M -22 48 L 22 48 L 16 32 C 52 24 62 -20 34 -44 C 16 -58 -16 -58 -34 -44 C -62 -20 -52 24 -16 32 Z" fill={S.cream} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 8 -54 C 46 -46 60 -12 42 18 L 16 32 L 22 48 L 4 48 L 4 28 Z" fill={S.creamShadow} />
      <path d="M -22 48 L 22 48 L 16 32 C 52 24 62 -20 34 -44 C 16 -58 -16 -58 -34 -44 C -62 -20 -52 24 -16 32 Z" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      {/* Scallop fan ribs */}
      {[-34, -18, 0, 18, 34].map((x) => (
        <line key={x} x1={0} y1={32} x2={x} y2={-42} stroke={S.ink} strokeWidth={3} strokeLinecap="round" opacity={0.5} />
      ))}
    </g>
  ),

  acorn_nut: () => (
    <g transform="rotate(14)">
      {/* Nut body */}
      <path d="M -32 -8 L 32 -8 C 34 28 16 52 0 60 C -16 52 -34 28 -32 -8 Z" fill={S.sand} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 6 -8 L 32 -8 C 34 28 16 52 0 60 C 12 42 14 14 6 -8 Z" fill={S.sandShadow} />
      <path d="M -20 6 Q -20 26 -10 38" fill="none" stroke={S.white} strokeWidth={4.5} strokeLinecap="round" opacity={0.55} />
      {/* Hat cap & stem */}
      <path d="M 0 -46 Q 6 -60 16 -62" fill="none" stroke={S.ink} strokeWidth={7} strokeLinecap="round" />
      <path d="M -42 -6 C -42 -42 42 -42 42 -6 Q 0 6 -42 -6 Z" fill={S.terracottaShadow} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M -22 -28 L -8 -8 M 0 -32 L 14 -6 M 20 -26 L 28 -10 M 22 -28 L 8 -8 M 0 -32 L -14 -6" stroke={S.ink} strokeWidth={2.5} opacity={0.45} />
    </g>
  ),
};
