import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {STYLE as S, STROKE as K} from './v2/palette';

export type AnimalId = 'owl' | 'pigeon' | 'crab' | 'octopus';
export type AnimalAction = 'idle' | 'signature';

export interface RiggedAnimalProps {
  id: AnimalId;
  sizePx?: number;
  action?: AnimalAction;
  flipX?: boolean;
  openMouth?: boolean;
  seed?: number;
}

/**
 * Rigged Vector Animals (Style Bible: #221B24 Espresso Ink, 4px outer / 3px detail, cel-shadow + highlight).
 * Every animal includes: idle breathing, periodic blink, head turn, optional mouth, and 1 signature action!
 */
export const RiggedAnimal: React.FC<RiggedAnimalProps> = ({
  id,
  sizePx = 190,
  action = 'signature',
  flipX = false,
  openMouth = false,
  seed = 1,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / Math.max(1, fps);

  const breath = Math.sin(t * 2.8 + seed) * 0.025;
  const blinkMod = (t + seed * 0.7) % 2.9;
  const isBlinking = blinkMod > 2.74 && blinkMod < 2.87;
  const headTurn = Math.sin(t * 1.4 + seed) * 7;
  const sig = action === 'signature';

  const renderOwl = () => {
    const flap = sig ? Math.sin(t * 7.5) * 26 : Math.sin(t * 2.2) * 5;
    const bob = sig ? Math.abs(Math.sin(t * 3.8)) * -8 : 0;
    return (
      <g transform={`translate(0, ${bob.toFixed(1)}) scale(${(1 - breath).toFixed(3)}, ${(1 + breath).toFixed(3)})`}>
        {/* Feet */}
        <path d="M -18 52 L -22 64 M -14 52 L -14 64 M 14 52 L 14 64 M 18 52 L 22 64" stroke={S.saffron} strokeWidth={5.5} strokeLinecap="round" />
        {/* Flapping wings */}
        <path d="M -38 0 Q -68 -14 -58 28 Q -42 36 -34 22 Z" transform={`rotate(${flap.toFixed(1)} -36 4)`} fill={S.sandShadow} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
        <path d="M 38 0 Q 68 -14 58 28 Q 42 36 34 22 Z" transform={`rotate(${(-flap).toFixed(1)} 36 4)`} fill={S.sandShadow} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
        {/* Plump body */}
        <ellipse cx={0} cy={14} rx={40} ry={44} fill={S.sand} stroke={S.ink} strokeWidth={K.prop} />
        <path d="M 12 -28 A 40 44 0 0 1 12 56 Q 34 32 34 -10 Z" fill={S.sandShadow} />
        <ellipse cx={0} cy={22} rx={24} ry={26} fill={S.cream} stroke={S.ink} strokeWidth={K.detail} />
        {/* Feather ticks */}
        <path d="M -12 16 Q -6 22 0 16 Q 6 22 12 16 M -8 30 Q 0 36 8 30" fill="none" stroke={S.sandShadow} strokeWidth={3} strokeLinecap="round" />
        {/* Turning head with ear tufts */}
        <g transform={`translate(${(headTurn * 0.4).toFixed(1)}, -24) rotate(${(headTurn * 1.1).toFixed(1)})`}>
          <polygon points="-32,-14 -42,-40 -14,-28" fill={S.terracottaShadow} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
          <polygon points="32,-14 42,-40 14,-28" fill={S.terracottaShadow} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
          <ellipse cx={0} cy={0} rx={36} ry={28} fill={S.sand} stroke={S.ink} strokeWidth={K.prop} />
          {/* Big golden eyes */}
          {[-15, 15].map((ex, i) => (
            <g key={i} transform={`translate(${ex}, -2)`}>
              <circle cx={0} cy={0} r={13} fill={S.saffron} stroke={S.ink} strokeWidth={3.5} />
              {isBlinking ? (
                <line x1={-9} y1={0} x2={9} y2={0} stroke={S.ink} strokeWidth={4} strokeLinecap="round" />
              ) : (
                <>
                  <circle cx={headTurn * 0.25} cy={0} r={6} fill={S.ink} />
                  <circle cx={headTurn * 0.25 - 2} cy={-2} r={2.2} fill={S.white} />
                </>
              )}
            </g>
          ))}
          {/* Beak (opens when hooting/speaking!) */}
          {openMouth || (sig && Math.sin(t * 5) > 0.5) ? (
            <ellipse cx={0} cy={12} rx={6} ry={8} fill={S.mouthDark} stroke={S.ink} strokeWidth={3} />
          ) : null}
          <polygon points="-7,6 7,6 0,18" fill={S.terracotta} stroke={S.ink} strokeWidth={3} strokeLinejoin="round" />
        </g>
      </g>
    );
  };

  const renderCrab = () => {
    const scuttleX = sig ? Math.sin(t * 4.5) * 14 : 0;
    const snap = sig ? Math.abs(Math.sin(t * 8.5)) * 18 : 4;
    return (
      <g transform={`translate(${scuttleX.toFixed(1)}, 12) scale(${(1 + breath).toFixed(3)}, ${(1 - breath).toFixed(3)})`}>
        {/* 6 jointed legs */}
        {[-1, 1].map((dir) => (
          <g key={dir}>
            {[8, 22, 36].map((ly, i) => (
              <path
                key={i}
                d={`M ${dir * 32} ${ly - 8} L ${dir * 52} ${ly + (sig ? Math.sin(t * 14 + i) * 6 : 0)} L ${dir * 60} ${ly + 16}`}
                fill="none"
                stroke={S.ink}
                strokeWidth={6}
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            ))}
          </g>
        ))}
        {/* Snapping claws */}
        {[-1, 1].map((dir) => (
          <g key={`c-${dir}`} transform={`translate(${dir * 44}, -26) rotate(${(dir * (-16 - snap)).toFixed(1)})`}>
            <path d={`M 0 26 Q ${dir * 6} 10 0 0`} fill="none" stroke={S.ink} strokeWidth={8} strokeLinecap="round" />
            <path d="M -12 4 C -22 -12 -10 -30 0 -18 C 10 -30 22 -12 12 4 Z" fill={S.terracotta} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
          </g>
        ))}
        {/* Shell */}
        <ellipse cx={0} cy={14} rx={44} ry={28} fill={S.terracotta} stroke={S.ink} strokeWidth={K.prop} />
        <path d="M 10 -12 A 44 28 0 0 1 12 40 Q 38 24 38 4 Z" fill={S.terracottaShadow} />
        <ellipse cx={0} cy={14} rx={44} ry={28} fill="none" stroke={S.ink} strokeWidth={K.prop} />
        <path d="M -28 2 Q -12 -8 8 -6" fill="none" stroke={S.white} strokeWidth={4.5} strokeLinecap="round" opacity={0.5} />
        {/* Eye stalks + blinking eyes */}
        {[-16, 16].map((ex, i) => (
          <g key={i} transform={`translate(${ex + headTurn * 0.3}, -18)`}>
            <line x1={0} y1={14} x2={0} y2={0} stroke={S.ink} strokeWidth={6} strokeLinecap="round" />
            <circle cx={0} cy={-6} r={11} fill={S.white} stroke={S.ink} strokeWidth={3.5} />
            {isBlinking ? (
              <line x1={-7} y1={-6} x2={7} y2={-6} stroke={S.ink} strokeWidth={3.5} strokeLinecap="round" />
            ) : (
              <circle cx={headTurn * 0.25} cy={-6} r={4.5} fill={S.ink} />
            )}
          </g>
        ))}
        {/* Smile / open mouth */}
        <path d={openMouth ? 'M -12 18 Q 0 32 12 18 Z' : 'M -12 20 Q 0 28 12 20'} fill={openMouth ? S.mouthDark : 'none'} stroke={S.ink} strokeWidth={3.5} strokeLinecap="round" />
      </g>
    );
  };

  const renderOctopus = () => {
    const floatY = Math.sin(t * 2.4 + seed) * 8;
    const wave = sig ? Math.sin(t * 6.5) * 14 : Math.sin(t * 2.2) * 5;
    return (
      <g transform={`translate(0, ${floatY.toFixed(1)})`}>
        {/* 6 waving curling tentacles */}
        {[-44, -26, -8, 10, 28, 46].map((tx, i) => (
          <path
            key={i}
            d={`M ${tx * 0.5} 18 Q ${tx + (i % 2 === 0 ? wave : -wave) * 0.5} 44 ${tx + (i % 2 === 0 ? -wave : wave)} 60`}
            fill="none"
            stroke={S.ink}
            strokeWidth={14}
            strokeLinecap="round"
          />
        ))}
        {[-44, -26, -8, 10, 28, 46].map((tx, i) => (
          <path
            key={`f-${i}`}
            d={`M ${tx * 0.5} 18 Q ${tx + (i % 2 === 0 ? wave : -wave) * 0.5} 44 ${tx + (i % 2 === 0 ? -wave : wave)} 60`}
            fill="none"
            stroke={i % 2 === 0 ? S.blush : S.blushShadow}
            strokeWidth={7}
            strokeLinecap="round"
          />
        ))}
        {/* Bulbous head mantle */}
        <g transform={`rotate(${(headTurn * 0.6).toFixed(1)})`}>
          <ellipse cx={0} cy={-12} rx={42} ry={38} fill={S.blush} stroke={S.ink} strokeWidth={K.prop} />
          <path d="M 12 -48 A 42 38 0 0 1 14 24 Q 36 8 36 -24 Z" fill={S.blushShadow} />
          <ellipse cx={0} cy={-12} rx={42} ry={38} fill="none" stroke={S.ink} strokeWidth={K.prop} />
          <path d="M -26 -30 Q -10 -40 6 -36" fill="none" stroke={S.white} strokeWidth={5} strokeLinecap="round" opacity={0.55} />
          {/* Expressive eyes */}
          {[-15, 15].map((ex, i) => (
            <g key={i} transform={`translate(${ex + headTurn * 0.35}, -4)`}>
              <circle cx={0} cy={0} r={11} fill={S.white} stroke={S.ink} strokeWidth={3.5} />
              {isBlinking ? (
                <line x1={-7} y1={0} x2={7} y2={0} stroke={S.ink} strokeWidth={3.5} strokeLinecap="round" />
              ) : (
                <>
                  <circle cx={headTurn * 0.25} cy={1} r={5} fill={S.ink} />
                  <circle cx={headTurn * 0.25 - 2} cy={-1} r={2} fill={S.white} />
                </>
              )}
            </g>
          ))}
          <ellipse cx={headTurn * 0.35} cy={12} rx={openMouth ? 8 : 5} ry={openMouth ? 7 : 4} fill={S.mouthDark} stroke={S.ink} strokeWidth={3} />
        </g>
      </g>
    );
  };

  const renderPigeon = () => {
    const headBob = sig ? Math.sin(t * 9.5) * 7 : 0;
    return (
      <g transform={`scale(${(1 - breath).toFixed(3)}, ${(1 + breath).toFixed(3)})`}>
        <path d="M -10 42 L -12 62 M 12 42 L 14 62 M -20 62 L -4 62 M 6 62 L 22 62" stroke={S.terracotta} strokeWidth={4.5} strokeLinecap="round" />
        {/* Tail & plump cobalt-teal body */}
        <polygon points="-34,12 -64,28 -56,42 -24,34" fill={S.cobaltShadow} stroke={S.ink} strokeWidth={K.prop} strokeLinejoin="round" />
        <ellipse cx={-4} cy={16} rx={38} ry={30} fill={S.tealSlate} stroke={S.ink} strokeWidth={K.prop} />
        <path d="M -28 16 Q -6 2 22 18 Q 2 34 -28 16 Z" fill={S.tealSlateShadow} stroke={S.ink} strokeWidth={K.detail} />
        {/* Bobbing pigeon head */}
        <g transform={`translate(${(22 + headBob).toFixed(1)}, -22)`}>
          <circle cx={0} cy={0} r={22} fill={S.tealSlate} stroke={S.ink} strokeWidth={K.prop} />
          <path d="M -16 14 Q 0 22 16 14" fill="none" stroke={S.saffron} strokeWidth={5} strokeLinecap="round" />
          <circle cx={7} cy={-4} r={7.5} fill={S.white} stroke={S.ink} strokeWidth={3} />
          {isBlinking ? (
            <line x1={2} y1={-4} x2={12} y2={-4} stroke={S.ink} strokeWidth={3} strokeLinecap="round" />
          ) : (
            <circle cx={8} cy={-4} r={3.5} fill={S.ink} />
          )}
          <polygon points="18,-2 34,2 18,8" fill={S.saffron} stroke={S.ink} strokeWidth={3} strokeLinejoin="round" />
        </g>
      </g>
    );
  };

  return (
    <div
      style={{
        width: sizePx,
        height: sizePx,
        transform: flipX ? 'scaleX(-1)' : undefined,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
      }}
    >
      <svg viewBox="-80 -80 160 160" width="100%" height="100%" style={{overflow: 'visible'}}>
        {id === 'owl' && renderOwl()}
        {id === 'crab' && renderCrab()}
        {id === 'octopus' && renderOctopus()}
        {id === 'pigeon' && renderPigeon()}
      </svg>
    </div>
  );
};
