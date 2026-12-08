import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {CameraMotionBlur} from '@remotion/motion-blur';
import {AudioData} from '@remotion/media-utils';
import {computeRig, ComputedRig} from './rig';
import {GestureName} from './gestures';
import {EyeState, FacePose, MouthShape, WordTimestamp} from './face';

export interface CharacterProps {
  gesture?: GestureName;
  gestureStartFrame?: number;
  staticPose?: boolean;
  eyeStateOverride?: EyeState | null;
  mouthOverride?: MouthShape | null;
  audioData?: AudioData | null;
  audioFrame?: number;
  words?: WordTimestamp[];
  emphasisWords?: string[];
  speechStartFrame?: number;
  emphasisBoost?: number;
  /** Size in px of the character SVG box */
  size?: number;
  /** Enable @remotion/motion-blur on fast gestures (8 samples for finals, off for drafts) */
  enableMotionBlur?: boolean;
  motionBlurSamples?: number;
  /** Optional pop-in scale multiplier */
  popScale?: number;
}

// Original "Pip" palette — completely distinct from reference (violet beanie + emerald sweater + coral scarf)
const PALETTE = {
  ink: '#14141A',
  head: '#FFF3E2',
  cheek: '#FF8A80',
  beanieMain: '#5B3FD9',
  beanieCuff: '#8B72FF',
  beaniePom: '#FF5A5F',
  pinGold: '#FFD21F',
  sweater: '#1FA876',
  sweaterDark: '#147A55',
  collar: '#E8FFF5',
  scarfMain: '#FF4D5A',
  scarfStripe: '#FFF3E2',
  mitten: '#FFFDF7',
  shoe: '#3B288A',
  shoeSole: '#FFFDF7',
  mouthInside: '#3A1118',
  tongue: '#FF6B7A',
  teeth: '#FFFFFF',
};

const STROKE = 5.5;

const renderEyes = (face: FacePose) => {
  const lx = -22 + face.lookX * 4.5;
  const rx = 22 + face.lookX * 4.5;
  const ey = -4 + face.lookY * 3.5;

  // Blinking overrides open/smirk smoothly
  if (face.blinkAmount >= 0.8) {
    return (
      <g>
        <path
          d={`M ${lx - 11} ${ey} Q ${lx} ${ey + 4} ${lx + 11} ${ey}`}
          fill="none"
          stroke={PALETTE.ink}
          strokeWidth={5}
          strokeLinecap="round"
        />
        <path
          d={`M ${rx - 11} ${ey} Q ${rx} ${ey + 4} ${rx + 11} ${ey}`}
          fill="none"
          stroke={PALETTE.ink}
          strokeWidth={5}
          strokeLinecap="round"
        />
      </g>
    );
  }

  if (face.eyeState === 'happy') {
    return (
      <g>
        <path
          d={`M ${lx - 11} ${ey + 4} Q ${lx} ${ey - 11} ${lx + 11} ${ey + 4}`}
          fill="none"
          stroke={PALETTE.ink}
          strokeWidth={5.5}
          strokeLinecap="round"
        />
        <path
          d={`M ${rx - 11} ${ey + 4} Q ${rx} ${ey - 11} ${rx + 11} ${ey + 4}`}
          fill="none"
          stroke={PALETTE.ink}
          strokeWidth={5.5}
          strokeLinecap="round"
        />
      </g>
    );
  }

  if (face.eyeState === 'shock') {
    return (
      <g>
        <circle cx={lx} cy={ey} r={14} fill="#FFFFFF" stroke={PALETTE.ink} strokeWidth={4.5} />
        <circle cx={rx} cy={ey} r={14} fill="#FFFFFF" stroke={PALETTE.ink} strokeWidth={4.5} />
        <circle cx={lx + face.lookX * 2} cy={ey + face.lookY * 2} r={4.2} fill={PALETTE.ink} />
        <circle cx={rx + face.lookX * 2} cy={ey + face.lookY * 2} r={4.2} fill={PALETTE.ink} />
      </g>
    );
  }

  const eyeScaleY = Math.max(0.25, 1 - face.blinkAmount * 0.85);

  if (face.eyeState === 'smirk') {
    return (
      <g>
        {/* Half-lidded confident eyes */}
        <g transform={`translate(${lx}, ${ey}) scale(1, ${eyeScaleY})`}>
          <ellipse cx={0} cy={3} rx={7} ry={6.5} fill={PALETTE.ink} />
          <circle cx={2.2} cy={1} r={2} fill="#FFFFFF" />
          <rect x={-13} y={-11} width={26} height={11} fill={PALETTE.head} />
          <line
            x1={-12}
            y1={0}
            x2={12}
            y2={-1}
            stroke={PALETTE.ink}
            strokeWidth={4.5}
            strokeLinecap="round"
          />
        </g>
        <g transform={`translate(${rx}, ${ey}) scale(1, ${eyeScaleY})`}>
          <ellipse cx={0} cy={3} rx={7} ry={6.5} fill={PALETTE.ink} />
          <circle cx={2.2} cy={1} r={2} fill="#FFFFFF" />
          <rect x={-13} y={-11} width={26} height={11} fill={PALETTE.head} />
          <line
            x1={-12}
            y1={-1}
            x2={12}
            y2={0}
            stroke={PALETTE.ink}
            strokeWidth={4.5}
            strokeLinecap="round"
          />
        </g>
      </g>
    );
  }

  // Default: open expressive eyes with bright highlight dot
  return (
    <g>
      <g transform={`translate(${lx}, ${ey}) scale(1, ${eyeScaleY})`}>
        <ellipse cx={0} cy={0} rx={7.5} ry={9.5} fill={PALETTE.ink} />
        <circle cx={2.4} cy={-3.2} r={2.5} fill="#FFFFFF" />
      </g>
      <g transform={`translate(${rx}, ${ey}) scale(1, ${eyeScaleY})`}>
        <ellipse cx={0} cy={0} rx={7.5} ry={9.5} fill={PALETTE.ink} />
        <circle cx={2.4} cy={-3.2} r={2.5} fill="#FFFFFF" />
      </g>
    </g>
  );
};

