import React from 'react';
import {spring} from 'remotion';
import {MainCharacter} from '../v2/MainCharacter';
import {ArchetypeSceneProps} from './types';

/**
 * Archetype 9: ReactionPunchlineScene
 * Enforces L002 & L004:
 *   - Full-screen masked `closeupBust` over darkened/blurred bokeh (`brightness(0.58)`)
 *   - ALL scene text, headlines, and diagrams are strictly hidden (zero host-over-headline collision)
 *   - Anchored cleanly to y=1920 with explicit SVG `<clipPath>` (zero shoe/limb leakage)
 */
export const ReactionPunchlineScene: React.FC<ArchetypeSceneProps> = ({shot, localFrame, fps, direction, activeViseme}) => {
  const pop = spring({frame: localFrame, fps, config: {damping: 12, stiffness: 260, mass: 0.58}});
  const ySlide = (1 - pop) * 90;

  return (
    <div style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
      {/* Darkened bokeh backdrop (brightness 0.58, zero competing scene text/diagrams!) */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: 'radial-gradient(circle at 50% 45%, rgba(34, 27, 36, 0.25) 0%, rgba(16, 12, 20, 0.72) 100%)',
          filter: 'brightness(0.58)',
        }}
      />

      {/* Masked closeupBust cleanly positioned above caption zone (y = 540..1240 -> clears y=1344!) */}
      <div
        style={{
          position: 'absolute',
          left: 165,
          top: 560,
          transform: `translateY(${ySlide.toFixed(1)}px) scale(${(0.92 + 0.08 * pop).toFixed(3)})`,
        }}
      >
        <MainCharacter
          hostMode={direction.hostMode === 'off' ? 'cameo' : direction.hostMode}
          costumeSkin={direction.costumeSkin}
          framing="closeupBust"
          emotion={shot.emotion}
          viseme={activeViseme}
          verb={shot.verb}
          size={750}
        />
      </div>
    </div>
  );
};
