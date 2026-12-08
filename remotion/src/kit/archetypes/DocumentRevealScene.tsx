import React from 'react';
import {interpolate, spring} from 'remotion';
import {RoughRect} from '../InkPrimitives';
import {useStudioTheme} from '../ThemeContext';
import {displayFont, uiFont} from '../fonts';
import {ArchetypeSceneProps, DocumentRevealParams} from './types';

/**
 * Archetype 2: DocumentRevealScene
 * Angled parchment/blueprint/dossier card with animated ink highlights, wax seal stamp,
 * or noir redaction wipe — 100% data-driven from `shot.params`.
 */
export const DocumentRevealScene: React.FC<ArchetypeSceneProps> = ({shot, localFrame, fps}) => {
  const theme = useStudioTheme();
  const p = (shot.params ?? {}) as unknown as DocumentRevealParams;

  const enter = spring({frame: localFrame, fps, config: {damping: 13, stiffness: 210, mass: 0.7}});
  const stamp = spring({frame: Math.max(0, localFrame - 18), fps, config: {damping: 10, stiffness: 290, mass: 0.55}});
  const wipe = interpolate(localFrame, [12, 34], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  const isBlueprint = p.style === 'blueprint';
  const cardFill = isBlueprint ? theme.accentSecondary : theme.paper;
  const textColor = isBlueprint ? theme.paper : theme.ink;
  const lines = p.lines ?? ['HISTORICAL RECORD', 'PRIMARY SOURCE VERIFIED', 'ARCHIVAL ENTRY'];

  return (
    <div style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920">
        <g
          transform={`translate(540, 690) rotate(${interpolate(enter, [0, 1], [-8, -2.5], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}).toFixed(2)}) scale(${(0.84 + 0.16 * enter).toFixed(3)})`}
          opacity={enter}
        >
          {/* Drop shadow */}
          <rect x={-350} y={-275} width={720} height={570} rx={22} fill={theme.ink} opacity={0.18} />
          {/* Hand-inked Rough.js document card */}
          <RoughRect
            x={-360}
            y={-290}
            width={720}
            height={570}
            fill={cardFill}
            stroke={theme.ink}
            fillStyle="solid"
            strokeWidth={6}
            seed={shot.id.length * 19}
          />
          {/* Title & subheading */}
          <text x={0} y={-195} textAnchor="middle" fill={isBlueprint ? theme.highlight : theme.ink} fontSize={44} fontWeight={900} fontFamily={displayFont} letterSpacing={1.5}>
            {p.heading ?? 'ARCHIVAL DOCUMENT'}
          </text>
          {p.subheading && (
            <text x={0} y={-150} textAnchor="middle" fill={theme.accentPrimary} fontSize={24} fontWeight={800} fontFamily={uiFont} letterSpacing={2}>
              {p.subheading}
            </text>
          )}
          <line x1={-280} y1={-122} x2={280} y2={-122} stroke={textColor} strokeWidth={4} opacity={0.35} />

          {/* Staggered lines (4f stagger per line) + animated highlight / redaction wipe */}
          {lines.slice(0, 4).map((line, i) => {
            const ly = -55 + i * 74;
            const lineOp = interpolate(localFrame, [8 + i * 4, 16 + i * 4], [0, 1], {
              extrapolateLeft: 'clamp',
              extrapolateRight: 'clamp',
            });
            const isRedacted = p.redactLineIndex === i;
            return (
              <g key={i} opacity={lineOp}>
                {!isRedacted && i === 0 && (
                  <rect x={-260} y={ly - 30} width={520 * wipe} height={42} rx={6} fill={theme.highlight} opacity={0.45} />
                )}
                <text x={-250} y={ly} fill={textColor} fontSize={28} fontWeight={700} fontFamily={uiFont}>
                  {line}
                </text>
                {isRedacted && (
                  <rect x={-260} y={ly - 30} width={520 * wipe} height={42} rx={4} fill={theme.ink} />
                )}
              </g>
            );
          })}

          {/* Wax seal / stamp */}
          {p.stampText && stamp > 0.01 && (
            <g transform={`translate(175, 175) rotate(-10) scale(${stamp.toFixed(3)})`}>
              <rect x={-155} y={-44} width={310} height={88} rx={16} fill={theme.accentPrimary} stroke={theme.ink} strokeWidth={6} />
              <text x={0} y={13} textAnchor="middle" fill={theme.highlight} fontSize={32} fontWeight={900} fontFamily={displayFont} letterSpacing={1.5}>
                {p.stampText}
              </text>
            </g>
          )}
        </g>
      </svg>
    </div>
  );
};
