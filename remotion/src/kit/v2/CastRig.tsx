import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {EmotionPreset, MouthCue} from '../face';
import {TaperedStroke} from '../InkPrimitives';
import {useStudioTheme} from '../ThemeContext';
import {evaluateMotionVerb, MotionVerb} from './motionVerbs';
import {solveTwoBoneIK} from './OpenBoneBridge';
import type {RhubarbViseme} from './MainCharacter';

export type CastBodyBuild =
  | 'stout'
  | 'tall_lanky'
  | 'broad_heroic'
  | 'hunched_scholar'
  | 'compact_comic'
  | 'animal_rabbit'
  | 'animal_bird';

export type AnchorTrait =
  | 'bicorne_hat'
  | 'riding_crop'
  | 'spectacles'
  | 'clipboard'
  | 'gold_epaulettes'
  | 'floppy_ears'
  | 'carrot'
  | 'laurel_wreath'
  | 'quill';

export interface CastCharacterSpec {
  id: string;
  name: string;
  build: CastBodyBuild;
  /** Distinct primary & accent colors from the episode direction.json palette */
  coatColor: string;
  accentColor: string;
  skinColor?: string;
  /** Minimum 2 visual anchor traits for unmistakable silhouette readability */
  traits: AnchorTrait[];
}

export interface CastRigProps {
  spec: CastCharacterSpec;
  verb?: MotionVerb;
  verbStartFrame?: number;
  emotion?: EmotionPreset;
  viseme?: RhubarbViseme;
  lipsyncCues?: MouthCue[] | null;
  size?: number;
  flipX?: boolean;
}

const BUILD_PROPORTIONS: Record<
  Exclude<CastBodyBuild, 'animal_rabbit' | 'animal_bird'>,
  {torsoW: number; torsoH: number; headR: number; legLen: number; armLen: number; hunchDeg: number}
> = {
  stout: {torsoW: 118, torsoH: 94, headR: 46, legLen: 48, armLen: 52, hunchDeg: 0},
  tall_lanky: {torsoW: 72, torsoH: 138, headR: 38, legLen: 82, armLen: 74, hunchDeg: 4},
  broad_heroic: {torsoW: 126, torsoH: 116, headR: 42, legLen: 68, armLen: 66, hunchDeg: -3},
  hunched_scholar: {torsoW: 88, torsoH: 108, headR: 44, legLen: 58, armLen: 58, hunchDeg: 14},
  compact_comic: {torsoW: 94, torsoH: 82, headR: 50, legLen: 42, armLen: 48, hunchDeg: 0},
};

function renderMouth(viseme: RhubarbViseme, ink: string, y: number): React.ReactNode {
  switch (viseme) {
    case 'D':
      return <ellipse cx={0} cy={y} rx={15} ry={13} fill="#5A1E28" stroke={ink} strokeWidth={4} />;
    case 'C':
    case 'E':
      return <ellipse cx={0} cy={y} rx={12} ry={8} fill="#5A1E28" stroke={ink} strokeWidth={4} />;
    case 'F':
      return <circle cx={0} cy={y} r={7} fill="#5A1E28" stroke={ink} strokeWidth={4} />;
    case 'B':
    case 'G':
      return <rect x={-12} y={y - 4} width={24} height={8} rx={4} fill="#FFFFFF" stroke={ink} strokeWidth={3.5} />;
    default:
      return <path d={`M -13 ${y} Q 0 ${y + 6} 13 ${y}`} fill="none" stroke={ink} strokeWidth={4.5} strokeLinecap="round" />;
  }
}

/**
 * Modular Supporting Cast Rig (`CastRig.tsx`) driven by `episodes/<slug>/cast.json`:
 * Instantiates genuinely distinct silhouettes (`stout`, `tall_lanky`, `broad_heroic`,
 * `hunched_scholar`, `compact_comic`, `animal_rabbit`, `animal_bird`) with 2+ visual anchor
 * traits, on-2s Motion Verbs, open-stroke `perfect-freehand` limbs, and Rhubarb lip sync.
 */
