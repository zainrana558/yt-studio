import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {computeRig} from '../rig';
import {MouthShape} from '../face';
import {FaceV2, V2FaceState} from './FaceV2';
import {HostV2Props} from './HostA';
import {STYLE, STROKE} from './palette';

const SlenderMitten: React.FC<{x: number; y: number; rot: number; side: 'L' | 'R'}> = ({
  x,
  y,
  rot,
  side,
}) => {
  const flip = side === 'L' ? -1 : 1;
  return (
    <g transform={`translate(${x.toFixed(1)}, ${y.toFixed(1)}) rotate(${rot.toFixed(1)}) scale(${flip}, 1)`}>
      <ellipse cx={0} cy={0} rx={15} ry={19} fill={STYLE.cream} stroke={STYLE.ink} strokeWidth={STROKE.hero} />
      <path d="M 4 -15 A 15 19 0 0 1 5 16 Q 13 9 13 -4 Z" fill={STYLE.creamShadow} />
      <ellipse cx={0} cy={0} rx={15} ry={19} fill="none" stroke={STYLE.ink} strokeWidth={STROKE.hero} />
      <ellipse
        cx={-13}
        cy={-2}
        rx={7}
        ry={5.5}
        transform="rotate(-24 -13 -2)"
        fill={STYLE.cream}
        stroke={STYLE.ink}
        strokeWidth={STROKE.prop}
      />
      <rect x={-11} y={12} width={22} height={9} rx={4} fill={STYLE.tealSlate} stroke={STYLE.ink} strokeWidth={STROKE.prop} />
    </g>
  );
};

/**
 * CONCEPT B — "BRAM" (Tall-Lean Eccentric Archivist / Storyteller)
 * Silhouette: Tall slender vertical proportions — elongated oval head, dramatic tall crooked
 * bent-tip Cobalt hat (+24 deg kink), long lean tapered tunic, sweeping asymmetric 5-segment
 * Dusty Teal-Slate shoulder cape-ribbon, swinging brass monocle-loupe cord, crooked Terracotta bowtie,
 * long thin legs with pointed-toe Warm Sand ankle boots.
 */
