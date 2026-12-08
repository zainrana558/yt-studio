import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {computeRig} from '../rig';
import {GestureName} from '../gestures';
import {MouthShape} from '../face';
import {FaceV2, V2FaceState} from './FaceV2';
import {STYLE, STROKE} from './palette';

export interface HostV2Props {
  gesture?: GestureName;
  staticPose?: boolean;
  faceStateOverride?: V2FaceState | null;
  mouthOverride?: MouthShape | null;
  size?: number;
  silhouette?: boolean;
}

const MittenV2: React.FC<{
  x: number;
  y: number;
  rot: number;
  side: 'L' | 'R';
  cuffColor: string;
  watchOnRight?: boolean;
}> = ({x, y, rot, side, cuffColor, watchOnRight}) => {
  const flip = side === 'L' ? -1 : 1;
  return (
    <g transform={`translate(${x.toFixed(1)}, ${y.toFixed(1)}) rotate(${rot.toFixed(1)}) scale(${flip}, 1)`}>
      {/* Big expressive cartoon mitten */}
      <ellipse
        cx={0}
        cy={0}
        rx={18}
        ry={20}
        fill={STYLE.cream}
        stroke={STYLE.ink}
        strokeWidth={STROKE.hero}
      />
      {/* Flat shadow crescent on mitten */}
      <path
        d="M 5 -16 A 18 20 0 0 1 6 17 Q 16 10 15 -4 Z"
        fill={STYLE.creamShadow}
      />
      {/* Re-stroke contour */}
      <ellipse
        cx={0}
        cy={0}
        rx={18}
        ry={20}
        fill="none"
        stroke={STYLE.ink}
        strokeWidth={STROKE.hero}
      />
      {/* Thumb */}
      <ellipse
        cx={-15}
        cy={-2}
        rx={8}
        ry={6}
        transform="rotate(-28 -15 -2)"
        fill={STYLE.cream}
        stroke={STYLE.ink}
        strokeWidth={STROKE.prop}
      />
      {/* Rolled cuff / optional asymmetric wristwatch */}
      <rect
        x={-13}
        y={12}
        width={26}
        height={10}
        rx={5}
        fill={cuffColor}
        stroke={STYLE.ink}
        strokeWidth={STROKE.prop}
      />
      {watchOnRight && side === 'R' && (
        <circle
          cx={0}
          cy={17}
          r={5.5}
          fill={STYLE.saffron}
          stroke={STYLE.ink}
          strokeWidth={STROKE.detail}
        />
      )}
    </g>
  );
};

/**
 * CONCEPT A — "MILO" (Big-Head / Small-Body Newsroom Sleuth)
 * Silhouette: Oversized wide squircle head (~48% of height), tilted flat newsie cap (-16 deg),
 * protruding right-side cowlick + tucked yellow pencil behind ear, compact pear-shaped Cobalt vest,
 * oversized swinging Press-Badge lanyard, short nimble legs.
 */
