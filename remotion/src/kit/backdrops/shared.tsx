import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {STYLE} from '../v2/palette';
import {BackdropVariant} from './types';

/**
 * Shared atmospheric palette helpers derived strictly from the Style Bible's 8 core colors
 * (Espresso Ink #221B24, Warm Paper Cream #FFF4E4, Saffron #F4B942, Terracotta #D95D39,
 *  Cobalt #2E5B9A, Dusty Teal-Slate #3E7E8C, Warm Sand #E3C08D, Blush Coral #F28482)
 * plus muted atmospheric tints for far-horizon depth and night skies.
 */
export const WORLD_COLORS = {
  ink: STYLE.ink,
  cream: STYLE.cream,
  creamShadow: STYLE.creamShadow,
  saffron: STYLE.saffron,
  saffronShadow: STYLE.saffronShadow,
  terracotta: STYLE.terracotta,
  terracottaShadow: STYLE.terracottaShadow,
  cobalt: STYLE.cobalt,
  cobaltShadow: STYLE.cobaltShadow,
  teal: STYLE.tealSlate,
  tealShadow: STYLE.tealSlateShadow,
  sand: STYLE.sand,
  sandShadow: STYLE.sandShadow,
  blush: STYLE.blush,
  blushShadow: STYLE.blushShadow,
  white: STYLE.white,
  // Atmospheric sky / far-depth tints (harmony with Cobalt, Teal, Cream & Ink — zero neon/purple/candy!)
  daySkyTop: '#4A89B8',
  daySkyMid: '#8CC4D6',
  daySkyLow: '#F7E7CE',
  warmSkyTop: '#D97B4A',
  warmSkyMid: '#F2B872',
  warmSkyLow: '#FCE8C8',
  nightSkyTop: '#161D2E',
  nightSkyMid: '#243554',
  nightSkyLow: '#334E6E',
  farDayStone: '#9EB3C2',
  farDayWarm: '#C8B097',
  farNightSlate: '#293A52',
  farNightDeep: '#1E2C42',
  foliageDay: '#3B6F68',
  foliageDayLight: '#568B7D',
  foliageDayDark: '#284F4C',
  foliageNight: '#1D3944',
  foliageNightDark: '#142834',
  snowLit: '#FAF3E8',
  snowShade: '#BDD0DE',
  snowNight: '#7C9BB5',
  snowNightShade: '#4B6985',
  stoneLit: '#D9CBB7',
  stoneMid: '#B9A791',
  stoneDark: '#8F7E6B',
  stoneNight: '#43536B',
  stoneNightDark: '#2E3B50',
  lavaBright: '#F4B942',
  lavaHot: '#E86A33',
  lavaDeep: '#9E3320',
} as const;

export function useBackdropTime(animate = true, timeSec?: number): number {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (timeSec !== undefined) return timeSec;
  return animate ? frame / Math.max(1, fps) : 0;
}

/** Shared depth blur filters (far horizon soft atmospheric blur + foreground framing lens blur) */
export const DepthFilters: React.FC<{uid: string}> = ({uid}) => (
  <>
    <filter id={`blur-far-${uid}`} x="-10%" y="-10%" width="120%" height="120%">
      <feGaussianBlur stdDeviation="1.3" />
    </filter>
    <filter id={`blur-fg-${uid}`} x="-15%" y="-15%" width="130%" height="130%">
      <feGaussianBlur stdDeviation="1.8" />
    </filter>
    <filter id={`glow-soft-${uid}`} x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="8" result="b" />
      <feMerge>
        <feMergeNode in="b" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
  </>
);

/** Sky gradient background (gradients permitted strictly on skies per Style Bible!) */
export const SkyGradient: React.FC<{
  uid: string;
  top: string;
  mid: string;
  bottom: string;
  height?: number;
}> = ({uid, top, mid, bottom, height = 1520}) => (
  <>
    <defs>
      <linearGradient id={`sky-${uid}`} x1="0%" y1="0%" x2="0%" y2="100%">
        <stop offset="0%" stopColor={top} />
        <stop offset="56%" stopColor={mid} />
        <stop offset="100%" stopColor={bottom} />
      </linearGradient>
    </defs>
    <rect x={-160} y={-80} width={1400} height={height} fill={`url(#sky-${uid})`} />
  </>
);

