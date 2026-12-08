import React from 'react';
import {CastRig} from '../v2/CastRig';
import {VaultAssetLoader} from '../VaultAssetLoader';
import {useStudioTheme} from '../ThemeContext';
import {displayFont} from '../fonts';
import {ArchetypeSceneProps, ChaosSwarmParams} from './types';

/**
 * Archetype 7: ChaosSwarmScene
 * Stampede swarm with squash-and-stretch hops, dust clouds, speed lines, and reactive micro-shake.
 */
export const ChaosSwarmScene: React.FC<ArchetypeSceneProps> = ({shot, localFrame, fps, direction, castMap, activeViseme}) => {
  const theme = useStudioTheme();
  const p = (shot.params ?? {}) as ChaosSwarmParams;
  const sec = localFrame / Math.max(1, fps);

  const shakeX = Math.sin(localFrame * 2.9) * 3.5;
  const shakeY = Math.cos(localFrame * 3.3) * 3.5;
  const swarmCount = Math.min(8, Math.max(4, p.swarmCount ?? 6));
  const leadCastId = shot.castIds?.[0];
  const leadCast = leadCastId ? castMap[leadCastId] : undefined;

  return (
    <div style={{position: 'absolute', inset: 0, transform: `translate(${shakeX.toFixed(1)}px, ${shakeY.toFixed(1)}px)`, pointerEvents: 'none'}}>
      {/* Comic speed lines & billowing dust puffs */}
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
        <g opacity={0.25}>
          {Array.from({length: 12}).map((_, i) => {
            const ang = (i * Math.PI) / 6;
            return (
              <line
                key={i}
                x1={540}
                y1={760}
                x2={540 + Math.cos(ang) * 900}
                y2={760 + Math.sin(ang) * 900}
                stroke={theme.paper}
                strokeWidth={9}
              />
            );
          })}
        </g>
        {[180, 420, 660, 890].map((dx, i) => {
          const puff = (sec * 1.8 + i * 0.25) % 1;
          return (
            <circle
              key={dx}
              cx={dx - puff * 65}
              cy={1240 - puff * 55}
              r={28 + puff * 34}
              fill={theme.paper}
              stroke={theme.ink}
              strokeWidth={4}
              opacity={(1 - puff) * 0.72}
            />
          );
        })}
      </svg>

      {/* Safe top banner (y = 95..195) */}
      {p.headline && (
        <div style={{position: 'absolute', top: 96, left: 80, right: 80, display: 'flex', justifyContent: 'center'}}>
          <div
            style={{
              background: theme.accentPrimary,
              border: `7px solid ${theme.ink}`,
              borderRadius: 24,
              padding: '12px 42px',
              color: theme.highlight,
              fontFamily: displayFont,
              fontSize: 48,
              letterSpacing: 2,
            }}
          >
            {p.headline}
          </div>
        </div>
      )}

      {/* Multiplying hopping swarm */}
      {Array.from({length: swarmCount}).map((_, i) => {
        const hop = Math.abs(Math.sin(sec * 9 + i * 1.15));
        const baseX = 140 + ((i * 175 + localFrame * 4) % 820);
        const baseY = 740 + (i % 3) * 185 - hop * 55;
        const sx = 1 + (0.5 - hop) * 0.16;
        const sy = 1 - (0.5 - hop) * 0.16;
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              inset: 0,
              transform: `scale(${sx.toFixed(3)}, ${sy.toFixed(3)})`,
              transformOrigin: `${baseX}px ${baseY}px`,
            }}
          >
            {leadCast && leadCast.build.startsWith('animal_') ? (
              <div style={{position: 'absolute', left: baseX - 110, top: baseY - 110}}>
                <CastRig spec={leadCast} verb="hop_squash_stretch" viseme={activeViseme} size={220} />
              </div>
            ) : (
              <VaultAssetLoader
                slug={p.propSlug ?? 'prop_02_fluffy_rabbit'}
                fallbackPrompt={p.propPrompt ?? 'hopping cartoon animal swarm'}
                x={baseX}
                y={baseY}
                size={190}
                episodeSlug={direction.episodeSlug}
              />
            )}
          </div>
        );
      })}
    </div>
  );
};
