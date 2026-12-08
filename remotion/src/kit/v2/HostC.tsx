import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {computeRig} from '../rig';
import {MouthShape} from '../face';
import {FaceV2, V2FaceState} from './FaceV2';
import {HostV2Props} from './HostA';
import {STYLE, STROKE} from './palette';

const ChunkyMitten: React.FC<{x: number; y: number; rot: number; side: 'L' | 'R'}> = ({
  x,
  y,
  rot,
  side,
}) => {
  const flip = side === 'L' ? -1 : 1;
  return (
    <g transform={`translate(${x.toFixed(1)}, ${y.toFixed(1)}) rotate(${rot.toFixed(1)}) scale(${flip}, 1)`}>
      <rect x={-18} y={-20} width={36} height={38} rx={16} fill={STYLE.cream} stroke={STYLE.ink} strokeWidth={STROKE.hero} />
      <path d="M 4 -17 L 15 -14 L 15 15 L 4 16 Z" fill={STYLE.creamShadow} />
      <rect x={-18} y={-20} width={36} height={38} rx={16} fill="none" stroke={STYLE.ink} strokeWidth={STROKE.hero} />
      <ellipse
        cx={-16}
        cy={-1}
        rx={8}
        ry={6.5}
        transform="rotate(-24 -16 -1)"
        fill={STYLE.cream}
        stroke={STYLE.ink}
        strokeWidth={STROKE.prop}
      />
      <rect x={-14} y={12} width={28} height={11} rx={5} fill={STYLE.tealSlate} stroke={STYLE.ink} strokeWidth={STROKE.prop} />
    </g>
  );
};

/**
 * CONCEPT C — "OLLIE" (Blocky-Round Workshop Tinkerer)
 * Silhouette: Stout, grounded rounded-cube head perched right onto a wide barrel overalls torso,
 * GIANT Saffron Gold wind-up key protruding asymmetrically from left upper back, tilted Dusty
 * Teal-Slate work cap with flipped-up Warm Sand visor bill, oversized Terracotta front belly pocket
 * holding a mini drafting ruler, 5-segment Saffron measuring-tape tail swinging off right hip,
 * and chunky wide Cobalt work-boots.
 */