const renderMouth = (shape: MouthShape) => {
  const my = 22;
  switch (shape) {
    case 'closed':
      return (
        <path
          d={`M -11 ${my} Q 0 ${my + 3} 11 ${my}`}
          fill="none"
          stroke={PALETTE.ink}
          strokeWidth={5}
          strokeLinecap="round"
        />
      );
    case 'smile':
      return (
        <path
          d={`M -16 ${my - 2} Q 0 ${my + 13} 16 ${my - 2}`}
          fill="none"
          stroke={PALETTE.ink}
          strokeWidth={5}
          strokeLinecap="round"
        />
      );
    case 'small':
      return (
        <ellipse
          cx={0}
          cy={my + 2}
          rx={8}
          ry={6.5}
          fill={PALETTE.mouthInside}
          stroke={PALETTE.ink}
          strokeWidth={4.5}
        />
      );
    case 'wide':
      return (
        <g>
          <path
            d={`M -18 ${my - 3} Q 0 ${my - 6} 18 ${my - 3} Q 18 ${my + 11} 0 ${my + 11} Q -18 ${my + 11} -18 ${my - 3} Z`}
            fill={PALETTE.mouthInside}
            stroke={PALETTE.ink}
            strokeWidth={4.5}
            strokeLinejoin="round"
          />
          <path
            d={`M -13 ${my - 2} L 13 ${my - 2} L 11 ${my + 2.5} L -11 ${my + 2.5} Z`}
            fill={PALETTE.teeth}
          />
        </g>
      );
    case 'bigD':
      return (
        <g>
          <path
            d={`M -20 ${my - 4} L 20 ${my - 4} Q 20 ${my + 20} 0 ${my + 20} Q -20 ${my + 20} -20 ${my - 4} Z`}
            fill={PALETTE.mouthInside}
            stroke={PALETTE.ink}
            strokeWidth={4.5}
            strokeLinejoin="round"
          />
          <rect x={-14} y={my - 2.5} width={28} height={5} rx={2} fill={PALETTE.teeth} />
          <ellipse cx={0} cy={my + 13} rx={10} ry={5} fill={PALETTE.tongue} />
        </g>
      );
    case 'shockO':
      return (
        <ellipse
          cx={0}
          cy={my + 5}
          rx={11}
          ry={14}
          fill={PALETTE.mouthInside}
          stroke={PALETTE.ink}
          strokeWidth={4.8}
        />
      );
  }
};

