import React from 'react';
import {interpolate, spring} from 'remotion';
import {VaultAssetLoader} from '../VaultAssetLoader';
import {useStudioTheme} from '../ThemeContext';
import {displayFont, uiFont} from '../fonts';
import {ArchetypeSceneProps, SplitContrastParams} from './types';

/**
 * Archetype 4: SplitContrastScene
 * Expectation-vs-Reality split with strictly isolated safe lanes (zero host-over-label collisions).
 */
export const SplitContrastScene: React.FC<ArchetypeSceneProps> = ({shot, localFrame, fps, direction}) => {
  const theme = useStudioTheme();
  const p = (shot.params ?? {}) as unknown as SplitContrastParams;

  const leftEnter = spring({frame: localFrame, fps, config: {damping: 13, stiffness: 230, mass: 0.65}});
  const rightEnter = spring({frame: Math.max(0, localFrame - 6), fps, config: {damping: 13, stiffness: 230, mass: 0.65}});
  const stampP = spring({frame: Math.max(0, localFrame - 18), fps, config: {damping: 10, stiffness: 300, mass: 0.55}});
  const dx = p.diagonal ? 45 : 0;

  return (
    <div style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
        <polygon points={`0,0 ${540 + dx},0 ${540 - dx},1920 0,1920`} fill={theme.accentSecondary} opacity={0.92} />
        <polygon points={`${540 + dx},0 1080,0 1080,1920 ${540 - dx},1920`} fill={theme.accentPrimary} opacity={0.88} />
        <line x1={540 + dx} y1={0} x2={540 - dx} y2={1920} stroke={theme.ink} strokeWidth={10} />

        {/* Left Header (isolated lane x = 50..490, y = 430..530) */}
        <g transform={`translate(270, 480) scale(${leftEnter.toFixed(3)})`}>
          <rect x={-210} y={-44} width={420} height={88} rx={20} fill={theme.paper} stroke={theme.ink} strokeWidth={6} />
          <text x={0} y={12} textAnchor="middle" fill={theme.ink} fontSize={32} fontWeight={800} fontFamily={uiFont}>
            {p.leftTitle ?? 'EXPECTATION'}
          </text>
          {p.leftSubtitle && (
            <text x={0} y={420} textAnchor="middle" fill={theme.paper} fontSize={34} fontWeight={900} fontFamily={displayFont} letterSpacing={1.5}>
              {p.leftSubtitle}
            </text>
          )}
        </g>

        {/* Right Header (isolated lane x = 590..1030, y = 430..530) */}
        <g transform={`translate(810, 480) scale(${rightEnter.toFixed(3)})`}>
          <rect x={-210} y={-44} width={420} height={88} rx={20} fill={theme.highlight} stroke={theme.ink} strokeWidth={6} />
          <text x={0} y={12} textAnchor="middle" fill={theme.ink} fontSize={32} fontWeight={800} fontFamily={uiFont}>
            {p.rightTitle ?? 'REALITY'}
          </text>
          {p.rightSubtitle && (
            <text x={0} y={420} textAnchor="middle" fill={theme.highlight} fontSize={34} fontWeight={900} fontFamily={displayFont} letterSpacing={1.5}>
              {p.rightSubtitle}
            </text>
          )}
        </g>

        {/* Optional Top Stamp (strictly above split headers y = 170..300) */}
        {p.stampText && stampP > 0.01 && (
          <g transform={`translate(540, 235) rotate(-5) scale(${stampP.toFixed(3)})`}>
            <rect x={-285} y={-58} width={570} height={116} rx={22} fill={theme.ink} stroke={theme.paper} strokeWidth={6} />
            <text x={0} y={16} textAnchor="middle" fill={theme.highlight} fontSize={46} fontWeight={900} fontFamily={displayFont} letterSpacing={1.5}>
              {p.stampText}
            </text>
          </g>
        )}
      </svg>

      {/* Left & Right Vault Props cleanly centered inside each lane (y = 700) */}
      <div style={{position: 'absolute', inset: 0, opacity: interpolate(leftEnter, [0, 1], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>
        <VaultAssetLoader
          slug={p.leftPropSlug ?? 'prop_03_wild_hare'}
          fallbackPrompt={p.leftPropPrompt ?? 'wild hare running'}
          label={p.leftTitle}
          x={270}
          y={715}
          size={240}
          episodeSlug={direction.episodeSlug}
        />
      </div>
      <div style={{position: 'absolute', inset: 0, opacity: interpolate(rightEnter, [0, 1], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>
        <VaultAssetLoader
          slug={p.rightPropSlug ?? 'prop_02_fluffy_rabbit'}
          fallbackPrompt={p.rightPropPrompt ?? 'tame farm rabbit'}
          label={p.rightTitle}
          x={810}
          y={715}
          size={240}
          episodeSlug={direction.episodeSlug}
        />
      </div>
    </div>
  );
};
