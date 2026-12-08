import React from 'react';
import {interpolate, useVideoConfig} from 'remotion';

export interface CaptionChunk {
  text: string;
  start: number;
  end: number;
  emphasis?: boolean;
}

export interface HookCardSpec {
  line1: string;
  line2: string;
  emoji: string;
  duration_sec?: number;
}

export interface EndCardSpec {
  verb: string;
  keyword: string;
  subtext: string;
  duration_sec?: number;
}

export interface ChannelConfig {
  channel_name?: string;
  watermark?: {
    text: string;
    opacity?: number;
    position?: 'top-left' | 'top-right';
  };
  end_card?: EndCardSpec;
}

const FONT_STACK = "'Montserrat', 'Poppins', 'Arial Rounded MT Bold', system-ui, sans-serif";
const INK = '#1B1620';

const HIGHLIGHT_WORDS = new Set([
  'EMUS', 'EMU', 'ARMY', 'BIRDS', 'LOST', '10,000', 'TEN', 'THOUSAND',
  'MACHINE', 'GUNS', 'YES', 'JAMS', 'TRUCK', 'ZERO', 'ONE', '986', '9,860',
  'AMBUSH', 'TWELVE', 'BULLETS', 'SCATTER', 'SPRINT', 'MOCKED', 'STAYED', 'ALLEGEDLY',
]);

export const FontLoader3D: React.FC = () => (
  <style>{`@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@700;800;900&display=swap');`}</style>
);

function renderHighlightedText(text: string) {
  const words = text.split(/(\s+)/);
  let highlightedOnce = false;
  return words.map((tok, i) => {
    const clean = tok.replace(/[^A-Za-z0-9,]/g, '').toUpperCase();
    if (!highlightedOnce && clean && HIGHLIGHT_WORDS.has(clean)) {
      highlightedOnce = true;
      return (
        <span key={i} style={{color: '#FFD23F'}}>
          {tok}
        </span>
      );
    }
    return <React.Fragment key={i}>{tok}</React.Fragment>;
  });
}

export const Captions3D: React.FC<{
  chunks: CaptionChunk[];
  currentSec: number;
}> = ({chunks, currentSec}) => {
  const {fps} = useVideoConfig();
  const active = chunks.find((c) => currentSec >= c.start && currentSec < c.end);
  if (!active) return null;

  const localFrame = Math.max(0, Math.round((currentSec - active.start) * fps));
  const popScale =
    localFrame === 0 ? 0.86 : localFrame === 1 ? 1.06 : 1.0;

  return (
    <div
      style={{
        position: 'absolute',
        left: 52,
        right: 52,
        top: '70%',
        transform: `translateY(-50%) scale(${popScale})`,
        textAlign: 'center',
        pointerEvents: 'none',
        zIndex: 40,
      }}
    >
      <span
        style={{
          fontFamily: FONT_STACK,
          fontWeight: 800,
          fontSize: 44,
          lineHeight: 1.12,
          color: '#FFFFFF',
          WebkitTextStroke: `5px ${INK}`,
          paintOrder: 'stroke fill',
          textShadow: '0 4px 12px rgba(0, 0, 0, 0.80)',
          letterSpacing: '-0.3px',
          display: 'inline-block',
        }}
      >
        {renderHighlightedText(active.text)}
      </span>
    </div>
  );
};

