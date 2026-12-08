import React from 'react';
import {AbsoluteFill} from 'remotion';
import {loadFont as loadLilita} from '@remotion/google-fonts/LilitaOne';
import {loadFont as loadPoppins} from '@remotion/google-fonts/Poppins';
import {Character} from '../kit/Character';
import {GestureName} from '../kit/gestures';
import {EyeState, MouthShape} from '../kit/face';

const {fontFamily: displayFont} = loadLilita();
const {fontFamily: uiFont} = loadPoppins('normal', {weights: ['700', '800']});

const POSES: Array<{gesture: GestureName; label: string}> = [
  {gesture: 'idle', label: 'IDLE'},
  {gesture: 'wave', label: 'WAVE'},
  {gesture: 'point', label: 'POINT'},
  {gesture: 'shrug', label: 'SHRUG'},
  {gesture: 'celebrate', label: 'CELEBRATE'},
  {gesture: 'shock', label: 'SHOCK'},
  {gesture: 'think', label: 'THINK'},
  {gesture: 'facepalm', label: 'FACEPALM'},
];

const FACES: Array<{eye: EyeState; mouth: MouthShape; label: string}> = [
  {eye: 'open', mouth: 'closed', label: 'OPEN / CLOSED'},
  {eye: 'open', mouth: 'small', label: 'OPEN / SMALL'},
  {eye: 'happy', mouth: 'smile', label: 'HAPPY / SMILE'},
  {eye: 'happy', mouth: 'bigD', label: 'HAPPY / BIG-D'},
  {eye: 'smirk', mouth: 'wide', label: 'SMIRK / WIDE'},
  {eye: 'shock', mouth: 'shockO', label: 'SHOCK / O'},
];

export const CharacterSheet: React.FC = () => {
  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#F4EFE6',
        padding: '32px 44px',
        fontFamily: uiFont,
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
          borderBottom: '5px solid #14141A',
          paddingBottom: 10,
        }}
      >
        <div style={{display: 'flex', alignItems: 'baseline', gap: 18}}>
          <span
            style={{
              fontFamily: displayFont,
              fontSize: 46,
              color: '#FFD21F',
              WebkitTextStroke: '2.8px #14141A',
              paintOrder: 'stroke fill',
              textShadow: '4px 4px 0px #14141A',
              letterSpacing: 1,
              whiteSpace: 'nowrap',
            }}
          >
            PIP — ORIGINAL CHARACTER SHEET
          </span>
          <span style={{fontSize: 18, fontWeight: 800, color: '#3B288A', whiteSpace: 'nowrap'}}>
            Violet Beanie · Emerald Sweater · 5-Seg Coral Scarf · Noodle Arms
          </span>
        </div>
        <div
          style={{
            backgroundColor: '#14141A',
            color: '#FFD21F',
            padding: '7px 16px',
            borderRadius: 12,
            fontSize: 16,
            fontWeight: 800,
            whiteSpace: 'nowrap',
          }}
        >
          1080×1920 · 30FPS RIG
        </div>
      </div>

      {/* Poses Grid (4x2) */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(4, 1fr)',
          gap: 16,
          marginTop: 14,
        }}
      >
        {POSES.map((p) => (
          <div
            key={p.gesture}
            style={{
              backgroundColor: '#FFFFFF',
              border: '4.5px solid #14141A',
              borderRadius: 20,
              boxShadow: '6px 6px 0px #14141A',
              height: 318,
              position: 'relative',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'flex-end',
              overflow: 'hidden',
              paddingBottom: 34,
            }}
          >
            <div style={{transform: `translateY(${p.gesture === 'celebrate' ? 28 : 16}px)`}}>
              <Character gesture={p.gesture} staticPose size={258} />
            </div>
            <div
              style={{
                position: 'absolute',
                bottom: 7,
                left: 12,
                right: 12,
                textAlign: 'center',
                fontSize: 17,
                fontWeight: 800,
                color: '#14141A',
                letterSpacing: 1,
              }}
            >
              {p.label}
            </div>
          </div>
        ))}
      </div>

      {/* Faces & Mouth Shapes Strip (6 cards) */}
      <div style={{marginTop: 14}}>
        <div
          style={{
            fontSize: 17,
            fontWeight: 800,
            color: '#14141A',
            marginBottom: 8,
            letterSpacing: 1,
          }}
        >
          FACE STATES &amp; 5 AUDIO-DRIVEN MOUTH SHAPES
        </div>
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(6, 1fr)',
            gap: 16,
          }}
        >
          {FACES.map((f) => (
            <div
              key={f.label}
              style={{
                backgroundColor: '#FFFDF7',
                border: '4px solid #14141A',
                borderRadius: 16,
                boxShadow: '5px 5px 0px #14141A',
                height: 230,
                position: 'relative',
                overflow: 'hidden',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              {/* Zoom cleanly onto head + full beanie + eyes + mouth */}
              <div style={{transform: 'translateY(112px) scale(2.05)'}}>
                <Character
                  gesture="idle"
                  staticPose
                  eyeStateOverride={f.eye}
                  mouthOverride={f.mouth}
                  size={230}
                />
              </div>
              <div
                style={{
                  position: 'absolute',
                  bottom: 6,
                  left: 6,
                  right: 6,
                  textAlign: 'center',
                  fontSize: 13,
                  fontWeight: 800,
                  color: '#14141A',
                  backgroundColor: 'rgba(255, 253, 247, 0.94)',
                  borderRadius: 6,
                  padding: '2px 4px',
                }}
              >
                {f.label}
              </div>
            </div>
          ))}
        </div>
      </div>
    </AbsoluteFill>
  );
};
