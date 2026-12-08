import React from 'react';
import {AbsoluteFill} from 'remotion';
import {loadFont as loadLilita} from '@remotion/google-fonts/LilitaOne';
import {loadFont as loadPoppins} from '@remotion/google-fonts/Poppins';
import {Sidekick, SidekickMood} from '../kit/v2/Sidekick';
import {HostA} from '../kit/v2/HostA';
import {STYLE} from '../kit/v2/palette';

const {fontFamily: displayFont} = loadLilita();
const {fontFamily: uiFont} = loadPoppins('normal', {weights: ['700', '800']});

const MOODS: Array<{mood: SidekickMood; label: string; note: string}> = [
  {mood: 'idle', label: '1. IDLE', note: 'Deadpan half-lidded stare'},
  {mood: 'blink', label: '2. BLINK', note: 'Slow unimpressed blink'},
  {mood: 'eyebrow', label: '3. EYEBROW RAISE', note: 'Skeptical fact-check brow'},
  {mood: 'shocked', label: '4. SHOCKED', note: 'Puffed wings + pin pupils'},
  {mood: 'smug', label: '5. SMUG', note: 'Wing on hip + crooked smirk'},
  {mood: 'laugh', label: '6. LAUGH', note: 'Head back + happy arcs'},
];

export const SidekickSheet: React.FC = () => {
  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#F6EFE6',
        padding: '32px 44px',
        fontFamily: uiFont,
        color: STYLE.ink,
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between',
      }}
    >
      {/* Header */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          borderBottom: `5px solid ${STYLE.ink}`,
          paddingBottom: 12,
        }}
      >
        <div>
          <div
            style={{
              fontFamily: displayFont,
              fontSize: 52,
              color: STYLE.saffron,
              WebkitTextStroke: `3px ${STYLE.ink}`,
              paintOrder: 'stroke fill',
              textShadow: `4px 4px 0px ${STYLE.ink}`,
              lineHeight: 1.05,
            }}
          >
            SIDEKICK — "CRUMB" (DEADPAN POCKET PIGEON-OWL)
          </div>
          <div style={{fontSize: 19, fontWeight: 700, marginTop: 4, color: '#4B3E4F'}}>
            Deadpan reaction creature · 0.30u host scale · 4px Espresso Ink outlines · Master Palette only
          </div>
        </div>
        <div
          style={{
            backgroundColor: STYLE.ink,
            color: STYLE.saffron,
            padding: '8px 18px',
            borderRadius: 12,
            fontSize: 17,
            fontWeight: 800,
          }}
        >
          6 REACTION STATES + SCALE TEST
        </div>
      </div>

      {/* Main Content: 3x2 Expression Grid + Right Scale & Silhouette Column */}
      <div style={{display: 'grid', gridTemplateColumns: '3fr 1.15fr', gap: 22, marginTop: 20, flex: 1}}>
        <div style={{display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 18}}>
          {MOODS.map((m) => (
            <div
              key={m.mood}
              style={{
                backgroundColor: '#FFFFFF',
                border: `4.5px solid ${STYLE.ink}`,
                borderRadius: 22,
                boxShadow: `6px 6px 0px ${STYLE.ink}`,
                position: 'relative',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                paddingBottom: 42,
              }}
            >
              <Sidekick mood={m.mood} size={275} />
              <div style={{position: 'absolute', bottom: 12, textAlign: 'center'}}>
                <div style={{fontSize: 20, fontWeight: 800, letterSpacing: 1}}>{m.label}</div>
                <div style={{fontSize: 14, fontWeight: 700, color: '#5A4D5E'}}>{m.note}</div>
              </div>
            </div>
          ))}
        </div>

        {/* Right Sidebar: Ground-Plane Scale Test + Silhouette Test */}
        <div style={{display: 'flex', flexDirection: 'column', gap: 18}}>
          <div
            style={{
              flex: 1.25,
              backgroundColor: '#FFFDF7',
              border: `4.5px solid ${STYLE.ink}`,
              borderRadius: 22,
              boxShadow: `6px 6px 0px ${STYLE.ink}`,
              padding: 16,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'space-between',
            }}
          >
            <div
              style={{
                backgroundColor: STYLE.ink,
                color: STYLE.cream,
                fontSize: 15,
                fontWeight: 800,
                padding: '5px 12px',
                borderRadius: 8,
              }}
            >
              SIZE SCALE (1.0u vs 0.30u)
            </div>
            <div
              style={{
                position: 'relative',
                width: '100%',
                height: 360,
                display: 'flex',
                alignItems: 'flex-end',
                justifyContent: 'center',
                paddingBottom: 18,
              }}
            >
              {/* Shared ground plane line */}
              <div
                style={{
                  position: 'absolute',
                  left: 24,
                  right: 24,
                  bottom: 24,
                  height: 4,
                  backgroundColor: STYLE.ink,
                  borderRadius: 2,
                }}
              />
              <div style={{opacity: 0.28, transform: 'translateX(-12px) translateY(27px)'}}>
                <HostA gesture="idle" staticPose size={320} silhouette />
              </div>
              <div style={{transform: 'translateX(-58px) translateY(4px)'}}>
                <Sidekick mood="eyebrow" size={112} />
              </div>
            </div>
            <div style={{fontSize: 14, fontWeight: 700, color: '#4B3E4F'}}>
              Shared ground contact plane (y = 0)
            </div>
          </div>

          <div
            style={{
              flex: 1,
              backgroundColor: '#FFFDF7',
              border: `4.5px solid ${STYLE.ink}`,
              borderRadius: 22,
              boxShadow: `6px 6px 0px ${STYLE.ink}`,
              padding: 16,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'space-between',
            }}
          >
            <div
              style={{
                backgroundColor: STYLE.ink,
                color: STYLE.cream,
                fontSize: 15,
                fontWeight: 800,
                padding: '5px 12px',
                borderRadius: 8,
              }}
            >
              SILHOUETTE TEST
            </div>
            <div style={{display: 'flex', gap: 10, alignItems: 'center'}}>
              <Sidekick mood="idle" size={175} silhouette />
              <Sidekick mood="shocked" size={175} silhouette />
            </div>
            <div style={{fontSize: 13, fontWeight: 700, color: '#4B3E4F'}}>
              Idle vs. Shocked solid-ink read
            </div>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
