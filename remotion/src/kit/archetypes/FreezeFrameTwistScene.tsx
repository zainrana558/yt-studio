import React from 'react';
import {interpolate, spring} from 'remotion';
import {useStudioTheme} from '../ThemeContext';
import {displayFont, uiFont} from '../fonts';
import {ArchetypeSceneProps, FreezeFrameTwistParams} from './types';

/**
 * Archetype 8: FreezeFrameTwistScene
 * Halts motion, executes an 8% dramatic zoom push, desaturates to B&W/sepia,
 * and slaps a single bold red accent stamp on the twist drop.
 */
export const FreezeFrameTwistScene: React.FC<ArchetypeSceneProps> = ({shot, localFrame, durationFrames, fps}) => {
  const theme = useStudioTheme();
  const p = (shot.params ?? {}) as unknown as FreezeFrameTwistParams;

  const zoom = interpolate(localFrame, [0, durationFrames], [1.0, 1.08], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const stampP = spring({frame: Math.max(0, localFrame - 6), fps, config: {damping: 9, stiffness: 320, mass: 0.52}});
  const shakeDecay = localFrame >= 6 && localFrame < 18 ? 1 - (localFrame - 6) / 12 : 0;
  const shakeX = Math.sin(localFrame * 3.4) * 4 * shakeDecay;
  const shakeY = Math.cos(localFrame * 2.8) * 4 * shakeDecay;

  return (
    <div style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
      {/* Desaturated / sepia backdrop wash with 8% zoom push */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: p.sepia
            ? 'radial-gradient(circle at 50% 45%, rgba(154, 122, 82, 0.58), rgba(34, 27, 36, 0.84))'
            : 'radial-gradient(circle at 50% 45%, rgba(92, 92, 102, 0.54), rgba(18, 18, 24, 0.86))',
          mixBlendMode: 'multiply',
          transform: `scale(${zoom.toFixed(4)})`,
        }}
      />

      {/* Single bold red twist stamp */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          paddingBottom: 320,
          transform: `translate(${shakeX.toFixed(1)}px, ${shakeY.toFixed(1)}px) rotate(-6deg) scale(${stampP.toFixed(3)})`,
        }}
      >
        <div
          style={{
            background: '#D93829',
            border: `9px solid ${theme.ink}`,
            borderRadius: 26,
            padding: '26px 56px',
            boxShadow: `10px 10px 0px ${theme.ink}`,
          }}
        >
          <div
            style={{
              fontFamily: displayFont,
              fontSize: 66,
              color: '#FFF4E4',
              letterSpacing: 2,
              textAlign: 'center',
            }}
          >
            {p.stampText ?? 'PLOT TWIST!'}
          </div>
          {p.sublabel && (
            <div
              style={{
                fontFamily: uiFont,
                fontSize: 26,
                fontWeight: 800,
                color: '#FFE600',
                textAlign: 'center',
                letterSpacing: 2,
                marginTop: 6,
              }}
            >
              {p.sublabel}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
