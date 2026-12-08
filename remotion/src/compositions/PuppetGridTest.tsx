import React from 'react';
import {AbsoluteFill} from 'remotion';
import {PUPPET_CAST, Puppet, PuppetAction, PuppetEmotion} from '../kit/v3/Puppet';

const EMOTIONS: PuppetEmotion[] = [
  'neutral_lidded',
  'smug',
  'angry',
  'shocked',
  'laugh',
  'panic_sweat',
  'sad',
  'smirk',
];

const ACTIONS: PuppetAction[] = ['point', 'wave', 'hold_prop', 'shrug', 'cower'];
const CHAR_IDS = Object.keys(PUPPET_CAST);

/**
 * Prompt 3 verification still: renders 8 emotions x 5 gestures grid + 6 distinct characters.
 * Width: 1920, Height: 1400.
 */
export const PuppetGridTest: React.FC = () => {
  return (
    <AbsoluteFill style={{backgroundColor: '#1E2430', padding: 24, fontFamily: 'sans-serif', color: '#FFFFFF'}}>
      <div style={{fontSize: 28, fontWeight: 900, marginBottom: 14, letterSpacing: 1}}>
        YT-STUDIO PUPPET RIG V2 — 8 EMOTIONS × 5 GESTURES & 6 CHARACTERS
      </div>
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: '110px repeat(8, 1fr)',
          gap: 8,
          alignItems: 'center',
        }}
      >
        <div />
        {EMOTIONS.map((e) => (
          <div key={e} style={{textAlign: 'center', fontSize: 13, fontWeight: 800, color: '#F5C451'}}>
            {e}
          </div>
        ))}

        {ACTIONS.map((act, rowIdx) => (
          <React.Fragment key={act}>
            <div style={{fontSize: 14, fontWeight: 800, color: '#9CC2E8'}}>{act.toUpperCase()}</div>
            {EMOTIONS.map((emo, colIdx) => {
              const charId = CHAR_IDS[(rowIdx + colIdx) % CHAR_IDS.length];
              return (
                <div
                  key={`${act}-${emo}`}
                  style={{
                    height: 215,
                    background: 'rgba(255,255,255,0.06)',
                    borderRadius: 10,
                    position: 'relative',
                    overflow: 'hidden',
                    border: '1px solid rgba(255,255,255,0.12)',
                  }}
                >
                  <div style={{position: 'absolute', left: '50%', top: '86%'}}>
                    <Puppet
                      character={charId}
                      emotion={emo}
                      action={act}
                      speaking={colIdx % 2 === 1}
                      audioLevel={colIdx % 2 === 1 ? 0.72 : 0}
                      propLabel={act === 'hold_prop' ? '1807' : undefined}
                      scale={0.72}
                      seed={rowIdx * 11 + colIdx}
                    />
                  </div>
                  <div
                    style={{
                      position: 'absolute',
                      bottom: 4,
                      left: 6,
                      fontSize: 10,
                      color: 'rgba(255,255,255,0.65)',
                    }}
                  >
                    {charId}
                  </div>
                </div>
              );
            })}
          </React.Fragment>
        ))}
      </div>
    </AbsoluteFill>
  );
};