const Mitten: React.FC<{x: number; y: number; rot: number; side: 'L' | 'R'}> = ({
  x,
  y,
  rot,
  side,
}) => {
  const flip = side === 'L' ? -1 : 1;
  return (
    <g transform={`translate(${x.toFixed(1)}, ${y.toFixed(1)}) rotate(${rot.toFixed(1)}) scale(${flip}, 1)`}>
      {/* Big chunky cartoon mitten with thumb */}
      <ellipse
        cx={0}
        cy={0}
        rx={16}
        ry={18}
        fill={PALETTE.mitten}
        stroke={PALETTE.ink}
        strokeWidth={STROKE}
      />
      <ellipse
        cx={-13}
        cy={-2}
        rx={7}
        ry={5.5}
        transform="rotate(-28 -13 -2)"
        fill={PALETTE.mitten}
        stroke={PALETTE.ink}
        strokeWidth={4.5}
      />
      {/* Wrist cuff */}
      <rect
        x={-11}
        y={11}
        width={22}
        height={8}
        rx={4}
        fill={PALETTE.sweaterDark}
        stroke={PALETTE.ink}
        strokeWidth={4.2}
      />
    </g>
  );
};

const CharacterBodySVG: React.FC<{rig: ComputedRig; popScale: number}> = ({rig, popScale}) => {
  const leftFootX = -26 - rig.legStride * 24;
  const rightFootX = 26 + rig.legStride * 24;
  const leftFootY = -Math.max(0, -rig.legStride) * 18;
  const rightFootY = -Math.max(0, rig.legStride) * 18;

  const leftHipX = -22;
  const rightHipX = 22;
  const hipY = -74;

  const leftKneeX = (leftHipX + leftFootX) * 0.5 - 8 * rig.legStride;
  const leftKneeY = (hipY + leftFootY) * 0.5 - 6;
  const rightKneeX = (rightHipX + rightFootX) * 0.5 + 8 * rig.legStride;
  const rightKneeY = (hipY + rightFootY) * 0.5 - 6;

  return (
    <svg
      viewBox="-240 -430 480 480"
      width="100%"
      height="100%"
      style={{overflow: 'visible'}}
    >
      {/* Ground shadow ellipse — scales inversely with jump height */}
      <ellipse
        cx={rig.rootOffsetX}
        cy={8}
        rx={72 * rig.shadowScale * popScale}
        ry={15 * rig.shadowScale * popScale}
        fill="#14141A"
        opacity={rig.shadowOpacity}
      />

      {/* ROOT (feet anchor at 0, 0) */}
      <g
        transform={`translate(${rig.rootOffsetX.toFixed(1)}, ${(-rig.rootJumpY).toFixed(1)}) rotate(${rig.rootSwayDeg.toFixed(2)}) scale(${(rig.scaleX * popScale).toFixed(4)}, ${(rig.scaleY * popScale).toFixed(4)})`}
      >
        {/* LEGS & SHOES */}
        <g>
          {/* Left leg */}
          <path
            d={`M ${leftHipX} ${hipY} Q ${leftKneeX.toFixed(1)} ${leftKneeY.toFixed(1)} ${leftFootX.toFixed(1)} ${(leftFootY - 12).toFixed(1)}`}
            fill="none"
            stroke={PALETTE.ink}
            strokeWidth={8.5}
            strokeLinecap="round"
          />
          {/* Right leg */}
          <path
            d={`M ${rightHipX} ${hipY} Q ${rightKneeX.toFixed(1)} ${rightKneeY.toFixed(1)} ${rightFootX.toFixed(1)} ${(rightFootY - 12).toFixed(1)}`}
            fill="none"
            stroke={PALETTE.ink}
            strokeWidth={8.5}
            strokeLinecap="round"
          />
          {/* Left sneaker */}
          <g transform={`translate(${(leftFootX - 6).toFixed(1)}, ${(leftFootY - 8).toFixed(1)})`}>
            <path
              d="M -20 8 Q -22 -10 -2 -10 L 14 -10 Q 22 -10 22 8 Z"
              fill={PALETTE.shoe}
              stroke={PALETTE.ink}
              strokeWidth={STROKE}
              strokeLinejoin="round"
            />
            <rect x={-19} y={3} width={40} height={6} rx={3} fill={PALETTE.shoeSole} stroke={PALETTE.ink} strokeWidth={3.5} />
          </g>
          {/* Right sneaker */}
          <g transform={`translate(${(rightFootX + 6).toFixed(1)}, ${(rightFootY - 8).toFixed(1)})`}>
            <path
              d="M -22 8 Q -22 -10 -14 -10 L 2 -10 Q 22 -10 20 8 Z"
              fill={PALETTE.shoe}
              stroke={PALETTE.ink}
              strokeWidth={STROKE}
              strokeLinejoin="round"
            />
            <rect x={-21} y={3} width={40} height={6} rx={3} fill={PALETTE.shoeSole} stroke={PALETTE.ink} strokeWidth={3.5} />
          </g>
        </g>

        {/* TORSO GROUP (pivots around hips at 0, -76) */}
        <g
          transform={`translate(0, ${(rig.torsoOffsetY - 76).toFixed(1)}) rotate(${rig.torsoTiltDeg.toFixed(2)}) scale(${rig.breathScaleX.toFixed(4)}, ${rig.breathScaleY.toFixed(4)}) translate(0, 76)`}
        >
          {/* Left noodle arm (behind torso slightly) */}
          <path
            d={rig.leftArm.pathD}
            fill="none"
            stroke={PALETTE.ink}
            strokeWidth={8.5}
            strokeLinecap="round"
          />
          <Mitten
            x={rig.leftArm.hand.x}
            y={rig.leftArm.hand.y}
            rot={rig.leftArm.handRot}
            side="L"
          />

          {/* Emerald sweater torso (clean trapezoid-rounded cartoon body) */}
          <path
            d="M -46 -202 Q 0 -212 46 -202 L 58 -76 Q 0 -64 -58 -76 Z"
            fill={PALETTE.sweater}
            stroke={PALETTE.ink}
            strokeWidth={STROKE}
            strokeLinejoin="round"
          />
          {/* Center placket stripe & button */}
          <path
            d="M -10 -202 L 10 -202 L 12 -74 L -12 -74 Z"
            fill={PALETTE.sweaterDark}
            stroke={PALETTE.ink}
            strokeWidth={4}
          />
          <circle
            cx={0}
            cy={-146}
            r={6.5}
            fill={PALETTE.pinGold}
            stroke={PALETTE.ink}
            strokeWidth={3.5}
          />
          {/* Collar accent */}
          <path
            d="M -30 -204 Q 0 -186 30 -204"
            fill="none"
            stroke={PALETTE.collar}
            strokeWidth={7}
            strokeLinecap="round"
          />

          {/* 5-SEGMENT FLOWING SCARF CHAIN (pure function of frame with 3,6,9,12,15f delays) */}
          <g>
            {/* Scarf tail segments drawn from tip to neck or neck to tip with crisp overlap */}
            {rig.scarfSegments.map((seg, idx) => {
              const midX = (seg.x1 + seg.x2) * 0.5;
              const midY = (seg.y1 + seg.y2) * 0.5;
              const segLen = Math.hypot(seg.x2 - seg.x1, seg.y2 - seg.y1);
              const rot = (Math.atan2(seg.x2 - seg.x1, seg.y2 - seg.y1) * 180) / Math.PI;
              const isStripe = idx % 2 === 1;
              return (
                <g
                  key={idx}
                  transform={`translate(${midX.toFixed(1)}, ${midY.toFixed(1)}) rotate(${(-rot).toFixed(1)})`}
                >
                  <rect
                    x={-seg.width / 2}
                    y={-segLen / 2 - 4}
                    width={seg.width}
                    height={segLen + 8}
                    rx={7}
                    fill={PALETTE.scarfMain}
                    stroke={PALETTE.ink}
                    strokeWidth={4.8}
                  />
                  {isStripe && (
                    <rect
                      x={-seg.width / 2 + 2.5}
                      y={-5}
                      width={seg.width - 5}
                      height={10}
                      rx={2}
                      fill={PALETTE.scarfStripe}
                    />
                  )}
                  {/* Tassel fringes on final 5th segment */}
                  {idx === 4 && (
                    <g stroke={PALETTE.ink} strokeWidth={4} strokeLinecap="round">
                      <line x1={-6} y1={segLen / 2 + 3} x2={-7} y2={segLen / 2 + 14} />
                      <line x1={0} y1={segLen / 2 + 4} x2={0} y2={segLen / 2 + 16} />
                      <line x1={6} y1={segLen / 2 + 3} x2={7} y2={segLen / 2 + 14} />
                    </g>
                  )}
                </g>
              );
            })}
            {/* Scarf neck wrap collar */}
            <rect
              x={-44}
              y={-216}
              width={88}
              height={24}
              rx={12}
              fill={PALETTE.scarfMain}
              stroke={PALETTE.ink}
              strokeWidth={STROKE}
            />
            <rect x={-14} y={-214} width={10} height={20} rx={3} fill={PALETTE.scarfStripe} />
            <rect x={12} y={-214} width={10} height={20} rx={3} fill={PALETTE.scarfStripe} />
          </g>

          {/* HEAD GROUP (pivots around neck at 0, -214) */}
          <g
            transform={`translate(0, ${(-266 + rig.headNodY).toFixed(1)}) rotate(${rig.headTiltDeg.toFixed(2)})`}
          >
            {/* Round warm-ivory head */}
            <circle
              cx={0}
              cy={0}
              r={58}
              fill={PALETTE.head}
              stroke={PALETTE.ink}
              strokeWidth={STROKE}
            />

            {/* Subtle cheek blush when smiling/happy */}
            {rig.face.cheekBlush > 0.05 && (
              <g opacity={rig.face.cheekBlush}>
                <ellipse cx={-34} cy={13} rx={9} ry={5.5} fill={PALETTE.cheek} />
                <ellipse cx={34} cy={13} rx={9} ry={5.5} fill={PALETTE.cheek} />
              </g>
            )}

            {/* Eyebrows */}
            <g transform={`translate(0, ${rig.face.browLiftY.toFixed(1)})`}>
              <line
                x1={-34}
                y1={-22}
                x2={-12}
                y2={-22}
                transform={`rotate(${rig.face.leftBrowAngle.toFixed(1)} -23 -22)`}
                stroke={PALETTE.ink}
                strokeWidth={5}
                strokeLinecap="round"
              />
              <line
                x1={12}
                y1={-22}
                x2={34}
                y2={-22}
                transform={`rotate(${rig.face.rightBrowAngle.toFixed(1)} 23 -22)`}
                stroke={PALETTE.ink}
                strokeWidth={5}
                strokeLinecap="round"
              />
            </g>

            {/* Eyes */}
            {renderEyes(rig.face)}

            {/* Mouth (5 shapes driven by audio amplitude or gesture) */}
            {renderMouth(rig.face.mouthShape)}

            {/* DISTINCTIVE HAT: Tilted royal-violet knit beanie + ribbed lavender cuff + bouncy coral pom-pom + gold pin */}
            <g transform="translate(0, -14) rotate(-8)">
              {/* Bouncy coral pom-pom with secondary lag */}
              <circle
                cx={-4 + rig.pomLagOffsetX}
                cy={-88 + rig.pomLagOffsetY}
                r={17}
                fill={PALETTE.beaniePom}
                stroke={PALETTE.ink}
                strokeWidth={STROKE}
              />
              {/* Beanie crown */}
              <path
                d="M -56 -24 C -58 -74 -26 -90 2 -88 C 34 -86 58 -68 56 -24 Z"
                fill={PALETTE.beanieMain}
                stroke={PALETTE.ink}
                strokeWidth={STROKE}
                strokeLinejoin="round"
              />
              {/* Subtle knit seam lines */}
              <path
                d="M -18 -82 Q -22 -54 -22 -26 M 16 -82 Q 20 -54 20 -26"
                fill="none"
                stroke="#3C24A3"
                strokeWidth={4}
                strokeLinecap="round"
              />
              {/* Ribbed lavender cuff */}
              <rect
                x={-61}
                y={-32}
                width={122}
                height={24}
                rx={12}
                fill={PALETTE.beanieCuff}
                stroke={PALETTE.ink}
                strokeWidth={STROKE}
              />
              {/* Ribbing ticks */}
              <g stroke="#5B3FD9" strokeWidth={3.5} strokeLinecap="round">
                <line x1={-40} y1={-28} x2={-40} y2={-12} />
                <line x1={-20} y1={-28} x2={-20} y2={-12} />
                <line x1={0} y1={-28} x2={0} y2={-12} />
                <line x1={20} y1={-28} x2={20} y2={-12} />
              </g>
              {/* Distinctive gold diamond badge pin on right cuff */}
              <polygon
                points="38,-28 46,-20 38,-12 30,-20"
                fill={PALETTE.pinGold}
                stroke={PALETTE.ink}
                strokeWidth={3.5}
                strokeLinejoin="round"
              />
            </g>
          </g>

          {/* Right noodle arm (in front of torso/head so wave, think, facepalm read cleanly!) */}
          <path
            d={rig.rightArm.pathD}
            fill="none"
            stroke={PALETTE.ink}
            strokeWidth={8.5}
            strokeLinecap="round"
          />
          <Mitten
            x={rig.rightArm.hand.x}
            y={rig.rightArm.hand.y}
            rot={rig.rightArm.handRot}
            side="R"
          />
        </g>
      </g>
    </svg>
  );
};