/** Twinkling stylized stars + optional crescent moon for night variants */
export const NightSkyDecor: React.FC<{
  t: number;
  moonX?: number;
  moonY?: number;
  moonR?: number;
  crescent?: boolean;
  starCount?: number;
}> = ({t, moonX = 835, moonY = 230, moonR = 54, crescent = true, starCount = 26}) => {
  const stars = Array.from({length: starCount}, (_, i) => {
    const sx = ((i * 197 + 73) % 1020) + 30;
    const sy = ((i * 131 + 41) % 620) + 45;
    const r = i % 5 === 0 ? 4.2 : i % 3 === 0 ? 3.0 : 2.1;
    const twinkle = 0.45 + 0.55 * (0.5 + 0.5 * Math.sin(t * (2.2 + (i % 4) * 0.7) + i * 1.3));
    return {sx, sy, r, twinkle, sparkle: i % 5 === 0};
  });

  return (
    <g>
      {stars.map((s, idx) =>
        s.sparkle ? (
          <g key={idx} transform={`translate(${s.sx}, ${s.sy})`} opacity={s.twinkle}>
            <path
              d={`M 0 ${-s.r * 2.2} L ${s.r * 0.55} ${-s.r * 0.55} L ${s.r * 2.2} 0 L ${s.r * 0.55} ${s.r * 0.55} L 0 ${s.r * 2.2} L ${-s.r * 0.55} ${s.r * 0.55} L ${-s.r * 2.2} 0 L ${-s.r * 0.55} ${-s.r * 0.55} Z`}
              fill={STYLE.cream}
            />
          </g>
        ) : (
          <circle key={idx} cx={s.sx} cy={s.sy} r={s.r} fill={STYLE.cream} opacity={s.twinkle} />
        ),
      )}
      {/* Stylized Moon */}
      <g transform={`translate(${moonX}, ${moonY})`}>
        <circle cx={0} cy={0} r={moonR * 1.65} fill={STYLE.saffron} opacity={0.12} />
        {crescent ? (
          <path
            d={`M ${-moonR * 0.2} ${-moonR} A ${moonR} ${moonR} 0 1 0 ${moonR * 0.85} ${moonR * 0.52} A ${moonR * 0.78} ${moonR * 0.78} 0 1 1 ${-moonR * 0.2} ${-moonR} Z`}
            fill={STYLE.cream}
            stroke={STYLE.ink}
            strokeWidth={3.5}
            strokeLinejoin="round"
          />
        ) : (
          <>
            <circle cx={0} cy={0} r={moonR} fill={STYLE.cream} stroke={STYLE.ink} strokeWidth={3.5} />
            <circle cx={-16} cy={-12} r={9} fill={STYLE.creamShadow} />
            <circle cx={14} cy={10} r={12} fill={STYLE.creamShadow} />
            <circle cx={6} cy={-20} r={6} fill={STYLE.creamShadow} />
          </>
        )}
      </g>
    </g>
  );
};

/** Stylized outlined cartoon sun with gentle rotating rays */
export const DaySun: React.FC<{x?: number; y?: number; r?: number; t: number; warm?: boolean}> = ({
  x = 840,
  y = 225,
  r = 56,
  t,
  warm = false,
}) => (
  <g transform={`translate(${x}, ${y})`}>
    <circle cx={0} cy={0} r={r * 1.9} fill={warm ? STYLE.saffron : STYLE.cream} opacity={0.22} />
    <circle cx={0} cy={0} r={r * 1.35} fill={STYLE.saffron} opacity={0.28} />
    <g transform={`rotate(${(t * 6).toFixed(1)})`}>
      {Array.from({length: 10}, (_, i) => {
        const ang = (i * 36 * Math.PI) / 180;
        const x1 = Math.cos(ang) * (r + 12);
        const y1 = Math.sin(ang) * (r + 12);
        const x2 = Math.cos(ang) * (r + 28);
        const y2 = Math.sin(ang) * (r + 28);
        return (
          <line
            key={i}
            x1={x1.toFixed(1)}
            y1={y1.toFixed(1)}
            x2={x2.toFixed(1)}
            y2={y2.toFixed(1)}
            stroke={STYLE.saffron}
            strokeWidth={5}
            strokeLinecap="round"
            opacity={0.75}
          />
        );
      })}
    </g>
    <circle
      cx={0}
      cy={0}
      r={r}
      fill={warm ? STYLE.saffron : '#FCE295'}
      stroke={STYLE.ink}
      strokeWidth={3.5}
    />
    <path
      d={`M ${-r * 0.55} ${-r * 0.25} A ${r * 0.65} ${r * 0.65} 0 0 1 ${-r * 0.1} ${-r * 0.62}`}
      fill="none"
      stroke={STYLE.white}
      strokeWidth={4.5}
      strokeLinecap="round"
      opacity={0.7}
    />
  </g>
);

