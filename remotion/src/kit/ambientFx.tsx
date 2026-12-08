import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {STYLE as S} from './v2/palette';

export type AmbientFxId =
  | 'dust_motes'
  | 'bubbles'
  | 'sparkles'
  | 'rain'
  | 'snow'
  | 'smoke'
  | 'steam'
  | 'fire'
  | 'leaves'
  | 'stars'
  | 'confetti'
  | 'lightning';

/**
 * 12 Pure-Vector Lightweight 60fps Ambient FX Layers (zero heavy SVG blur -> blazing fast draft renders!).
 */
export const AmbientFxLayer: React.FC<{effects: AmbientFxId[]}> = ({effects}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / Math.max(1, fps);

  if (!effects.length) return null;

  return (
    <svg
      viewBox="0 0 1080 1920"
      width="100%"
      height="100%"
      style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}
    >
      {effects.map((fx) => {
        switch (fx) {
          case 'dust_motes':
            return (
              <g key={fx}>
                {Array.from({length: 16}, (_, i) => {
                  const x = ((i * 197 + 60 + Math.sin(t * 0.9 + i * 1.7) * 38) % 1020) + 30;
                  const y = ((i * 211 + 120 - t * (16 + (i % 3) * 6)) % 1420 + 1420) % 1420 + 80;
                  const op = 0.35 + 0.35 * Math.sin(t * 2.2 + i);
                  return <circle key={i} cx={x.toFixed(1)} cy={y.toFixed(1)} r={i % 3 === 0 ? 5.5 : 3.5} fill={S.saffron} opacity={op.toFixed(2)} />;
                })}
              </g>
            );

          case 'bubbles':
            return (
              <g key={fx}>
                {Array.from({length: 14}, (_, i) => {
                  const prog = (t * (0.24 + (i % 4) * 0.05) + i * 0.17) % 1;
                  const x = 90 + ((i * 163) % 900) + Math.sin(t * 3 + i) * 18;
                  const y = 1520 - prog * 1420;
                  const r = 7 + (i % 3) * 5;
                  return (
                    <g key={i} transform={`translate(${x.toFixed(1)}, ${y.toFixed(1)})`} opacity={0.75}>
                      <circle cx={0} cy={0} r={r} fill={S.cream} fillOpacity={0.25} stroke={S.cream} strokeWidth={2.8} />
                      <circle cx={-r * 0.3} cy={-r * 0.3} r={r * 0.25} fill={S.white} />
                    </g>
                  );
                })}
              </g>
            );

          case 'sparkles':
            return (
              <g key={fx}>
                {Array.from({length: 12}, (_, i) => {
                  const x = 100 + ((i * 223) % 880);
                  const y = 180 + ((i * 191) % 1160);
                  const s = Math.max(0, Math.sin(t * 4.5 + i * 1.4));
                  if (s < 0.15) return null;
                  const r = 14 * s;
                  return (
                    <path
                      key={i}
                      transform={`translate(${x}, ${y})`}
                      d={`M 0 ${-r} L ${r * 0.28} ${-r * 0.28} L ${r} 0 L ${r * 0.28} ${r * 0.28} L 0 ${r} L ${-r * 0.28} ${r * 0.28} L ${-r} 0 L ${-r * 0.28} ${-r * 0.28} Z`}
                      fill={i % 2 === 0 ? S.saffron : S.cream}
                      stroke={S.ink}
                      strokeWidth={2}
                      opacity={s.toFixed(2)}
                    />
                  );
                })}
              </g>
            );

          case 'rain':
            return (
              <g key={fx} opacity={0.55}>
                {Array.from({length: 24}, (_, i) => {
                  const prog = (t * 2.2 + i * 0.19) % 1;
                  const x = ((i * 149) % 1080) - prog * 120;
                  const y = prog * 1650 - 80;
                  return <line key={i} x1={x.toFixed(1)} y1={y.toFixed(1)} x2={(x - 14).toFixed(1)} y2={(y + 52).toFixed(1)} stroke={S.cream} strokeWidth={3.5} strokeLinecap="round" />;
                })}
              </g>
            );

          case 'snow':
            return (
              <g key={fx}>
                {Array.from({length: 18}, (_, i) => {
                  const x = (((i * 173 + Math.sin(t * 1.4 + i) * 32) % 1080) + 1080) % 1080;
                  const y = ((i * 157 + t * (72 + (i % 3) * 20)) % 1560);
                  return <circle key={i} cx={x.toFixed(1)} cy={y.toFixed(1)} r={i % 3 === 0 ? 7.5 : 5} fill={S.white} stroke={S.ink} strokeWidth={2} opacity={0.85} />;
                })}
              </g>
            );

          case 'smoke':
          case 'steam':
            return (
              <g key={fx}>
                {Array.from({length: 8}, (_, i) => {
                  const prog = (t * 0.35 + i * 0.125) % 1;
                  const x = 160 + (i % 2) * 740 + Math.sin(prog * 5 + i) * 36;
                  const y = 1440 - prog * 540;
                  const r = 18 + prog * 36;
                  return (
                    <circle
                      key={i}
                      cx={x.toFixed(1)}
                      cy={y.toFixed(1)}
                      r={r.toFixed(1)}
                      fill={fx === 'steam' ? S.cream : '#8B848A'}
                      stroke={S.ink}
                      strokeWidth={2.5}
                      opacity={((1 - prog) * 0.45).toFixed(2)}
                    />
                  );
                })}
              </g>
            );

          case 'fire':
            return (
              <g key={fx}>
                {Array.from({length: 14}, (_, i) => {
                  const prog = (t * (0.42 + (i % 3) * 0.12) + i * 0.14) % 1;
                  const x = 90 + ((i * 179) % 900) + Math.sin(t * 4 + i) * 26;
                  const y = 1520 - prog * 1120;
                  const r = 4.5 + (i % 3) * 2.5;
                  return (
                    <g key={i} transform={`translate(${x.toFixed(1)}, ${y.toFixed(1)})`} opacity={((1 - prog) * 0.9).toFixed(2)}>
                      <circle cx={0} cy={0} r={r * 2} fill={S.terracotta} opacity={0.38} />
                      <circle cx={0} cy={0} r={r} fill={S.saffron} />
                    </g>
                  );
                })}
              </g>
            );

          case 'leaves':
            return (
              <g key={fx}>
                {Array.from({length: 10}, (_, i) => {
                  const x = (((i * 211 + t * (48 + (i % 3) * 14)) % 1160) + 1160) % 1160 - 40;
                  const y = ((i * 173 + t * 54 + Math.sin(t * 2.5 + i) * 42) % 1460) + 60;
                  const rot = (t * 65 + i * 50) % 360;
                  return (
                    <ellipse
                      key={i}
                      cx={x.toFixed(1)}
                      cy={y.toFixed(1)}
                      rx={14}
                      ry={7}
                      transform={`rotate(${rot.toFixed(0)} ${x.toFixed(1)} ${y.toFixed(1)})`}
                      fill={i % 2 === 0 ? '#568B7D' : S.saffron}
                      stroke={S.ink}
                      strokeWidth={2.5}
                    />
                  );
                })}
              </g>
            );

          case 'stars':
            return (
              <g key={fx}>
                {Array.from({length: 16}, (_, i) => {
                  const x = 60 + ((i * 193) % 960);
                  const y = 70 + ((i * 127) % 520);
                  const op = 0.35 + 0.65 * (0.5 + 0.5 * Math.sin(t * 3.5 + i * 1.3));
                  return <circle key={i} cx={x} cy={y} r={i % 3 === 0 ? 4.5 : 3} fill={S.cream} opacity={op.toFixed(2)} />;
                })}
              </g>
            );

          case 'confetti':
            return (
              <g key={fx}>
                {Array.from({length: 18}, (_, i) => {
                  const cols = [S.saffron, S.terracotta, S.cobalt, S.tealSlate, S.blush];
                  const x = (((i * 167 + Math.sin(t * 2 + i) * 35) % 1040) + 1040) % 1040 + 20;
                  const y = ((i * 131 + t * (125 + (i % 4) * 28)) % 1560);
                  const rot = (t * 140 + i * 40) % 360;
                  return (
                    <rect
                      key={i}
                      x={x - 7}
                      y={y - 4}
                      width={14}
                      height={8}
                      rx={2}
                      transform={`rotate(${rot.toFixed(0)} ${x.toFixed(1)} ${y.toFixed(1)})`}
                      fill={cols[i % cols.length]}
                      stroke={S.ink}
                      strokeWidth={2}
                    />
                  );
                })}
              </g>
            );

          case 'lightning': {
            const flash = (t % 1.8) > 1.58 && (t % 1.8) < 1.69;
            if (!flash) return null;
            return (
              <g key={fx}>
                <rect x={0} y={0} width={1080} height={1920} fill={S.cream} opacity={0.22} />
                <polygon
                  points="860,60 795,295 852,295 770,540 915,245 855,245"
                  fill={S.saffron}
                  stroke={S.ink}
                  strokeWidth={4}
                  strokeLinejoin="round"
                />
              </g>
            );
          }
        }
      })}
    </svg>
  );
};
