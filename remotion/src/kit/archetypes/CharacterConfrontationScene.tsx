import React from 'react';
import {spring} from 'remotion';
import {CastRig} from '../v2/CastRig';
import {MainCharacter} from '../v2/MainCharacter';
import {useStudioTheme} from '../ThemeContext';
import {uiFont} from '../fonts';
import {ArchetypeSceneProps} from './types';

/**
 * Archetype 5: CharacterConfrontationScene
 * Two-character staging with strict safe lanes (Left: 0..380, Right: 700..1080),
 * grounded above the caption safe zone (bottom y <= 1320), zero overlapping labels.
 */
export const CharacterConfrontationScene: React.FC<ArchetypeSceneProps> = ({
  shot,
  localFrame,
  fps,
  direction,
  castMap,
  activeViseme,
}) => {
  const theme = useStudioTheme();
  const enterL = spring({frame: localFrame, fps, config: {damping: 13, stiffness: 220, mass: 0.65}});
  const enterR = spring({frame: Math.max(0, localFrame - 5), fps, config: {damping: 13, stiffness: 220, mass: 0.65}});

  const ids = shot.castIds ?? [];
  const leftSpec = ids[0] ? castMap[ids[0]] : undefined;
  const rightSpec = ids[1] ? castMap[ids[1]] : ids[0] && shot.framing !== 'offscreen' ? castMap[ids[0]] : undefined;
  const verbs = shot.castVerbs ?? [];
  const headline = (shot.params?.headline as string | undefined) ?? undefined;

  return (
    <div style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
      {headline && (
        <div style={{position: 'absolute', top: 90, left: 80, right: 80, display: 'flex', justifyContent: 'center'}}>
          <div
            style={{
              background: theme.paper,
              border: `6px solid ${theme.ink}`,
              borderRadius: 20,
              padding: '12px 32px',
              fontFamily: uiFont,
              fontWeight: 800,
              fontSize: 30,
              color: theme.ink,
            }}
          >
            {headline}
          </div>
        </div>
      )}

      {/* Left Safe Lane (x = 30..390, grounded at bottom = 600 -> y = 1320 < 1344 caption top!) */}
      <div
        style={{
          position: 'absolute',
          left: 35,
          bottom: 600,
          transform: `translateX(${((1 - enterL) * -140).toFixed(1)}px)`,
        }}
      >
        {shot.framing !== 'offscreen' && direction.hostMode !== 'off' ? (
          <MainCharacter
            hostMode={direction.hostMode}
            costumeSkin={direction.costumeSkin}
            framing="full"
            emotion={shot.emotion}
            viseme={activeViseme}
            verb={shot.verb}
            size={360}
          />
        ) : leftSpec ? (
          <CastRig
            spec={leftSpec}
            verb={verbs[0] ?? 'explain_one_hand'}
            emotion={shot.emotion}
            viseme={activeViseme}
            size={350}
          />
        ) : null}
      </div>

      {/* Right Safe Lane (x = 680..1040, facing left toward opponent) */}
      {rightSpec && (
        <div
          style={{
            position: 'absolute',
            right: 35,
            bottom: 600,
            transform: `translateX(${((1 - enterR) * 140).toFixed(1)}px)`,
          }}
        >
          <CastRig
            spec={rightSpec}
            verb={verbs[1] ?? verbs[0] ?? 'march_proud'}
            emotion={shot.emotion}
            viseme={activeViseme}
            size={350}
            flipX
          />
        </div>
      )}
    </div>
  );
};
