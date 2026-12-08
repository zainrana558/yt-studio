import React from 'react';
import {random, useCurrentFrame, useVideoConfig} from 'remotion';
import {STYLE as S, STROKE as K} from './v2/palette';

export type CrowdEra = 'ancient' | 'medieval' | '1800s' | 'modern' | 'scientist';
export type CrowdAction = 'sway' | 'cheer' | 'gasp' | 'walk';
export type BodyType = 'lean' | 'average' | 'broad';

export interface CrowdSpec {
  preset: CrowdEra;
  count: number;
  action: CrowdAction;
  layer?: 'back' | 'mid';
  seed?: number;
  /** Optional safe-zone split so extras flank left & right instead of hiding behind center host */
  flankHost?: boolean;
}

const ERA_PALETTES: Record<CrowdEra, {outfits: string[]; hats: number[]; accents: string[]}> = {
  ancient: {outfits: [S.cream, S.sand, S.terracotta, S.cobalt], hats: [0, 1, 2, 7], accents: [S.saffron, S.terracotta]},
  medieval: {outfits: [S.tealSlate, S.terracottaShadow, S.sandShadow, S.cobaltShadow], hats: [0, 3, 1, 7], accents: [S.saffron, S.sand]},
  '1800s': {outfits: [S.cobaltShadow, S.tealSlateShadow, S.sandShadow, S.terracottaShadow], hats: [4, 5, 7, 0], accents: [S.cream, S.saffron]},
  modern: {outfits: [S.cobalt, S.terracotta, S.tealSlate, S.saffron], hats: [0, 1, 5, 7], accents: [S.cream, S.blush]},
  scientist: {outfits: [S.cream, S.creamShadow, S.tealSlate, S.cream], hats: [0, 1, 6, 7], accents: [S.cobalt, S.saffron]},
};

const BODY_TYPES: BodyType[] = ['lean', 'average', 'broad'];
const SKIN_TONES = [S.cream, S.creamShadow, S.sand];