export const HookCard3D: React.FC<{
  hook: HookCardSpec;
  currentSec: number;
}> = ({hook, currentSec}) => {
  const dur = hook.duration_sec ?? 2.5;
  if (currentSec > dur) return null;

  const opacity = interpolate(currentSec, [0, 0.14, dur - 0.18, dur], [0, 1, 1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const scale = interpolate(currentSec, [0, 0.12], [0.9, 1.0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <div
      style={{
        position: 'absolute',
        left: 48,
        right: 48,
        top: '22%',
        transform: `translateY(-50%) scale(${scale.toFixed(3)})`,
        textAlign: 'center',
        opacity,
        pointerEvents: 'none',
        zIndex: 42,
      }}
    >
      <div
        style={{
          fontFamily: FONT_STACK,
          fontWeight: 800,
          fontSize: 34,
          lineHeight: 1.22,
          color: '#FFFFFF',
          WebkitTextStroke: `5px ${INK}`,
          paintOrder: 'stroke fill',
          textShadow: '0 4px 14px rgba(0, 0, 0, 0.82)',
        }}
      >
        <div>{hook.line1}</div>
        <div>
          {hook.line2} {hook.emoji || '🤔'}
        </div>
      </div>
    </div>
  );
};

export const EndCard3D: React.FC<{
  endCard: EndCardSpec;
  remainingSec: number;
}> = ({endCard, remainingSec}) => {
  const dur = endCard.duration_sec ?? 3.2;
  if (remainingSec > dur) return null;

  const elapsed = dur - remainingSec;
  const pop = interpolate(elapsed, [0, 0.14], [0.86, 1.0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: 'linear-gradient(180deg, rgba(14,20,34,0.52) 0%, rgba(14,20,34,0.22) 60%, rgba(14,20,34,0.45) 100%)',
          pointerEvents: 'none',
          zIndex: 43,
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: 44,
          right: 44,
          top: '33%',
          transform: `translateY(-50%) scale(${pop.toFixed(3)})`,
          textAlign: 'center',
          pointerEvents: 'none',
          zIndex: 45,
        }}
      >
        <div
          style={{
            fontFamily: FONT_STACK,
            fontWeight: 900,
            fontSize: 38,
            letterSpacing: 3,
            color: '#FFFFFF',
            WebkitTextStroke: `6px ${INK}`,
            paintOrder: 'stroke fill',
            textShadow: '0 4px 12px rgba(0,0,0,0.8)',
          }}
        >
          {endCard.verb.toUpperCase()}
        </div>
        <div style={{position: 'relative', display: 'inline-block', marginTop: -6}}>
          <span
            style={{
              fontFamily: FONT_STACK,
              fontWeight: 900,
              fontSize: 118,
              lineHeight: 1.0,
              color: INK,
              WebkitTextStroke: `16px ${INK}`,
              textShadow: '0 8px 24px rgba(0,0,0,0.85)',
            }}
          >
            {endCard.keyword.toUpperCase()}
          </span>
          <span
            style={{
              position: 'absolute',
              inset: 0,
              fontFamily: FONT_STACK,
              fontWeight: 900,
              fontSize: 118,
              lineHeight: 1.0,
              background: 'linear-gradient(180deg, #FFD23F 0%, #F7861B 100%)',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
            }}
          >
            {endCard.keyword.toUpperCase()}
          </span>
        </div>
        {endCard.subtext && (
          <div
            style={{
              marginTop: 8,
              fontFamily: FONT_STACK,
              fontWeight: 800,
              fontSize: 22,
              color: '#FFFFFF',
              WebkitTextStroke: `4px ${INK}`,
              paintOrder: 'stroke fill',
              textShadow: '0 3px 10px rgba(0,0,0,0.75)',
            }}
          >
            {endCard.subtext}
          </div>
        )}
      </div>
    </>
  );
};

export const Watermark3D: React.FC<{channel?: ChannelConfig}> = ({channel}) => {
  const wm = channel?.watermark;
  const text = wm?.text || 'HISTORY SHORTS';
  return (
    <div
      style={{
        position: 'absolute',
        top: 24,
        left: 26,
        opacity: wm?.opacity ?? 0.4,
        fontFamily: FONT_STACK,
        fontWeight: 800,
        fontSize: 15,
        letterSpacing: 1.6,
        color: '#FFFFFF',
        textShadow: '0 1px 4px rgba(0,0,0,0.75)',
        pointerEvents: 'none',
        zIndex: 50,
      }}
    >
      {text}
    </div>
  );
};
