import React from 'react';
import {MouthMorph, MouthShape, mouthShapeToMorph} from '../face';
import {STYLE, STROKE} from './palette';

export type V2FaceState =
  | 'open'
  | 'happy'
  | 'smirk'
  | 'shock'
  | 'skeptical'
  | 'angry'
  | 'blink'
  | 'worried';

export interface FaceV2Props {
  faceState: V2FaceState;
  mouthShape: MouthShape;
  mouthMorph?: MouthMorph;
  blinkAmount?: number; // continuous 0..1 smooth 60fps eyelid sweep!
  browLiftY?: number; // continuous eyebrow punctuation synced to voice!
  leftBrowAngle?: number;
  rightBrowAngle?: number;
  eyeOpenness?: number; // 0.7..1.2 emotion-driven eye openness
  pupilScale?: number; // 0.6..1.15 emotion-driven pupil size
  lookX?: number;
  lookY?: number;
  eyeSpacing?: number; // half-distance between eyes (default 27)
  eyeY?: number; // default -8
  mouthY?: number; // default 27
  eyeScale?: number; // default 1.0 (~2x v1 size!)
  skinColor?: string;
}

/**
 * High-appeal V2 cartoon face with silky 60fps parametric viseme lip-sync & smooth blinking:
 * - Eyes ~2x larger than v1 with sclera, Espresso Ink pupils, dual catchlights, continuous eyelid sweep & lively brows
 * - Parametric morphing mouth supporting MBP, FV (teeth on lower lip!), OO, EE, LTH (lifted tongue), AH, AA, SMILE, SHOCK
 */
