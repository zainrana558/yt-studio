import React from 'react';
import {STYLE as S, STROKE as K} from '../v2/palette';
import {PropManifestEntry} from './types';

/**
 * WORLD KIT 2 — PROP BATCH 2: SCIENCE (20 SVG Props)
 * Unified 160x160 coordinate system (-80..+80), Style Bible Ink #221B24, 4px outer / 3px detail.
 */
export const SCIENCE_PROP_MANIFEST: PropManifestEntry[] = [
  {id: 'erlenmeyer_flask', label: 'Lab Flask', category: 'science', batch: 2, tags: ['chemistry', 'lab', 'liquid', 'experiment'], nouns: ['flask', 'chemistry', 'potion', 'acid', 'lab'], size: 0.28, anchor: 'bottom', idle: ['bob', 'wobble'], enter: ['pop', 'drop-bounce', 'slide-in']},
  {id: 'microscope', label: 'Microscope', category: 'science', batch: 2, tags: ['biology', 'lab', 'cells', 'science'], nouns: ['microscope', 'cells', 'bacteria', 'zoom'], size: 0.38, anchor: 'bottom', idle: ['pulse', 'wobble'], enter: ['drop-bounce', 'slide-in', 'pop']},
  {id: 'atom_model', label: 'Atom', category: 'science', batch: 2, tags: ['physics', 'quantum', 'chemistry', 'energy'], nouns: ['atom', 'electron', 'nucleus', 'physics'], size: 0.30, anchor: 'center', idle: ['spin', 'pulse'], enter: ['spin-in', 'pop', 'slide-in']},
  {id: 'dna_helix', label: 'DNA Helix', category: 'science', batch: 2, tags: ['biology', 'genetics', 'life', 'health'], nouns: ['dna', 'genes', 'helix', 'genome'], size: 0.34, anchor: 'center', idle: ['bob', 'wobble'], enter: ['pop', 'spin-in', 'slide-in']},
  {id: 'brass_telescope', label: 'Telescope', category: 'science', batch: 2, tags: ['astronomy', 'space', 'stars', 'optics'], nouns: ['telescope', 'stars', 'astronomy', 'observe'], size: 0.44, anchor: 'bottom', idle: ['wobble', 'pulse'], enter: ['slide-in', 'drop-bounce', 'pop']},
  {id: 'space_rocket', label: 'Rocket', category: 'science', batch: 2, tags: ['space', 'launch', 'aerospace', 'fast'], nouns: ['rocket', 'spaceship', 'launch', 'orbit'], size: 0.42, anchor: 'center', idle: ['bob', 'flicker'], enter: ['slide-in', 'pop', 'spin-in']},
  {id: 'ringed_planet', label: 'Ringed Planet', category: 'science', batch: 2, tags: ['space', 'astronomy', 'saturn', 'cosmos'], nouns: ['planet', 'saturn', 'orbit', 'space'], size: 0.36, anchor: 'center', idle: ['bob', 'wobble'], enter: ['spin-in', 'pop', 'slide-in']},
  {id: 'horseshoe_magnet', label: 'Magnet', category: 'science', batch: 2, tags: ['physics', 'force', 'attract', 'electric'], nouns: ['magnet', 'magnetic', 'attract', 'poles'], size: 0.26, anchor: 'center', idle: ['wobble', 'pulse'], enter: ['pop', 'drop-bounce', 'spin-in']},
  {id: 'battery_cell', label: 'Battery', category: 'science', batch: 2, tags: ['energy', 'power', 'electric', 'charge'], nouns: ['battery', 'power', 'charge', 'electricity'], size: 0.28, anchor: 'bottom', idle: ['pulse', 'bob'], enter: ['drop-bounce', 'pop', 'slide-in']},
  {id: 'brass_gear', label: 'Mechanical Gear', category: 'science', batch: 2, tags: ['engineering', 'machine', 'system', 'work'], nouns: ['gear', 'cog', 'engine', 'mechanism'], size: 0.28, anchor: 'center', idle: ['spin', 'pulse'], enter: ['spin-in', 'pop', 'slide-in']},
  {id: 'lightbulb', label: 'Lightbulb', category: 'science', batch: 2, tags: ['idea', 'invention', 'electric', 'bright'], nouns: ['lightbulb', 'idea', 'bulb', 'electricity'], size: 0.28, anchor: 'center', idle: ['flicker', 'pulse'], enter: ['pop', 'drop-bounce', 'spin-in']},
  {id: 'mini_volcano', label: 'Volcano', category: 'science', batch: 2, tags: ['geology', 'lava', 'earth', 'eruption'], nouns: ['volcano', 'lava', 'magma', 'eruption'], size: 0.44, anchor: 'bottom', idle: ['pulse', 'flicker'], enter: ['drop-bounce', 'pop', 'slide-in']},
  {id: 'test_tube_rack', label: 'Test Tubes', category: 'science', batch: 2, tags: ['chemistry', 'lab', 'samples', 'test'], nouns: ['test tubes', 'samples', 'vials', 'lab'], size: 0.34, anchor: 'bottom', idle: ['bob', 'wobble'], enter: ['drop-bounce', 'slide-in', 'pop']},
  {id: 'beaker_cup', label: 'Lab Beaker', category: 'science', batch: 2, tags: ['chemistry', 'measure', 'liquid', 'lab'], nouns: ['beaker', 'cup', 'measure', 'chemical'], size: 0.26, anchor: 'bottom', idle: ['wobble', 'bob'], enter: ['drop-bounce', 'pop', 'slide-in']},
  {id: 'magnifying_glass', label: 'Magnifier', category: 'science', batch: 2, tags: ['inspect', 'clue', 'research', 'optics'], nouns: ['magnifying glass', 'lens', 'clue', 'search'], size: 0.28, anchor: 'center', idle: ['wobble', 'bob'], enter: ['pop', 'spin-in', 'slide-in']},
  {id: 'thermometer', label: 'Thermometer', category: 'science', batch: 2, tags: ['heat', 'temperature', 'climate', 'weather'], nouns: ['thermometer', 'temperature', 'heat', 'hot'], size: 0.30, anchor: 'bottom', idle: ['pulse', 'wobble'], enter: ['slide-in', 'pop', 'drop-bounce']},
  {id: 'prism_beam', label: 'Light Prism', category: 'science', batch: 2, tags: ['optics', 'light', 'physics', 'spectrum'], nouns: ['prism', 'light', 'spectrum', 'ray'], size: 0.32, anchor: 'bottom', idle: ['pulse', 'flicker'], enter: ['pop', 'spin-in', 'slide-in']},
  {id: 'balance_scale', label: 'Balance Scale', category: 'science', batch: 2, tags: ['weight', 'measure', 'justice', 'lab'], nouns: ['scale', 'balance', 'weight', 'mass'], size: 0.38, anchor: 'bottom', idle: ['wobble', 'bob'], enter: ['drop-bounce', 'pop', 'slide-in']},
  {id: 'satellite', label: 'Satellite', category: 'science', batch: 2, tags: ['space', 'orbit', 'signal', 'tech'], nouns: ['satellite', 'orbit', 'probe', 'gps'], size: 0.40, anchor: 'center', idle: ['bob', 'wobble'], enter: ['slide-in', 'spin-in', 'pop']},
  {id: 'fossil_ammonite', label: 'Ammonite Fossil', category: 'science', batch: 2, tags: ['geology', 'ancient', 'prehistoric', 'shell'], nouns: ['fossil', 'ammonite', 'ancient', 'dinosaur'], size: 0.30, anchor: 'center', idle: ['spin', 'pulse'], enter: ['drop-bounce', 'spin-in', 'pop']},
];

