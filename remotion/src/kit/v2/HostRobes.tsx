import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {CameraMotionBlur} from '@remotion/motion-blur';
import {AudioData} from '@remotion/media-utils';
import {computeRig, ComputedRig, IKLegGeometry} from '../rig';
import {GestureName, HandPose} from '../gestures';
import {EmotionPreset, EyeState, LookEvent, MouthCue, MouthShape, WordTimestamp} from '../face';
import {FaceV2, V2FaceState} from './FaceV2';
import {STYLE, STROKE} from './palette';

export type HostFraming = 'full' | 'waistUp' | 'closeupBust' | 'offscreen';

export interface HostRobesProps {
  gesture?: GestureName;
  gestureStartFrame?: number;
  enterFrame?: number;
  staticPose?: boolean;
  /** Shot framing mode: full body, waist-up medium, tight closeup bust, or offscreen cutaway! */
  framing?: HostFraming;
  /** Storyboard-driven acting emotion (replaces random timer lids!) */
  emotion?: EmotionPreset;
  /** Offline Rhubarb Preston Blair phoneme cues (lipsync.json) */
  lipsyncCues?: MouthCue[] | null;
  faceStateOverride?: V2FaceState | null;
  mouthOverride?: MouthShape | null;
  audioData?: AudioData | null;
  audioFrame?: number;
  words?: WordTimestamp[];
  emphasisWords?: string[];
  speechStartFrame?: number;
  emphasisBoost?: number;
  lookEvents?: LookEvent[];
  size?: number;
  silhouette?: boolean;
  enableMotionBlur?: boolean;
  motionBlurSamples?: number;
  popScaleX?: number;
  popScaleY?: number;
  /** External upward hop/lift in rig units (scales & fades floor contact shadow!) */
  hopY?: number;
}

/**
 * Expressive articulated cartoon hand with proper fingers, thumb, cel-shadow & wrist cuff:
 * - 'point': crisp extended index finger pointing outward + curled middle/ring/pinky + tucked thumb
 * - 'one' / 'two' / 'three': clear 1, 2, or 3 raised counting fingers!
 * - 'open': warm open palm with 4 fanned fingers + thumb (wave, present, talk, shrug, celebrate, shock)
 * - 'relaxed': natural gently curled everyday hand with finger detail (idle, walk, think)
 */
