import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {PuppetAction, PuppetEmotion} from './Puppet';

const INK = '#15151A';

/**
 * Stylized 2D Emu Puppet matching Brief §3:
 * shaggy brown oval body, long thin neck, small head, tiny black beak,
 * heavy-lidded smug eyes, skinny legs; optional napkin bib (shot 21) or stolen slouch hat (shot 26).
 */
export const EmuPuppet: React.FC<{
  variant?: 'emu' | 'emu_bib' | 'emu_hat';
  emotion?: PuppetEmotion;
  action?: PuppetAction;
  facing?: 'left' | 'right';
  scale?: number;
  seed?: number;
}> = ({variant = 'emu', emotion = 'smug', action = 'idle', facing = 'right', scale = 1, seed = 1}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = (frame + seed * 13) / Math.max(1, fps);
  const running = action === 'run_away';
  const bob = running ? Math.abs(Math.sin(t * 18)) * 12 : Math.sin(t * 5.2) * 4;
  const stride = running ? Math.sin(t * 20) * 24 : Math.sin(t * 4) * 4;
  const wingWave = action === 'wave' ? Math.sin(t * 14) * 28 : 0;
  const dizzy = emotion === 'sad' && action === 'cower';
  const flipX = facing === 'left' ? -1 : 1;

  return (
    <div
      style={{
        width: 210,
        height: 270,
        transform: `translate(-50%, -92%) scale(${(scale * flipX).toFixed(4)}, ${scale.toFixed(4)})`,
        transformOrigin: '50% 92%',
        position: 'relative',
        pointerEvents: 'none',
      }}
    >
      <svg width={210} height={270} viewBox="0 0 210 270" overflow="visible">
        <ellipse cx={105} cy={254} rx={42} ry={10} fill="rgba(10, 10, 16, 0.38)" />
        <g transform={dizzy ? 'translate(105, 225) rotate(78) translate(-105, -225)' : `translate(0, ${(-bob).toFixed(1)})`}>
          {/* Skinny stick legs + 3-toed feet */}
          <path d={`M 95 190 L ${90 - stride} 248`} stroke={INK} strokeWidth={5} strokeLinecap="round" fill="none" />
          <path d={`M 115 190 L ${120 + stride} 248`} stroke={INK} strokeWidth={5} strokeLinecap="round" fill="none" />
          <path d={`M ${80 - stride} 250 L ${90 - stride} 248 L ${100 - stride} 251`} stroke={INK} strokeWidth={4} strokeLinecap="round" fill="none" />
          <path d={`M ${110 + stride} 251 L ${120 + stride} 248 L ${130 + stride} 250`} stroke={INK} strokeWidth={4} strokeLinecap="round" fill="none" />

          {/* Shaggy brown oval body */}
          <ellipse cx={102} cy={166} rx={48} ry={34} fill="#6E5138" stroke={INK} strokeWidth={4.5} />
          {/* Shaggy feather tufts */}
          <path d="M 60 156 Q 48 164 56 174 M 66 144 Q 54 148 60 156 M 142 152 Q 154 162 146 172" stroke={INK} strokeWidth={3.5} strokeLinecap="round" fill="none" />
          {/* Tiny wing (waves in shot 25!) */}
          <path
            d={`M 118 158 Q ${144 + wingWave * 0.4} ${148 - Math.abs(wingWave)} ${154 + wingWave * 0.6} ${138 - wingWave}`}
            stroke="#59402B"
            strokeWidth={11}
            strokeLinecap="round"
            fill="none"
          />
          <path
            d={`M 118 158 Q ${144 + wingWave * 0.4} ${148 - Math.abs(wingWave)} ${154 + wingWave * 0.6} ${138 - wingWave}`}
            stroke={INK}
            strokeWidth={4}
            strokeLinecap="round"
            fill="none"
          />

          {/* Long thin curved neck */}
          <path d="M 122 142 Q 134 102 126 68" stroke="#7A5B40" strokeWidth={18} strokeLinecap="round" fill="none" />
          <path d="M 113 142 Q 125 102 117 68" stroke={INK} strokeWidth={4} strokeLinecap="round" fill="none" />
          <path d="M 131 142 Q 143 102 135 68" stroke={INK} strokeWidth={4} strokeLinecap="round" fill="none" />

          {/* Optional white napkin bib (Shot 21) */}
          {variant === 'emu_bib' && (
            <path d="M 106 126 L 146 126 L 138 166 L 112 166 Z" fill="#FFFFFF" stroke={INK} strokeWidth={3.5} strokeLinejoin="round" />
          )}

          {/* Small head */}
          <ellipse cx={128} cy={58} rx={22} ry={19} fill="#846447" stroke={INK} strokeWidth={4} />
          {/* Tiny black beak */}
          <path d="M 148 56 L 172 60 L 148 66 Z" fill="#1E1E24" stroke={INK} strokeWidth={3} strokeLinejoin="round" />

          {/* Heavy-lidded smug eyes (or raised eyebrow in smirk!) */}
          <circle cx={134} cy={55} r={6.5} fill="#FFF8E8" stroke={INK} strokeWidth={2.5} />
          <circle cx={136} cy={56} r={2.6} fill={INK} />
          {emotion === 'smirk' ? (
            <path d="M 124 44 Q 134 38 144 45" stroke={INK} strokeWidth={3.2} strokeLinecap="round" fill="none" />
          ) : (
            <line x1={126} y1={52} x2={143} y2={52} stroke={INK} strokeWidth={3.5} strokeLinecap="round" />
          )}

          {/* Optional stolen slouch hat (Shot 26!) */}
          {variant === 'emu_hat' && (
            <g transform="translate(126, 39) rotate(-8)">
              <path d="M -30 4 Q 0 -4 30 4 Q 18 10 -28 8 Z" fill="#7D704E" stroke={INK} strokeWidth={3.5} />
              <path d="M -18 2 L -10 -16 L 12 -14 L 18 2 Z" fill="#8C7E58" stroke={INK} strokeWidth={3.5} strokeLinejoin="round" />
              {/* Pinned-up left brim */}
              <path d="M -26 4 L -20 -12" stroke={INK} strokeWidth={4} strokeLinecap="round" />
            </g>
          )}
        </g>

        {/* Dizzy stars for Shot 11 (stylized only, zero gore!) */}
        {dizzy && (
          <g>
            {[0, 1, 2].map((si) => {
              const ang = t * 5 + (si * Math.PI * 2) / 3;
              const sx = 128 + Math.cos(ang) * 28;
              const sy = 165 + Math.sin(ang) * 12;
              return (
                <text key={si} x={sx} y={sy} fontSize={20} fill="#FFD646" stroke={INK} strokeWidth={1} textAnchor="middle">
                  ★
                </text>
              );
            })}
          </g>
        )}
      </svg>
    </div>
  );
};