export const HostB: React.FC<HostV2Props> = ({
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

  // Tall-lean arm anchoring (higher shoulders at y=-228, longer sweeping arms)
  const lShoulder = {x: -36, y: -222};
  const rShoulder = {x: 36, y: -222};
  const lHand = {x: rig.leftArm.hand.x * 1.06, y: rig.leftArm.hand.y * 1.08 - 18};
  const rHand = {x: rig.rightArm.hand.x * 1.06, y: rig.rightArm.hand.y * 1.08 - 18};
  const lCtrl = {x: (lShoulder.x + lHand.x) * 0.5 - 24, y: (lShoulder.y + lHand.y) * 0.5 + 16};
  const rCtrl = {x: (rShoulder.x + rHand.x) * 0.5 + 24, y: (rShoulder.y + rHand.y) * 0.5 + 16};

  // Idle quirk: bowtie twitch & swinging monocle-loupe cord
  const bowtieTwitch = staticPose ? 9 : 9 + Math.sin((frame / fps) * 6.0) * 4;
  const loupeSwing = (rig.scarfSegments[1]?.angleDeg ?? 14) * 0.45;
  const filterId = `sil-b-${uid}`;

  return (
    <div style={{width: size, height: size, position: 'relative'}}>
      <svg viewBox="-230 -470 460 510" width="100%" height="100%" style={{overflow: 'visible'}}>
        <defs>
          <filter id={filterId}>
            <feFlood floodColor={STYLE.ink} result="flood" />
            <feComposite in="flood" in2="SourceAlpha" operator="in" />
          </filter>
          <clipPath id={`head-b-${uid}`}>
            <ellipse cx={0} cy={0} rx={62} ry={74} />
          </clipPath>
          <clipPath id={`coat-b-${uid}`}>
            <path d="M -36 -232 Q 0 -240 36 -232 L 50 -96 Q 0 -86 -50 -96 Z" />
          </clipPath>
        </defs>

        {!silhouette && (
          <ellipse
            cx={rig.rootOffsetX}
            cy={6}
            rx={62 * rig.shadowScale}
            ry={13 * rig.shadowScale}
            fill={STYLE.ink}
            opacity={0.24}
          />
        )}

        <g filter={silhouette ? `url(#${filterId})` : undefined}>
          <g
            transform={`translate(${rig.rootOffsetX.toFixed(1)}, ${(-rig.rootJumpY).toFixed(1)}) rotate(${rig.rootSwayDeg.toFixed(2)}) scale(${rig.scaleX.toFixed(4)}, ${rig.scaleY.toFixed(4)})`}
          >
            {/* Long lean legs (hip at y=-96) */}
            <path
              d={`M -18 -96 Q -22 -52 ${(-22 - rig.legStride * 26).toFixed(1)} -12`}
              fill="none"
              stroke={STYLE.ink}
              strokeWidth={8}
              strokeLinecap="round"
            />
            <path
              d={`M 18 -96 Q 22 -52 ${(22 + rig.legStride * 26).toFixed(1)} -12`}
              fill="none"
              stroke={STYLE.ink}
              strokeWidth={8}
              strokeLinecap="round"
            />
            {/* Pointed-toe Warm Sand ankle boots */}
            <g transform={`translate(${(-28 - rig.legStride * 26).toFixed(1)}, -8)`}>
              <path
                d="M -26 8 Q -24 -8 -6 -12 L 14 -12 L 16 8 Z"
                fill={STYLE.sand}
                stroke={STYLE.ink}
                strokeWidth={STROKE.hero}
                strokeLinejoin="round"
              />
              <path d="M -22 3 L 14 3" stroke={STYLE.ink} strokeWidth={STROKE.detail} />
            </g>
            <g transform={`translate(${(28 + rig.legStride * 26).toFixed(1)}, -8)`}>
              <path
                d="M -16 8 L -14 -12 L 6 -12 Q 24 -8 26 8 Z"
                fill={STYLE.sand}
                stroke={STYLE.ink}
                strokeWidth={STROKE.hero}
                strokeLinejoin="round"
              />
              <path d="M -14 3 L 22 3" stroke={STYLE.ink} strokeWidth={STROKE.detail} />
            </g>

            {/* Long lean Torso Group */}
            <g
              transform={`translate(0, ${(rig.torsoOffsetY - 96).toFixed(1)}) rotate(${rig.torsoTiltDeg.toFixed(2)}) scale(${rig.breathScaleX.toFixed(4)}, ${rig.breathScaleY.toFixed(4)}) translate(0, 96)`}
            >
              {/* 5-SEGMENT ASYMMETRIC BILLOWING CAPE-RIBBON (behind left shoulder, driven by rig.scarfSegments!) */}
              <g transform="translate(-38, -18)">
                {rig.scarfSegments.map((seg, idx) => {
                  const mx = (seg.x1 + seg.x2) * 0.5 - 24 - idx * 10;
                  const my = (seg.y1 + seg.y2) * 0.5 - 12;
                  const segLen = Math.hypot(seg.x2 - seg.x1, seg.y2 - seg.y1) * 1.12;
                  const rot = (Math.atan2(seg.x2 - seg.x1, seg.y2 - seg.y1) * 180) / Math.PI - 22;
                  const w = 32 + idx * 3;
                  return (
                    <g key={idx} transform={`translate(${mx.toFixed(1)}, ${my.toFixed(1)}) rotate(${(-rot).toFixed(1)})`}>
                      <rect
                        x={-w / 2}
                        y={-segLen / 2 - 5}
                        width={w}
                        height={segLen + 10}
                        rx={8}
                        fill={idx % 2 === 0 ? STYLE.tealSlate : STYLE.tealSlateShadow}
                        stroke={STYLE.ink}
                        strokeWidth={STROKE.prop}
                      />
                      {idx === 4 && (
                        <polygon
                          points={`${-w / 2},${segLen / 2 + 2} 0,${segLen / 2 - 8} ${w / 2},${segLen / 2 + 2} ${w / 2},${segLen / 2 + 16} 0,${segLen / 2 + 4} ${-w / 2},${segLen / 2 + 16}`}
                          fill={STYLE.tealSlate}
                          stroke={STYLE.ink}
                          strokeWidth={STROKE.prop}
                          strokeLinejoin="round"
                        />
                      )}
                    </g>
                  );
                })}
              </g>

              {/* Left noodle arm */}
              <path
                d={`M ${lShoulder.x} ${lShoulder.y} Q ${lCtrl.x.toFixed(1)} ${lCtrl.y.toFixed(1)} ${lHand.x.toFixed(1)} ${lHand.y.toFixed(1)}`}
                fill="none"
                stroke={STYLE.ink}
                strokeWidth={8}
                strokeLinecap="round"
              />
              <SlenderMitten x={lHand.x} y={lHand.y} rot={rig.leftArm.handRot} side="L" />

              {/* Long lean Cobalt Denim coat/tunic with Warm Sand lapels */}
              <path d="M -36 -232 Q 0 -240 36 -232 L 50 -96 Q 0 -86 -50 -96 Z" fill={STYLE.cobalt} />
              <g clipPath={`url(#coat-b-${uid})`}>
                {/* Flat ~20% shadow right side */}
                <path d="M 14 -240 L 60 -240 L 60 -82 L -56 -82 L -56 -96 Q 16 -96 18 -240 Z" fill={STYLE.cobaltShadow} />
                {/* Highlight stripe left */}
                <path d="M -30 -220 L -40 -114" stroke={STYLE.white} strokeWidth={5.5} strokeLinecap="round" opacity={0.4} />
                {/* Warm Sand waistcoat center panel */}
                <polygon points="-14,-236 14,-236 20,-90 -20,-90" fill={STYLE.sand} stroke={STYLE.ink} strokeWidth={STROKE.detail} />
                <circle cx={0} cy={-172} r={4.5} fill={STYLE.saffron} stroke={STYLE.ink} strokeWidth={2.5} />
                <circle cx={0} cy={-142} r={4.5} fill={STYLE.saffron} stroke={STYLE.ink} strokeWidth={2.5} />
              </g>
              <path
                d="M -36 -232 Q 0 -240 36 -232 L 50 -96 Q 0 -86 -50 -96 Z"
                fill="none"
                stroke={STYLE.ink}
                strokeWidth={STROKE.hero}
                strokeLinejoin="round"
              />

              {/* Asymmetric shoulder capelet + brass clasp on left collarbone */}
              <path
                d="M -44 -226 Q -12 -242 28 -232 Q 4 -202 -46 -196 Z"
                fill={STYLE.tealSlate}
                stroke={STYLE.ink}
                strokeWidth={STROKE.prop}
                strokeLinejoin="round"
              />
              <circle cx={-26} cy={-216} r={9} fill={STYLE.saffron} stroke={STYLE.ink} strokeWidth={STROKE.prop} />

              {/* Swinging Brass Monocle-Loupe on cord (right lapel — NOT goggles!) */}
              <g transform={`translate(24, -206) rotate(${loupeSwing.toFixed(1)})`}>
                <path d="M 0 0 Q 6 24 0 46" fill="none" stroke={STYLE.ink} strokeWidth={STROKE.detail} />
                <circle cx={0} cy={58} r={14} fill={STYLE.white} opacity={0.75} stroke={STYLE.saffron} strokeWidth={5} />
                <circle cx={0} cy={58} r={14} fill="none" stroke={STYLE.ink} strokeWidth={STROKE.detail} />
                <line x1={-5} y1={52} x2={3} y2={62} stroke={STYLE.white} strokeWidth={3} strokeLinecap="round" />
              </g>

              {/* Crooked Oversized Terracotta Bowtie */}
              <g transform={`translate(0, -230) rotate(${bowtieTwitch.toFixed(1)})`}>
                <polygon
                  points="-34,-14 -4,-3 -4,7 -34,16"
                  fill={STYLE.terracotta}
                  stroke={STYLE.ink}
                  strokeWidth={STROKE.prop}
                  strokeLinejoin="round"
                />
                <polygon
                  points="34,-14 4,-3 4,7 34,16"
                  fill={STYLE.terracottaShadow}
                  stroke={STYLE.ink}
                  strokeWidth={STROKE.prop}
                  strokeLinejoin="round"
                />
                <circle cx={0} cy={1} r={9} fill={STYLE.terracotta} stroke={STYLE.ink} strokeWidth={STROKE.prop} />
              </g>

              {/* ELONGATED OVAL HEAD */}
              <g transform={`translate(0, ${(-308 + rig.headNodY).toFixed(1)}) rotate(${rig.headTiltDeg.toFixed(2)})`}>
                <ellipse cx={-60} cy={6} rx={11} ry={14} fill={STYLE.cream} stroke={STYLE.ink} strokeWidth={STROKE.hero} />
                <ellipse cx={60} cy={6} rx={11} ry={14} fill={STYLE.creamShadow} stroke={STYLE.ink} strokeWidth={STROKE.hero} />

                <ellipse cx={0} cy={0} rx={62} ry={74} fill={STYLE.cream} />
                <g clipPath={`url(#head-b-${uid})`}>
                  <path d="M 22 -82 L 70 -82 L 70 84 L -70 84 L -70 58 Q 28 60 30 -82 Z" fill={STYLE.creamShadow} />
                  <path d="M -46 -34 Q -40 -52 -24 -58" fill="none" stroke={STYLE.white} strokeWidth={7} strokeLinecap="round" opacity={0.7} />
                </g>
                <ellipse cx={0} cy={0} rx={62} ry={74} fill="none" stroke={STYLE.ink} strokeWidth={STROKE.hero} />

                {/* BIG V2 EXPRESSIVE FACE */}
                <FaceV2
                  faceState={resolvedFace}
                  mouthShape={resolvedMouth}
                  lookX={rig.face.lookX}
                  lookY={rig.face.lookY}
                  eyeSpacing={25}
                  eyeY={-10}
                  mouthY={32}
                  eyeScale={1.0}
                />

                {/* TALL CROOKED BENT-TIP ARCHIVIST HAT (unmistakable tall kinked silhouette!) */}
                <g transform="translate(0, -56)">
                  {/* Sweeping asymmetrical brim */}
                  <path
                    d="M -76 8 Q -20 -6 84 2 Q 52 20 -66 18 Q -84 16 -76 8 Z"
                    fill={STYLE.cobaltShadow}
                    stroke={STYLE.ink}
                    strokeWidth={STROKE.hero}
                    strokeLinejoin="round"
                  />
                  {/* Tall crooked crown with dramatic +24 deg bent tip to right */}
                  <path
                    d={`M -48 4 L -38 -62 Q -30 -92 18 -96 Q ${56 + rig.pomLagOffsetX * 0.4} -98 ${76 + rig.pomLagOffsetX * 0.6} -66 Q 52 -72 34 -60 L 46 4 Z`}
                    fill={STYLE.cobalt}
                    stroke={STYLE.ink}
                    strokeWidth={STROKE.hero}
                    strokeLinejoin="round"
                  />
                  {/* Cel shadow along right edge of tall crown */}
                  <path
                    d="M 18 -90 Q 48 -90 66 -68 Q 48 -72 30 -60 L 42 2 L 16 2 L 12 -64 Z"
                    fill={STYLE.cobaltShadow}
                  />
                  {/* Crisp highlight stripe on left slope */}
                  <path d="M -34 -14 L -28 -62" stroke={STYLE.white} strokeWidth={6} strokeLinecap="round" opacity={0.45} />
                  {/* Warm Sand hatband + Saffron buckle */}
                  <path
                    d="M -46 -12 Q 0 -18 46 -12 L 47 4 Q 0 -2 -47 4 Z"
                    fill={STYLE.sand}
                    stroke={STYLE.ink}
                    strokeWidth={STROKE.prop}
                    strokeLinejoin="round"
                  />
                  <rect x={-16} y={-16} width={22} height={20} rx={4} fill={STYLE.saffron} stroke={STYLE.ink} strokeWidth={STROKE.prop} />
                </g>
              </g>

              {/* Right noodle arm */}
              <path
                d={`M ${rShoulder.x} ${rShoulder.y} Q ${rCtrl.x.toFixed(1)} ${rCtrl.y.toFixed(1)} ${rHand.x.toFixed(1)} ${rHand.y.toFixed(1)}`}
                fill="none"
                stroke={STYLE.ink}
                strokeWidth={8}
                strokeLinecap="round"
              />
              <SlenderMitten x={rHand.x} y={rHand.y} rot={rig.rightArm.handRot} side="R" />
            </g>
          </g>
        </g>
      </svg>
    </div>
  );
};
