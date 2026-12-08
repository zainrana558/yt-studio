import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {STYLE, STROKE} from './palette';

export type SidekickMood = 'idle' | 'blink' | 'eyebrow' | 'shocked' | 'smug' | 'laugh';

export interface SidekickProps {
  mood?: SidekickMood;
  size?: number;
  silhouette?: boolean;
  animate?: boolean;
  /** External upward hop/lift in SVG units (keeps floor contact shadow grounded while scaling & fading!) */
  hopY?: number;
}

/**
 * SIDEKICK — "CRUMB" (Deadpan Pocket Pigeon / Burrowing-Owl Sidekick, ~0.30u host height)
 * Uses 4px prop/sidekick outlines, 3px detail lines, flat ~20% cel-shadow + highlight stripe,
 * and strictly uses the 8-color Master Palette.
 */
export const Sidekick: React.FC<SidekickProps> = ({
  mood = 'idle',
  size = 240,
  silhouette = false,
  animate = false,
  hopY = 0,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = animate ? frame / fps : 0;
  const uid = React.useId().replace(/:/g, '');
  const filterId = `sil-sk-${uid}`;

  const isShocked = mood === 'shocked';
  const isLaugh = mood === 'laugh';
  const isSmug = mood === 'smug';

  // Alive subtle breathing, head-feather bob & deadpan sway (never frozen!)
  const breath = animate ? Math.sin(t * 2 * Math.PI * 0.72) : 0;
  const sway = animate ? Math.sin(t * 2 * Math.PI * 0.46) * 2.4 : 0;
  const laughBob = isLaugh && animate ? Math.abs(Math.sin(t * 14)) * 6 : 0;
  const tuftWiggle = animate ? Math.sin(t * 2 * Math.PI * 0.72 - 0.6) * 6 : 0;

  const jumpY = (isShocked ? 20 : isLaugh ? 6 : 0) + laughBob + Math.max(0, hopY);
  const shadowScale = Math.max(0.4, 1 - jumpY / 140);
  const shadowAlpha = Math.max(0.06, 0.26 * (1 - jumpY / 130));
  const bodyTilt = (isLaugh ? -10 : isSmug ? 6 : mood === 'eyebrow' ? -4 : 0) + sway;
  const scaleY = (isShocked ? 1.08 : isLaugh ? 0.96 : 1) * (1 + breath * 0.018);
  const scaleX = 1 / scaleY;

  const renderEyes = () => {
    const lx = -22;
    const rx = 22;
    const ey = -102;

    if (mood === 'blink') {
      return (
        <g>
          <line x1={lx - 13} y1={ey + 2} x2={lx + 13} y2={ey + 2} stroke={STYLE.ink} strokeWidth={4.5} strokeLinecap="round" />
          <line x1={rx - 13} y1={ey + 2} x2={rx + 13} y2={ey + 2} stroke={STYLE.ink} strokeWidth={4.5} strokeLinecap="round" />
          <line x1={lx - 13} y1={ey - 10} x2={lx + 11} y2={ey - 10} stroke={STYLE.ink} strokeWidth={4.5} strokeLinecap="round" />
          <line x1={rx - 11} y1={ey - 10} x2={rx + 13} y2={ey - 10} stroke={STYLE.ink} strokeWidth={4.5} strokeLinecap="round" />
        </g>
      );
    }

    if (mood === 'laugh') {
      return (
        <g>
          <path d={`M ${lx - 13} ${ey + 4} Q ${lx} ${ey - 12} ${lx + 13} ${ey + 4}`} fill="none" stroke={STYLE.ink} strokeWidth={4.8} strokeLinecap="round" />
          <path d={`M ${rx - 13} ${ey + 4} Q ${rx} ${ey - 12} ${rx + 13} ${ey + 4}`} fill="none" stroke={STYLE.ink} strokeWidth={4.8} strokeLinecap="round" />
          <ellipse cx={lx - 10} cy={ey + 16} rx={8} ry={5} fill={STYLE.blush} opacity={0.8} />
          <ellipse cx={rx + 10} cy={ey + 16} rx={8} ry={5} fill={STYLE.blush} opacity={0.8} />
        </g>
      );
    }

    const r = isShocked ? 16 : 14;
    const pupilR = isShocked ? 3.5 : 6.2;
    const lookX = isSmug ? 4.5 : mood === 'eyebrow' ? -3 : 0;

    return (
      <g>
        {[
          {cx: lx, side: 'L' as const},
          {cx: rx, side: 'R' as const},
        ].map(({cx, side}) => {
          const cid = `sk-eye-${uid}-${side}`;
          // Deadpan flat upper lid by default; lifted on shock & right eye of eyebrow raise
          const lidY =
            isShocked
              ? -r - 8
              : mood === 'eyebrow' && side === 'R'
                ? -r - 4
                : isSmug
                  ? -1
                  : -4;
          return (
            <g key={side} transform={`translate(${cx}, ${ey})`}>
              <defs>
                <clipPath id={cid}>
                  <circle cx={0} cy={0} r={r} />
                </clipPath>
              </defs>
              <circle cx={0} cy={0} r={r} fill={STYLE.white} stroke={STYLE.ink} strokeWidth={STROKE.prop} />
              <g clipPath={`url(#${cid})`}>
                <circle cx={lookX} cy={2} r={pupilR} fill={STYLE.ink} />
                <circle cx={lookX - 2.2} cy={0} r={isShocked ? 1.3 : 2.3} fill={STYLE.white} />
                {lidY > -r - 2 && (
                  <>
                    <rect x={-r - 4} y={-r - 6} width={r * 2 + 8} height={r + 6 + lidY} fill={STYLE.tealSlate} />
                    <line x1={-r - 2} y1={lidY} x2={r + 2} y2={lidY} stroke={STYLE.ink} strokeWidth={STROKE.prop} />
                  </>
                )}
              </g>
              <circle cx={0} cy={0} r={r} fill="none" stroke={STYLE.ink} strokeWidth={STROKE.prop} />
            </g>
          );
        })}

        {/* Expressive deadpan brows */}
        {mood === 'eyebrow' ? (
          <>
            <line x1={lx - 14} y1={ey - 14} x2={lx + 11} y2={ey - 11} stroke={STYLE.ink} strokeWidth={5} strokeLinecap="round" />
            <path d={`M ${rx - 12} ${ey - 22} Q ${rx + 2} ${ey - 30} ${rx + 14} ${ey - 21}`} fill="none" stroke={STYLE.ink} strokeWidth={5} strokeLinecap="round" />
          </>
        ) : isShocked ? (
          <>
            <line x1={lx - 14} y1={ey - 24} x2={lx + 10} y2={ey - 28} stroke={STYLE.ink} strokeWidth={5} strokeLinecap="round" />
            <line x1={rx - 10} y1={ey - 28} x2={rx + 14} y2={ey - 24} stroke={STYLE.ink} strokeWidth={5} strokeLinecap="round" />
          </>
        ) : isSmug ? (
          <>
            <line x1={lx - 14} y1={ey - 13} x2={lx + 12} y2={ey - 10} stroke={STYLE.ink} strokeWidth={5} strokeLinecap="round" />
            <line x1={rx - 12} y1={ey - 16} x2={rx + 14} y2={ey - 20} stroke={STYLE.ink} strokeWidth={5} strokeLinecap="round" />
          </>
        ) : (
          <>
            <line x1={lx - 14} y1={ey - 14} x2={lx + 12} y2={ey - 14} stroke={STYLE.ink} strokeWidth={5} strokeLinecap="round" />
            <line x1={rx - 12} y1={ey - 14} x2={rx + 14} y2={ey - 14} stroke={STYLE.ink} strokeWidth={5} strokeLinecap="round" />
          </>
        )}
      </g>
    );
  };

  const renderBeak = () => {
    const by = -82;
    if (isShocked) {
      return (
        <g>
          <ellipse cx={0} cy={by + 6} rx={12} ry={14} fill={STYLE.mouthDark} stroke={STYLE.ink} strokeWidth={STROKE.prop} />
          <ellipse cx={0} cy={by + 14} rx={7} ry={4.5} fill={STYLE.blush} />
          <polygon points="-13,-88 13,-88 0,-98" fill={STYLE.saffron} stroke={STYLE.ink} strokeWidth={STROKE.prop} strokeLinejoin="round" />
        </g>
      );
    }
    if (isLaugh) {
      return (
        <g>
          <path d={`M -16 ${by - 4} L 16 ${by - 4} Q 14 ${by + 16} 0 ${by + 16} Q -14 ${by + 16} -16 ${by - 4} Z`} fill={STYLE.mouthDark} stroke={STYLE.ink} strokeWidth={STROKE.prop} strokeLinejoin="round" />
          <ellipse cx={0} cy={by + 10} rx={8} ry={4.5} fill={STYLE.blush} />
          <polygon points="-15,-86 15,-86 0,-98" fill={STYLE.saffron} stroke={STYLE.ink} strokeWidth={STROKE.prop} strokeLinejoin="round" />
        </g>
      );
    }
    if (isSmug) {
      return (
        <g>
          <polygon points="-10,-85 15,-89 2,-72" fill={STYLE.saffron} stroke={STYLE.ink} strokeWidth={STROKE.prop} strokeLinejoin="round" />
          <path d="M -6 -82 Q 8 -80 16 -87" fill="none" stroke={STYLE.ink} strokeWidth={STROKE.detail} strokeLinecap="round" />
        </g>
      );
    }
    return (
      <polygon
        points="-11,-86 11,-86 0,-71"
        fill={STYLE.saffron}
        stroke={STYLE.ink}
        strokeWidth={STROKE.prop}
        strokeLinejoin="round"
      />
    );
  };

  return (
    <div style={{width: size, height: size, position: 'relative'}}>
      <svg viewBox="-120 -205 240 230" width="100%" height="100%" style={{overflow: 'visible'}}>
        <defs>
          <filter id={filterId}>
            <feFlood floodColor={STYLE.ink} result="flood" />
            <feComposite in="flood" in2="SourceAlpha" operator="in" />
          </filter>
          <clipPath id={`sk-body-${uid}`}>
            <path d="M -56 -72 C -58 -144 -34 -162 0 -162 C 34 -162 58 -144 56 -72 C 55 -28 34 -18 0 -18 C -34 -18 -55 -28 -56 -72 Z" />
          </clipPath>
        </defs>

        {/* Soft two-tier elliptical ground contact shadow (stays planted on floor while Crumb hops!) */}
        {!silhouette && (
          <g>
            <ellipse
              cx={0}
              cy={5}
              rx={56 * shadowScale}
              ry={13 * shadowScale}
              fill="rgba(15, 25, 55, 0.14)"
              opacity={shadowAlpha * 2.4}
            />
            <ellipse
              cx={0}
              cy={4}
              rx={44 * shadowScale}
              ry={9 * shadowScale}
              fill={STYLE.ink}
              opacity={shadowAlpha}
            />
          </g>
        )}

        <g filter={silhouette ? `url(#${filterId})` : undefined}>
          <g transform={`translate(0, ${-jumpY}) rotate(${bodyTilt}) scale(${scaleX.toFixed(3)}, ${scaleY.toFixed(3)})`}>
            {/* Tiny stick feet */}
            <g stroke={STYLE.saffron} strokeWidth={5.5} strokeLinecap="round">
              <line x1={-16} y1={-22} x2={-18} y2={0} />
              <line x1={16} y1={-22} x2={18} y2={0} />
              <line x1={-26} y1={0} x2={-10} y2={0} />
              <line x1={10} y1={0} x2={26} y2={0} />
            </g>
            <g stroke={STYLE.ink} strokeWidth={STROKE.detail} strokeLinecap="round" fill="none">
              <path d="M -16 -22 L -18 0 M -27 0 L -9 0" />
              <path d="M 16 -22 L 18 0 M 9 0 L 27 0" />
            </g>

            {/* Asymmetric Terracotta single crooked head feather tuft with subtle trailing wiggle */}
            <g transform={`rotate(${tuftWiggle.toFixed(1)} 0 -158)`}>
              <path
                d="M -4 -158 Q -22 -192 8 -184 Q 4 -172 16 -180 Q 10 -166 6 -158 Z"
                fill={STYLE.terracotta}
                stroke={STYLE.ink}
                strokeWidth={STROKE.prop}
                strokeLinejoin="round"
              />
            </g>

            {/* Plump Dusty Teal-Slate body + flat cel-shadow + highlight + Warm Sand belly */}
            <path
              d="M -56 -72 C -58 -144 -34 -162 0 -162 C 34 -162 58 -144 56 -72 C 55 -28 34 -18 0 -18 C -34 -18 -55 -28 -56 -72 Z"
              fill={STYLE.tealSlate}
            />
            <g clipPath={`url(#sk-body-${uid})`}>
              {/* Flat ~20% shadow right & bottom */}
              <path d="M 22 -168 L 66 -168 L 66 -10 L -66 -10 L -66 -32 Q 26 -30 28 -168 Z" fill={STYLE.tealSlateShadow} />
              {/* Warm Sand belly oval */}
              <ellipse cx={0} cy={-44} rx={36} ry={34} fill={STYLE.sand} stroke={STYLE.ink} strokeWidth={STROKE.detail} />
              <path d="M 12 -74 L 40 -74 L 40 -8 L 8 -8 Z" fill={STYLE.sandShadow} opacity={0.55} />
              {/* Crisp top-left highlight stripe */}
              <path d="M -42 -128 Q -36 -146 -18 -150" fill="none" stroke={STYLE.white} strokeWidth={5.5} strokeLinecap="round" opacity={0.55} />
              {/* Directional cel-shading contour shadow (right & bottom) */}
              <path d="M 24 -168 L 66 -168 L 66 -10 L -66 -10 L -66 -28 Q 28 -26 30 -168 Z" fill="rgba(15, 25, 55, 0.16)" />
            </g>
            <path
              d="M -56 -72 C -58 -144 -34 -162 0 -162 C 34 -162 58 -144 56 -72 C 55 -28 34 -18 0 -18 C -34 -18 -55 -28 -56 -72 Z"
              fill="none"
              stroke={STYLE.ink}
              strokeWidth={STROKE.prop}
            />

            {/* Expressive little wings (puff out on shock, wing-on-hip on smug!) */}
            <path
              d={
                isShocked
                  ? 'M -52 -88 Q -88 -110 -78 -72 Q -62 -64 -52 -72 Z'
                  : isSmug
                    ? 'M -54 -84 Q -78 -68 -60 -46 Q -52 -54 -52 -68 Z'
                    : 'M -54 -88 Q -70 -62 -52 -42 Q -46 -62 -50 -82 Z'
              }
              fill={STYLE.tealSlate}
              stroke={STYLE.ink}
              strokeWidth={STROKE.prop}
              strokeLinejoin="round"
            />
            <path
              d={
                isShocked
                  ? 'M 52 -88 Q 88 -110 78 -72 Q 62 -64 52 -72 Z'
                  : 'M 54 -88 Q 70 -62 52 -42 Q 46 -62 50 -82 Z'
              }
              fill={STYLE.tealSlateShadow}
              stroke={STYLE.ink}
              strokeWidth={STROKE.prop}
              strokeLinejoin="round"
            />

            {/* Face */}
            {renderEyes()}
            {renderBeak()}
          </g>
        </g>
      </svg>
    </div>
  );
};