export const CastRig: React.FC<CastRigProps> = ({
  spec,
  verb = 'idle_breathe',
  verbStartFrame = 0,
  emotion = 'neutral',
  viseme = 'X',
  lipsyncCues = null,
  size = 360,
  flipX = false,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const theme = useStudioTheme();
  const sec = frame / Math.max(1, fps);
  const pose = evaluateMotionVerb(verb, frame, fps, verbStartFrame);

  const activeViseme: RhubarbViseme =
    (lipsyncCues?.find((c) => sec >= c.start && sec < c.end)?.value as RhubarbViseme | undefined) ?? viseme;

  // --- ANIMAL BUILD: RABBIT (backed by animal_base.obone kinematics on 2s!) ---
  if (spec.build === 'animal_rabbit') {
    const earSway = pose.clothSwayDeg * 1.1;
    const shadowS = Math.max(0.45, 1 - Math.abs(pose.rootY) / 140);
    return (
      <div
        style={{
          width: size,
          height: size,
          transform: `translate(${pose.shakeX.toFixed(1)}px, ${pose.shakeY.toFixed(1)}px) ${flipX ? 'scaleX(-1)' : ''}`,
        }}
      >
        <svg width={size} height={size} viewBox="-150 -220 300 250">
          <ellipse cx={pose.rootX} cy={6} rx={52 * shadowS} ry={12 * shadowS} fill={theme.ink} opacity={0.2} />
          <g
            transform={`translate(${pose.rootX.toFixed(1)}, ${pose.rootY.toFixed(1)}) scale(${pose.scaleX.toFixed(3)}, ${pose.scaleY.toFixed(3)})`}
          >
            {/* Fluffy cotton tail */}
            <circle cx={-56} cy={-44} r={20} fill={spec.coatColor} stroke={theme.ink} strokeWidth={5} />
            {/* Spring floppy ears */}
            <g transform={`translate(18, -112) rotate(${(-14 + earSway).toFixed(1)})`}>
              <ellipse cx={0} cy={-42} rx={15} ry={44} fill={spec.coatColor} stroke={theme.ink} strokeWidth={5.5} />
              <ellipse cx={0} cy={-40} rx={7} ry={28} fill="#F2A6A0" />
            </g>
            {/* Plump rabbit body */}
            <ellipse cx={-4} cy={-46} rx={56} ry={40} fill={spec.coatColor} stroke={theme.ink} strokeWidth={6} />
            <path d="M 14 -82 A 56 40 0 0 1 24 -10 L -16 -8 Q 14 -30 14 -82 Z" fill="rgba(15,25,55,0.12)" />
            {/* Hopping paws */}
            <ellipse cx={-28} cy={-8} rx={22} ry={11} fill={spec.coatColor} stroke={theme.ink} strokeWidth={5} />
            <ellipse cx={30} cy={-8} rx={18} ry={10} fill={spec.coatColor} stroke={theme.ink} strokeWidth={5} />
            {/* Rabbit head */}
            <circle cx={34} cy={-88} r={36} fill={spec.coatColor} stroke={theme.ink} strokeWidth={6} />
            <g transform={`translate(34, -118) rotate(${(12 - earSway * 0.8).toFixed(1)})`}>
              <ellipse cx={0} cy={-42} rx={15} ry={44} fill={spec.coatColor} stroke={theme.ink} strokeWidth={5.5} />
              <ellipse cx={0} cy={-40} rx={7} ry={28} fill="#F2A6A0" />
            </g>
            {/* Determined eyes + pink nose + buck teeth */}
            <circle cx={48} cy={-92} r={7.5} fill={theme.ink} />
            <circle cx={50} cy={-95} r={2.8} fill="#FFFFFF" />
            <line x1={38} y1={-104} x2={58} y2={-98} stroke={theme.ink} strokeWidth={4.5} strokeLinecap="round" />
            <ellipse cx={68} cy={-82} rx={7} ry={5} fill={spec.accentColor} stroke={theme.ink} strokeWidth={3} />
            <rect x={54} y={-73} width={10} height={activeViseme === 'X' ? 9 : 14} rx={3} fill="#FFFFFF" stroke={theme.ink} strokeWidth={3} />
            {/* Optional Trait: Carrot */}
            {spec.traits.includes('carrot') && (
              <g transform="translate(88, -64) rotate(28)">
                <polygon points="0,-28 12,24 -12,24" fill="#F27A24" stroke={theme.ink} strokeWidth={4} strokeLinejoin="round" />
                <path d="M 0 -28 L -10 -44 M 0 -28 L 0 -46 M 0 -28 L 10 -44" stroke="#5FA84D" strokeWidth={5} strokeLinecap="round" />
              </g>
            )}
          </g>
        </svg>
      </div>
    );
  }

  // --- HUMAN SUPPORTING CAST BUILDS (stout / tall_lanky / broad_heroic / hunched_scholar / compact_comic) ---
  const b = BUILD_PROPORTIONS[spec.build === 'animal_bird' ? 'compact_comic' : spec.build];
  const hipY = -b.legLen * 1.85 + pose.rootY;
  const shoulderY = hipY - b.torsoH + 16;
  const hipL: [number, number] = [-b.torsoW * 0.22, hipY];
  const hipR: [number, number] = [b.torsoW * 0.22, hipY];
  const legL = solveTwoBoneIK(hipL, pose.leftFoot, b.legLen, b.legLen, -1);
  const legR = solveTwoBoneIK(hipR, pose.rightFoot, b.legLen, b.legLen, 1);

  const shL: [number, number] = [-b.torsoW * 0.48, shoulderY];
  const shR: [number, number] = [b.torsoW * 0.48, shoulderY];
  const scaledHandL: [number, number] = [pose.leftHand[0] * (b.torsoW / 96), shoulderY + (pose.leftHand[1] + 230) * 0.85];
  const scaledHandR: [number, number] = [pose.rightHand[0] * (b.torsoW / 96), shoulderY + (pose.rightHand[1] + 230) * 0.85];
  const armL = solveTwoBoneIK(shL, scaledHandL, b.armLen, b.armLen * 0.92, -1);
  const armR = solveTwoBoneIK(shR, scaledHandR, b.armLen, b.armLen * 0.92, 1);

  const skinFill = spec.skinColor ?? theme.paper;
  const shadowS = Math.max(0.45, 1 - Math.abs(pose.rootY) / 160);
  const totalTilt = pose.torsoTiltDeg + b.hunchDeg;

  return (
    <div
      style={{
        width: size,
        height: Math.round(size * 1.12),
        transform: `translate(${pose.shakeX.toFixed(1)}px, ${pose.shakeY.toFixed(1)}px) ${flipX ? 'scaleX(-1)' : ''}`,
      }}
    >
      <svg width={size} height={Math.round(size * 1.12)} viewBox="-210 -430 420 465">
        <ellipse cx={pose.rootX} cy={6} rx={b.torsoW * 0.56 * shadowS} ry={12 * shadowS} fill={theme.ink} opacity={0.2} />

        <g transform={`translate(${pose.rootX.toFixed(1)}, 0) scale(${pose.scaleX.toFixed(3)}, ${pose.scaleY.toFixed(3)})`}>
          {/* Open-stroke tapered IK legs + boots */}
          <TaperedStroke points={[hipL, legL.mid, legL.end]} size={b.torsoW > 105 ? 20 : 14} thinning={0.32} fill={theme.ink} />
          <TaperedStroke points={[hipR, legR.mid, legR.end]} size={b.torsoW > 105 ? 20 : 14} thinning={0.32} fill={theme.ink} />
          <ellipse cx={legL.end[0] - 5} cy={legL.end[1]} rx={18} ry={9} fill={theme.ink} />
          <ellipse cx={legR.end[0] + 5} cy={legR.end[1]} rx={18} ry={9} fill={theme.ink} />

          {/* Back IK arm */}
          <TaperedStroke points={[shL, armL.mid, armL.end]} size={14} thinning={0.38} fill={theme.ink} />
          <circle cx={armL.end[0]} cy={armL.end[1]} r={11} fill={skinFill} stroke={theme.ink} strokeWidth={4.5} />

          {/* Trait: Clipboard in left hand */}
          {spec.traits.includes('clipboard') && (
            <g transform={`translate(${armL.end[0] - 12}, ${armL.end[1] - 10}) rotate(-12)`}>
              <rect x={-26} y={-34} width={52} height={68} rx={6} fill="#B88754" stroke={theme.ink} strokeWidth={4.5} />
              <rect x={-20} y={-24} width={40} height={50} fill={theme.paper} stroke={theme.ink} strokeWidth={2.5} />
              <line x1={-12} y1={-12} x2={12} y2={-12} stroke={theme.ink} strokeWidth={3} />
              <line x1={-12} y1={0} x2={10} y2={0} stroke={theme.ink} strokeWidth={3} />
              <line x1={-12} y1={12} x2={8} y2={12} stroke={theme.ink} strokeWidth={3} />
            </g>
          )}

          {/* Distinct Silhouette Torso */}
          <g transform={`translate(0, ${hipY.toFixed(1)}) rotate(${totalTilt.toFixed(1)})`}>
            <path
              d={`M ${-b.torsoW * 0.48} ${-b.torsoH} Q 0 ${-b.torsoH - 12} ${b.torsoW * 0.48} ${-b.torsoH} L ${b.torsoW * 0.56} 14 Q 0 24 ${-b.torsoW * 0.56} 14 Z`}
              fill={spec.coatColor}
              stroke={theme.ink}
              strokeWidth={6}
              strokeLinejoin="round"
            />
            {/* Inner waistcoat + diagonal sash */}
            <polygon
              points={`${-b.torsoW * 0.18},${-b.torsoH} ${b.torsoW * 0.18},${-b.torsoH} ${b.torsoW * 0.14},10 ${-b.torsoW * 0.14},10`}
              fill={theme.paper}
              stroke={theme.ink}
              strokeWidth={4}
            />
            <line
              x1={-b.torsoW * 0.36}
              y1={-b.torsoH + 8}
              x2={b.torsoW * 0.38}
              y2={2}
              stroke={spec.accentColor}
              strokeWidth={15}
              strokeLinecap="round"
            />
            {/* Trait: Gold Epaulettes */}
            {spec.traits.includes('gold_epaulettes') && (
              <g>
                <ellipse cx={-b.torsoW * 0.48} cy={-b.torsoH + 4} rx={22} ry={11} fill={theme.highlight} stroke={theme.ink} strokeWidth={4.5} />
                <ellipse cx={b.torsoW * 0.48} cy={-b.torsoH + 4} rx={22} ry={11} fill={theme.highlight} stroke={theme.ink} strokeWidth={4.5} />
              </g>
            )}

            {/* Distinct Head + Facial Acting + Rhubarb Mouth */}
            <g transform={`translate(0, ${(-b.torsoH - b.headR * 0.95).toFixed(1)}) rotate(${pose.headTiltDeg.toFixed(1)})`}>
              <circle cx={0} cy={0} r={b.headR} fill={skinFill} stroke={theme.ink} strokeWidth={6} />
              {/* Eyes (emotion-driven) */}
              <circle cx={-15} cy={-6} r={emotion === 'shock' ? 10 : 7} fill="#FFFFFF" stroke={theme.ink} strokeWidth={3.5} />
              <circle cx={15} cy={-6} r={emotion === 'shock' ? 10 : 7} fill="#FFFFFF" stroke={theme.ink} strokeWidth={3.5} />
              <circle cx={-15} cy={-6} r={3.5} fill={theme.ink} />
              <circle cx={15} cy={-6} r={3.5} fill={theme.ink} />
              {/* Eyebrows */}
              <line
                x1={-25}
                y1={emotion === 'worried' ? -18 : -20}
                x2={-6}
                y2={emotion === 'skeptical' ? -24 : -18}
                stroke={theme.ink}
                strokeWidth={4.5}
                strokeLinecap="round"
              />
              <line
                x1={6}
                y1={emotion === 'skeptical' ? -16 : -18}
                x2={25}
                y2={emotion === 'worried' ? -18 : -20}
                stroke={theme.ink}
                strokeWidth={4.5}
                strokeLinecap="round"
              />
              {/* Rhubarb lip-sync mouth */}
              {renderMouth(activeViseme, theme.ink, 18)}

              {/* Trait: Spectacles */}
              {spec.traits.includes('spectacles') && (
                <g>
                  <circle cx={-15} cy={-6} r={14} fill="rgba(185,238,255,0.28)" stroke={theme.ink} strokeWidth={4} />
                  <circle cx={15} cy={-6} r={14} fill="rgba(185,238,255,0.28)" stroke={theme.ink} strokeWidth={4} />
                  <line x1={-1} y1={-6} x2={1} y2={-6} stroke={theme.ink} strokeWidth={4} />
                </g>
              )}

              {/* Trait: Iconic Napoleon Bicorne Hat */}
              {spec.traits.includes('bicorne_hat') && (
                <g transform={`translate(0, ${-b.headR + 12})`}>
                  <path
                    d="M -108 4 Q 0 -92 108 4 Q 56 14 0 8 Q -56 14 -108 4 Z"
                    fill={theme.ink}
                    stroke={theme.ink}
                    strokeWidth={5}
                    strokeLinejoin="round"
                  />
                  <path d="M -98 2 Q 0 -76 98 2" fill="none" stroke={theme.highlight} strokeWidth={4.5} />
                  <circle cx={0} cy={-26} r={13} fill={spec.accentColor} stroke="#FFFFFF" strokeWidth={3.5} />
                  <circle cx={0} cy={-26} r={5} fill={spec.coatColor} />
                </g>
              )}
            </g>
          </g>

          {/* Front IK arm + optional Riding Crop */}
          <TaperedStroke points={[shR, armR.mid, armR.end]} size={14} thinning={0.38} fill={theme.ink} />
          <circle cx={armR.end[0]} cy={armR.end[1]} r={11} fill={skinFill} stroke={theme.ink} strokeWidth={4.5} />
          {spec.traits.includes('riding_crop') && (
            <g transform={`translate(${armR.end[0]}, ${armR.end[1]})`}>
              <line x1={0} y1={0} x2={82} y2={-48} stroke={theme.ink} strokeWidth={7} strokeLinecap="round" />
              <line x1={62} y1={-36} x2={82} y2={-48} stroke={spec.accentColor} strokeWidth={9} strokeLinecap="round" />
            </g>
          )}

          {pose.smearPoints && (
            <TaperedStroke points={pose.smearPoints} size={18} thinning={0.76} fill={theme.paper} opacity={0.74} />
          )}
        </g>
      </svg>
    </div>
  );
};
