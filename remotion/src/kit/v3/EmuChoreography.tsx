import React from 'react';
import {AbsoluteFill} from 'remotion';

const INK = '#1B1620';
const CREAM = '#FAF6EE';
const NAVY = '#1F3A93';
const RED = '#C8302B';
const CHIP_BG = '#1F2A44';
const FONT = "'Montserrat', 'Poppins', sans-serif";

export const EmuChoreography: React.FC<{
  action: string;
  label?: string | null;
  frame: number;
  fps: number;
  width: number;
  height: number;
}> = ({action, label, frame, fps}) => {
  const t = frame / Math.max(1, fps);
  const pop = Math.min(1.0, 0.84 + t * 1.4);

  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      {/* Date/location chip: dark navy #1F2A44 rounded rectangle, white small caps, top-left */}
      {label && label !== 'Figures vary by source.' && (
        <div
          style={{
            position: 'absolute',
            left: 26,
            top: 56,
            background: CHIP_BG,
            color: '#FFFFFF',
            border: `2.5px solid ${INK}`,
            borderRadius: 8,
            padding: '5px 13px',
            fontFamily: FONT,
            fontWeight: 800,
            fontSize: 14,
            letterSpacing: 1.5,
            fontVariant: 'small-caps',
            textTransform: 'uppercase',
            boxShadow: '0 4px 12px rgba(0,0,0,0.45)',
          }}
        >
          {label}
        </div>
      )}

      {/* Shot 6: Cream-white YES! approval stamp card */}
      {action === 'pearce_stamp_yes' && (
        <div
          style={{
            position: 'absolute',
            left: '50%',
            top: '27%',
            transform: `translate(-50%, -50%) scale(${t < 0.3 ? 1.3 - t : 1.0}) rotate(-8deg)`,
            border: `6px solid ${RED}`,
            borderRadius: 12,
            padding: '6px 26px',
            color: RED,
            background: CREAM,
            fontFamily: FONT,
            fontWeight: 900,
            fontSize: 54,
            letterSpacing: 4,
            boxShadow: '0 10px 24px rgba(0,0,0,0.5)',
          }}
        >
          YES!
        </div>
      )}

      {/* Shot 18: Cream-white OPERATION SCOREBOARD card with navy & red numbers */}
      {action === 'scoreboard_insert' && (
        <>
          <div
            style={{
              position: 'absolute',
              left: '50%',
              top: '27%',
              transform: `translate(-50%, -50%) scale(${pop})`,
              width: 560,
              background: CREAM,
              border: `5px solid ${INK}`,
              borderRadius: 16,
              padding: '16px 24px',
              boxShadow: '0 12px 28px rgba(0,0,0,0.55)',
              fontFamily: FONT,
              textAlign: 'center',
            }}
          >
            <div style={{fontSize: 16, color: INK, fontWeight: 900, letterSpacing: 2, marginBottom: 10, opacity: 0.75}}>
              OPERATION SCOREBOARD
            </div>
            <div style={{display: 'flex', justifyContent: 'space-around', alignItems: 'center'}}>
              <div>
                <div style={{fontSize: 52, fontWeight: 900, color: NAVY, lineHeight: 1.0}}>2,500</div>
                <div style={{fontSize: 13, fontWeight: 800, color: INK, letterSpacing: 1.4, marginTop: 4}}>BULLETS FIRED</div>
              </div>
              <div style={{width: 2, height: 54, background: 'rgba(27,22,32,0.18)'}} />
              <div>
                <div style={{fontSize: 48, fontWeight: 900, color: RED, lineHeight: 1.0}}>50–200?</div>
                <div style={{fontSize: 13, fontWeight: 800, color: INK, letterSpacing: 1.4, marginTop: 4}}>EMUS HIT</div>
              </div>
            </div>
          </div>
          <div
            style={{
              position: 'absolute',
              left: 0,
              right: 0,
              bottom: 62,
              textAlign: 'center',
              fontFamily: FONT,
              fontSize: 15,
              fontWeight: 700,
              color: 'rgba(255,255,255,0.88)',
              textShadow: '0 2px 6px rgba(0,0,0,0.9)',
            }}
          >
            Figures vary by source.
          </div>
        </>
      )}

      {/* Shot 19: Cream-white Newspaper headline card */}
      {action === 'newspaper_insert' && (
        <div
          style={{
            position: 'absolute',
            left: '50%',
            top: '28%',
            transform: `translate(-50%, -50%) scale(${pop}) rotate(-2.5deg)`,
            width: 520,
            background: CREAM,
            border: `5px solid ${INK}`,
            borderRadius: 12,
            padding: '14px 20px',
            textAlign: 'center',
            fontFamily: FONT,
            color: INK,
            boxShadow: '0 12px 28px rgba(0,0,0,0.55)',
          }}
        >
          <div style={{fontSize: 13, fontWeight: 800, borderBottom: `2.5px solid ${INK}`, paddingBottom: 5, letterSpacing: 2}}>
            THE PERTH CHRONICLE · 1932
          </div>
          <div style={{fontSize: 34, fontWeight: 900, marginTop: 8, lineHeight: 1.06, color: NAVY}}>
            ARMY vs EMUS: ROUND 1
          </div>
          <div style={{fontSize: 15, fontWeight: 800, marginTop: 6, color: RED}}>
            &ldquo;BIRDS WIN OPENING SKIRMISH&rdquo;
          </div>
        </div>
      )}

      {/* Shot 23: Cream-white FINAL REPORT card with bold navy & red numbers */}
      {action === 'report_numbers_pop' && (
        <div
          style={{
            position: 'absolute',
            left: '50%',
            top: '27%',
            transform: `translate(-50%, -50%) scale(${pop})`,
            width: 540,
            background: CREAM,
            border: `5px solid ${INK}`,
            borderRadius: 16,
            padding: '16px 24px',
            boxShadow: '0 12px 28px rgba(0,0,0,0.55)',
            fontFamily: FONT,
            textAlign: 'center',
          }}
        >
          <div style={{fontSize: 15, fontWeight: 900, letterSpacing: 2, color: INK, opacity: 0.75, marginBottom: 10}}>
            FINAL REPORT
          </div>
          <div style={{display: 'flex', justifyContent: 'space-around', alignItems: 'center'}}>
            <div>
              <div style={{fontSize: 54, fontWeight: 900, color: RED, lineHeight: 1.0}}>986</div>
              <div style={{fontSize: 13, fontWeight: 800, color: INK, letterSpacing: 1.4, marginTop: 4}}>BIRDS</div>
            </div>
            <div style={{width: 2, height: 54, background: 'rgba(27,22,32,0.18)'}} />
            <div>
              <div style={{fontSize: 54, fontWeight: 900, color: NAVY, lineHeight: 1.0}}>9,860</div>
              <div style={{fontSize: 13, fontWeight: 800, color: INK, letterSpacing: 1.4, marginTop: 4}}>BULLETS</div>
            </div>
          </div>
        </div>
      )}

      {/* Shot 24: Cream-white 10 PER BIRD card */}
      {action === 'calculator_10' && (
        <div
          style={{
            position: 'absolute',
            left: '50%',
            top: '27%',
            transform: `translate(-50%, -50%) scale(${pop})`,
            background: CREAM,
            border: `5px solid ${INK}`,
            borderRadius: 16,
            padding: '14px 36px',
            boxShadow: '0 12px 28px rgba(0,0,0,0.55)',
            fontFamily: FONT,
            textAlign: 'center',
          }}
        >
          <div style={{fontSize: 64, fontWeight: 900, color: RED, lineHeight: 1.0}}>10</div>
          <div style={{fontSize: 14, fontWeight: 800, color: NAVY, letterSpacing: 1.5, marginTop: 4}}>
            BULLETS PER BIRD
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};