export const FaceV2: React.FC<FaceV2Props> = ({
  faceState,
  mouthShape,
  mouthMorph,
  blinkAmount = 0,
  browLiftY = 0,
  leftBrowAngle,
  rightBrowAngle,
  eyeOpenness = 1,
  pupilScale = 1,
  lookX = 0,
  lookY = 0,
  eyeSpacing = 27,
  eyeY = -8,
  mouthY = 27,
  eyeScale = 1,
  skinColor = STYLE.cream,
}) => {
  const uid = React.useId().replace(/:/g, '');
  const lx = -eyeSpacing;
  const rx = eyeSpacing;
  const px = lookX * 5.2;
  const py = lookY * 4.2;

  const morph: MouthMorph = mouthMorph ?? mouthShapeToMorph(mouthShape);

  // Brow geometry per face state + continuous speech/emphasis brow lift!
  const browSpec = (() => {
    switch (faceState) {
      case 'happy':
        return {ly: -35, ry: -35, la: leftBrowAngle ?? -15, ra: rightBrowAngle ?? 15};
      case 'smirk':
        return {ly: -31, ry: -36, la: leftBrowAngle ?? 11, ra: rightBrowAngle ?? -14};
      case 'shock':
        return {ly: -44, ry: -44, la: leftBrowAngle ?? -20, ra: rightBrowAngle ?? 20};
      case 'skeptical':
        return {ly: -28, ry: -41, la: leftBrowAngle ?? 8, ra: rightBrowAngle ?? -18};
      case 'angry':
        return {ly: -28, ry: -28, la: leftBrowAngle ?? 22, ra: rightBrowAngle ?? -22};
      case 'blink':
        return {ly: -31, ry: -31, la: leftBrowAngle ?? -4, ra: rightBrowAngle ?? 4};
      case 'worried':
        return {ly: -38, ry: -38, la: leftBrowAngle ?? -22, ra: rightBrowAngle ?? 22};
      case 'open':
      default:
        return {ly: -34, ry: -34, la: leftBrowAngle ?? -7, ra: rightBrowAngle ?? 7};
    }
  })();

  const clampedLift = Math.max(-10, Math.min(6, browLiftY));
  const cheekOpacity =
    faceState === 'happy'
      ? 0.85
      : faceState === 'shock' || faceState === 'angry'
        ? 0.15
        : faceState === 'worried'
          ? 0.45
          : 0.55;

  const renderSingleEye = (cx: number, side: 'L' | 'R') => {
    const rX = 16 * eyeScale * (0.94 + 0.06 * eyeOpenness);
    const rY = 19 * eyeScale * Math.max(0.75, Math.min(1.18, eyeOpenness));

    if (faceState === 'blink' || blinkAmount >= 0.68) {
      return (
        <g transform={`translate(${cx}, ${eyeY})`}>
          <path
            d={`M ${-rX} 2 Q 0 ${rY * 0.48} ${rX} 2`}
            fill="none"
            stroke={STYLE.ink}
            strokeWidth={5}
            strokeLinecap="round"
          />
          <line
            x1={side === 'L' ? -rX + 2 : rX - 2}
            y1={4}
            x2={side === 'L' ? -rX - 5 : rX + 5}
            y2={9}
            stroke={STYLE.ink}
            strokeWidth={STROKE.detail}
            strokeLinecap="round"
          />
        </g>
      );
    }

    if (faceState === 'happy') {
      return (
        <g transform={`translate(${cx}, ${eyeY})`}>
          <path
            d={`M ${-rX} 6 Q 0 ${-rY * 0.95} ${rX} 6`}
            fill="none"
            stroke={STYLE.ink}
            strokeWidth={5.5}
            strokeLinecap="round"
          />
          <path
            d={`M ${-rX * 0.65} 12 Q 0 8 ${rX * 0.65} 12`}
            fill="none"
            stroke={STYLE.creamShadow}
            strokeWidth={STROKE.detail}
            strokeLinecap="round"
          />
        </g>
      );
    }

    const isShock = faceState === 'shock';
    const basePupilRX = isShock ? 5.2 : 8.2;
    const basePupilRY = isShock ? 6.0 : 10.2;
    const pupilRX = basePupilRX * eyeScale * pupilScale;
    const pupilRY = basePupilRY * eyeScale * pupilScale;
    const clipId = `eye-${uid}-${side}`;

    // Base eyelid positions for current emotion
    let upperLidY = -rY - 6;
    let upperLidTilt = 0;
    let lowerLidY = rY + 8;

    if (faceState === 'smirk') {
      upperLidY = -3;
      upperLidTilt = side === 'L' ? 6 : -6;
      lowerLidY = rY - 4;
    } else if (faceState === 'skeptical') {
      upperLidY = side === 'L' ? -2 : -rY - 4;
      upperLidTilt = side === 'L' ? 4 : -4;
      lowerLidY = side === 'L' ? rY - 3 : rY + 6;
    } else if (faceState === 'angry') {
      upperLidY = -5;
      upperLidTilt = side === 'L' ? 18 : -18;
      lowerLidY = rY - 5;
    } else if (faceState === 'worried') {
      upperLidY = -10;
      upperLidTilt = side === 'L' ? -15 : 15;
    }

    // Smooth continuous 60fps blink eyelid sweep (keeps pupil warm & visible right up to crisp closed-lid arc at 0.68!)
    if (blinkAmount > 0.02) {
      const k = Math.min(1, blinkAmount / 0.68);
      const halfLidY = 2; // meets just above lower pupil edge -> zero blank eyeballs!
      upperLidY = upperLidY + (halfLidY - upperLidY) * k;
      upperLidTilt *= 1 - k * 0.85;
      lowerLidY = Math.min(lowerLidY, rY + 6 - k * 9);
    }

    return (
      <g transform={`translate(${cx}, ${eyeY})`}>
        <defs>
          <clipPath id={clipId}>
            <ellipse cx={0} cy={0} rx={rX} ry={rY} />
          </clipPath>
        </defs>
        <ellipse
          cx={0}
          cy={0}
          rx={rX}
          ry={rY}
          fill={STYLE.white}
          stroke={STYLE.ink}
          strokeWidth={STROKE.prop}
        />
        <g clipPath={`url(#${clipId})`}>
          <rect x={-rX - 2} y={-rY - 2} width={rX * 2 + 4} height={7} fill="#E6DFD6" />
          <ellipse
            cx={px * 0.85}
            cy={py * 0.75 + 1.5}
            rx={pupilRX}
            ry={pupilRY}
            fill={STYLE.ink}
          />
          <circle
            cx={px * 0.85 - pupilRX * 0.32}
            cy={py * 0.75 - pupilRY * 0.25}
            r={isShock ? 1.8 : 3.1 * eyeScale}
            fill={STYLE.white}
          />
          {!isShock && (
            <circle
              cx={px * 0.85 + pupilRX * 0.35}
              cy={py * 0.75 + pupilRY * 0.38}
              r={1.6 * eyeScale}
              fill={STYLE.white}
            />
          )}

          {upperLidY > -rY - 3 && (
            <g transform={`rotate(${upperLidTilt.toFixed(1)})`}>
              <rect
                x={-rX - 8}
                y={-rY - 14}
                width={rX * 2 + 16}
                height={Math.max(0, rY + 14 + upperLidY)}
                fill={skinColor}
              />
              <line
                x1={-rX - 6}
                y1={upperLidY}
                x2={rX + 6}
                y2={upperLidY}
                stroke={STYLE.ink}
                strokeWidth={STROKE.prop}
                strokeLinecap="round"
              />
            </g>
          )}

          {lowerLidY < rY + 4 && (
            <g>
              <rect
                x={-rX - 6}
                y={lowerLidY}
                width={rX * 2 + 12}
                height={rY + 10}
                fill={skinColor}
              />
              <line
                x1={-rX - 4}
                y1={lowerLidY}
                x2={rX + 4}
                y2={lowerLidY}
                stroke={STYLE.ink}
                strokeWidth={STROKE.detail}
                strokeLinecap="round"
              />
            </g>
          )}
        </g>

        <ellipse
          cx={0}
          cy={0}
          rx={rX}
          ry={rY}
          fill="none"
          stroke={STYLE.ink}
          strokeWidth={STROKE.prop}
        />

        {!isShock && blinkAmount < 0.4 && (
          <path
            d={`M ${-rX * 0.55} ${-rY - 4} Q 0 ${-rY - 7} ${rX * 0.55} ${-rY - 4}`}
            fill="none"
            stroke={STYLE.creamShadow}
            strokeWidth={STROKE.detail}
            strokeLinecap="round"
          />
        )}
      </g>
    );
  };

  /**
   * Smooth 60fps Parametric Morphing Mouth:
   * Continuously animates width, jaw opening, lip corners, roundness (O vs EE/AA),
   * upper teeth reveal, F/V lower-lip tuck, and scalloped coral tongue!
   */
  const renderMouth = () => {
    const my = mouthY;

    // 1. Clean toothy grin for happy/wave/walk smile override
    if (morph.smileGrin >= 0.55) {
      const w = morph.width;
      const topY = my - 4;
      const botY = my + 14;
      return (
        <g>
          <path
            d={`M ${-w.toFixed(1)} ${topY} Q 0 ${my - 1} ${w.toFixed(1)} ${topY} Q ${(w * 0.92).toFixed(1)} ${botY} 0 ${botY} Q ${(-w * 0.92).toFixed(1)} ${botY} ${-w.toFixed(1)} ${topY} Z`}
            fill={STYLE.white}
            stroke={STYLE.ink}
            strokeWidth={4.4}
            strokeLinejoin="round"
          />
          <line x1={0} y1={my - 2} x2={0} y2={my + 12} stroke="#E2D6C8" strokeWidth={2.2} strokeLinecap="round" />
          <path
            d={`M ${(-w - 3).toFixed(1)} ${topY - 2} Q ${(-w).toFixed(1)} ${topY + 2} ${(-w - 2).toFixed(1)} ${topY + 6}`}
            fill="none"
            stroke={STYLE.ink}
            strokeWidth={STROKE.detail}
            strokeLinecap="round"
          />
          <path
            d={`M ${(w + 3).toFixed(1)} ${topY - 2} Q ${(w).toFixed(1)} ${topY + 2} ${(w + 2).toFixed(1)} ${topY + 6}`}
            fill="none"
            stroke={STYLE.ink}
            strokeWidth={STROKE.detail}
            strokeLinecap="round"
          />
        </g>
      );
    }

    // 2. Closed / pressed lips (REST or MBP consonants — crisp hand-inked curve!)
    if (morph.openY < 2.2) {
      const w = morph.width;
      const cY = my + morph.cornerY;
      const midY = my + 1.8 + morph.upperCurve * 0.6;
      const isPressed = morph.cornerY > 0; // MBP bilabial press
      return (
        <g>
          <path
            d={`M ${-w.toFixed(1)} ${cY.toFixed(1)} Q 0 ${midY.toFixed(1)} ${w.toFixed(1)} ${cY.toFixed(1)}`}
            fill="none"
            stroke={STYLE.ink}
            strokeWidth={isPressed ? 5.2 : 4.6}
            strokeLinecap="round"
          />
          {/* Subtle corner cheek dimples on natural relaxed smile */}
          {!isPressed && (
            <>
              <circle cx={-w - 1.5} cy={cY - 0.5} r={1.4} fill={STYLE.ink} opacity={0.45} />
              <circle cx={w + 1.5} cy={cY - 0.5} r={1.4} fill={STYLE.ink} opacity={0.45} />
            </>
          )}
          {/* Subtle lower-lip chin crease */}
          <path
            d={`M ${(-w * 0.35).toFixed(1)} ${(my + 7.5).toFixed(1)} Q 0 ${(my + 9.5).toFixed(1)} ${(w * 0.35).toFixed(1)} ${(my + 7.5).toFixed(1)}`}
            fill="none"
            stroke={STYLE.creamShadow}
            strokeWidth={STROKE.detail}
            strokeLinecap="round"
          />
        </g>
      );
    }

    // 3. Smooth Parametric Open Speech Mouth (continuous across FV, OO, EE, LTH, AH, AA, SHOCK!)
    const w = morph.width;
    const h = morph.openY;
    const r = morph.roundness;

    // Anchor upper lip near my - 3..my - 5 so the LOWER JAW drops naturally downward as h grows!
    const topCornerY = my - 2.5 + morph.cornerY * 0.55 - h * 0.08;
    const topMidY = topCornerY + morph.upperCurve - r * (h * 0.22);
    const botY = topCornerY + h;

    // Bezier side & bottom control factors smoothly morph between rounded O and expressive D/EE!
    const sideX = w * (0.96 + r * 0.08);
    const sideY = topCornerY + h * (0.58 - r * 0.06);
    const botCtrlX = w * (0.76 - r * 0.24);

    const cavityD = [
      `M ${(-w).toFixed(1)} ${topCornerY.toFixed(1)}`,
      `Q 0 ${topMidY.toFixed(1)} ${w.toFixed(1)} ${topCornerY.toFixed(1)}`,
      `C ${sideX.toFixed(1)} ${sideY.toFixed(1)} ${botCtrlX.toFixed(1)} ${botY.toFixed(1)} 0 ${botY.toFixed(1)}`,
      `C ${(-botCtrlX).toFixed(1)} ${botY.toFixed(1)} ${(-sideX).toFixed(1)} ${sideY.toFixed(1)} ${(-w).toFixed(1)} ${topCornerY.toFixed(1)}`,
      'Z',
    ].join(' ');

    const mouthClipId = `m-morph-${uid}`;

    // Upper teeth height smoothly scales with teeth reveal & opening
    const teethH = Math.min(8.5, Math.max(0, morph.upperTeeth * (3.2 + h * 0.26)));
    const teethTopY = Math.min(topCornerY, topMidY) - 1.5;

    // Coral tongue smoothly lifts inside cavity on AH / LTH / AA
    const tongueH = Math.max(0, morph.tongueLift * Math.min(11, h * 0.52));
    const tongueW = w * (0.68 - r * 0.14);
    const tongueCenterY = botY + 2.5 - tongueH * 0.48;

    // F/V lower-lip tuck rises gently up to meet the bottom edge of upper teeth!
    const tuckAmt = morph.lowerLipTuck;
    const tuckY = botY - tuckAmt * Math.max(0, h - teethH * 0.85);

    return (
      <g>
        <defs>
          <clipPath id={mouthClipId}>
            <path d={cavityD} />
          </clipPath>
        </defs>

        {/* Deep burgundy mouth interior */}
        <path d={cavityD} fill={STYLE.mouthDark} />

        {/* Clipped interior: coral tongue, crisp upper teeth, and F/V lower-lip tuck */}
        <g clipPath={`url(#${mouthClipId})`}>
          {/* Scalloped Blush Coral tongue */}
          {tongueH > 1.2 && tuckAmt < 0.65 && (
            <g>
              <ellipse
                cx={-tongueW * 0.26}
                cy={tongueCenterY}
                rx={tongueW * 0.56}
                ry={tongueH * 0.72}
                fill={STYLE.blush}
              />
              <ellipse
                cx={tongueW * 0.26}
                cy={tongueCenterY}
                rx={tongueW * 0.56}
                ry={tongueH * 0.72}
                fill={STYLE.blush}
              />
              <path
                d={`M ${(-tongueW * 0.45).toFixed(1)} ${(tongueCenterY - tongueH * 0.35).toFixed(1)} Q 0 ${(tongueCenterY - tongueH * 0.12).toFixed(1)} ${(tongueW * 0.45).toFixed(1)} ${(tongueCenterY - tongueH * 0.35).toFixed(1)}`}
                fill="none"
                stroke={STYLE.blushShadow}
                strokeWidth={2}
                strokeLinecap="round"
                opacity={0.65}
              />
            </g>
          )}

          {/* Crisp upper teeth row */}
          {teethH > 1.0 && (
            <g>
              <rect
                x={-(w * 0.92)}
                y={teethTopY}
                width={w * 1.84}
                height={teethH + 1.5}
                rx={2.5}
                fill={STYLE.white}
              />
              <line
                x1={-w * 0.85}
                y1={teethTopY + teethH + 0.5}
                x2={w * 0.85}
                y2={teethTopY + teethH + 0.5}
                stroke="#DDD2C4"
                strokeWidth={1.6}
              />
            </g>
          )}

          {/* F/V lower-lip tuck gently touching upper teeth */}
          {tuckAmt > 0.18 && (
            <g>
              <path
                d={`M ${(-w - 2).toFixed(1)} ${(tuckY + 2).toFixed(1)} Q 0 ${(tuckY - 1.5).toFixed(1)} ${(w + 2).toFixed(1)} ${(tuckY + 2).toFixed(1)} L ${(w + 2).toFixed(1)} ${(botY + 6).toFixed(1)} L ${(-w - 2).toFixed(1)} ${(botY + 6).toFixed(1)} Z`}
                fill={skinColor}
              />
              <path
                d={`M ${(-w).toFixed(1)} ${(tuckY + 2).toFixed(1)} Q 0 ${(tuckY - 1.5).toFixed(1)} ${(w).toFixed(1)} ${(tuckY + 2).toFixed(1)}`}
                fill="none"
                stroke={STYLE.ink}
                strokeWidth={3.2}
                strokeLinecap="round"
              />
            </g>
          )}
        </g>

        {/* Crisp Espresso Ink outer lip contour */}
        <path
          d={cavityD}
          fill="none"
          stroke={STYLE.ink}
          strokeWidth={4.5}
          strokeLinejoin="round"
          strokeLinecap="round"
        />

        {/* Subtle lower-lip chin crease tracking jaw drop! */}
        {h < 22 && (
          <path
            d={`M ${(-w * 0.28).toFixed(1)} ${(botY + 5.2).toFixed(1)} Q 0 ${(botY + 6.8).toFixed(1)} ${(w * 0.28).toFixed(1)} ${(botY + 5.2).toFixed(1)}`}
            fill="none"
            stroke={STYLE.creamShadow}
            strokeWidth={STROKE.detail}
            strokeLinecap="round"
            opacity={0.8}
          />
        )}
      </g>
    );
  };

  return (
    <g>
      {/* Warm Blush Coral cheeks */}
      <g opacity={cheekOpacity}>
        <ellipse cx={lx - 15} cy={eyeY + 23} rx={11} ry={6.5} fill={STYLE.blush} />
        <ellipse cx={rx + 15} cy={eyeY + 23} rx={11} ry={6.5} fill={STYLE.blush} />
      </g>

      {/* Subtle bridge nose curve */}
      <path
        d={`M -3 ${eyeY + 12} Q 0 ${eyeY + 16} 4 ${eyeY + 13}`}
        fill="none"
        stroke={STYLE.creamShadow}
        strokeWidth={3.4}
        strokeLinecap="round"
      />

      {/* Big expressive eyes (~2x v1) with continuous 60fps blinking */}
      {renderSingleEye(lx, 'L')}
      {renderSingleEye(rx, 'R')}

      {/* Thick expressive eyebrows with live speech punctuation lift */}
      <line
        x1={lx - 14}
        y1={eyeY + browSpec.ly + clampedLift}
        x2={lx + 13}
        y2={eyeY + browSpec.ly + clampedLift}
        transform={`rotate(${browSpec.la} ${lx} ${eyeY + browSpec.ly + clampedLift})`}
        stroke={STYLE.ink}
        strokeWidth={6}
        strokeLinecap="round"
      />
      <line
        x1={rx - 13}
        y1={eyeY + browSpec.ry + clampedLift}
        x2={rx + 14}
        y2={eyeY + browSpec.ry + clampedLift}
        transform={`rotate(${browSpec.ra} ${rx} ${eyeY + browSpec.ry + clampedLift})`}
        stroke={STYLE.ink}
        strokeWidth={6}
        strokeLinecap="round"
      />

      {/* Parametric 60fps viseme mouth with teeth, tongue & F/V tuck */}
      {renderMouth()}
    </g>
  );
};
