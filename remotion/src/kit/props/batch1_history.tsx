import React from 'react';
import {STYLE as S, STROKE as K} from '../v2/palette';
import {PropManifestEntry} from './types';

/**
 * WORLD KIT 2 — PROP BATCH 1: HISTORY (20 SVG Props)
 * All props authored in a unified 160x160 coordinate system (-80..+80)
 * strictly obeying docs/style-bible.md:
 * - Master ink: Espresso Ink #221B24
 * - Outer contour: 4px (STROKE.prop), interior detail: 3px (STROKE.detail), rounded caps & joins
 * - 1 flat ~20% cel-shadow + 1 crisp top-left highlight stripe on every major form
 */
export const HISTORY_PROP_MANIFEST: PropManifestEntry[] = [
  {id: 'amphora', label: 'Amphora', category: 'history', batch: 1, tags: ['rome', 'greece', 'ancient', 'pottery'], nouns: ['amphora', 'vase', 'jar', 'pot', 'clay'], size: 0.34, anchor: 'bottom', idle: ['wobble', 'bob'], enter: ['drop-bounce', 'pop', 'slide-in']},
  {id: 'roman_column', label: 'Roman Column', category: 'history', batch: 1, tags: ['rome', 'greece', 'architecture', 'marble'], nouns: ['column', 'pillar', 'temple', 'marble'], size: 0.72, anchor: 'bottom', idle: ['pulse', 'bob'], enter: ['slide-in', 'drop-bounce', 'pop']},
  {id: 'gold_coin', label: 'Gold Coin', category: 'history', batch: 1, tags: ['currency', 'rome', 'treasure', 'gold'], nouns: ['coin', 'gold', 'money', 'aureus', 'denarius'], size: 0.22, anchor: 'center', idle: ['spin', 'bob'], enter: ['spin-in', 'pop', 'drop-bounce']},
  {id: 'parchment_scroll', label: 'Scroll', category: 'history', batch: 1, tags: ['writing', 'ancient', 'document', 'history'], nouns: ['scroll', 'parchment', 'decree', 'document'], size: 0.28, anchor: 'center', idle: ['bob', 'wobble'], enter: ['pop', 'slide-in', 'spin-in']},
  {id: 'tower_shield', label: 'Shield', category: 'history', batch: 1, tags: ['battle', 'knight', 'rome', 'defense'], nouns: ['shield', 'armor', 'defense', 'crest'], size: 0.42, anchor: 'center', idle: ['wobble', 'pulse'], enter: ['drop-bounce', 'pop', 'slide-in']},
  {id: 'roman_helmet', label: 'Centurion Helmet', category: 'history', batch: 1, tags: ['rome', 'soldier', 'armor', 'battle'], nouns: ['helmet', 'galea', 'centurion', 'legion'], size: 0.32, anchor: 'bottom', idle: ['wobble', 'bob'], enter: ['drop-bounce', 'pop', 'spin-in']},
  {id: 'trireme_ship', label: 'Ancient Ship', category: 'history', batch: 1, tags: ['sea', 'greece', 'rome', 'navy'], nouns: ['ship', 'trireme', 'galley', 'sail', 'vessel'], size: 0.56, anchor: 'bottom', idle: ['bob', 'wobble'], enter: ['slide-in', 'pop', 'drop-bounce']},
  {id: 'catapult', label: 'Catapult', category: 'history', batch: 1, tags: ['siege', 'medieval', 'rome', 'war'], nouns: ['catapult', 'onager', 'trebuchet', 'siege'], size: 0.54, anchor: 'bottom', idle: ['wobble', 'pulse'], enter: ['drop-bounce', 'slide-in', 'pop']},
  {id: 'royal_crown', label: 'Royal Crown', category: 'history', batch: 1, tags: ['king', 'emperor', 'royalty', 'gold'], nouns: ['crown', 'king', 'queen', 'emperor', 'ruler'], size: 0.28, anchor: 'bottom', idle: ['bob', 'pulse'], enter: ['drop-bounce', 'pop', 'spin-in']},
  {id: 'wax_candle', label: 'Wax Candle', category: 'history', batch: 1, tags: ['light', 'medieval', 'night', 'fire'], nouns: ['candle', 'flame', 'wax', 'light'], size: 0.28, anchor: 'bottom', idle: ['flicker', 'pulse'], enter: ['pop', 'drop-bounce', 'slide-in']},
  {id: 'feather_quill', label: 'Quill & Ink', category: 'history', batch: 1, tags: ['writing', 'scholar', 'author', 'history'], nouns: ['quill', 'feather', 'ink', 'pen', 'write'], size: 0.26, anchor: 'bottom', idle: ['wobble', 'bob'], enter: ['pop', 'spin-in', 'slide-in']},
  {id: 'treasure_map', label: 'Ancient Map', category: 'history', batch: 1, tags: ['navigation', 'explore', 'history', 'chart'], nouns: ['map', 'chart', 'atlas', 'route'], size: 0.36, anchor: 'center', idle: ['bob', 'wobble'], enter: ['pop', 'slide-in', 'spin-in']},
  {id: 'brass_compass', label: 'Compass', category: 'history', batch: 1, tags: ['navigation', 'sea', 'explore', 'brass'], nouns: ['compass', 'north', 'direction', 'navigate'], size: 0.24, anchor: 'center', idle: ['wobble', 'spin'], enter: ['spin-in', 'pop', 'drop-bounce']},
  {id: 'oil_lantern', label: 'Oil Lantern', category: 'history', batch: 1, tags: ['light', 'night', 'medieval', 'explore'], nouns: ['lantern', 'lamp', 'light', 'torch'], size: 0.32, anchor: 'bottom', idle: ['flicker', 'wobble'], enter: ['drop-bounce', 'pop', 'slide-in']},
  {id: 'blacksmith_anvil', label: 'Anvil', category: 'history', batch: 1, tags: ['forge', 'craft', 'medieval', 'metal'], nouns: ['anvil', 'blacksmith', 'forge', 'iron'], size: 0.44, anchor: 'bottom', idle: ['pulse', 'wobble'], enter: ['drop-bounce', 'pop', 'slide-in']},
  {id: 'hourglass', label: 'Hourglass', category: 'history', batch: 1, tags: ['time', 'ancient', 'sand', 'countdown'], nouns: ['hourglass', 'time', 'timer', 'sand'], size: 0.30, anchor: 'bottom', idle: ['wobble', 'bob'], enter: ['pop', 'drop-bounce', 'spin-in']},
  {id: 'gladius_sword', label: 'Gladius Sword', category: 'history', batch: 1, tags: ['battle', 'rome', 'weapon', 'history'], nouns: ['sword', 'gladius', 'blade', 'weapon'], size: 0.38, anchor: 'center', idle: ['wobble', 'bob'], enter: ['spin-in', 'slide-in', 'pop']},
  {id: 'stone_tablet', label: 'Stone Tablet', category: 'history', batch: 1, tags: ['law', 'ancient', 'carving', 'history'], nouns: ['tablet', 'stone', 'law', 'inscription'], size: 0.38, anchor: 'bottom', idle: ['pulse', 'bob'], enter: ['drop-bounce', 'slide-in', 'pop']},
  {id: 'laurel_wreath', label: 'Laurel Wreath', category: 'history', batch: 1, tags: ['victory', 'rome', 'greece', 'award'], nouns: ['laurel', 'wreath', 'victory', 'emperor'], size: 0.32, anchor: 'center', idle: ['pulse', 'bob'], enter: ['pop', 'spin-in', 'slide-in']},
  {id: 'wax_seal_letter', label: 'Sealed Letter', category: 'history', batch: 1, tags: ['message', 'royal', 'history', 'mail'], nouns: ['letter', 'envelope', 'seal', 'message'], size: 0.28, anchor: 'center', idle: ['bob', 'wobble'], enter: ['slide-in', 'pop', 'spin-in']},
];

