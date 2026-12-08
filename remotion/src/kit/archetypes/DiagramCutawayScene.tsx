import React from 'react';
import {Easing, interpolate, spring} from 'remotion';
import {FlubberMorph, RoughCircle, RoughRect, TaperedStroke} from '../InkPrimitives';
import {useStudioTheme} from '../ThemeContext';
import {displayFont, uiFont} from '../fonts';
import {ArchetypeSceneProps, DiagramCutawayParams} from './types';

const DEFAULT_FROM = 'M -85 0 L -30 -75 L 65 -60 L 90 15 L 25 80 L -65 65 Z';
const DEFAULT_TO = 'M -90 -20 L 0 -95 L 90 -20 L 55 85 L -55 85 Z';

/**
 * Archetype 6: DiagramCutawayScene
 * Cross-section zoom loupe with Rough.js callouts and smooth `flubber` SVG shape morphs.
 */
export const DiagramCutawayScene: React.FC<ArchetypeSceneProps> = ({shot, localFrame, durationFrames, fps}) => {
  const theme = useStudioTheme();
  const p = (shot.params ?? {}) as DiagramCutawayParams;

  const enter = spring({frame: localFrame, fps, config: {damping: 13, stiffness: 220, mass: 0.65}});
  const morphP = Easing.bezier(0.22, 1, 0.36, 1)(
    interpolate(localFrame, [12, Math.max(28, durationFrames - 12)], [0, 1], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    }),
  );

  return (
    <div style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920">
        {p.headline && (
          <g transform={`translate(540, 155) scale(${enter.toFixed(3)})`}>
            <rect x={-320} y={-48} width={640} height={96} rx={22} fill={theme.accentSecondary} stroke={theme.ink} strokeWidth={7} />
            <text x={0} y={15} textAnchor="middle" fill={theme.highlight} fontSize={40} fontWeight={900} fontFamily={displayFont} letterSpacing={1.5}>
              {p.headline}
            </text>
          </g>
        )}

        {/* Cross-section circular zoom loupe centered at (540, 740) */}
        <g transform={`translate(540, 740) scale(${(0.85 + 0.15 * enter).toFixed(3)})`}>
          <RoughCircle cx={0} cy={0} diameter={520} fill={theme.paper} stroke={theme.ink} fillStyle="solid" strokeWidth={8} seed={91} />
          <circle cx={0} cy={0} r={225} fill="none" stroke={theme.highlight} strokeWidth={5} strokeDasharray="18 14" opacity={0.85} />
          <FlubberMorph
            fromPath={p.fromPath ?? DEFAULT_FROM}
            toPath={p.toPath ?? DEFAULT_TO}
            progress={morphP}
            fill={theme.accentPrimary}
            stroke={theme.ink}
            strokeWidth={7}
            transform="scale(1.35)"
          />
          {p.loupeLabel && (
            <text x={0} y={200} textAnchor="middle" fill={theme.ink} fontSize={26} fontWeight={800} fontFamily={uiFont}>
              {p.loupeLabel}
            </text>
          )}
        </g>

        {/* Left & Right Rough.js callout cards with perfect-freehand pointer strokes */}
        {p.calloutLeft && (
          <g opacity={interpolate(localFrame, [10, 20], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}>
            <RoughRect x={55} y={1030} width={350} height={96} fill={theme.paper} stroke={theme.ink} fillStyle="solid" strokeWidth={5} seed={11} />
            <text x={230} y={1088} textAnchor="middle" fill={theme.ink} fontSize={26} fontWeight={800} fontFamily={uiFont}>
              {p.calloutLeft}
            </text>
            <TaperedStroke points={[[230, 1030], [320, 960], [385, 895]]} size={10} fill={theme.ink} />
          </g>
        )}
        {p.calloutRight && (
          <g opacity={interpolate(localFrame, [15, 25], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}>
            <RoughRect x={675} y={1030} width={350} height={96} fill={theme.highlight} stroke={theme.ink} fillStyle="solid" strokeWidth={5} seed={22} />
            <text x={850} y={1088} textAnchor="middle" fill={theme.ink} fontSize={26} fontWeight={800} fontFamily={uiFont}>
              {p.calloutRight}
            </text>
            <TaperedStroke points={[[850, 1030], [760, 960], [695, 895]]} size={10} fill={theme.ink} />
          </g>
        )}
      </svg>
    </div>
  );
};