const RobeHand: React.FC<{x: number; y: number; rot: number; side: 'L' | 'R'; pose?: HandPose}> = ({
  x,
  y,
  rot,
  side,
  pose = 'relaxed',
}) => {
  const flip = side === 'L' ? -1 : 1;

  const renderFinger = (fx: number, fy: number, len: number, width: number, angleDeg: number, shaded = false) => (
    <g transform={`translate(${fx}, ${fy}) rotate(${angleDeg})`}>
      <rect
        x={-width / 2}
        y={-len}
        width={width}
        height={len + 4}
        rx={width / 2}
        fill={shaded ? STYLE.creamShadow : STYLE.cream}
        stroke={STYLE.ink}
        strokeWidth={STROKE.prop}
      />
    </g>
  );

  const renderCurledFinger = (cx: number, cy: number, rx = 4.6, ry = 5.5, shaded = false) => (
    <ellipse
      cx={cx}
      cy={cy}
      rx={rx}
      ry={ry}
      fill={shaded ? STYLE.creamShadow : STYLE.cream}
      stroke={STYLE.ink}
      strokeWidth={STROKE.prop}
    />
  );

  const renderPalmBase = (rx = 14, ry = 12.5) => (
    <g>
      <ellipse cx={0} cy={1} rx={rx} ry={ry} fill={STYLE.cream} stroke={STYLE.ink} strokeWidth={STROKE.hero} />
      <path d={`M 3 ${-ry + 3} A ${rx} ${ry} 0 0 1 4 ${ry - 1} Q ${rx - 2} 5 ${rx - 2} -3 Z`} fill={STYLE.creamShadow} />
      <ellipse cx={0} cy={1} rx={rx} ry={ry} fill="none" stroke={STYLE.ink} strokeWidth={STROKE.hero} />
    </g>
  );

  const renderCuff = () => (
    <g>
      <path
        d="M -14 10 L 14 10 L 11 23 L -11 23 Z"
        fill={STYLE.cobalt}
        stroke={STYLE.ink}
        strokeWidth={STROKE.prop}
        strokeLinejoin="round"
      />
      <line x1={-11} y1={14.5} x2={11} y2={14.5} stroke={STYLE.saffron} strokeWidth={3.6} strokeLinecap="round" />
    </g>
  );

  const renderHandBody = () => {
    switch (pose) {
      case 'point':
        return (
          <g>
            {/* Extended pointing index finger along -Y (aims directly at target via handRot!) */}
            {renderFinger(-5, -6, 26, 9, -2)}
            {renderPalmBase(13.5, 11.5)}
            {/* 3 neatly curled fingers across right half of palm */}
            {renderCurledFinger(3, -5, 4.6, 5.2, false)}
            {renderCurledFinger(8.5, -2.5, 4.4, 5.0, true)}
            {renderCurledFinger(12, 1.5, 4.0, 4.5, true)}
            {/* Tucked thumb resting slightly over middle finger */}
            <ellipse
              cx={-9}
              cy={-2}
              rx={8}
              ry={4.6}
              transform="rotate(24 -9 -2)"
              fill={STYLE.cream}
              stroke={STYLE.ink}
              strokeWidth={STROKE.prop}
            />
          </g>
        );

      case 'one':
        return (
          <g>
            {/* 1 upright index finger ("One!" / "Aha!") */}
            {renderFinger(-4, -6, 25, 9, -5)}
            {renderPalmBase(13.5, 11.5)}
            {renderCurledFinger(3.5, -4.5, 4.6, 5.2, false)}
            {renderCurledFinger(8.5, -2, 4.4, 5.0, true)}
            {renderCurledFinger(12, 2, 4.0, 4.5, true)}
            <ellipse
              cx={-8.5}
              cy={-1}
              rx={8}
              ry={4.6}
              transform="rotate(28 -8.5 -1)"
              fill={STYLE.cream}
              stroke={STYLE.ink}
              strokeWidth={STROKE.prop}
            />
          </g>
        );

      case 'two':
        return (
          <g>
            {/* 2 clear raised counting fingers (index + middle in crisp V!) */}
            {renderFinger(-6.5, -6, 25, 8.6, -13)}
            {renderFinger(2.5, -6.5, 26, 8.6, 11)}
            {renderPalmBase(13.5, 11.5)}
            {renderCurledFinger(8.5, -2, 4.4, 5.0, true)}
            {renderCurledFinger(12, 2, 4.0, 4.5, true)}
            <ellipse
              cx={-7.5}
              cy={0}
              rx={8}
              ry={4.5}
              transform="rotate(26 -7.5 0)"
              fill={STYLE.cream}
              stroke={STYLE.ink}
              strokeWidth={STROKE.prop}
            />
          </g>
        );

      case 'three':
        return (
          <g>
            {/* 3 clear raised counting fingers (index + middle + ring fanned!) */}
            {renderFinger(-8.5, -5.5, 24, 8.2, -20)}
            {renderFinger(-0.5, -7, 26, 8.2, 0)}
            {renderFinger(7.5, -5.5, 23, 8.0, 19, true)}
            {renderPalmBase(14, 11.5)}
            {renderCurledFinger(12, 2, 4.0, 4.5, true)}
            <ellipse
              cx={-7}
              cy={1}
              rx={8}
              ry={4.5}
              transform="rotate(24 -7 1)"
              fill={STYLE.cream}
              stroke={STYLE.ink}
              strokeWidth={STROKE.prop}
            />
          </g>
        );

      case 'open':
        return (
          <g>
            {/* Warm open palm with 4 fanned fingers + articulated thumb */}
            {renderFinger(-9.5, -5, 19, 7.6, -20)}
            {renderFinger(-3, -7, 21.5, 7.6, -5)}
            {renderFinger(3.8, -6.5, 20.5, 7.6, 9)}
            {renderFinger(10, -4, 17, 7.2, 24, true)}
            {/* Thumb extending naturally on inner (-X) side */}
            {renderFinger(-12, 2, 16, 7.8, -56)}
            {renderPalmBase(14, 12)}
            {/* Subtle open-palm crease */}
            <path
              d="M -6 -2 Q 0 1 7 -1"
              fill="none"
              stroke={STYLE.creamShadow}
              strokeWidth={2.5}
              strokeLinecap="round"
            />
          </g>
        );

      case 'relaxed':
      default:
        return (
          <g>
            {/* Natural gently-curled everyday hand with clear fingers (not a blank oval!) */}
            {renderFinger(-7.5, -5, 14, 7.5, -9)}
            {renderFinger(-1, -6.5, 15.5, 7.5, 0)}
            {renderFinger(5.5, -5.5, 14.5, 7.2, 9)}
            {renderFinger(10.5, -3, 12, 6.8, 19, true)}
            {renderFinger(-12, 1, 13.5, 7.5, -42)}
            {renderPalmBase(13.5, 11.5)}
          </g>
        );
    }
  };

  return (
    <g transform={`translate(${x.toFixed(1)}, ${y.toFixed(1)}) rotate(${rot.toFixed(1)}) scale(${flip}, 1)`}>
      {renderHandBody()}
      {renderCuff()}
    </g>
  );
};

/**
 * Sculpted 2-segment cel-shaded trouser leg + cuffed leather adventurer boot.
 * Replaces thin stick lines with proper volumetric limbs (thigh -> knee -> calf -> boot cuff -> boot)
 * oriented cleanly by leg.facingDir (+1 forward for walk, -1/+1 for natural grounded stance).
 */