export const HISTORY_PROP_RENDERERS: Record<string, React.FC> = {
  amphora: () => (
    <g>
      {/* Twin handles */}
      <path d="M -18 -40 C -46 -34 -46 6 -24 14 M 18 -40 C 46 -34 46 6 24 14" fill="none" stroke={S.ink} strokeWidth={7} strokeLinecap="round" />
      <path d="M -18 -40 C -46 -34 -46 6 -24 14 M 18 -40 C 46 -34 46 6 24 14" fill="none" stroke={S.terracotta} strokeWidth={3} strokeLinecap="round" />
      {/* Body */}
      <path d="M -18 -46 L 18 -46 L 15 -22 C 36 -8 38 36 12 62 L -12 62 C -38 36 -36 -8 -15 -22 Z" fill={S.terracotta} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 6 -46 L 18 -46 L 15 -22 C 36 -8 38 36 12 62 L -2 62 C 16 38 18 -4 6 -22 Z" fill={S.terracottaShadow} />
      {/* Rim & pedestal foot */}
      <rect x={-24} y={-56} width={48} height={12} rx={5} fill={S.terracotta} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={-18} y={56} width={36} height={12} rx={4} fill={S.terracottaShadow} stroke={S.ink} strokeWidth={K.prop} />
      {/* Greek key decorative saffron band */}
      <path d="M -30 8 Q 0 14 30 8 M -29 20 Q 0 26 29 20" fill="none" stroke={S.saffron} strokeWidth={4} strokeLinecap="round" />
      <path d="M -21 -6 Q -24 14 -16 34" fill="none" stroke={S.white} strokeWidth={4} strokeLinecap="round" opacity={0.5} />
    </g>
  ),

  roman_column: () => (
    <g>
      <rect x={-26} y={-44} width={52} height={96} fill={S.cream} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={6} y={-44} width={20} height={96} fill={S.creamShadow} />
      {[-14, 0, 14].map((x) => (
        <line key={x} x1={x} y1={-36} x2={x} y2={46} stroke={S.ink} strokeWidth={K.detail} opacity={0.35} />
      ))}
      <line x1={-19} y1={-36} x2={-19} y2={42} stroke={S.white} strokeWidth={4} strokeLinecap="round" opacity={0.6} />
      {/* Ionic capital */}
      <rect x={-40} y={-62} width={80} height={18} rx={5} fill={S.cream} stroke={S.ink} strokeWidth={K.prop} />
      <circle cx={-32} cy={-44} r={11} fill={S.cream} stroke={S.ink} strokeWidth={K.prop} />
      <circle cx={-32} cy={-44} r={4} fill={S.creamShadow} stroke={S.ink} strokeWidth={2.5} />
      <circle cx={32} cy={-44} r={11} fill={S.creamShadow} stroke={S.ink} strokeWidth={K.prop} />
      <circle cx={32} cy={-44} r={4} fill={S.cream} stroke={S.ink} strokeWidth={2.5} />
      {/* Base plinth */}
      <rect x={-36} y={48} width={72} height={12} rx={3} fill={S.cream} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={-44} y={58} width={88} height={14} rx={4} fill={S.creamShadow} stroke={S.ink} strokeWidth={K.prop} />
    </g>
  ),

  gold_coin: () => (
    <g>
      <ellipse cx={6} cy={4} rx={48} ry={48} fill={S.saffronShadow} stroke={S.ink} strokeWidth={K.prop} />
      <circle cx={-2} cy={0} r={48} fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} />
      <circle cx={-2} cy={0} r={37} fill="none" stroke={S.saffronShadow} strokeWidth={4} />
      {/* Stamped laurel & profile emblem */}
      <path d="M -18 22 C -30 4 -24 -18 -8 -26 M 14 22 C 26 4 20 -18 4 -26" fill="none" stroke={S.ink} strokeWidth={K.detail} strokeLinecap="round" opacity={0.65} />
      <polygon points="-2,-18 4,-4 18,-4 7,5 11,18 -2,10 -15,18 -11,5 -22,-4 -8,-4" fill={S.cream} stroke={S.ink} strokeWidth={K.detail} strokeLinejoin="round" />
      <path d="M -34 -22 A 40 40 0 0 1 -8 -38" fill="none" stroke={S.white} strokeWidth={5} strokeLinecap="round" opacity={0.65} />
    </g>
  ),

  parchment_scroll: () => (
    <g transform="rotate(-12)">
      <rect x={-44} y={-44} width={88} height={88} rx={8} fill={S.cream} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={22} y={-44} width={22} height={88} rx={4} fill={S.creamShadow} />
      {/* Top & bottom wooden rollers */}
      <rect x={-54} y={-54} width={108} height={18} rx={9} fill={S.sand} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={-54} y={36} width={108} height={18} rx={9} fill={S.sandShadow} stroke={S.ink} strokeWidth={K.prop} />
      <circle cx={-56} cy={-45} r={7} fill={S.saffron} stroke={S.ink} strokeWidth={K.detail} />
      <circle cx={56} cy={-45} r={7} fill={S.saffronShadow} stroke={S.ink} strokeWidth={K.detail} />
      <circle cx={-56} cy={45} r={7} fill={S.saffron} stroke={S.ink} strokeWidth={K.detail} />
      <circle cx={56} cy={45} r={7} fill={S.saffronShadow} stroke={S.ink} strokeWidth={K.detail} />
      {/* Script lines + red ribbon */}
      {[-20, -6, 8, 22].map((y, i) => (
        <line key={y} x1={-28} y1={y} x2={i === 3 ? 6 : 26} y2={y} stroke={S.ink} strokeWidth={3.2} strokeLinecap="round" opacity={0.5} />
      ))}
      <circle cx={24} cy={22} r={10} fill={S.terracotta} stroke={S.ink} strokeWidth={K.detail} />
    </g>
  ),

  tower_shield: () => (
    <g>
      <path d="M -46 -56 L 46 -56 L 46 6 C 46 42 18 62 0 70 C -18 62 -46 42 -46 6 Z" fill={S.cobalt} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 0 -56 L 46 -56 L 46 6 C 46 42 18 62 0 70 Z" fill={S.cobaltShadow} />
      <path d="M -46 -56 L 46 -56 L 46 6 C 46 42 18 62 0 70 C -18 62 -46 42 -46 6 Z" fill="none" stroke={S.saffron} strokeWidth={8} />
      <path d="M -46 -56 L 46 -56 L 46 6 C 46 42 18 62 0 70 C -18 62 -46 42 -46 6 Z" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      {/* Central bronze boss & winged motif */}
      <path d="M -28 -8 L 28 -8 M 0 -36 L 0 38" stroke={S.saffron} strokeWidth={6} strokeLinecap="round" />
      <circle cx={0} cy={-4} r={15} fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} />
      <circle cx={-4} cy={-8} r={4} fill={S.white} opacity={0.75} />
    </g>
  ),

  roman_helmet: () => (
    <g>
      {/* Plumed terracotta crest + bronze crest holder */}
      <path d="M -48 -18 C -56 -64 -20 -74 14 -68 C 46 -62 56 -38 48 -16 Q 0 -30 -48 -18 Z" fill={S.terracotta} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 10 -68 C 44 -62 54 -38 48 -16 L 14 -24 Z" fill={S.terracottaShadow} />
      <rect x={-10} y={-28} width={20} height={14} rx={4} fill={S.saffronShadow} stroke={S.ink} strokeWidth={K.detail} />
      {/* Dark recessed visor interior behind cheek guards */}
      <path d="M -26 22 L 26 22 L 18 56 L -18 56 Z" fill={S.ink} opacity={0.22} />
      {/* Bronze helmet dome & cheek guards */}
      <path d="M -44 18 C -44 -34 44 -34 44 18 L 54 28 L 36 32 L 26 62 L 6 52 L 10 24 L -10 24 L -6 52 L -26 62 L -36 32 L -54 28 Z" fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 8 -20 C 32 -14 44 2 44 18 L 54 28 L 36 32 L 26 62 L 10 50 L 14 22 Z" fill={S.saffronShadow} />
      <path d="M -44 18 C -44 -34 44 -34 44 18 L 54 28 L 36 32 L 26 62 L 6 52 L 10 24 L -10 24 L -6 52 L -26 62 L -36 32 L -54 28 Z" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M -28 -8 Q -12 -22 6 -22" fill="none" stroke={S.white} strokeWidth={4.5} strokeLinecap="round" opacity={0.65} />
    </g>
  ),

  trireme_ship: () => (
    <g>
      {/* Mast & billowing cream square sail */}
      <line x1={0} y1={-56} x2={0} y2={24} stroke={S.ink} strokeWidth={6} strokeLinecap="round" />
      <path d="M -38 -42 Q 6 -52 44 -42 Q 52 -12 40 16 Q 4 8 -38 16 Q -28 -12 -38 -42 Z" fill={S.cream} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M -34 -14 Q 6 -22 44 -14" fill="none" stroke={S.terracotta} strokeWidth={7} />
      <path d="M -38 -42 Q 6 -52 44 -42 Q 52 -12 40 16 Q 4 8 -38 16 Q -28 -12 -38 -42 Z" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      {/* Wooden hull with curved bow ram */}
      <path d="M -64 20 L 58 20 Q 68 20 72 34 L 44 54 L -46 54 Q -60 40 -64 20 Z" fill={S.sandShadow} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M -52 38 L 54 38 L 44 54 L -46 54 Z" fill={S.terracottaShadow} />
      <path d="M -64 20 L 58 20 Q 68 20 72 34 L 44 54 L -46 54 Q -60 40 -64 20 Z" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      {/* Row of oars */}
      {[-32, -16, 0, 16, 32].map((ox) => (
        <line key={ox} x1={ox} y1={42} x2={ox - 10} y2={68} stroke={S.ink} strokeWidth={3.5} strokeLinecap="round" />
      ))}
      <circle cx={42} cy={30} r={5} fill={S.cream} stroke={S.ink} strokeWidth={2.5} />
    </g>
  ),

  catapult: () => (
    <g>
      {/* Outlined wooden throwing arm & stone boulder */}
      <line x1={-12} y1={32} x2={-42} y2={-44} stroke={S.ink} strokeWidth={16} strokeLinecap="round" />
      <line x1={-12} y1={32} x2={-42} y2={-44} stroke={S.sand} strokeWidth={8} strokeLinecap="round" />
      <path d="M -60 -36 Q -44 -20 -26 -38 L -34 -54 L -56 -52 Z" fill={S.terracotta} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <circle cx={-44} cy={-48} r={13} fill={S.creamShadow} stroke={S.ink} strokeWidth={K.prop} />
      {/* Timber frame */}
      <rect x={-52} y={24} width={104} height={20} rx={5} fill={S.sand} stroke={S.ink} strokeWidth={K.prop} />
      <path d="M 10 24 L 32 -28 L 46 -28 L 28 24 Z" fill={S.sandShadow} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <line x1={-36} y1={24} x2={34} y2={-22} stroke={S.ink} strokeWidth={3.5} strokeDasharray="6 4" />
      {/* Twin wooden spoked wheels */}
      {[-34, 34].map((wx) => (
        <g key={wx} transform={`translate(${wx}, 46)`}>
          <circle cx={0} cy={0} r={18} fill={S.terracottaShadow} stroke={S.ink} strokeWidth={K.prop} />
          <circle cx={0} cy={0} r={7} fill={S.saffron} stroke={S.ink} strokeWidth={K.detail} />
        </g>
      ))}
    </g>
  ),

  royal_crown: () => (
    <g>
      <path d="M -52 38 L -58 -24 L -24 6 L 0 -46 L 24 6 L 58 -24 L 52 38 Z" fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 0 -46 L 24 6 L 58 -24 L 52 38 L 6 38 Z" fill={S.saffronShadow} />
      <path d="M -52 38 L -58 -24 L -24 6 L 0 -46 L 24 6 L 58 -24 L 52 38 Z" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      {/* Crown band & gems */}
      <rect x={-54} y={28} width={108} height={22} rx={6} fill={S.terracotta} stroke={S.ink} strokeWidth={K.prop} />
      <circle cx={-30} cy={39} r={6} fill={S.cream} stroke={S.ink} strokeWidth={2.5} />
      <circle cx={0} cy={39} r={7.5} fill={S.tealSlate} stroke={S.ink} strokeWidth={2.5} />
      <circle cx={30} cy={39} r={6} fill={S.cream} stroke={S.ink} strokeWidth={2.5} />
      {/* Crown point orbs */}
      <circle cx={-58} cy={-28} r={7} fill={S.saffron} stroke={S.ink} strokeWidth={3} />
      <circle cx={0} cy={-50} r={8.5} fill={S.saffron} stroke={S.ink} strokeWidth={3} />
      <circle cx={58} cy={-28} r={7} fill={S.saffronShadow} stroke={S.ink} strokeWidth={3} />
    </g>
  ),

  wax_candle: () => (
    <g>
      {/* Flame glow & outer flame */}
      <circle cx={0} cy={-44} r={24} fill={S.saffron} opacity={0.28} />
      <path d="M -11 -26 Q -14 -48 0 -64 Q 14 -48 11 -26 Z" fill={S.terracotta} stroke={S.ink} strokeWidth={3.5} strokeLinejoin="round" />
      <path d="M -5 -28 Q -7 -42 0 -52 Q 7 -42 5 -28 Z" fill={S.saffron} />
      <line x1={0} y1={-26} x2={0} y2={-18} stroke={S.ink} strokeWidth={3.5} />
      {/* Dripping wax cylinder */}
      <rect x={-22} y={-18} width={44} height={68} rx={6} fill={S.cream} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={4} y={-18} width={18} height={68} rx={4} fill={S.creamShadow} />
      <path d="M -22 -12 Q -12 -2 -12 8 Q -6 14 -2 -4 Q 8 10 14 2 Q 22 6 22 -12" fill={S.cream} stroke={S.ink} strokeWidth={K.detail} strokeLinejoin="round" />
      {/* Brass saucer holder */}
      <path d="M -44 48 L 44 48 Q 36 66 0 66 Q -36 66 -44 48 Z" fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <circle cx={44} cy={52} r={10} fill="none" stroke={S.ink} strokeWidth={4} />
    </g>
  ),

  feather_quill: () => (
    <g>
      {/* Glass inkwell */}
      <rect x={-36} y={14} width={46} height={48} rx={10} fill={S.cobalt} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={-12} y={14} width={22} height={48} rx={6} fill={S.cobaltShadow} />
      <rect x={-24} y={2} width={22} height={14} rx={4} fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} />
      <line x1={-26} y1={24} x2={-26} y2={48} stroke={S.white} strokeWidth={4} strokeLinecap="round" opacity={0.55} />
      {/* Curved writing quill dipping into inkwell */}
      <path d="M -12 8 C 8 -14 20 -44 56 -64 C 52 -24 32 2 -6 12 Z" fill={S.cream} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 10 -24 C 24 -38 40 -52 56 -64 C 52 -32 38 -10 12 2 Z" fill={S.tealSlate} opacity={0.85} />
      <path d="M -14 14 Q 18 -24 54 -62" fill="none" stroke={S.ink} strokeWidth={4} strokeLinecap="round" />
    </g>
  ),

  treasure_map: () => (
    <g>
      {/* Folded 3-panel parchment map */}
      <path d="M -62 -38 L -20 -48 L 22 -36 L 62 -46 L 62 42 L 22 52 L -20 40 L -62 50 Z" fill={S.sand} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M -20 -48 L 22 -36 L 22 52 L -20 40 Z" fill={S.cream} stroke={S.ink} strokeWidth={K.detail} />
      <path d="M 22 -36 L 62 -46 L 62 42 L 22 52 Z" fill={S.sandShadow} stroke={S.ink} strokeWidth={K.detail} />
      {/* Coastline + dotted path + Terracotta X */}
      <path d="M -48 16 Q -18 -18 14 6 Q 32 18 44 -14" fill="none" stroke={S.ink} strokeWidth={3.5} strokeDasharray="6 6" strokeLinecap="round" />
      <path d="M 34 -24 L 52 -6 M 52 -24 L 34 -6" stroke={S.terracotta} strokeWidth={6} strokeLinecap="round" />
      <circle cx={-42} cy={-16} r={10} fill={S.tealSlate} stroke={S.ink} strokeWidth={2.5} opacity={0.8} />
    </g>
  ),

  brass_compass: () => (
    <g>
      {/* Top hanging ring */}
      <circle cx={0} cy={-56} r={11} fill="none" stroke={S.ink} strokeWidth={5} />
      <circle cx={0} cy={6} r={52} fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} />
      <circle cx={0} cy={6} r={40} fill={S.cream} stroke={S.ink} strokeWidth={K.prop} />
      {/* Cardinal ticks */}
      {[0, 90, 180, 270].map((a) => (
        <line key={a} x1={0} y1={-34} x2={0} y2={-26} transform={`translate(0, 6) rotate(${a})`} stroke={S.ink} strokeWidth={3.5} strokeLinecap="round" />
      ))}
      {/* Terracotta / Cobalt compass needle */}
      <g transform="translate(0, 6) rotate(32)">
        <polygon points="0,-30 9,0 -9,0" fill={S.terracotta} stroke={S.ink} strokeWidth={3} strokeLinejoin="round" />
        <polygon points="0,30 9,0 -9,0" fill={S.cobalt} stroke={S.ink} strokeWidth={3} strokeLinejoin="round" />
        <circle cx={0} cy={0} r={6} fill={S.saffron} stroke={S.ink} strokeWidth={3} />
      </g>
    </g>
  ),

  oil_lantern: () => (
    <g>
      <path d="M -18 -54 Q 0 -72 18 -54" fill="none" stroke={S.ink} strokeWidth={5} strokeLinecap="round" />
      <path d="M -32 -32 L 32 -32 L 18 -52 L -18 -52 Z" fill={S.cobaltShadow} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      {/* Glowing saffron glass chamber */}
      <rect x={-26} y={-32} width={52} height={68} rx={8} fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} />
      <ellipse cx={0} cy={2} rx={12} ry={18} fill={S.cream} />
      <line x1={-10} y1={-32} x2={-10} y2={36} stroke={S.ink} strokeWidth={3.5} />
      <line x1={10} y1={-32} x2={10} y2={36} stroke={S.ink} strokeWidth={3.5} />
      <rect x={-34} y={36} width={68} height={18} rx={6} fill={S.cobaltShadow} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={-26} y={54} width={52} height={12} rx={4} fill={S.ink} />
    </g>
  ),

  blacksmith_anvil: () => (
    <g>
      <path d="M -68 -16 L -34 -22 L 56 -22 L 56 8 L 28 16 L 34 44 L 54 56 L -48 56 L -28 44 L -24 14 Q -46 8 -68 -16 Z" fill={S.tealSlateShadow} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M -68 -16 L -34 -22 L 56 -22 L 56 -8 L -42 -8 Z" fill={S.tealSlate} />
      <path d="M -68 -16 L -34 -22 L 56 -22 L 56 8 L 28 16 L 34 44 L 54 56 L -48 56 L -28 44 L -24 14 Q -46 8 -68 -16 Z" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <line x1={-28} y1={-15} x2={38} y2={-15} stroke={S.white} strokeWidth={4} strokeLinecap="round" opacity={0.45} />
    </g>
  ),

  hourglass: () => (
    <g>
      {/* Glass bulbs */}
      <path d="M -32 -46 L 32 -46 C 32 -14 10 -6 6 0 C 10 6 32 14 32 46 L -32 46 C -32 14 -10 6 -6 0 C -10 -6 -32 -14 -32 -46 Z" fill={S.cream} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      {/* Trickling sand */}
      <path d="M -22 -24 L 22 -24 C 16 -10 6 -4 0 0 C -6 -4 -16 -10 -22 -24 Z" fill={S.saffron} />
      <path d="M 0 18 L 26 44 L -26 44 Z" fill={S.saffronShadow} />
      <line x1={0} y1={0} x2={0} y2={30} stroke={S.saffron} strokeWidth={3.5} strokeDasharray="4 4" />
      {/* Top & bottom wood frames + brass rods */}
      <line x1={-36} y1={-46} x2={-36} y2={46} stroke={S.saffronShadow} strokeWidth={5} />
      <line x1={36} y1={-46} x2={36} y2={46} stroke={S.saffronShadow} strokeWidth={5} />
      <rect x={-46} y={-58} width={92} height={14} rx={5} fill={S.terracotta} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={-46} y={44} width={92} height={14} rx={5} fill={S.terracottaShadow} stroke={S.ink} strokeWidth={K.prop} />
    </g>
  ),

  gladius_sword: () => (
    <g transform="rotate(42)">
      {/* Broad pointed Roman blade */}
      <path d="M -12 18 L -14 -46 L 0 -70 L 14 -46 L 12 18 Z" fill={S.cream} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 0 -70 L 14 -46 L 12 18 L 0 18 Z" fill={S.creamShadow} />
      <line x1={0} y1={-60} x2={0} y2={16} stroke={S.ink} strokeWidth={2.5} opacity={0.45} />
      {/* Guard, leather grip & saffron pommel */}
      <rect x={-28} y={16} width={56} height={12} rx={5} fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={-8} y={28} width={16} height={26} rx={4} fill={S.terracotta} stroke={S.ink} strokeWidth={K.prop} />
      <circle cx={0} cy={60} r={11} fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} />
    </g>
  ),

  stone_tablet: () => (
    <g>
      <path d="M -46 62 L -46 -26 A 46 38 0 0 1 46 -26 L 46 62 Z" fill={S.sand} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 16 -58 A 46 38 0 0 1 46 -26 L 46 62 L 22 62 L 22 -54 Z" fill={S.sandShadow} />
      <path d="M -46 62 L -46 -26 A 46 38 0 0 1 46 -26 L 46 62 Z" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      {/* Carved horizontal text grooves */}
      {[-28, -10, 8, 26, 42].map((y, i) => (
        <line key={y} x1={-28} y1={y} x2={i === 4 ? 8 : 26} y2={y} stroke={S.ink} strokeWidth={4} strokeLinecap="round" opacity={0.55} />
      ))}
      <path d="M -36 -22 L -36 38" stroke={S.white} strokeWidth={4} strokeLinecap="round" opacity={0.4} />
    </g>
  ),

  laurel_wreath: () => (
    <g>
      {/* Curved golden laurel stems */}
      <path d="M -8 50 C -58 34 -64 -26 -20 -52" fill="none" stroke={S.saffronShadow} strokeWidth={5.5} strokeLinecap="round" />
      <path d="M 8 50 C 58 34 64 -26 20 -52" fill="none" stroke={S.saffronShadow} strokeWidth={5.5} strokeLinecap="round" />
      {/* 5 pairs of pointed overlapping laurel leaves per branch */}
      {[
        {x: 24, y: -46, a: -52},
        {x: 42, y: -26, a: -22},
        {x: 49, y: -2, a: 6},
        {x: 44, y: 22, a: 34},
        {x: 28, y: 40, a: 58},
      ].map((lf, i) => (
        <g key={i}>
          {/* Left branch outer + inner pointed leaf */}
          <path
            d="M 0 0 Q -14 -12 -24 0 Q -14 12 0 0 Z"
            transform={`translate(${-lf.x}, ${lf.y}) rotate(${-lf.a})`}
            fill={i % 2 === 0 ? S.saffron : S.saffronShadow}
            stroke={S.ink}
            strokeWidth={3.2}
            strokeLinejoin="round"
          />
          <path
            d="M 0 0 Q 14 -12 24 0 Q 14 12 0 0 Z"
            transform={`translate(${lf.x}, ${lf.y}) rotate(${lf.a})`}
            fill={i % 2 === 0 ? S.saffron : S.saffronShadow}
            stroke={S.ink}
            strokeWidth={3.2}
            strokeLinejoin="round"
          />
        </g>
      ))}
      {/* Terracotta imperial bow at bottom */}
      <path d="M -4 52 L -20 68 L -8 66 L 0 54 L 8 66 L 20 68 L 4 52 Z" fill={S.terracotta} stroke={S.ink} strokeWidth={3.2} strokeLinejoin="round" />
      <circle cx={0} cy={49} r={9} fill={S.terracotta} stroke={S.ink} strokeWidth={3.5} />
    </g>
  ),

  wax_seal_letter: () => (
    <g transform="rotate(-6)">
      <rect x={-56} y={-38} width={112} height={76} rx={10} fill={S.cream} stroke={S.ink} strokeWidth={K.prop} />
      <path d="M -54 -34 L 0 12 L 54 -34" fill={S.creamShadow} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <line x1={-52} y1={34} x2={-14} y2={2} stroke={S.ink} strokeWidth={3} opacity={0.35} />
      <line x1={52} y1={34} x2={14} y2={2} stroke={S.ink} strokeWidth={3} opacity={0.35} />
      {/* Bold terracotta wax seal */}
      <circle cx={0} cy={12} r={16} fill={S.terracotta} stroke={S.ink} strokeWidth={K.prop} />
      <circle cx={0} cy={12} r={8} fill={S.terracottaShadow} />
      <circle cx={-4} cy={7} r={3} fill={S.white} opacity={0.6} />
    </g>
  ),
};