export const SCIENCE_PROP_RENDERERS: Record<string, React.FC> = {
  erlenmeyer_flask: () => (
    <g>
      {/* Floating bubbles */}
      <circle cx={-4} cy={-62} r={6} fill={S.tealSlate} stroke={S.ink} strokeWidth={3} />
      <circle cx={10} cy={-48} r={4.5} fill={S.cream} stroke={S.ink} strokeWidth={2.5} />
      {/* Glass flask silhouette */}
      <path d="M -14 -44 L 14 -44 L 14 -14 L 48 48 Q 52 60 38 60 L -38 60 Q -52 60 -48 48 L -14 -14 Z" fill={S.cream} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      {/* Bubbling teal solution */}
      <path d="M -28 14 Q -8 22 10 12 Q 24 6 30 16 L 46 48 Q 50 58 38 58 L -38 58 Q -50 58 -46 48 Z" fill={S.tealSlate} stroke={S.ink} strokeWidth={3.2} strokeLinejoin="round" />
      <path d="M 8 14 L 30 16 L 46 48 Q 50 58 38 58 L 8 58 Z" fill={S.tealSlateShadow} />
      <circle cx={-12} cy={38} r={6} fill={S.cream} opacity={0.7} />
      <circle cx={10} cy={46} r={4.5} fill={S.cream} opacity={0.7} />
      {/* Glass highlight & rim */}
      <line x1={-28} y1={24} x2={-38} y2={46} stroke={S.white} strokeWidth={4.5} strokeLinecap="round" opacity={0.65} />
      <rect x={-20} y={-50} width={40} height={10} rx={5} fill={S.cream} stroke={S.ink} strokeWidth={K.prop} />
    </g>
  ),

  microscope: () => (
    <g>
      {/* Curved cobalt C-arm */}
      <path d="M 10 -16 C 48 -14 48 44 10 46" fill="none" stroke={S.ink} strokeWidth={18} strokeLinecap="round" />
      <path d="M 10 -16 C 48 -14 48 44 10 46" fill="none" stroke={S.cobalt} strokeWidth={10} strokeLinecap="round" />
      {/* Base & specimen stage */}
      <rect x={-44} y={46} width={88} height={16} rx={6} fill={S.cobaltShadow} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={-38} y={20} width={56} height={10} rx={4} fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} />
      {/* Angled brass eyepiece tube */}
      <g transform="translate(-8, -14) rotate(22)">
        <rect x={-12} y={-44} width={24} height={62} rx={5} fill={S.cream} stroke={S.ink} strokeWidth={K.prop} />
        <rect x={2} y={-44} width={10} height={62} rx={3} fill={S.creamShadow} />
        <rect x={-16} y={-54} width={32} height={12} rx={4} fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} />
        <rect x={-8} y={18} width={16} height={14} rx={3} fill={S.terracotta} stroke={S.ink} strokeWidth={K.detail} />
      </g>
      <circle cx={26} cy={12} r={10} fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} />
    </g>
  ),

  atom_model: () => (
    <g>
      {[0, 60, 120].map((a) => (
        <ellipse
          key={a}
          cx={0}
          cy={0}
          rx={56}
          ry={22}
          transform={`rotate(${a})`}
          fill="none"
          stroke={S.cobalt}
          strokeWidth={5}
        />
      ))}
      {[0, 60, 120].map((a) => (
        <ellipse
          key={`i-${a}`}
          cx={0}
          cy={0}
          rx={56}
          ry={22}
          transform={`rotate(${a})`}
          fill="none"
          stroke={S.ink}
          strokeWidth={2.5}
          opacity={0.7}
        />
      ))}
      {/* Nucleus */}
      <circle cx={0} cy={0} r={16} fill={S.terracotta} stroke={S.ink} strokeWidth={K.prop} />
      <circle cx={-5} cy={-5} r={4.5} fill={S.white} opacity={0.65} />
      {/* Orbiting saffron electrons */}
      {[
        {x: 52, y: -8},
        {x: -30, y: -44},
        {x: -26, y: 46},
      ].map((e, i) => (
        <circle key={i} cx={e.x} cy={e.y} r={8.5} fill={S.saffron} stroke={S.ink} strokeWidth={3.5} />
      ))}
    </g>
  ),

  dna_helix: () => {
    // Clean mathematically symmetric double-helix (1.25 turns) with horizontal base-pair rungs!
    const steps = 24;
    const ptsA: string[] = [];
    const ptsB: string[] = [];
    for (let i = 0; i <= steps; i++) {
      const u = i / steps;
      const y = -56 + u * 112;
      const x = Math.sin(u * Math.PI * 2.2) * 24;
      ptsA.push(`${i === 0 ? 'M' : 'L'} ${x.toFixed(1)} ${y.toFixed(1)}`);
      ptsB.push(`${i === 0 ? 'M' : 'L'} ${(-x).toFixed(1)} ${y.toFixed(1)}`);
    }
    const dA = ptsA.join(' ');
    const dB = ptsB.join(' ');
    return (
      <g transform="rotate(26)">
        {[-44, -28, -12, 12, 28, 44].map((y, i) => {
          const u = (y + 56) / 112;
          const x = Math.sin(u * Math.PI * 2.2) * 22;
          return (
            <g key={y}>
              <line x1={-x} y1={y} x2={0} y2={y} stroke={i % 2 === 0 ? S.saffron : S.terracotta} strokeWidth={7} strokeLinecap="round" />
              <line x1={0} y1={y} x2={x} y2={y} stroke={i % 2 === 0 ? S.tealSlate : S.blush} strokeWidth={7} strokeLinecap="round" />
            </g>
          );
        })}
        <path d={dA} fill="none" stroke={S.ink} strokeWidth={13} strokeLinecap="round" strokeLinejoin="round" />
        <path d={dA} fill="none" stroke={S.cobalt} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" />
        <path d={dB} fill="none" stroke={S.ink} strokeWidth={13} strokeLinecap="round" strokeLinejoin="round" />
        <path d={dB} fill="none" stroke={S.terracotta} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" />
      </g>
    );
  },

  brass_telescope: () => (
    <g>
      {/* Wooden tripod legs */}
      <line x1={0} y1={6} x2={-38} y2={62} stroke={S.ink} strokeWidth={11} strokeLinecap="round" />
      <line x1={0} y1={6} x2={-38} y2={62} stroke={S.sandShadow} strokeWidth={4.5} strokeLinecap="round" />
      <line x1={0} y1={6} x2={38} y2={62} stroke={S.ink} strokeWidth={11} strokeLinecap="round" />
      <line x1={0} y1={6} x2={38} y2={62} stroke={S.sandShadow} strokeWidth={4.5} strokeLinecap="round" />
      <line x1={0} y1={6} x2={0} y2={64} stroke={S.ink} strokeWidth={10} strokeLinecap="round" />
      {/* Angled brass refractor barrel */}
      <g transform="translate(0, -14) rotate(-28)">
        <path d="M -52 -10 L 42 -20 L 42 20 L -52 10 Z" fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
        <path d="M -52 0 L 42 2 L 42 20 L -52 10 Z" fill={S.saffronShadow} />
        <rect x={42} y={-24} width={14} height={48} rx={4} fill={S.cobalt} stroke={S.ink} strokeWidth={K.prop} />
        <rect x={-62} y={-12} width={12} height={24} rx={3} fill={S.terracotta} stroke={S.ink} strokeWidth={K.prop} />
        <line x1={-36} y1={-6} x2={26} y2={-12} stroke={S.white} strokeWidth={4} strokeLinecap="round" opacity={0.6} />
      </g>
      <circle cx={0} cy={4} r={9} fill={S.terracotta} stroke={S.ink} strokeWidth={3.5} />
    </g>
  ),

  space_rocket: () => (
    <g transform="rotate(28)">
      {/* Exhaust flame */}
      <path d="M -14 38 Q 0 74 14 38 Z" fill={S.terracotta} stroke={S.ink} strokeWidth={3.5} strokeLinejoin="round" />
      <path d="M -7 38 Q 0 58 7 38 Z" fill={S.saffron} />
      {/* Side fins */}
      <path d="M -22 12 L -42 36 L -20 36 Z" fill={S.terracotta} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 22 12 L 42 36 L 20 36 Z" fill={S.terracottaShadow} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      {/* Fuselage */}
      <path d="M 0 -64 C 26 -38 28 8 20 38 L -20 38 C -28 8 -26 -38 0 -64 Z" fill={S.cream} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 4 -58 C 26 -34 28 8 20 38 L 6 38 C 12 8 12 -32 4 -58 Z" fill={S.creamShadow} />
      {/* Red nosecone */}
      <path d="M 0 -64 C 12 -52 19 -38 22 -28 L -22 -28 C -19 -38 -12 -52 0 -64 Z" fill={S.terracotta} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      {/* Cobalt porthole window */}
      <circle cx={0} cy={-4} r={13} fill={S.tealSlate} stroke={S.ink} strokeWidth={K.prop} />
      <circle cx={-4} cy={-8} r={4} fill={S.white} opacity={0.7} />
    </g>
  ),

  ringed_planet: () => (
    <g transform="rotate(-18)">
      {/* Back ring arc */}
      <path d="M -64 0 A 64 18 0 0 1 64 0" fill="none" stroke={S.ink} strokeWidth={13} />
      <path d="M -64 0 A 64 18 0 0 1 64 0" fill="none" stroke={S.saffron} strokeWidth={6} />
      {/* Planet sphere */}
      <circle cx={0} cy={0} r={38} fill={S.terracotta} stroke={S.ink} strokeWidth={K.prop} />
      <path d="M 10 -36 A 38 38 0 0 1 12 36 Q 28 18 28 -14 Z" fill={S.terracottaShadow} />
      <path d="M -34 -10 Q 0 -2 34 -10 M -36 10 Q 0 18 36 10" fill="none" stroke={S.sand} strokeWidth={6} opacity={0.85} />
      <circle cx={0} cy={0} r={38} fill="none" stroke={S.ink} strokeWidth={K.prop} />
      {/* Front ring arc overlapping planet */}
      <path d="M -64 0 A 64 18 0 0 0 64 0" fill="none" stroke={S.ink} strokeWidth={13} strokeLinecap="round" />
      <path d="M -64 0 A 64 18 0 0 0 64 0" fill="none" stroke={S.saffron} strokeWidth={6} strokeLinecap="round" />
    </g>
  ),

  horseshoe_magnet: () => (
    <g>
      {/* Electric spark ticks */}
      <path d="M -18 -56 L -12 -46 M 0 -62 L 0 -50 M 18 -56 L 12 -46" stroke={S.saffron} strokeWidth={5} strokeLinecap="round" />
      {/* U-shape terracotta horseshoe body */}
      <path d="M -40 -26 L -40 16 A 40 40 0 0 0 40 16 L 40 -26 L 18 -26 L 18 16 A 18 18 0 0 1 -18 16 L -18 -26 Z" fill={S.terracotta} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      {/* Steel cream tips */}
      <rect x={-40} y={-38} width={22} height={18} rx={3} fill={S.cream} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={18} y={-38} width={22} height={18} rx={3} fill={S.creamShadow} stroke={S.ink} strokeWidth={K.prop} />
      <path d="M -32 -14 L -32 14" stroke={S.white} strokeWidth={4} strokeLinecap="round" opacity={0.45} />
    </g>
  ),

  battery_cell: () => (
    <g>
      <rect x={-16} y={-58} width={32} height={12} rx={4} fill={S.sand} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={-36} y={-46} width={72} height={106} rx={12} fill={S.cobalt} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={14} y={-46} width={22} height={106} rx={8} fill={S.cobaltShadow} />
      {/* 3 Saffron charge bars */}
      {[-28, -4, 20].map((y) => (
        <rect key={y} x={-22} y={y} width={44} height={16} rx={4} fill={S.saffron} stroke={S.ink} strokeWidth={3} />
      ))}
      <rect x={-36} y={-46} width={72} height={106} rx={12} fill="none" stroke={S.ink} strokeWidth={K.prop} />
      <line x1={-27} y1={-34} x2={-27} y2={42} stroke={S.white} strokeWidth={4} strokeLinecap="round" opacity={0.45} />
    </g>
  ),

  brass_gear: () => (
    <g>
      {/* 8 gear teeth */}
      {Array.from({length: 8}, (_, i) => (
        <rect
          key={i}
          x={-11}
          y={-58}
          width={22}
          height={22}
          rx={5}
          transform={`rotate(${i * 45})`}
          fill={S.saffron}
          stroke={S.ink}
          strokeWidth={K.prop}
        />
      ))}
      <circle cx={0} cy={0} r={42} fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} />
      <path d="M 14 -38 A 42 42 0 0 1 14 38 Q 34 18 34 -18 Z" fill={S.saffronShadow} />
      <circle cx={0} cy={0} r={42} fill="none" stroke={S.ink} strokeWidth={K.prop} />
      <circle cx={0} cy={0} r={17} fill={S.cream} stroke={S.ink} strokeWidth={K.prop} />
      <path d="M -28 -22 A 34 34 0 0 1 -6 -34" fill="none" stroke={S.white} strokeWidth={4.5} strokeLinecap="round" opacity={0.65} />
    </g>
  ),

  lightbulb: () => (
    <g>
      {/* Radiant light rays */}
      {[-55, -25, 0, 25, 55].map((a) => (
        <line key={a} x1={0} y1={-56} x2={0} y2={-68} transform={`translate(0, -8) rotate(${a})`} stroke={S.saffron} strokeWidth={5} strokeLinecap="round" />
      ))}
      {/* Bulb glass */}
      <path d="M -20 26 C -22 14 -40 4 -40 -16 A 40 40 0 1 1 40 -16 C 40 4 22 14 20 26 Z" fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <circle cx={-12} cy={-26} r={12} fill={S.cream} opacity={0.8} />
      {/* Filament */}
      <path d="M -8 24 L -8 -8 Q 0 -16 8 -8 L 8 24" fill="none" stroke={S.ink} strokeWidth={3} strokeLinecap="round" opacity={0.65} />
      {/* Screw base */}
      <rect x={-18} y={26} width={36} height={24} rx={5} fill={S.tealSlate} stroke={S.ink} strokeWidth={K.prop} />
      <line x1={-16} y1={34} x2={16} y2={34} stroke={S.ink} strokeWidth={3} />
      <line x1={-16} y1={42} x2={16} y2={42} stroke={S.ink} strokeWidth={3} />
      <path d="M -10 50 L 10 50 L 6 60 L -6 60 Z" fill={S.ink} />
    </g>
  ),

  mini_volcano: () => (
    <g>
      {/* Smoke puffs */}
      <circle cx={6} cy={-50} r={14} fill={S.creamShadow} stroke={S.ink} strokeWidth={3} />
      <circle cx={22} cy={-60} r={11} fill={S.cream} stroke={S.ink} strokeWidth={3} />
      {/* Cone */}
      <polygon points="-64,54 -18,-32 18,-32 64,54" fill={S.tealSlateShadow} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <polygon points="4,-32 18,-32 64,54 14,54" fill={S.ink} opacity={0.28} />
      {/* Dripping terracotta/saffron lava crown */}
      <path d="M -20 -32 L 20 -32 L 26 -6 Q 16 4 8 -14 Q 0 12 -10 -12 Q -18 2 -24 -8 Z" fill={S.terracotta} stroke={S.ink} strokeWidth={3.5} strokeLinejoin="round" />
      <ellipse cx={0} cy={-32} rx={18} ry={6} fill={S.saffron} stroke={S.ink} strokeWidth={3} />
    </g>
  ),

  test_tube_rack: () => (
    <g>
      {/* 3 Colorful glass test tubes */}
      {[
        {x: -30, c: S.terracotta, h: 36},
        {x: 0, c: S.tealSlate, h: 48},
        {x: 30, c: S.saffron, h: 30},
      ].map((tb, i) => (
        <g key={i} transform={`translate(${tb.x}, 0)`}>
          <rect x={-10} y={-52} width={20} height={96} rx={10} fill={S.cream} stroke={S.ink} strokeWidth={K.prop} />
          <rect x={-8} y={42 - tb.h} width={16} height={tb.h} rx={8} fill={tb.c} />
          <rect x={-10} y={-52} width={20} height={96} rx={10} fill="none" stroke={S.ink} strokeWidth={K.prop} />
          <line x1={-13} y1={-52} x2={13} y2={-52} stroke={S.ink} strokeWidth={5} strokeLinecap="round" />
        </g>
      ))}
      {/* Wooden lab rack */}
      <rect x={-56} y={-10} width={112} height={14} rx={4} fill={S.sand} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={-56} y={42} width={112} height={16} rx={5} fill={S.sandShadow} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={-52} y={-10} width={12} height={62} fill={S.sand} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={40} y={-10} width={12} height={62} fill={S.sandShadow} stroke={S.ink} strokeWidth={K.prop} />
    </g>
  ),

  beaker_cup: () => (
    <g>
      <path d="M -42 -48 L -34 -40 L -34 48 Q -34 58 -22 58 L 28 58 Q 40 58 40 48 L 40 -48 Z" fill={S.cream} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M -32 4 Q -6 -4 14 6 Q 28 12 38 4 L 38 48 Q 38 56 28 56 L -22 56 Q -32 56 -32 48 Z" fill={S.saffron} />
      <path d="M 14 6 L 38 4 L 38 48 Q 38 56 28 56 L 14 56 Z" fill={S.saffronShadow} />
      <path d="M -42 -48 L -34 -40 L -34 48 Q -34 58 -22 58 L 28 58 Q 40 58 40 48 L 40 -48 Z" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      {/* Measurement graduation ticks */}
      {[-22, -4, 14, 32].map((y) => (
        <line key={y} x1={-32} y1={y} x2={-16} y2={y} stroke={S.ink} strokeWidth={3.2} strokeLinecap="round" opacity={0.7} />
      ))}
      <line x1={26} y1={-34} x2={26} y2={38} stroke={S.white} strokeWidth={4} strokeLinecap="round" opacity={0.55} />
    </g>
  ),

  magnifying_glass: () => (
    <g>
      {/* Wooden handle */}
      <path d="M 16 16 L 56 56" stroke={S.ink} strokeWidth={20} strokeLinecap="round" />
      <path d="M 16 16 L 56 56" stroke={S.terracotta} strokeWidth={11} strokeLinecap="round" />
      {/* Brass rim & clear teal-tinted lens */}
      <circle cx={-12} cy={-12} r={42} fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} />
      <circle cx={-12} cy={-12} r={31} fill="#D5ECEE" stroke={S.ink} strokeWidth={K.prop} />
      <path d="M -30 -24 A 24 24 0 0 1 -6 -34" fill="none" stroke={S.white} strokeWidth={5.5} strokeLinecap="round" />
    </g>
  ),

  thermometer: () => (
    <g>
      <path d="M -14 -56 A 14 14 0 0 1 14 -56 L 14 16 A 24 24 0 1 1 -14 16 Z" fill={S.cream} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <rect x={-5} y={-24} width={10} height={52} rx={5} fill={S.terracotta} />
      <circle cx={0} cy={34} r={16} fill={S.terracotta} stroke={S.ink} strokeWidth={3} />
      <circle cx={-5} cy={29} r={4.5} fill={S.white} opacity={0.7} />
      {[-42, -26, -10, 6].map((y) => (
        <line key={y} x1={16} y1={y} x2={28} y2={y} stroke={S.ink} strokeWidth={3.5} strokeLinecap="round" />
      ))}
    </g>
  ),

  prism_beam: () => (
    <g>
      {/* Incoming cream light ray */}
      <line x1={-70} y1={12} x2={-18} y2={-4} stroke={S.cream} strokeWidth={9} strokeLinecap="round" />
      <line x1={-70} y1={12} x2={-18} y2={-4} stroke={S.ink} strokeWidth={2.5} strokeLinecap="round" opacity={0.4} />
      {/* Dispersed Style Bible spectrum rays */}
      <line x1={16} y1={-10} x2={70} y2={-26} stroke={S.terracotta} strokeWidth={7} strokeLinecap="round" />
      <line x1={18} y1={-2} x2={70} y2={-6} stroke={S.saffron} strokeWidth={7} strokeLinecap="round" />
      <line x1={20} y1={6} x2={70} y2={14} stroke={S.tealSlate} strokeWidth={7} strokeLinecap="round" />
      <line x1={22} y1={14} x2={70} y2={34} stroke={S.cobalt} strokeWidth={7} strokeLinecap="round" />
      {/* Glass triangle prism */}
      <polygon points="0,-54 -48,48 48,48" fill="#E3F2F5" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <polygon points="0,-54 48,48 8,48" fill="#BBD8DF" />
      <polygon points="0,-54 -48,48 48,48" fill="none" stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <line x1={-10} y1={-22} x2={-32} y2={28} stroke={S.white} strokeWidth={5} strokeLinecap="round" opacity={0.75} />
    </g>
  ),

  balance_scale: () => (
    <g>
      {/* Stand */}
      <rect x={-32} y={48} width={64} height={14} rx={5} fill={S.saffronShadow} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={-6} y={-44} width={12} height={94} rx={4} fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} />
      {/* Tilted brass beam */}
      <line x1={-54} y1={-32} x2={54} y2={-40} stroke={S.ink} strokeWidth={11} strokeLinecap="round" />
      <line x1={-54} y1={-32} x2={54} y2={-40} stroke={S.saffron} strokeWidth={4.5} strokeLinecap="round" />
      {/* Left pan */}
      <line x1={-50} y1={-32} x2={-64} y2={8} stroke={S.ink} strokeWidth={3} />
      <line x1={-50} y1={-32} x2={-36} y2={8} stroke={S.ink} strokeWidth={3} />
      <path d="M -68 8 L -32 8 Q -36 26 -50 26 Q -64 26 -68 8 Z" fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      {/* Right pan */}
      <line x1={50} y1={-40} x2={36} y2={0} stroke={S.ink} strokeWidth={3} />
      <line x1={50} y1={-40} x2={64} y2={0} stroke={S.ink} strokeWidth={3} />
      <path d="M 32 0 L 68 0 Q 64 18 50 18 Q 36 18 32 0 Z" fill={S.saffronShadow} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <circle cx={0} cy={-44} r={9} fill={S.terracotta} stroke={S.ink} strokeWidth={3.5} />
    </g>
  ),

  satellite: () => (
    <g transform="rotate(-22)">
      {/* Twin cobalt solar arrays */}
      <rect x={-68} y={-18} width={44} height={36} rx={4} fill={S.cobalt} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={24} y={-18} width={44} height={36} rx={4} fill={S.cobalt} stroke={S.ink} strokeWidth={K.prop} />
      <line x1={-46} y1={-18} x2={-46} y2={18} stroke={S.cream} strokeWidth={2.5} opacity={0.65} />
      <line x1={-68} y1={0} x2={-24} y2={0} stroke={S.cream} strokeWidth={2.5} opacity={0.65} />
      <line x1={46} y1={-18} x2={46} y2={18} stroke={S.cream} strokeWidth={2.5} opacity={0.65} />
      <line x1={24} y1={0} x2={68} y2={0} stroke={S.cream} strokeWidth={2.5} opacity={0.65} />
      {/* Gold foil core */}
      <rect x={-20} y={-24} width={40} height={48} rx={8} fill={S.saffron} stroke={S.ink} strokeWidth={K.prop} />
      <rect x={4} y={-24} width={16} height={48} rx={5} fill={S.saffronShadow} />
      {/* Comms dish */}
      <path d="M -18 28 Q 0 48 18 28 Z" fill={S.cream} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <line x1={0} y1={38} x2={0} y2={52} stroke={S.ink} strokeWidth={3.5} />
      <circle cx={0} cy={54} r={5} fill={S.terracotta} stroke={S.ink} strokeWidth={2.5} />
    </g>
  ),

  fossil_ammonite: () => (
    <g>
      {/* Sandstone rock matrix */}
      <path d="M -52 10 C -58 -36 -20 -58 22 -50 C 56 -44 64 -4 50 32 C 38 62 -38 60 -52 10 Z" fill={S.sand} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
      <path d="M 14 -50 C 54 -44 64 -4 50 32 C 38 56 8 56 -4 48 Q 34 24 22 -48 Z" fill={S.sandShadow} />
      {/* Radial prehistoric shell chamber ribs */}
      {[0, 40, 80, 120, 160, 200, 240, 280, 320].map((a) => {
        const rad = (a * Math.PI) / 180;
        return (
          <line
            key={a}
            x1={(Math.cos(rad) * 14).toFixed(1)}
            y1={(Math.sin(rad) * 14).toFixed(1)}
            x2={(Math.cos(rad) * 38).toFixed(1)}
            y2={(Math.sin(rad) * 38).toFixed(1)}
            stroke={S.ink}
            strokeWidth={2.8}
            strokeLinecap="round"
            opacity={0.55}
          />
        );
      })}
      {/* Spiral ammonite shell */}
      <path
        d="M -2 2 C 8 -8 22 0 18 14 C 12 30 -16 32 -26 14 C -38 -10 -18 -40 12 -36 C 42 -32 48 10 26 36"
        fill="none"
        stroke={S.ink}
        strokeWidth={6}
        strokeLinecap="round"
      />
      <path
        d="M -2 2 C 8 -8 22 0 18 14 C 12 30 -16 32 -26 14 C -38 -10 -18 -40 12 -36 C 42 -32 48 10 26 36"
        fill="none"
        stroke={S.cream}
        strokeWidth={2.2}
        strokeLinecap="round"
      />
    </g>
  ),
};