const CharacterInner: React.FC<Omit<CharacterProps, 'enableMotionBlur' | 'motionBlurSamples'>> = ({
  gesture = 'idle',
  gestureStartFrame = 0,
  staticPose = false,
  eyeStateOverride = null,
  mouthOverride = null,
  audioData = null,
  audioFrame,
  words = [],
  emphasisWords = [],
  speechStartFrame = 0,
  emphasisBoost = 0,
  size = 640,
  popScale = 1,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const effectiveAudioFrame =
    audioFrame !== undefined ? audioFrame : audioData ? frame - speechStartFrame : -1;

  const rig = computeRig({
    frame,
    fps,
    gesture,
    gestureStartFrame,
    staticPose,
    eyeStateOverride,
    mouthOverride,
    audioData,
    audioFrame: effectiveAudioFrame,
    words,
    emphasisWords,
    speechStartFrame,
    emphasisBoost,
  });

  return (
    <div
      style={{
        width: size,
        height: size,
        position: 'relative',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
      }}
    >
      <CharacterBodySVG rig={rig} popScale={popScale} />
    </div>
  );
};

export const Character: React.FC<CharacterProps> = ({
  enableMotionBlur = false,
  motionBlurSamples = 8,
  size = 640,
  ...rest
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  // Check if current frame is inside a fast gesture whip window
  const probeRig = computeRig({
    frame,
    fps,
    gesture: rest.gesture ?? 'idle',
    gestureStartFrame: rest.gestureStartFrame ?? 0,
    staticPose: rest.staticPose ?? false,
  });

  // Apply @remotion/motion-blur on the character group ONLY during fast gestures.
  // Outer relative fixed-size box keeps <CameraMotionBlur>'s internal <AbsoluteFill>
  // pixel-locked to the exact same position as non-blurred frames.
  return (
    <div
      style={{
        position: 'relative',
        width: size,
        height: size,
        overflow: 'visible',
      }}
    >
      {enableMotionBlur && probeRig.motionBlurShutter > 0 && !rest.staticPose ? (
        <CameraMotionBlur shutterAngle={probeRig.motionBlurShutter} samples={motionBlurSamples}>
          <CharacterInner {...rest} size={size} />
        </CameraMotionBlur>
      ) : (
        <CharacterInner {...rest} size={size} />
      )}
    </div>
  );
};