const IKLeg: React.FC<{leg: IKLegGeometry; isRear?: boolean}> = ({leg, isRear = false}) => {
  const {hip, knee, ankle, footRotDeg, facingDir} = leg;

  const norm = (x: number, y: number) => {
    const l = Math.hypot(x, y) || 1;
    return {x: x / l, y: y / l};
  };

  // Segment unit directions & left-facing normals (when pointing down (0,+1), left normal is (-1,0))
  const u1 = norm(knee.x - hip.x, knee.y - hip.y);
  const u2 = norm(ankle.x - knee.x, ankle.y - knee.y);
  const n1 = {x: -u1.y, y: u1.x};
  const n2 = {x: -u2.y, y: u2.x};
  const nk = norm(n1.x + n2.x, n1.y + n2.y);

  // Tapered masculine trouser half-widths (hip -> knee -> ankle cuff)
  const wHip = 13.5;
  const wKnee = 11.2;
  const wAnkle = 8.4;

  // Left (lit) contour edge
  const hL = {x: hip.x + n1.x * wHip, y: hip.y + n1.y * wHip};
  const kL = {x: knee.x + nk.x * wKnee, y: knee.y + nk.y * wKnee};
  const aL = {x: ankle.x + n2.x * wAnkle, y: ankle.y + n2.y * wAnkle};

  // Right (shadow) contour edge
  const hR = {x: hip.x - n1.x * wHip, y: hip.y - n1.y * wHip};
  const kR = {x: knee.x - nk.x * (wKnee + 1.2), y: knee.y - nk.y * (wKnee + 1.2)};
  const aR = {x: ankle.x - n2.x * wAnkle, y: ankle.y - n2.y * wAnkle};

  // Smooth anatomical trouser polygon (rounded over knee!)
  const trouserD = [
    `M ${hL.x.toFixed(1)} ${hL.y.toFixed(1)}`,
    `Q ${kL.x.toFixed(1)} ${kL.y.toFixed(1)} ${aL.x.toFixed(1)} ${aL.y.toFixed(1)}`,
    `L ${aR.x.toFixed(1)} ${aR.y.toFixed(1)}`,
    `Q ${kR.x.toFixed(1)} ${kR.y.toFixed(1)} ${hR.x.toFixed(1)} ${hR.y.toFixed(1)}`,
    'Z',
  ].join(' ');

  // 1-step cel-shadow strip along trailing/right half of trouser
  const shadowD = [
    `M ${(hip.x + n1.x * 1.5).toFixed(1)} ${(hip.y + n1.y * 1.5).toFixed(1)}`,
    `Q ${(knee.x + nk.x * 1.0).toFixed(1)} ${(knee.y + nk.y * 1.0).toFixed(1)} ${(ankle.x + n2.x * 0.5).toFixed(1)} ${(ankle.y + n2.y * 0.5).toFixed(1)}`,
    `L ${aR.x.toFixed(1)} ${aR.y.toFixed(1)}`,
    `Q ${kR.x.toFixed(1)} ${kR.y.toFixed(1)} ${hR.x.toFixed(1)} ${hR.y.toFixed(1)}`,
    'Z',
  ].join(' ');

  // Subtle front trouser highlight crease
  const hlStart = {x: hip.x + n1.x * 5.5 + u1.x * 16, y: hip.y + n1.y * 5.5 + u1.y * 16};
  const hlEnd = {x: knee.x + nk.x * 4.5 + u2.x * 14, y: knee.y + nk.y * 4.5 + u2.y * 14};

  const trouserBase = isRear ? STYLE.tealSlateShadow : STYLE.tealSlate;
  const bootBase = isRear ? STYLE.terracottaShadow : STYLE.terracotta;
  const cuffBase = isRear ? STYLE.sandShadow : STYLE.sand;

  return (
    <g>
      {/* Sculpted volumetric trouser leg */}
      <path d={trouserD} fill={trouserBase} />
      {!isRear && <path d={shadowD} fill={STYLE.tealSlateShadow} />}
      {!isRear && (
        <line
          x1={hlStart.x.toFixed(1)}
          y1={hlStart.y.toFixed(1)}
          x2={hlEnd.x.toFixed(1)}
          y2={hlEnd.y.toFixed(1)}
          stroke={STYLE.white}
          strokeWidth={3}
          strokeLinecap="round"
          opacity={0.3}
        />
      )}
      <path
        d={trouserD}
        fill="none"
        stroke={STYLE.ink}
        strokeWidth={STROKE.hero}
        strokeLinejoin="round"
      />

      {/* Articulated cuffed leather boot pivoted cleanly at ankle (sole rests on ground y = 0!) */}
      <g
        transform={`translate(${ankle.x.toFixed(1)}, ${(ankle.y + 3).toFixed(1)}) rotate(${footRotDeg.toFixed(1)}) scale(${facingDir}, 1)`}
      >
        {/* Main structured boot body */}
        <path
          d="M -14 8 L -13 -10 L 8 -10 Q 25 -8 28 3 Q 28 8 22 8 Z"
          fill={bootBase}
          stroke={STYLE.ink}
          strokeWidth={STROKE.hero}
          strokeLinejoin="round"
        />
        {/* Flat cel-shadow on heel + sole */}
        {!isRear && (
          <path
            d="M -13 -10 L -3 -10 L -2 4 L 26 4 Q 26 8 22 8 L -14 8 Z"
            fill={STYLE.terracottaShadow}
          />
        )}
        {/* Crisp boot toe highlight */}
        {!isRear && (
          <path
            d="M 10 -6 Q 19 -5 22 0"
            fill="none"
            stroke={STYLE.cream}
            strokeWidth={3.5}
            strokeLinecap="round"
            opacity={0.5}
          />
        )}
        {/* Outer boot contour + dark sole line */}
        <path
          d="M -14 8 L -13 -10 L 8 -10 Q 25 -8 28 3 Q 28 8 22 8 Z"
          fill="none"
          stroke={STYLE.ink}
          strokeWidth={STROKE.hero}
          strokeLinejoin="round"
        />
        <line x1={-13} y1={4.5} x2={25} y2={4.5} stroke={STYLE.ink} strokeWidth={STROKE.detail} strokeLinecap="round" />

        {/* Folded sand leather ankle cuff (bridges trouser hem into boot cleanly!) */}
        <path
          d="M -14 -16 Q -2 -18 11 -16 L 10 -7 Q -2 -5 -14 -7 Z"
          fill={cuffBase}
          stroke={STYLE.ink}
          strokeWidth={STROKE.prop}
          strokeLinejoin="round"
        />
        <line x1={-9} y1={-11.5} x2={6} y2={-11.5} stroke={STYLE.saffron} strokeWidth={2.8} strokeLinecap="round" />
      </g>
    </g>
  );
};