export const HostA: React.FC<HostV2Props> = ({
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

  // Compact body proportion remapping (big head, small nimble body!)
  const lHand = {
    x: rig.leftArm.hand.x * 0.92,
    y: rig.leftArm.hand.y * 0.78 - 18,
  };
  const rHand = {
    x: rig.rightArm.hand.x * 0.95,
    y: rig.rightArm.hand.y * 0.85 - 24,
  };
  const lShoulder = {x: -42, y: -138};
  const rShoulder = {x: 42, y: -138};
  const lCtrl = {x: (lShoulder.x + lHand.x) * 0.5 - 22, y: (lShoulder.y + lHand.y) * 0.5 + 14};
  const rCtrl = {x: (rShoulder.x + rHand.x) * 0.5 + 24, y: (rShoulder.y + rHand.y) * 0.5 + 14};

  // Swinging press-badge lanyard driven by scarf tip lag
  const tipSeg = rig.scarfSegments[2];
  const badgeSwingDeg = (tipSeg?.angleDeg ?? 14) * 0.55;
  // Idle quirk: pencil wiggle behind ear
  const pencilWiggle = staticPose ? 0 : Math.sin((frame / fps) * 7.5) * 4;

  const filterId = `sil-a-${uid}`;

  return (
    <div style={{width: size, height: size, position: 'relative'}}>
      <svg viewBox="-230 -400 460 440" width="100%" height="100%" style={{overflow: 'visible'}}>
        <defs>
          <filter id={filterId}>
            <feFlood floodColor={STYLE.ink} result="flood" />
            <feComposite in="flood" in2="SourceAlpha" operator="in" />
          </filter>
          <clipPath id={`head-a-${uid}`}>
            <rect x={-86} y={-74} width={172} height={144} rx={64} />
          </clipPath>
          <clipPath id={`vest-a-${uid}`}>
            <path d="M -44 -148 Q 0 -156 44 -148 L 58 -52 Q 0 -40 -58 -52 Z" />
          </clipPath>
        </defs>

        {/* Ground plane contact shadow (excluded from black silhouette filter) */}
        {!silhouette && (
          <ellipse
            cx={rig.rootOffsetX}
            cy={6}
            rx={68 * rig.shadowScale}
            ry={14 * rig.shadowScale}
            fill={STYLE.ink}
            opacity={0.24}
          />
        )}

        <g filter={silhouette ? `url(#${filterId})` : undefined}>
          <g
            transform={`translate(${rig.rootOffsetX.toFixed(1)}, ${(-rig.rootJumpY).toFixed(1)}) rotate(${rig.rootSwayDeg.toFixed(2)}) scale(${rig.scaleX.toFixed(4)}, ${rig.scaleY.toFixed(4)})`}
          >
            {/* Short nimble legs + rounded Terracotta sneakers */}
            <path
              d={`M -22 -52 Q -25 -30 ${(-24 - rig.legStride * 18).toFixed(1)} -12`}
              fill="none"
              stroke={STYLE.ink}
              strokeWidth={8.5}
              strokeLinecap="round"
            />
            <path
              d={`M 22 -52 Q 25 -30 ${(24 + rig.legStride * 18).toFixed(1)} -12`}
              fill="none"
              stroke={STYLE.ink}
              strokeWidth={8.5}
              strokeLinecap="round"
            />
            {/* Shoes */}
            <g transform={`translate(${(-28 - rig.legStride * 18).toFixed(1)}, -8)`}>
              <path
                d="M -22 8 Q -24 -12 -2 -12 L 14 -12 Q 22 -12 22 8 Z"
                fill={STYLE.terracotta}
                stroke={STYLE.ink}
                strokeWidth={STROKE.hero}
                strokeLinejoin="round"
              />
              <rect x={-20} y={2} width={40} height={6} rx={3} fill={STYLE.cream} stroke={STYLE.ink} strokeWidth={STROKE.detail} />
            </g>
            <g transform={`translate(${(28 + rig.legStride * 18).toFixed(1)}, -8)`}>
              <path
                d="M -22 8 Q -22 -12 -14 -12 L 2 -12 Q 24 -12 22 8 Z"
                fill={STYLE.terracotta}
                stroke={STYLE.ink}
                strokeWidth={STROKE.hero}
                strokeLinejoin="round"
              />
              <rect x={-20} y={2} width={40} height={6} rx={3} fill={STYLE.cream} stroke={STYLE.ink} strokeWidth={STROKE.detail} />
            </g>

            {/* Compact pear-shaped torso (small body vs big head!) */}
            <g
              transform={`translate(0, ${(rig.torsoOffsetY - 56).toFixed(1)}) rotate(${rig.torsoTiltDeg.toFixed(2)}) scale(${rig.breathScaleX.toFixed(4)}, ${rig.breathScaleY.toFixed(4)}) translate(0, 56)`}
            >
              {/* Left noodle arm */}
              <path
                d={`M ${lShoulder.x} ${lShoulder.y} Q ${lCtrl.x.toFixed(1)} ${lCtrl.y.toFixed(1)} ${lHand.x.toFixed(1)} ${lHand.y.toFixed(1)}`}
                fill="none"
                stroke={STYLE.ink}
                strokeWidth={8.5}
                strokeLinecap="round"
              />
              <MittenV2 x={lHand.x} y={lHand.y} rot={rig.leftArm.handRot} side="L" cuffColor={STYLE.cobalt} />

              {/* Cobalt Denim vest torso + flat shadow + highlight stripe */}
              <path d="M -44 -148 Q 0 -156 44 -148 L 58 -52 Q 0 -40 -58 -52 Z" fill={STYLE.cobalt} />
              <g clipPath={`url(#vest-a-${uid})`}>
                {/* Flat 20% darker shadow along right & bottom */}
                <path d="M 16 -156 L 68 -156 L 68 -36 L -60 -36 L -60 -52 Q 22 -52 24 -156 Z" fill={STYLE.cobaltShadow} />
                {/* Crisp top-left highlight stripe */}
                <path d="M -38 -140 L -46 -68" stroke={STYLE.white} strokeWidth={6} strokeLinecap="round" opacity={0.45} />
                {/* Cream shirt V-collar */}
                <polygon points="-24,-154 24,-154 0,-116" fill={STYLE.cream} stroke={STYLE.ink} strokeWidth={STROKE.prop} strokeLinejoin="round" />
              </g>
              <path
                d="M -44 -148 Q 0 -156 44 -148 L 58 -52 Q 0 -40 -58 -52 Z"
                fill="none"
                stroke={STYLE.ink}
                strokeWidth={STROKE.hero}
                strokeLinejoin="round"
              />

              {/* Quirky swinging Press-Badge Lanyard (driven by rig lag!) */}
              <g transform={`translate(0, -144) rotate(${badgeSwingDeg.toFixed(1)})`}>
                <path d="M -16 0 L -4 48 M 16 0 L 4 48" stroke={STYLE.terracotta} strokeWidth={5} strokeLinecap="round" />
                <g transform="translate(0, 52)">
                  <rect x={-17} y={-4} width={34} height={42} rx={7} fill={STYLE.saffron} stroke={STYLE.ink} strokeWidth={STROKE.prop} />
                  <rect x={2} y={-2} width={13} height={38} rx={4} fill={STYLE.saffronShadow} />
                  <rect x={-17} y={-4} width={34} height={42} rx={7} fill="none" stroke={STYLE.ink} strokeWidth={STROKE.prop} />
                  <rect x={-10} y={5} width={20} height={11} rx={3} fill={STYLE.cream} stroke={STYLE.ink} strokeWidth={STROKE.detail} />
                  <line x1={-9} y1={24} x2={9} y2={24} stroke={STYLE.ink} strokeWidth={STROKE.detail} strokeLinecap="round" />
                  <line x1={-9} y1={31} x2={5} y2={31} stroke={STYLE.ink} strokeWidth={STROKE.detail} strokeLinecap="round" />
                </g>
              </g>

              {/* BIG OVERSIZED HEAD (~48% of total height!) */}
              <g transform={`translate(0, ${(-226 + rig.headNodY).toFixed(1)}) rotate(${rig.headTiltDeg.toFixed(2)})`}>
                {/* Right ear + TUCKED SAFFRON PENCIL projecting boldly past head silhouette */}
                <g transform={`translate(90, -14) rotate(${(30 + pencilWiggle).toFixed(1)})`}>
                  <rect x={-7} y={-54} width={14} height={74} rx={4} fill={STYLE.saffron} stroke={STYLE.ink} strokeWidth={STROKE.prop} />
                  <rect x={-7} y={-64} width={14} height={14} rx={3} fill={STYLE.blush} stroke={STYLE.ink} strokeWidth={STROKE.prop} />
                  <polygon points="-7,20 7,20 0,36" fill={STYLE.sand} stroke={STYLE.ink} strokeWidth={STROKE.prop} strokeLinejoin="round" />
                  <polygon points="-3.5,29 3.5,29 0,36" fill={STYLE.ink} />
                </g>
                {/* Left & Right round cartoon ears */}
                <circle cx={-86} cy={8} r={14} fill={STYLE.cream} stroke={STYLE.ink} strokeWidth={STROKE.hero} />
                <circle cx={86} cy={8} r={14} fill={STYLE.creamShadow} stroke={STYLE.ink} strokeWidth={STROKE.hero} />

                {/* Oversized Squircle-Bean Head with flat cel-shadow + highlight stripe */}
                <rect x={-86} y={-74} width={172} height={144} rx={64} fill={STYLE.cream} />
                <g clipPath={`url(#head-a-${uid})`}>
                  <path d="M 38 -82 L 96 -82 L 96 80 L -96 80 L -96 54 Q 44 58 46 -82 Z" fill={STYLE.creamShadow} />
                  <path d="M -68 -44 Q -62 -60 -42 -62" fill="none" stroke={STYLE.white} strokeWidth={8} strokeLinecap="round" opacity={0.7} />
                </g>
                <rect
                  x={-86}
                  y={-74}
                  width={172}
                  height={144}
                  rx={64}
                  fill="none"
                  stroke={STYLE.ink}
                  strokeWidth={STROKE.hero}
                />

                {/* BIG V2 FACE (eyes ~2x v1 size!) */}
                <FaceV2
                  faceState={resolvedFace}
                  mouthShape={resolvedMouth}
                  lookX={rig.face.lookX}
                  lookY={rig.face.lookY}
                  eyeSpacing={32}
                  eyeY={-4}
                  mouthY={35}
                  eyeScale={1.12}
                />

                {/* Asymmetric protruding espresso cowlick hair tuft on right temple */}
                <path
                  d={`M 48 -66 Q 76 -108 ${94 + rig.pomLagOffsetX * 0.5} -84 Q 76 -72 68 -52 Q 92 -70 98 -50 Q 74 -48 56 -48 Z`}
                  fill={STYLE.ink}
                  stroke={STYLE.ink}
                  strokeWidth={STROKE.prop}
                  strokeLinejoin="round"
                />

                {/* ASYMMETRIC TILTED TERRACOTTA NEWSIE CAP (-16 deg) */}
                <g transform="translate(-14, -56) rotate(-16)">
                  {/* Bold visor brim projecting left */}
                  <path
                    d="M -98 10 Q -52 -10 42 4 Q 18 22 -84 22 Q -104 20 -98 10 Z"
                    fill={STYLE.terracottaShadow}
                    stroke={STYLE.ink}
                    strokeWidth={STROKE.hero}
                    strokeLinejoin="round"
                  />
                  {/* Slouchy puffy newsie crown */}
                  <path
                    d="M -76 8 C -88 -42 -30 -64 26 -54 C 72 -46 82 -14 68 12 Q 0 0 -76 8 Z"
                    fill={STYLE.terracotta}
                    stroke={STYLE.ink}
                    strokeWidth={STROKE.hero}
                    strokeLinejoin="round"
                  />
                  {/* Flat shadow wedge on right side of crown */}
                  <path
                    d="M 28 -52 C 66 -44 76 -14 64 10 L 34 6 C 46 -18 42 -38 28 -52 Z"
                    fill={STYLE.terracottaShadow}
                  />
                  {/* Crisp top-left highlight stripe */}
                  <path
                    d="M -54 -24 Q -26 -42 8 -40"
                    fill="none"
                    stroke={STYLE.cream}
                    strokeWidth={6}
                    strokeLinecap="round"
                    opacity={0.55}
                  />
                  {/* Top brass cap button */}
                  <circle cx={-6} cy={-54} r={7.5} fill={STYLE.saffron} stroke={STYLE.ink} strokeWidth={STROKE.prop} />
                  {/* Stitched panel seam (3px detail) */}
                  <path d="M -6 -46 Q 16 -22 14 4" fill="none" stroke={STYLE.ink} strokeWidth={STROKE.detail} strokeLinecap="round" />
                </g>
              </g>

              {/* Right noodle arm (in front, with asymmetric rolled sleeve & saffron watch) */}
              <path
                d={`M ${rShoulder.x} ${rShoulder.y} Q ${rCtrl.x.toFixed(1)} ${rCtrl.y.toFixed(1)} ${rHand.x.toFixed(1)} ${rHand.y.toFixed(1)}`}
                fill="none"
                stroke={STYLE.ink}
                strokeWidth={8.5}
                strokeLinecap="round"
              />
              <MittenV2
                x={rHand.x}
                y={rHand.y}
                rot={rig.rightArm.handRot}
                side="R"
                cuffColor={STYLE.cream}
                watchOnRight
              />
            </g>
          </g>
        </g>
      </svg>
    </div>
  );
};