/** Crisp flat-outlined drifting cartoon cloud (flat bottom + cel-shadow band + Espresso Ink stroke) */
export const OutlinedCloud: React.FC<{
  x: number;
  y: number;
  scale?: number;
  t: number;
  speed?: number;
  variant: BackdropVariant;
  tint?: string;
}> = ({x, y, scale = 1, t, speed = 14, variant, tint}) => {
  const wrappedX = (((x + t * speed + 260) % 1560) + 1560) % 1560 - 260;
  const fill = tint ?? (variant === 'day' ? STYLE.cream : '#3A4F6E');
  const shadow = variant === 'day' ? '#E4DACB' : '#2A3C57';
  const strokeOpacity = variant === 'day' ? 0.72 : 0.65;

  return (
    <g transform={`translate(${wrappedX.toFixed(1)}, ${y}) scale(${scale})`}>
      <path
        d="M -78 22 C -94 22 -96 -2 -74 -6 C -70 -30 -38 -42 -18 -26 C -6 -52 34 -52 46 -24 C 72 -28 92 -8 84 14 C 90 20 84 22 72 22 Z"
        fill={fill}
      />
      <path
        d="M -82 12 Q 0 18 82 10 L 78 22 L -78 22 Z"
        fill={shadow}
        opacity={0.75}
      />
      <path
        d="M -78 22 C -94 22 -96 -2 -74 -6 C -70 -30 -38 -42 -18 -26 C -6 -52 34 -52 46 -24 C 72 -28 92 -8 84 14 C 90 20 84 22 72 22 Z"
        fill="none"
        stroke={STYLE.ink}
        strokeWidth={3.2}
        strokeLinejoin="round"
        opacity={strokeOpacity}
      />
    </g>
  );
};

/** Ambient drifting flock of distant outlined birds */
export const FlyingBirds: React.FC<{
  baseX: number;
  baseY: number;
  t: number;
  count?: number;
  color?: string;
  speed?: number;
}> = ({baseX, baseY, t, count = 4, color = STYLE.ink, speed = 28}) => (
  <g>
    {Array.from({length: count}, (_, i) => {
      const bx = (((baseX + i * 38 + t * speed + 120) % 1320) + 1320) % 1320 - 120;
      const by = baseY + (i % 2 === 0 ? -12 : 14) * (i * 0.5 + 1) + Math.sin(t * 2.5 + i) * 6;
      const flap = Math.sin(t * 7.5 + i * 1.4) * 7;
      const s = 0.72 + (i % 3) * 0.16;
      return (
        <path
          key={i}
          transform={`translate(${bx.toFixed(1)}, ${by.toFixed(1)}) scale(${s})`}
          d={`M -16 ${flap.toFixed(1)} Q -7 ${(-8 - flap * 0.3).toFixed(1)} 0 0 Q 7 ${(-8 - flap * 0.3).toFixed(1)} 16 ${flap.toFixed(1)}`}
          fill="none"
          stroke={color}
          strokeWidth={3.2}
          strokeLinecap="round"
          strokeLinejoin="round"
          opacity={0.75}
        />
      );
    })}
  </g>
);

/** Flickering wall torch or brazier flame (ambient animation — glows warmly at night!) */
export const FlickeringFlame: React.FC<{
  x: number;
  y: number;
  scale?: number;
  t: number;
  seed?: number;
  variant: BackdropVariant;
}> = ({x, y, scale = 1, t, seed = 0, variant}) => {
  const flick = Math.sin(t * 15 + seed * 3.1) * 0.12 + Math.cos(t * 23 + seed) * 0.08;
  const sway = Math.sin(t * 11 + seed * 2) * 3.5;
  const glowOpacity = variant === 'night' ? 0.34 + flick * 0.3 : 0.14;
  return (
    <g transform={`translate(${x}, ${y}) scale(${scale})`}>
      <circle cx={0} cy={-16} r={48 + flick * 18} fill={STYLE.saffron} opacity={glowOpacity} />
      <circle cx={0} cy={-14} r={24 + flick * 8} fill={STYLE.terracotta} opacity={glowOpacity * 0.9} />
      <path
        d={`M -12 0 Q -15 -18 ${sway.toFixed(1)} ${(-38 - flick * 22).toFixed(1)} Q 15 -18 12 0 Z`}
        fill={STYLE.terracotta}
        stroke={STYLE.ink}
        strokeWidth={3.2}
        strokeLinejoin="round"
      />
      <path
        d={`M -6 -2 Q -8 -14 ${(sway * 0.6).toFixed(1)} ${(-25 - flick * 14).toFixed(1)} Q 8 -14 6 -2 Z`}
        fill={STYLE.saffron}
      />
      <ellipse cx={0} cy={-6} rx={3.5} ry={5} fill={STYLE.cream} />
    </g>
  );
};

/** Helper to wrap a parallax layer with horizontal shift and optional filter */
export const ParallaxLayer: React.FC<{
  speed: number;
  panX: number;
  filter?: string;
  opacity?: number;
  children: React.ReactNode;
}> = ({speed, panX, filter, opacity = 1, children}) => (
  <g
    transform={`translate(${(-panX * speed).toFixed(1)}, 0)`}
    filter={filter}
    opacity={opacity}
  >
    {children}
  </g>
);