function mapEyeState(eye: EyeState, gesture: GestureName): V2FaceState {
  if (eye === 'shock') return 'shock';
  if (eye === 'happy') return 'happy';
  if (eye === 'skeptical') return 'skeptical';
  if (eye === 'angry') return 'angry';
  if (eye === 'worried') return 'worried';
  if (eye === 'smirk') return 'smirk';
  return gesture === 'idle' ? 'smirk' : 'open';
}

const HostRobesSVG: React.FC<{
  rig: ComputedRig;
  gesture: GestureName;
  framing: HostFraming;
  faceStateOverride: V2FaceState | null;
  mouthOverride: MouthShape | null;
  silhouette: boolean;
  popScaleX: number;
  popScaleY: number;
  hopY: number;
}> = ({rig, gesture, framing, faceStateOverride, mouthOverride, silhouette, popScaleX, popScaleY, hopY}) => {
  const uid = React.useId().replace(/:/g, '');
  const filterId = `sil-robes-${uid}`;

  const resolvedFace: V2FaceState =
    faceStateOverride ?? mapEyeState(rig.face.eyeState, gesture);
  const resolvedMouth: MouthShape = mouthOverride ?? rig.face.mouthShape;
  const resolvedBlink = faceStateOverride ? 0 : rig.face.blinkAmount;
  const resolvedBrowLift = faceStateOverride ? 0 : rig.face.browLiftY;
  const jawDrop = mouthOverride ? 0 : rig.face.jawDropPx;
  const earParallax = rig.headTurnX * 0.28;

  const totalScaleX = rig.scaleX * popScaleX;
  const totalScaleY = rig.scaleY * popScaleY;
  const totalLift = Math.max(0, rig.rootJumpY + hopY);
  const floorShadowScale = Math.max(0.42, rig.shadowScale * (1 - hopY / 220));
  const floorShadowOpacity = Math.max(0.06, rig.shadowOpacity * Math.max(0.25, 1 - hopY / 200));

  const viewBox =
    framing === 'closeupBust'
      ? '-140 -415 280 220'
      : framing === 'waistUp'
        ? '-195 -420 390 315'
        : '-240 -430 480 470';

  return (
    <svg
      viewBox={viewBox}
      width="100%"
      height="100%"
      style={{overflow: framing === 'full' ? 'visible' : 'hidden'}}
    >
      <defs>
        <filter id={filterId}>
          <feFlood floodColor={STYLE.ink} result="flood" />
          <feComposite in="flood" in2="SourceAlpha" operator="in" />
        </filter>
        <clipPath id={`head-r-${uid}`}>
          <path
            d={`M -64 -26 C -64 -70 -38 -82 0 -82 C 38 -82 64 -70 64 -26 L 62 ${(24 + jawDrop * 0.5).toFixed(1)} C 60 ${(62 + jawDrop).toFixed(1)} 32 ${(76 + jawDrop).toFixed(1)} 0 ${(76 + jawDrop).toFixed(1)} C -32 ${(76 + jawDrop).toFixed(1)} -60 ${(62 + jawDrop).toFixed(1)} -62 ${(24 + jawDrop * 0.5).toFixed(1)} Z`}
          />
        </clipPath>
        <clipPath id={`robe-r-${uid}`}>
          <path d="M -52 -216 Q 0 -226 52 -216 L 72 -68 Q 0 -56 -72 -68 Z" />
        </clipPath>
      </defs>

      {/* Soft two-tier elliptical ground contact shadow (stays planted at y = 0, scales down & fades on lift!) */}
      {!silhouette && (
        <g>
          <ellipse
            cx={rig.rootOffsetX}
            cy={7}
            rx={92 * floorShadowScale * popScaleX}
            ry={19 * floorShadowScale * popScaleX}
            fill="rgba(15, 25, 55, 0.14)"
            opacity={floorShadowOpacity * 2.6}
          />
          <ellipse
            cx={rig.rootOffsetX}
            cy={6}
            rx={74 * floorShadowScale * popScaleX}
            ry={13 * floorShadowScale * popScaleX}
            fill={STYLE.ink}
            opacity={floorShadowOpacity}
          />
        </g>
      )}

      {/* Walk contact dust puff (spawns on contact frame, rises & fades over 0.11s — fps-independent!) */}
      {!silhouette && rig.dustPuff.active && (() => {
        const dProg = Math.min(1, rig.dustPuff.ageSec / 0.11);
        return (
          <g
            transform={`translate(${(rig.rootOffsetX + rig.dustPuff.x).toFixed(1)}, 2)`}
            opacity={Math.max(0, 0.85 * (1 - dProg))}
          >
            <circle
              cx={-14 - dProg * 24}
              cy={-4 - dProg * 14}
              r={7 + dProg * 11}
              fill={STYLE.sand}
              stroke={STYLE.ink}
              strokeWidth={STROKE.detail}
            />
            <circle
              cx={-26 - dProg * 32}
              cy={-8 - dProg * 17}
              r={4.5 + dProg * 8}
              fill={STYLE.cream}
              stroke={STYLE.ink}
              strokeWidth={STROKE.detail}
            />
          </g>
        );
      })()}

      <g filter={silhouette ? `url(#${filterId})` : undefined}>
        {/* ROOT ANCHORED AT GROUND (feet contact plane y = 0) */}
        <g
          transform={`translate(${rig.rootOffsetX.toFixed(1)}, ${(-totalLift).toFixed(1)}) scale(${totalScaleX.toFixed(4)}, ${totalScaleY.toFixed(4)})`}
        >
          {/* SCULPTED 2-SEGMENT IK LEGS (left leg shaded as rear leg during walk for instant depth!) */}
          <IKLeg leg={rig.leftLeg} isRear={gesture === 'walk'} />
          <IKLeg leg={rig.rightLeg} isRear={false} />

          {/* HIPS + LOWER ROBE BASE (sways gently from feet + independent hip rotation!) */}
          <g
            transform={`translate(0, ${rig.hipsOffsetY.toFixed(1)}) rotate(${(rig.rootSwayDeg * 0.65 + rig.hipsRotDeg).toFixed(2)})`}
          >
            {/* 5-SEGMENT TRAILING WAIST SASH — anchored on OUTER right hip (56, -112), BEHIND/OUTSIDE torso so it NEVER slides across chest! */}
            <g>
              {rig.scarfSegments.map((seg, idx) => {
                const mx = (seg.x1 + seg.x2) * 0.5;
                const my = (seg.y1 + seg.y2) * 0.5;
                const segLen = Math.hypot(seg.x2 - seg.x1, seg.y2 - seg.y1);
                const rot = (Math.atan2(seg.x2 - seg.x1, seg.y2 - seg.y1) * 180) / Math.PI;
                return (
                  <g
                    key={idx}
                    transform={`translate(${mx.toFixed(1)}, ${my.toFixed(1)}) rotate(${(-rot).toFixed(1)})`}
                  >
                    <rect
                      x={-seg.width / 2}
                      y={-segLen / 2 - 4}
                      width={seg.width}
                      height={segLen + 8}
                      rx={6}
                      fill={idx % 2 === 0 ? STYLE.terracotta : STYLE.terracottaShadow}
                      stroke={STYLE.ink}
                      strokeWidth={STROKE.prop}
                    />
                    {idx === 3 && (
                      <rect
                        x={-seg.width / 2 + 2}
                        y={-2}
                        width={seg.width - 4}
                        height={7}
                        rx={2}
                        fill={STYLE.saffron}
                      />
                    )}
                    {idx === 4 && (
                      <g stroke={STYLE.saffron} strokeWidth={4} strokeLinecap="round">
                        <line x1={-5} y1={segLen / 2 + 3} x2={-6} y2={segLen / 2 + 13} />
                        <line x1={0} y1={segLen / 2 + 4} x2={0} y2={segLen / 2 + 15} />
                        <line x1={5} y1={segLen / 2 + 3} x2={6} y2={segLen / 2 + 13} />
                      </g>
                    )}
                  </g>
                );
              })}
            </g>

            {/* CHEST / UPPER TORSO GROUP (pivots at waist y=-110 with independent twist & shoulder breathing!) */}
            <g
              transform={`translate(${rig.chestTwistX.toFixed(1)}, -110) rotate(${(rig.torsoTiltDeg + rig.rootSwayDeg * 0.35).toFixed(2)}) scale(${rig.breathScaleX.toFixed(4)}, ${rig.breathScaleY.toFixed(4)}) translate(0, 110)`}
            >
              {/* Back-swept outer Cobalt mantle edge with 3f collar/cloth drag */}
              <path
                d={`M -52 -208 Q ${(-82 + rig.collarLagDeg * 2).toFixed(1)} -156 ${(-78 + rig.collarLagDeg * 3.2).toFixed(1)} -92 Q -54 -80 -44 -94 Z`}
                fill={STYLE.cobaltShadow}
                stroke={STYLE.ink}
                strokeWidth={STROKE.hero}
                strokeLinejoin="round"
              />

              {/* Left arm smear arc (fast gesture frames only!) */}
              {!silhouette && rig.leftArm.smearPathD && (
                <path d={rig.leftArm.smearPathD} fill={STYLE.cream} opacity={0.45} />
              )}
              {/* Left noodle arm */}
              <path
                d={rig.leftArm.pathD}
                fill="none"
                stroke={STYLE.ink}
                strokeWidth={9}
                strokeLinecap="round"
              />
              <RobeHand
                x={rig.leftArm.hand.x}
                y={rig.leftArm.hand.y}
                rot={rig.leftArm.handRot}
                side="L"
                pose={rig.leftArm.handPose}
              />

              {/* Tucked parchment scroll angled cleanly out of left waist sash */}
              <g transform={`translate(-62, -118) rotate(${(-32 + rig.collarLagDeg * 0.6).toFixed(1)})`}>
                <rect x={-11} y={-44} width={22} height={74} rx={8} fill={STYLE.cream} stroke={STYLE.ink} strokeWidth={STROKE.prop} />
                <rect x={2} y={-42} width={8} height={70} rx={4} fill={STYLE.creamShadow} />
                <rect x={-11} y={-44} width={22} height={74} rx={8} fill="none" stroke={STYLE.ink} strokeWidth={STROKE.prop} />
                <ellipse cx={0} cy={-44} rx={11} ry={5} fill={STYLE.sand} stroke={STYLE.ink} strokeWidth={STROKE.detail} />
                <rect x={-12} y={-10} width={24} height={9} rx={3} fill={STYLE.terracotta} stroke={STYLE.ink} strokeWidth={STROKE.detail} />
              </g>

              {/* LAYERED KNEE-LENGTH ROBE BODY (cleanly reveals sculpted trouser legs & cuffed boots!) */}
              <path d="M -52 -216 Q 0 -226 52 -216 L 72 -68 Q 0 -56 -72 -68 Z" fill={STYLE.cobalt} />
              <g clipPath={`url(#robe-r-${uid})`}>
                <path d="M 24 -226 L 86 -226 L 86 -44 L -86 -44 L -86 -68 Q 30 -70 30 -226 Z" fill={STYLE.cobaltShadow} />
                <path d="M -18 -224 L 18 -224 L 24 -56 L -24 -56 Z" fill={STYLE.sand} stroke={STYLE.ink} strokeWidth={STROKE.prop} />
                <path d="M 6 -224 L 20 -224 L 26 -56 L 10 -56 Z" fill={STYLE.sandShadow} />
                <line x1={-19} y1={-220} x2={-25} y2={-58} stroke={STYLE.saffron} strokeWidth={6} />
                <line x1={19} y1={-220} x2={25} y2={-58} stroke={STYLE.saffronShadow} strokeWidth={6} />
                <path d="M -42 -196 L -54 -92" stroke={STYLE.white} strokeWidth={6} strokeLinecap="round" opacity={0.42} />
                {/* Diagonal Terracotta draped mantle wrap */}
                <path
                  d="M -56 -214 Q 6 -188 64 -152 L 66 -124 Q 2 -156 -60 -184 Z"
                  fill={STYLE.terracotta}
                  stroke={STYLE.ink}
                  strokeWidth={STROKE.prop}
                />
                <path d="M -74 -79 Q 0 -67 74 -79" fill="none" stroke={STYLE.saffron} strokeWidth={6} />
                {/* Directional cel-shading contour shadow (right & bottom) */}
                <path d="M 32 -226 L 86 -226 L 86 -44 L -86 -44 L -86 -64 Q 36 -66 38 -226 Z" fill="rgba(15, 25, 55, 0.16)" />
              </g>
              <path
                d="M -52 -216 Q 0 -226 52 -216 L 72 -68 Q 0 -56 -72 -68 Z"
                fill="none"
                stroke={STYLE.ink}
                strokeWidth={STROKE.hero}
                strokeLinejoin="round"
              />

              {/* Terracotta Waist Sash Belt */}
              <path
                d="M -60 -128 Q 0 -116 60 -128 L 63 -108 Q 0 -96 -63 -108 Z"
                fill={STYLE.terracotta}
                stroke={STYLE.ink}
                strokeWidth={STROKE.prop}
                strokeLinejoin="round"
              />
              <path d="M 18 -124 L 60 -128 L 63 -108 L 16 -104 Z" fill={STYLE.terracottaShadow} />
              <path
                d="M -60 -128 Q 0 -116 60 -128 L 63 -108 Q 0 -96 -63 -108 Z"
                fill="none"
                stroke={STYLE.ink}
                strokeWidth={STROKE.prop}
                strokeLinejoin="round"
              />

              {/* HIGH ASYMMETRIC STANDING COLLAR + MEDALLION (moves with shoulder breathing + 3f drag!) */}
              <g transform={`translate(0, ${rig.shoulderBreathY.toFixed(1)}) rotate(${rig.collarLagDeg.toFixed(1)} 0 -216)`}>
                <path
                  d="M -56 -212 L -46 -246 Q -20 -232 4 -216 Q 28 -232 50 -240 L 54 -208 Q 0 -196 -56 -212 Z"
                  fill={STYLE.terracotta}
                  stroke={STYLE.ink}
                  strokeWidth={STROKE.hero}
                  strokeLinejoin="round"
                />
                <path d="M -42 -236 L -20 -224" stroke={STYLE.cream} strokeWidth={4.5} strokeLinecap="round" opacity={0.5} />
                <circle cx={-34} cy={-198} r={13} fill={STYLE.saffron} stroke={STYLE.ink} strokeWidth={STROKE.prop} />
                <circle cx={-34} cy={-198} r={5.5} fill={STYLE.cream} stroke={STYLE.ink} strokeWidth={STROKE.detail} />
              </g>

              {/* ARTICULATED NECK connecting chest to head */}
              <rect
                x={-16}
                y={-236 + rig.headNodY * 0.35}
                width={32}
                height={28}
                rx={10}
                fill={STYLE.creamShadow}
                stroke={STYLE.ink}
                strokeWidth={STROKE.prop}
              />

              {/* HEAD GROUP (eye-led head turn + counter-tilt + subtle jaw squash!) */}
              <g
                transform={`translate(${rig.headTurnX.toFixed(1)}, ${(-286 + rig.headNodY + rig.shoulderBreathY * 0.5).toFixed(1)}) rotate(${rig.headTiltDeg.toFixed(2)}) scale(${(1 / rig.jawSquash).toFixed(4)}, ${rig.jawSquash.toFixed(4)})`}
              >
                <ellipse
                  cx={(-63 - earParallax).toFixed(1)}
                  cy={8}
                  rx={11}
                  ry={15}
                  fill={STYLE.cream}
                  stroke={STYLE.ink}
                  strokeWidth={STROKE.hero}
                />
                <circle
                  cx={(-69 - earParallax).toFixed(1)}
                  cy={17}
                  r={5}
                  fill={STYLE.saffron}
                  stroke={STYLE.ink}
                  strokeWidth={STROKE.detail}
                />
                <ellipse
                  cx={(63 - earParallax).toFixed(1)}
                  cy={8}
                  rx={11}
                  ry={15}
                  fill={STYLE.creamShadow}
                  stroke={STYLE.ink}
                  strokeWidth={STROKE.hero}
                />

                <path
                  d={`M -64 -26 C -64 -70 -38 -82 0 -82 C 38 -82 64 -70 64 -26 L 62 ${(24 + jawDrop * 0.5).toFixed(1)} C 60 ${(62 + jawDrop).toFixed(1)} 32 ${(76 + jawDrop).toFixed(1)} 0 ${(76 + jawDrop).toFixed(1)} C -32 ${(76 + jawDrop).toFixed(1)} -60 ${(62 + jawDrop).toFixed(1)} -62 ${(24 + jawDrop * 0.5).toFixed(1)} Z`}
                  fill={STYLE.cream}
                />
                <g clipPath={`url(#head-r-${uid})`}>
                  <path d="M 26 -88 L 74 -88 L 74 88 L -74 88 L -74 56 Q 32 58 34 -88 Z" fill={STYLE.creamShadow} />
                  <path d="M -50 -24 L -48 16" stroke={STYLE.white} strokeWidth={6} strokeLinecap="round" opacity={0.65} />
                  <path
                    d={`M -58 26 Q -56 ${(78 + jawDrop).toFixed(1)} 0 ${(80 + jawDrop).toFixed(1)} Q 56 ${(78 + jawDrop).toFixed(1)} 58 26 L 52 26 Q 48 ${(56 + jawDrop * 0.85).toFixed(1)} 26 ${(60 + jawDrop * 0.85).toFixed(1)} Q 14 ${(48 + jawDrop * 0.85).toFixed(1)} 0 ${(48 + jawDrop * 0.85).toFixed(1)} Q -14 ${(48 + jawDrop * 0.85).toFixed(1)} -26 ${(60 + jawDrop * 0.85).toFixed(1)} Q -48 ${(56 + jawDrop * 0.85).toFixed(1)} -52 26 Z`}
                    fill={STYLE.ink}
                  />
                  {/* Directional cel-shading contour shadow (right & bottom) */}
                  <path d="M 30 -88 L 74 -88 L 74 88 L -74 88 L -74 60 Q 34 62 36 -88 Z" fill="rgba(15, 25, 55, 0.16)" />
                </g>
                <path
                  d={`M -64 -26 C -64 -70 -38 -82 0 -82 C 38 -82 64 -70 64 -26 L 62 ${(24 + jawDrop * 0.5).toFixed(1)} C 60 ${(62 + jawDrop).toFixed(1)} 32 ${(76 + jawDrop).toFixed(1)} 0 ${(76 + jawDrop).toFixed(1)} C -32 ${(76 + jawDrop).toFixed(1)} -60 ${(62 + jawDrop).toFixed(1)} -62 ${(24 + jawDrop * 0.5).toFixed(1)} Z`}
                  fill="none"
                  stroke={STYLE.ink}
                  strokeWidth={STROKE.hero}
                  strokeLinejoin="round"
                />

                {/* Face shifts slightly with headTurnX for 2.5D head-turn feel while eyes lead! */}
                <g transform={`translate(${(rig.headTurnX * 0.55).toFixed(1)}, 0)`}>
                  <FaceV2
                    faceState={resolvedFace}
                    mouthShape={resolvedMouth}
                    mouthMorph={mouthOverride ? undefined : rig.face.mouthMorph}
                    blinkAmount={resolvedBlink}
                    browLiftY={resolvedBrowLift}
                    leftBrowAngle={rig.face.leftBrowAngle}
                    rightBrowAngle={rig.face.rightBrowAngle}
                    eyeOpenness={rig.face.eyeOpenness}
                    pupilScale={rig.face.pupilScale}
                    lookX={rig.face.lookX}
                    lookY={rig.face.lookY}
                    eyeSpacing={26}
                    eyeY={-10}
                    mouthY={27}
                    eyeScale={1.04}
                  />
                </g>

                {/* Swept-back hair + 3f lagging loose forehead lock */}
                <g>
                  <path
                    d={`M -66 -18 C -72 -68 -48 -106 4 -104 C 44 -102 74 -88 ${(86 + rig.hairLagOffsetX * 0.4).toFixed(1)} -62 C 70 -66 64 -54 66 -20 Q 48 -46 18 -54 Q -18 -60 -48 -42 Q -56 -28 -66 -18 Z`}
                    fill={STYLE.ink}
                    stroke={STYLE.ink}
                    strokeWidth={STROKE.hero}
                    strokeLinejoin="round"
                  />
                  <path
                    d="M -38 -82 Q 4 -94 46 -78"
                    fill="none"
                    stroke={STYLE.tealSlate}
                    strokeWidth={7}
                    strokeLinecap="round"
                    opacity={0.75}
                  />
                  <path
                    d="M -26 -68 Q 10 -76 36 -66"
                    fill="none"
                    stroke={STYLE.white}
                    strokeWidth={3.5}
                    strokeLinecap="round"
                    opacity={0.35}
                  />
                  {/* Forehead strand with 3-frame overlapping lag */}
                  <path
                    d={`M 10 -66 Q ${(22 + rig.hairLagOffsetX * 0.8).toFixed(1)} -46 ${(14 + rig.hairLagOffsetX * 1.3).toFixed(1)} -30 Q 32 -44 30 -66 Z`}
                    fill={STYLE.ink}
                    stroke={STYLE.ink}
                    strokeWidth={STROKE.detail}
                    strokeLinejoin="round"
                  />
                  <path
                    d="M -64 -44 Q 0 -64 64 -44"
                    fill="none"
                    stroke={STYLE.saffron}
                    strokeWidth={6.5}
                    strokeLinecap="round"
                  />
                </g>
              </g>

              {/* Right arm smear arc (fast gesture frames only!) */}
              {!silhouette && rig.rightArm.smearPathD && (
                <path d={rig.rightArm.smearPathD} fill={STYLE.cream} opacity={0.48} />
              )}
              {/* Right noodle arm (in front) */}
              <path
                d={rig.rightArm.pathD}
                fill="none"
                stroke={STYLE.ink}
                strokeWidth={9}
                strokeLinecap="round"
              />
              <RobeHand
                x={rig.rightArm.hand.x}
                y={rig.rightArm.hand.y}
                rot={rig.rightArm.handRot}
                side="R"
                pose={rig.rightArm.handPose}
              />
            </g>
          </g>
        </g>
      </g>
    </svg>
  );
};