const CrowdPerson: React.FC<{
  idx: number;
  era: CrowdEra;
  action: CrowdAction;
  t: number;
  seed: number;
  scale: number;
}> = ({idx, era, action, t, seed, scale}) => {
  const palette = ERA_PALETTES[era];
  const r = (k: string) => random(`extra-${seed}-${idx}-${k}`);

  const bodyType = BODY_TYPES[Math.floor(r('body') * BODY_TYPES.length)];
  const outfitColor = palette.outfits[Math.floor(r('out') * palette.outfits.length)];
  const accentColor = palette.accents[Math.floor(r('acc') * palette.accents.length)];
  const hatIdx = palette.hats[Math.floor(r('hat') * palette.hats.length)];
  const skinColor = SKIN_TONES[Math.floor(r('skin') * SKIN_TONES.length)];

  const torsoW = bodyType === 'lean' ? 36 : bodyType === 'broad' ? 54 : 44;
  const phase = idx * 1.37 + seed * 0.9;

  const sway = Math.sin(t * 2.2 + phase) * 3.5;
  const cheerHop = action === 'cheer' ? Math.abs(Math.sin(t * 6.5 + phase)) * 18 : 0;
  const walkBob = action === 'walk' ? Math.abs(Math.sin(t * 8 + phase)) * 8 : 0;
  const gaspScaleY = action === 'gasp' ? 1.06 : 1;
  const armUp = action === 'cheer' ? -72 - Math.sin(t * 8 + phase) * 14 : action === 'gasp' ? -44 : 18;

  return (
    <g
      transform={`scale(${scale.toFixed(3)}) translate(0, ${(-cheerHop - walkBob).toFixed(1)}) rotate(${sway.toFixed(1)}) scale(${(1 / gaspScaleY).toFixed(3)}, ${gaspScaleY.toFixed(3)})`}
    >
      {/* Ground contact shadow */}
      <ellipse cx={0} cy={4} rx={torsoW * 0.8} ry={8} fill={S.ink} opacity={0.22} />
      {/* Legs */}
      <line x1={-12} y1={-46} x2={-14} y2={0} stroke={S.ink} strokeWidth={9} strokeLinecap="round" />
      <line x1={12} y1={-46} x2={14} y2={0} stroke={S.ink} strokeWidth={9} strokeLinecap="round" />
      {/* Arms */}
      <path d={`M ${-torsoW * 0.5} -106 Q ${-torsoW * 0.85} ${-86 + armUp * 0.5} ${-torsoW * 0.9} ${-66 + armUp}`} fill="none" stroke={S.ink} strokeWidth={7.5} strokeLinecap="round" />
      <path d={`M ${torsoW * 0.5} -106 Q ${torsoW * 0.85} ${-86 + armUp * 0.5} ${torsoW * 0.9} ${-66 + armUp}`} fill="none" stroke={S.ink} strokeWidth={7.5} strokeLinecap="round" />
      {/* Outfit torso */}
      <path
        d={`M ${-torsoW * 0.55} -122 L ${torsoW * 0.55} -122 L ${torsoW * 0.65} -40 L ${-torsoW * 0.65} -40 Z`}
        fill={outfitColor}
        stroke={S.ink}
        strokeWidth={K.prop}
        strokeLinejoin="round"
      />
      {/* Era sash/lapel detail */}
      {era === 'ancient' && <path d={`M ${-torsoW * 0.5} -120 L ${torsoW * 0.55} -74`} stroke={accentColor} strokeWidth={8} strokeLinecap="round" />}
      {era === 'scientist' && <line x1={0} y1={-120} x2={0} y2={-42} stroke={S.ink} strokeWidth={3} opacity={0.45} />}
      {era !== 'ancient' && <rect x={-torsoW * 0.58} y={-74} width={torsoW * 1.16} height={11} rx={3} fill={accentColor} stroke={S.ink} strokeWidth={2.5} />}
      {/* Head */}
      <circle cx={0} cy={-152} r={28} fill={skinColor} stroke={S.ink} strokeWidth={K.prop} />
      {/* Simple lower-contrast background extra eyes (never compete with hero!) */}
      <circle cx={-9} cy={-154} r={3.5} fill={S.ink} />
      <circle cx={9} cy={-154} r={3.5} fill={S.ink} />
      {action === 'gasp' ? (
        <circle cx={0} cy={-140} r={5.5} fill={S.mouthDark} stroke={S.ink} strokeWidth={2.5} />
      ) : (
        <path d={action === 'cheer' ? 'M -8 -142 Q 0 -132 8 -142' : 'M -6 -140 Q 0 -137 6 -140'} fill="none" stroke={S.ink} strokeWidth={3} strokeLinecap="round" />
      )}
      {/* 8 Parametric Hat/Hair presets */}
      {hatIdx === 0 && <path d="M -27 -158 C -26 -184 26 -184 27 -158 Q 0 -168 -27 -158 Z" fill={S.ink} />}
      {hatIdx === 1 && (
        <g fill={S.terracottaShadow} stroke={S.ink} strokeWidth={3}>
          <circle cx={-18} cy={-174} r={10} />
          <circle cx={0} cy={-180} r={12} />
          <circle cx={18} cy={-174} r={10} />
        </g>
      )}
      {hatIdx === 2 && <path d="M -24 -172 Q 0 -184 24 -172" fill="none" stroke={S.saffron} strokeWidth={6} strokeLinecap="round" />}
      {hatIdx === 3 && <path d="M -30 -150 C -34 -190 34 -190 30 -150 L 34 -124 L 22 -124 L 22 -152 Q 0 -174 -22 -152 L -22 -124 L -34 -124 Z" fill={accentColor} stroke={S.ink} strokeWidth={3.5} />}
      {hatIdx === 4 && (
        <g fill={S.ink} stroke={S.ink} strokeWidth={3}>
          <rect x={-32} y={-176} width={64} height={8} rx={3} />
          <rect x={-20} y={-208} width={40} height={34} rx={4} />
        </g>
      )}
      {hatIdx === 5 && <path d="M -26 -166 C -26 -186 24 -186 26 -166 L 38 -164 L -26 -164 Z" fill={S.cobalt} stroke={S.ink} strokeWidth={3.5} strokeLinejoin="round" />}
      {hatIdx === 6 && (
        <g>
          <path d="M -26 -160 C -26 -186 26 -186 26 -160 Z" fill={S.ink} />
          <circle cx={-10} cy={-170} r={8} fill={S.tealSlate} stroke={S.ink} strokeWidth={3} />
          <circle cx={10} cy={-170} r={8} fill={S.tealSlate} stroke={S.ink} strokeWidth={3} />
        </g>
      )}
      {hatIdx === 7 && (
        <g fill={S.ink}>
          <path d="M -27 -158 C -26 -184 26 -184 27 -158 Z" />
          <circle cx={0} cy={-188} r={11} />
        </g>
      )}
    </g>
  );
};

/**
 * Parametric Background Crowd Generator (Style Bible: 0.78-0.85u height, 4px strokes, lower contrast so host pops!)
 */
export const CrowdExtras: React.FC<{spec: CrowdSpec; groundY?: number}> = ({spec, groundY = 1480}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / Math.max(1, fps);
  const seed = spec.seed ?? 11;
  const count = Math.max(1, Math.min(8, spec.count));

  // Position extras neatly flanking left & right of center host (x = 130..315 & x = 765..925)
  const slots = spec.flankHost !== false
    ? [145, 905, 255, 815, 95, 955, 210, 865]
    : [160, 310, 460, 620, 770, 910, 230, 840];

  return (
    <svg
      viewBox="0 0 1080 1920"
      width="100%"
      height="100%"
      style={{position: 'absolute', inset: 0, pointerEvents: 'none', opacity: 0.9}}
    >
      {Array.from({length: count}, (_, i) => {
        const baseX = slots[i % slots.length];
        const walkShift = spec.action === 'walk' ? (((t * (42 + (i % 3) * 14) + i * 190) % 1220) - 70) : baseX;
        const depthScale = 2.65 + (i % 2) * 0.25; // ~0.72-0.82u of hero Cyrus height!
        return (
          <g key={i} transform={`translate(${walkShift.toFixed(1)}, ${groundY - 4})`}>
            <CrowdPerson idx={i} era={spec.preset} action={spec.action} t={t} seed={seed} scale={depthScale} />
          </g>
        );
      })}
    </svg>
  );
};