export const HostC: React.FC<HostV2Props> = ({
  gesture = 'idle',
  staticPose = true,
  faceStateOverride = null,
  mouthOverride = null,
  size = 340,
  silhouette = false,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const uid = React.useId().replace(/:/g, '');
  const rig = computeRig({frame, fps, gesture, staticPose});

  const resolvedFace: V2FaceState =
    faceStateOverride ??
    (rig.face.eyeState === 'shock'
      ? 'shock'
      : rig.face.eyeState === 'happy'
        ? 'happy'
        : rig.face.eyeState === 'smirk'
          ? 'smirk'
          : 'open');
  const resolvedMouth: MouthShape = mouthOverride ?? rig.face.mouthShape;

  // Wide sturdy shoulder anchors on barrel torso
  const lShoulder = {x: -64, y: -158};
  const rShoulder = {x: 64, y: -158};
  const lHand = {x: rig.leftArm.hand.x * 1.12 - 14, y: rig.leftArm.hand.y * 0.92 - 8};
  const rHand = {x: rig.rightArm.hand.x * 1.12 + 14, y: rig.rightArm.hand.y * 0.92 - 8};
  const lCtrl = {x: (lShoulder.x + lHand.x) * 0.5 - 24, y: (lShoulder.y + lHand.y) * 0.5 + 14};
  const rCtrl = {x: (rShoulder.x + rHand.x) * 0.5 + 24, y: (rShoulder.y + rHand.y) * 0.5 + 14};

  // Signature idle quirk: rhythmic stepped wind-up key rotation ("tick-pause-tick")
  const keySpin = staticPose
    ? 0
    : Math.sin((frame / fps) * 4.5) * 14 + Math.floor((frame / fps) * 2) * 18;
  const filterId = `sil-c-${uid}`;

  return (
    <div style={{width: size, height: size, position: 'relative'}}>
      <svg viewBox="-250 -410 500 450" width="100%" height="100%" style={{overflow: 'visible'}}>
        <defs>
          <filter id={filterId}>
            <feFlood floodColor={STYLE.ink} result="flood" />
            <feComposite in="flood" in2="SourceAlpha" operator="in" />
          </filter>
          <clipPath id={`head-c-${uid}`}>
            <rect x={-76} y={-68} width={152} height={132} rx={36} />
          </clipPath>
          <clipPath id={`torso-c-${uid}`}>
            <rect x={-68} y={-174} width={136} height={116} rx={44} />
          </clipPath>
        </defs>

        {!silhouette && (
          <ellipse
            cx={rig.rootOffsetX}
            cy={6}
            rx={82 * rig.shadowScale}
            ry={16 * rig.shadowScale}
            fill={STYLE.ink}
            opacity={0.24}
          />
        )}

        <g filter={silhouette ? `url(#${filterId})` : undefined}>
          <g
            transform={`translate(${rig.rootOffsetX.toFixed(1)}, ${(-rig.rootJumpY).toFixed(1)}) rotate(${rig.rootSwayDeg.toFixed(2)}) scale(${rig.scaleX.toFixed(4)}, ${rig.scaleY.toFixed(4)})`}
          >
            {/* Sturdy short legs + CHUNKY Cobalt work boots */}
            <path
              d={`M -34 -64 L ${(-36 - rig.legStride * 20).toFixed(1)} -16`}
              fill="none"
              stroke={STYLE.ink}
              strokeWidth={10}
              strokeLinecap="round"
            />
            <path
              d={`M 34 -64 L ${(36 + rig.legStride * 20).toFixed(1)} -16`}
              fill="none"
              stroke={STYLE.ink}
              strokeWidth={10}
              strokeLinecap="round"
            />
            {/* Chunky work boots with Saffron lace tabs */}
            <g transform={`translate(${(-40 - rig.legStride * 20).toFixed(1)}, -10)`}>
              <path
                d="M -26 10 Q -28 -14 -4 -14 L 18 -14 Q 26 -14 26 10 Z"
                fill={STYLE.cobalt}
                stroke={STYLE.ink}
                strokeWidth={STROKE.hero}
                strokeLinejoin="round"
              />
              <rect x={-24} y={3} width={48} height={7} rx={3} fill={STYLE.sand} stroke={STYLE.ink} strokeWidth={STROKE.detail} />
              <rect x={-8} y={-18} width={12} height={8} rx={3} fill={STYLE.saffron} stroke={STYLE.ink} strokeWidth={STROKE.detail} />
            </g>
            <g transform={`translate(${(40 + rig.legStride * 20).toFixed(1)}, -10)`}>
              <path
                d="M -26 10 Q -26 -14 -18 -14 L 4 -14 Q 28 -14 26 10 Z"
                fill={STYLE.cobalt}
                stroke={STYLE.ink}
                strokeWidth={STROKE.hero}
                strokeLinejoin="round"
              />
              <rect x={-24} y={3} width={48} height={7} rx={3} fill={STYLE.sand} stroke={STYLE.ink} strokeWidth={STROKE.detail} />
              <rect x={-4} y={-18} width={12} height={8} rx={3} fill={STYLE.saffron} stroke={STYLE.ink} strokeWidth={STROKE.detail} />
            </g>

            {/* STOUT BARREL TORSO */}
            <g
              transform={`translate(0, ${(rig.torsoOffsetY - 64).toFixed(1)}) rotate(${rig.torsoTiltDeg.toFixed(2)}) scale(${rig.breathScaleX.toFixed(4)}, ${rig.breathScaleY.toFixed(4)}) translate(0, 64)`}
            >
              {/* SIGNATURE ASYMMETRIC FEATURE: GIANT SAFFRON WIND-UP KEY protruding from left upper back! */}
              <g transform={`translate(-76, -162) rotate(${(-24 + (keySpin % 24) * 0.4).toFixed(1)})`}>
                {/* Key shaft */}
                <rect x={-26} y={-8} width={34} height={16} rx={6} fill={STYLE.saffronShadow} stroke={STYLE.ink} strokeWidth={STROKE.hero} />
                {/* Twin bow loops of wind-up key (huge iconic silhouette!) */}
                <circle cx={-38} cy={-24} r={22} fill={STYLE.saffron} stroke={STYLE.ink} strokeWidth={STROKE.hero} />
                <circle cx={-38} cy={-24} r={8.5} fill={STYLE.cream} stroke={STYLE.ink} strokeWidth={STROKE.prop} />
                <circle cx={-38} cy={24} r={22} fill={STYLE.saffron} stroke={STYLE.ink} strokeWidth={STROKE.hero} />
                <circle cx={-38} cy={24} r={8.5} fill={STYLE.cream} stroke={STYLE.ink} strokeWidth={STROKE.prop} />
                {/* Highlight stripe on top bow */}
                <path d="M -52 -32 A 16 16 0 0 1 -36 -40" fill="none" stroke={STYLE.white} strokeWidth={4.5} strokeLinecap="round" opacity={0.65} />
              </g>

              {/* Left noodle arm */}
              <path
                d={`M ${lShoulder.x} ${lShoulder.y} Q ${lCtrl.x.toFixed(1)} ${lCtrl.y.toFixed(1)} ${lHand.x.toFixed(1)} ${lHand.y.toFixed(1)}`}
                fill="none"
                stroke={STYLE.ink}
                strokeWidth={9}
                strokeLinecap="round"
              />
              <ChunkyMitten x={lHand.x} y={lHand.y} rot={rig.leftArm.handRot} side="L" />

              {/* Barrel overalls body (Warm Sand + Dusty Teal-Slate straps + cel shadow + highlight) */}
              <rect x={-68} y={-174} width={136} height={116} rx={44} fill={STYLE.sand} />
              <g clipPath={`url(#torso-c-${uid})`}>
                {/* Flat ~20% darker shadow right & bottom */}
                <path d="M 28 -182 L 80 -182 L 80 -48 L -80 -48 L -80 -70 Q 32 -70 36 -182 Z" fill={STYLE.sandShadow} />
                {/* Top-left highlight stripe */}
                <path d="M -54 -154 Q -58 -124 -54 -96" fill="none" stroke={STYLE.white} strokeWidth={6} strokeLinecap="round" opacity={0.55} />
                {/* Dusty Teal-Slate overall straps */}
                <rect x={-44} y={-178} width={18} height={66} rx={4} fill={STYLE.tealSlate} stroke={STYLE.ink} strokeWidth={STROKE.prop} />
                <rect x={26} y={-178} width={18} height={66} rx={4} fill={STYLE.tealSlateShadow} stroke={STYLE.ink} strokeWidth={STROKE.prop} />
                <circle cx={-35} cy={-124} r={5.5} fill={STYLE.saffron} stroke={STYLE.ink} strokeWidth={STROKE.detail} />
                <circle cx={35} cy={-124} r={5.5} fill={STYLE.saffron} stroke={STYLE.ink} strokeWidth={STROKE.detail} />
              </g>
              <rect
                x={-68}
                y={-174}
                width={136}
                height={116}
                rx={44}
                fill="none"
                stroke={STYLE.ink}
                strokeWidth={STROKE.hero}
              />

              {/* Oversized Terracotta Rust front belly pocket holding a mini Saffron ruler */}
              <g transform="translate(0, -108)">
                {/* Mini ruler sticking out of right side of pocket */}
                <g transform="translate(22, -24) rotate(12)">
                  <rect x={-10} y={-24} width={20} height={36} rx={3} fill={STYLE.saffron} stroke={STYLE.ink} strokeWidth={STROKE.prop} />
                  <line x1={-10} y1={-15} x2={-2} y2={-15} stroke={STYLE.ink} strokeWidth={STROKE.detail} />
                  <line x1={-10} y1={-7} x2={2} y2={-7} stroke={STYLE.ink} strokeWidth={STROKE.detail} />
                </g>
                <path
                  d="M -42 -12 L 42 -12 L 38 22 Q 0 34 -38 22 Z"
                  fill={STYLE.terracotta}
                  stroke={STYLE.ink}
                  strokeWidth={STROKE.prop}
                  strokeLinejoin="round"
                />
                <path d="M 16 -10 L 40 -10 L 36 20 Q 24 25 14 26 Z" fill={STYLE.terracottaShadow} />
                <path
                  d="M -42 -12 L 42 -12 L 38 22 Q 0 34 -38 22 Z"
                  fill="none"
                  stroke={STYLE.ink}
                  strokeWidth={STROKE.prop}
                  strokeLinejoin="round"
                />
              </g>

              {/* Quirky 5-segment Saffron Measuring-Tape Tail off right hip (driven by rig.scarfSegments!) */}
              <g transform="translate(48, 86)">
                {rig.scarfSegments.slice(0, 4).map((seg, idx) => {
                  const mx = (seg.x1 + seg.x2) * 0.5;
                  const my = (seg.y1 + seg.y2) * 0.5;
                  const segLen = Math.hypot(seg.x2 - seg.x1, seg.y2 - seg.y1) * 0.85;
                  const rot = (Math.atan2(seg.x2 - seg.x1, seg.y2 - seg.y1) * 180) / Math.PI;
                  return (
                    <g key={idx} transform={`translate(${mx.toFixed(1)}, ${my.toFixed(1)}) rotate(${(-rot).toFixed(1)})`}>
                      <rect
                        x={-9}
                        y={-segLen / 2 - 3}
                        width={18}
                        height={segLen + 6}
                        rx={4}
                        fill={STYLE.saffron}
                        stroke={STYLE.ink}
                        strokeWidth={STROKE.prop}
                      />
                      <line x1={-8} y1={-4} x2={0} y2={-4} stroke={STYLE.ink} strokeWidth={STROKE.detail} />
                      <line x1={-8} y1={4} x2={-2} y2={4} stroke={STYLE.ink} strokeWidth={STROKE.detail} />
                    </g>
                  );
                })}
              </g>

              {/* BLOCKY-ROUND BREADLOAF HEAD perched right on barrel shoulders! */}
              <g transform={`translate(0, ${(-236 + rig.headNodY).toFixed(1)}) rotate(${rig.headTiltDeg.toFixed(2)})`}>
                <rect x={-86} y={-8} width={16} height={28} rx={8} fill={STYLE.cream} stroke={STYLE.ink} strokeWidth={STROKE.hero} />
                <rect x={70} y={-8} width={16} height={28} rx={8} fill={STYLE.creamShadow} stroke={STYLE.ink} strokeWidth={STROKE.hero} />

                <rect x={-76} y={-68} width={152} height={132} rx={36} fill={STYLE.cream} />
                <g clipPath={`url(#head-c-${uid})`}>
                  <path d="M 38 -76 L 86 -76 L 86 74 L -86 74 L -86 48 Q 42 52 44 -76 Z" fill={STYLE.creamShadow} />
                  <path d="M -60 -36 L -60 -50 Q -60 -56 -46 -56" fill="none" stroke={STYLE.white} strokeWidth={7} strokeLinecap="round" opacity={0.7} />
                </g>
                <rect
                  x={-76}
                  y={-68}
                  width={152}
                  height={132}
                  rx={36}
                  fill="none"
                  stroke={STYLE.ink}
                  strokeWidth={STROKE.hero}
                />

                {/* BIG WIDE-SET EXPRESSIVE V2 FACE */}
                <FaceV2
                  faceState={resolvedFace}
                  mouthShape={resolvedMouth}
                  lookX={rig.face.lookX}
                  lookY={rig.face.lookY}
                  eyeSpacing={32}
                  eyeY={-8}
                  mouthY={32}
                  eyeScale={1.08}
                />

                {/* DUSTY TEAL-SLATE FLAT-TOP WORK CAP with FLIPPED-UP WARM SAND VISOR! */}
                <g transform="translate(0, -64) rotate(6)">
                  {/* Flat-top boxy cap crown */}
                  <path
                    d="M -68 6 L -62 -40 Q 0 -48 62 -40 L 68 6 Z"
                    fill={STYLE.tealSlate}
                    stroke={STYLE.ink}
                    strokeWidth={STROKE.hero}
                    strokeLinejoin="round"
                  />
                  {/* Flat cel-shadow on right side of cap */}
                  <path d="M 24 -42 L 62 -40 L 66 4 L 28 4 Z" fill={STYLE.tealSlateShadow} />
                  {/* Highlight stripe */}
                  <path d="M -52 -28 L -14 -32" stroke={STYLE.white} strokeWidth={5.5} strokeLinecap="round" opacity={0.45} />
                  {/* Re-stroke crown */}
                  <path
                    d="M -68 6 L -62 -40 Q 0 -48 62 -40 L 68 6 Z"
                    fill="none"
                    stroke={STYLE.ink}
                    strokeWidth={STROKE.hero}
                    strokeLinejoin="round"
                  />
                  {/* Flipped-up angled Warm Sand front visor (super distinctive silhouette!) */}
                  <path
                    d="M -72 6 Q 0 -24 72 6 Q 42 -6 -42 -6 Z"
                    fill={STYLE.sand}
                    stroke={STYLE.ink}
                    strokeWidth={STROKE.hero}
                    strokeLinejoin="round"
                  />
                  <path
                    d="M -66 2 Q 0 -32 66 2 L 58 -16 Q 0 -42 -58 -16 Z"
                    fill={STYLE.sand}
                    stroke={STYLE.ink}
                    strokeWidth={STROKE.prop}
                    strokeLinejoin="round"
                  />
                  {/* Small Terracotta workshop emblem patch on flipped visor */}
                  <rect x={-14} y={-24} width={28} height={14} rx={4} fill={STYLE.terracotta} stroke={STYLE.ink} strokeWidth={STROKE.detail} />
                </g>
              </g>

              {/* Right noodle arm */}
              <path
                d={`M ${rShoulder.x} ${rShoulder.y} Q ${rCtrl.x.toFixed(1)} ${rCtrl.y.toFixed(1)} ${rHand.x.toFixed(1)} ${rHand.y.toFixed(1)}`}
                fill="none"
                stroke={STYLE.ink}
                strokeWidth={9}
                strokeLinecap="round"
              />
              <ChunkyMitten x={rHand.x} y={rHand.y} rot={rig.rightArm.handRot} side="R" />
            </g>
          </g>
        </g>
      </svg>
    </div>
  );
};