const HostRobesInner: React.FC<Omit<HostRobesProps, 'enableMotionBlur' | 'motionBlurSamples'>> = ({
  gesture = 'idle',
  gestureStartFrame = 0,
  enterFrame,
  staticPose = true,
  framing = 'full',
  emotion,
  lipsyncCues = null,
  faceStateOverride = null,
  mouthOverride = null,
  audioData = null,
  audioFrame,
  words = [],
  emphasisWords = [],
  speechStartFrame = 0,
  emphasisBoost = 0,
  lookEvents = [],
  size = 340,
  silhouette = false,
  popScaleX = 1,
  popScaleY = 1,
  hopY = 0,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  if (framing === 'offscreen') return null;

  const effectiveAudioFrame =
    audioFrame !== undefined
      ? audioFrame
      : audioData || (lipsyncCues && lipsyncCues.length > 0)
        ? frame - speechStartFrame
        : -1;

  const rig = computeRig({
    frame,
    fps,
    gesture,
    gestureStartFrame,
    enterFrame,
    staticPose,
    emotion,
    lipsyncCues,
    mouthOverride,
    audioData,
    audioFrame: effectiveAudioFrame,
    words,
    emphasisWords,
    speechStartFrame,
    emphasisBoost,
    lookEvents,
  });

  return (
    <div style={{width: size, height: size, position: 'relative'}}>
      <HostRobesSVG
        rig={rig}
        gesture={gesture}
        framing={framing}
        faceStateOverride={faceStateOverride}
        mouthOverride={mouthOverride}
        silhouette={silhouette}
        popScaleX={popScaleX}
        popScaleY={popScaleY}
        hopY={hopY}
      />
    </div>
  );
};

export const HostRobes: React.FC<HostRobesProps> = ({
  enableMotionBlur = false,
  motionBlurSamples = 8,
  size = 340,
  ...rest
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  if (rest.framing === 'offscreen') return null;

  // Skip redundant rig evaluation completely when motion blur is disabled (2x faster draft renders!)
  const shutter =
    enableMotionBlur && !rest.staticPose
      ? computeRig({
          frame,
          fps,
          gesture: rest.gesture ?? 'idle',
          gestureStartFrame: rest.gestureStartFrame ?? 0,
          staticPose: false,
        }).motionBlurShutter
      : 0;

  // Outer fixed-size relative box guarantees <CameraMotionBlur> stays 100% pixel-locked!
  return (
    <div style={{position: 'relative', width: size, height: size, overflow: 'visible'}}>
      {shutter > 0 ? (
        <CameraMotionBlur shutterAngle={shutter} samples={motionBlurSamples}>
          <HostRobesInner {...rest} size={size} />
        </CameraMotionBlur>
      ) : (
        <HostRobesInner {...rest} size={size} />
      )}
    </div>
  );
};
