import React from 'react';
import {Easing, interpolate, spring} from 'remotion';
import {VaultAssetLoader} from '../VaultAssetLoader';
import {useStudioTheme} from '../ThemeContext';
import {displayFont, uiFont} from '../fonts';
import {ArchetypeSceneProps, EscalatingCounterParams} from './types';

/**
 * Archetype 3: EscalatingCounterScene
 * Kinetic odometer counter + multiplying vault/fallback prop swarm + damped impact shake.
 */
export const EscalatingCounterScene: React.FC<ArchetypeSceneProps> = ({shot, localFrame, durationFrames, fps, direction}) => {
  const theme = useStudioTheme();
  const p = (shot.params ?? {}) as unknown as EscalatingCounterParams;

  const target = p.targetNumber ?? 1000;
  const countP = Easing.bezier(0.22, 1, 0.36, 1)(
    interpolate(localFrame, [6, Math.max(24, durationFrames - 14)], [0, 1], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    }),
  );
  const currentNum = Math.round(target * countP);
  const hitFrame = Math.max(24, durationFrames - 14);
  const shakeDecay = localFrame >= hitFrame ? Math.max(0, 1 - (localFrame - hitFrame) / 10) : 0;
  const shakeX = Math.sin(localFrame * 3.1) * 4 * shakeDecay;
  const shakeY = Math.cos(localFrame * 2.7) * 4 * shakeDecay;

  const badgeP = spring({frame: localFrame, fps, config: {damping: 12, stiffness: 250, mass: 0.6}});
  const count = Math.min(8, Math.max(3, p.propCount ?? 6));

  return (
    <div style={{position: 'absolute', inset: 0, transform: `translate(${shakeX.toFixed(1)}px, ${shakeY.toFixed(1)}px)`, pointerEvents: 'none'}}>
      {/* Kinetic Odometer Pill (safe top lane y = 180..340) */}
      <div
        style={{
          position: 'absolute',
          top: 190,
          left: 90,
          right: 90,
          display: 'flex',
          justifyContent: 'center',
          transform: `scale(${badgeP.toFixed(3)})`,
        }}
      >
        <div
          style={{
            background: theme.accentSecondary,
            border: `7px solid ${theme.ink}`,
            borderRadius: 28,
            padding: '20px 54px',
            textAlign: 'center',
          }}
        >
          <div style={{fontFamily: displayFont, fontSize: 84, color: theme.highlight, lineHeight: 1.05, letterSpacing: 2}}>
            {currentNum.toLocaleString()}
            {p.suffix ?? '+'}
          </div>
          {p.subtitle && (
            <div style={{fontFamily: uiFont, fontSize: 24, fontWeight: 800, color: theme.paper, letterSpacing: 2, marginTop: 6}}>
              {p.subtitle}
            </div>
          )}
        </div>
      </div>

      {/* Multiplying prop grid (staggered by 4f each, strictly inside y = 520..1120) */}
      {Array.from({length: count}).map((_, i) => {
        const pop = spring({frame: Math.max(0, localFrame - 8 - i * 4), fps, config: {damping: 12, stiffness: 260, mass: 0.55}});
        if (pop <= 0.02) return null;
        const col = i % 3;
        const row = Math.floor(i / 3);
        const x = 230 + col * 310;
        const y = 640 + row * 280;
        return (
          <div key={i} style={{position: 'absolute', inset: 0, transform: `scale(${pop.toFixed(3)})`, transformOrigin: `${x}px ${y}px`}}>
            <VaultAssetLoader
              slug={p.propSlug ?? 'prop_02_fluffy_rabbit'}
              fallbackPrompt={p.propPrompt ?? 'editorial 2D prop item'}
              x={x}
              y={y}
              size={195}
              rotationDeg={(i % 2 === 0 ? -1 : 1) * 5}
              episodeSlug={direction.episodeSlug}
            />
          </div>
        );
      })}
    </div>
  );
};
