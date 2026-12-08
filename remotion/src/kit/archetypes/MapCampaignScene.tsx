import React from 'react';
import {Easing, interpolate, spring} from 'remotion';
import {RealMapEngine} from '../RealMapEngine';
import {useStudioTheme} from '../ThemeContext';
import {displayFont} from '../fonts';
import {ArchetypeSceneProps, MapCampaignParams} from './types';

/**
 * Archetype 1: MapCampaignScene
 * Uses offline `RealMapEngine` (d3-geo + world-atlas), animated great-circle route arcs,
 * territory highlights, city pins, and smooth zoom targets.
 */
export const MapCampaignScene: React.FC<ArchetypeSceneProps> = ({shot, localFrame, durationFrames, fps}) => {
  const theme = useStudioTheme();
  const p = (shot.params ?? {}) as MapCampaignParams;

  // HIT -> hold (15f) -> build -> HIT timing
  const enter = spring({frame: localFrame, fps, config: {damping: 13, stiffness: 220, mass: 0.65}});
  const exitStart = Math.max(20, durationFrames - 8);
  const exit = interpolate(localFrame, [exitStart, durationFrames], [1, 0.92], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const routeP = Easing.bezier(0.22, 1, 0.36, 1)(
    interpolate(localFrame, [10, Math.max(25, durationFrames - 16)], [0, 1], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    }),
  );
  const zoom = interpolate(localFrame, [0, durationFrames], [1.0, 1.07], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <div style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
      {/* Safe-lane diegetic headline (y = 85..180) */}
      {p.headline && (
        <div
          style={{
            position: 'absolute',
            top: 86,
            left: 80,
            right: 80,
            display: 'flex',
            justifyContent: 'center',
            transform: `scale(${(enter * exit).toFixed(3)})`,
          }}
        >
          <div
            style={{
              background: theme.accentSecondary,
              border: `6px solid ${theme.ink}`,
              borderRadius: 22,
              padding: '12px 36px',
              color: theme.highlight,
              fontFamily: displayFont,
              fontSize: 44,
              letterSpacing: 1.5,
            }}
          >
            {p.headline}
          </div>
        </div>
      )}

      {/* Real offline d3-geo map centered strictly above caption safe zone (y = 230..1010) */}
      <div
        style={{
          position: 'absolute',
          left: 60,
          top: 230,
          transform: `translateY(${interpolate(enter, [0, 1], [60, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}).toFixed(1)}px) scale(${(0.94 + 0.06 * enter).toFixed(3)})`,
          opacity: enter,
        }}
      >
        <RealMapEngine
          region={p.region ?? 'europe'}
          width={960}
          height={760}
          highlightIds={p.highlightIds ?? ['250']}
          routeWaypoints={p.routeWaypoints ?? []}
          routeProgress={routeP}
          pins={p.pins ?? []}
          zoom={zoom}
        />
      </div>
    </div>
  );
};
