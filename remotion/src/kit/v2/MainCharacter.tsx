import React, {useId} from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {EmotionPreset, MouthCue, MouthShape} from '../face';
import {FaceV2, V2FaceState} from './FaceV2';
import {TaperedStroke} from '../InkPrimitives';
import {useStudioTheme} from '../ThemeContext';
import {evaluateMotionVerb, MotionVerb} from './motionVerbs';
import {solveTwoBoneIK} from './OpenBoneBridge';

export type HostMode = 'cameo' | 'costumed' | 'off';
export type HostCostumeSkin = 'explorer_robes' | 'archival_vest' | 'lab_coat' | 'imperial_coat';
export type MainCharacterFraming = 'full' | 'waistUp' | 'closeupBust' | 'offscreen';
export type RhubarbViseme = 'A' | 'B' | 'C' | 'D' | 'E' | 'F' | 'G' | 'H' | 'X';

export interface MainCharacterProps {
  hostMode?: HostMode;
  costumeSkin?: HostCostumeSkin;
  framing?: MainCharacterFraming;
  emotion?: EmotionPreset;
  /** Direct Rhubarb Preston Blair viseme ('A'..'H' | 'X') */
  viseme?: RhubarbViseme;
  /** Optional full Rhubarb cue list (overrides static viseme if provided) */
  lipsyncCues?: MouthCue[] | null;
  verb?: MotionVerb;
  verbStartFrame?: number;
  size?: number;
  flipX?: boolean;
}

const VISEME_TO_MOUTH: Record<RhubarbViseme, MouthShape> = {
  A: 'closed',
  B: 'small',
  C: 'wide',
  D: 'bigD',
  E: 'shockO',
  F: 'shockO',
  G: 'small',
  H: 'wide',
  X: 'closed',
};

const EMOTION_TO_FACE: Record<EmotionPreset, V2FaceState> = {
  neutral: 'open',
  explaining: 'open',
  skeptical: 'skeptical',
  shock: 'shock',
  excited: 'happy',
  smug: 'smirk',
  worried: 'worried',
};

const EMOTION_BROW_OFFSET: Record<EmotionPreset, number> = {
  neutral: 0,
  explaining: -2,
  skeptical: -3,
  shock: -9,
  excited: -6,
  smug: 1,
  worried: -5,
};

function resolveVisemeAtTime(cues: MouthCue[] | null | undefined, sec: number, fallback: RhubarbViseme): RhubarbViseme {
  if (!cues || cues.length === 0) return fallback;
  const hit = cues.find((c) => sec >= c.start && sec < c.end);
  return (hit?.value as RhubarbViseme | undefined) ?? 'X';
}

/**
 * Upgraded Modular Main Character (Cyrus) — Phase 3:
 * - Identical recognizable face/identity across all genres (`hostMode`: cameo | costumed | off).
 * - Driven strictly by 15 Motion Verbs stepped on 2s (ZERO default jazz-hands T-pose).
 * - Strictly emotion-driven eyes (ZERO timer-based sleepy eyelids).
 * - Explicit SVG `<clipPath>` on `closeupBust` & `waistUp` (ZERO shoe/limb leakage ever).
 * - Tapered `perfect-freehand` open-stroke limbs + 2-bone analytic IK + spring scarf + smear arcs.
 */
export const MainCharacter: React.FC<MainCharacterProps> = ({
  hostMode = 'costumed',
  costumeSkin = 'explorer_robes',
  framing = 'full',
  emotion = 'explaining',
  viseme = 'X',
  lipsyncCues = null,
  verb = 'explain_one_hand',
  verbStartFrame = 0,
  size = 420,
  flipX = false,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const theme = useStudioTheme();
  const uid = useId().replace(/:/g, '');

  if (hostMode === 'off' || framing === 'offscreen') return null;

  const sec = frame / Math.max(1, fps);
  const pose = evaluateMotionVerb(verb, frame, fps, verbStartFrame);
  const activeViseme = resolveVisemeAtTime(lipsyncCues, sec, viseme);
  const mouthShape = VISEME_TO_MOUTH[activeViseme] ?? 'closed';
  const faceState = EMOTION_TO_FACE[emotion] ?? 'neutral';
  const browLift = EMOTION_BROW_OFFSET[emotion] ?? 0;

  // Costume skin color palette (keeps face/hair/beard/earring identity 100% locked!)
  const coatFill =
    costumeSkin === 'lab_coat'
      ? '#F4F1EA'
      : costumeSkin === 'archival_vest'
        ? theme.muted
        : costumeSkin === 'imperial_coat'
          ? '#223B6B'
          : theme.accentSecondary;
  const sashFill =
    costumeSkin === 'lab_coat' ? theme.accentSecondary : theme.accentPrimary;

  // Framing viewBox + explicit clipPath rect (L001/L002: zero shoe/limb leakage on closeupBust & waistUp!)
  const frameSpec =
    framing === 'closeupBust'
      ? {vb: '-145 -385 290 210', clip: {x: -145, y: -385, w: 290, h: 205}, aspect: 210 / 290}
      : framing === 'waistUp'
        ? {vb: '-175 -390 350 265', clip: {x: -175, y: -390, w: 350, h: 260}, aspect: 265 / 350}
        : {vb: '-190 -395 380 420', clip: {x: -220, y: -420, w: 440, h: 460}, aspect: 420 / 380};

  // Analytic 2-bone IK for legs & arms (open-stroke tapered ink limbs!)
  const hipL: [number, number] = [-22, -130 + pose.rootY];
  const hipR: [number, number] = [22, -130 + pose.rootY];
  const legL = solveTwoBoneIK(hipL, pose.leftFoot, 68, 66, -1);
  const legR = solveTwoBoneIK(hipR, pose.rightFoot, 68, 66, 1);

  const shL: [number, number] = [-46, -238 + pose.rootY];
  const shR: [number, number] = [46, -238 + pose.rootY];
  const armL = solveTwoBoneIK(shL, pose.leftHand, 62, 58, -1);
  const armR = solveTwoBoneIK(shR, pose.rightHand, 62, 58, 1);

  const shadowScale = Math.max(0.45, 1 - Math.abs(pose.rootY) / 160);
  const clipId = `mc-clip-${uid}`;
  const svgHeight = Math.round(size * frameSpec.aspect);

  return (
    <div
      style={{
        width: size,
        height: svgHeight,
        position: 'relative',
        overflow: 'hidden',
        transform: `translate(${pose.shakeX.toFixed(1)}px, ${pose.shakeY.toFixed(1)}px) ${flipX ? 'scaleX(-1)' : ''}`,
      }}
    >
      <svg width={size} height={svgHeight} viewBox={frameSpec.vb} style={{display: 'block', overflow: 'hidden'}}>
        <defs>
          <clipPath id={clipId}>
            <rect x={frameSpec.clip.x} y={frameSpec.clip.y} width={frameSpec.clip.w} height={frameSpec.clip.h} />
          </clipPath>
        </defs>

        <g clipPath={`url(#${clipId})`}>
          {/* Dynamic elliptical floor contact shadow (full framing only) */}
          {framing === 'full' && (
            <ellipse
              cx={pose.rootX}
              cy={4}
              rx={56 * shadowScale}
              ry={11 * shadowScale}
              fill={theme.ink}
              opacity={0.2 * shadowScale}
            />
          )}

          <g
            transform={`translate(${pose.rootX.toFixed(1)}, 0) scale(${pose.scaleX.toFixed(3)}, ${pose.scaleY.toFixed(3)})`}
          >
            {/* Spring-physics trailing scarf/coat tail behind torso */}
            <g transform={`translate(28, ${(-215 + pose.rootY).toFixed(1)}) rotate(${pose.clothSwayDeg.toFixed(1)})`}>
              <path
                d="M 0 0 Q 34 38 46 86 L 20 92 Q 12 46 -12 8 Z"
                fill={sashFill}
                stroke={theme.ink}
                strokeWidth={5}
                strokeLinejoin="round"
              />
            </g>

            {/* Open-stroke tapered IK legs + planted boots (hidden completely in closeupBust/waistUp clipPath!) */}
            {framing === 'full' && (
              <g>
                <TaperedStroke points={[hipL, legL.mid, legL.end]} size={16} thinning={0.35} fill={theme.ink} />
                <TaperedStroke points={[hipR, legR.mid, legR.end]} size={16} thinning={0.35} fill={theme.ink} />
                {/* Grounded boots */}
                <ellipse cx={legL.end[0] - 4} cy={legL.end[1]} rx={18} ry={9} fill={theme.ink} />
                <ellipse cx={legR.end[0] + 4} cy={legR.end[1]} rx={18} ry={9} fill={theme.ink} />
              </g>
            )}

            {/* Back open-stroke IK arm */}
            <TaperedStroke points={[shL, armL.mid, armL.end]} size={15} thinning={0.4} fill={theme.ink} />
            <circle cx={armL.end[0]} cy={armL.end[1]} r={11} fill={theme.paper} stroke={theme.ink} strokeWidth={4.5} />

            {/* Articulated Torso & Costume */}
            <g transform={`translate(0, ${(-130 + pose.rootY).toFixed(1)}) rotate(${pose.torsoTiltDeg.toFixed(1)})`}>
              <path
                d="M -46 -112 Q 0 -122 46 -112 L 58 6 Q 0 16 -58 6 Z"
                fill={coatFill}
                stroke={theme.ink}
                strokeWidth={6}
                strokeLinejoin="round"
              />
              {/* Directional cel-shading right/bottom contour */}
              <path d="M 16 -110 L 46 -112 L 58 6 L 14 10 Z" fill="rgba(15, 25, 55, 0.16)" />
              {/* Diagonal sash / lapel trim */}
              <path
                d="M -40 -106 L 44 -14 L 30 4 L -50 -86 Z"
                fill={sashFill}
                stroke={theme.ink}
                strokeWidth={4.5}
                strokeLinejoin="round"
              />
              <circle cx={-34} cy={-94} r={11} fill={theme.highlight} stroke={theme.ink} strokeWidth={4} />

              {/* Iconic Locked Head Identity (Cyrus: warm cream face, espresso hair, neat beard, gold earring, cap) */}
              <g transform={`translate(0, -124) rotate(${pose.headTiltDeg.toFixed(1)})`}>
                {/* Neck */}
                <rect x={-14} y={-8} width={28} height={22} rx={8} fill={theme.paper} stroke={theme.ink} strokeWidth={5} />
                {/* Ears + signature gold earring */}
                <circle cx={-56} cy={-48} r={12} fill={theme.paper} stroke={theme.ink} strokeWidth={5} />
                <circle cx={-58} cy={-36} r={5.5} fill={theme.highlight} stroke={theme.ink} strokeWidth={2.5} />
                <circle cx={56} cy={-48} r={12} fill={theme.paper} stroke={theme.ink} strokeWidth={5} />
                {/* Face silhouette */}
                <rect x={-54} y={-106} width={108} height={106} rx={48} fill={theme.paper} stroke={theme.ink} strokeWidth={6} />
                {/* Signature neat espresso beard */}
                <path
                  d="M -52 -42 Q -50 6 0 10 Q 50 6 52 -42 Q 36 -14 0 -14 Q -36 -14 -52 -42 Z"
                  fill={theme.ink}
                />
                {/* Signature cap + saffron band */}
                <path
                  d="M -58 -86 Q -42 -148 18 -144 Q 68 -138 66 -88 Q 20 -102 -58 -86 Z"
                  fill={theme.ink}
                  stroke={theme.ink}
                  strokeWidth={5}
                  strokeLinejoin="round"
                />
                <path d="M -56 -88 Q 8 -102 64 -88" fill="none" stroke={theme.highlight} strokeWidth={7} strokeLinecap="round" />
                <path d="M -32 -120 Q 10 -128 42 -112" fill="none" stroke={theme.muted} strokeWidth={6} strokeLinecap="round" />

                {/* Emotion-driven eyes + 9-viseme Rhubarb mouth (FaceV2) */}
                <g transform="translate(0, -48) scale(0.95)">
                  <FaceV2
                    faceState={faceState}
                    mouthShape={mouthShape}
                    blinkAmount={0}
                    browLiftY={browLift}
                    eyeOpenness={emotion === 'shock' ? 1.18 : emotion === 'smug' ? 0.88 : 1.02}
                    pupilScale={emotion === 'shock' ? 0.72 : 1.0}
                    lookX={0}
                    lookY={0}
                  />
                </g>
              </g>
            </g>

            {/* Front open-stroke tapered IK arm + expressive hand */}
            <TaperedStroke points={[shR, armR.mid, armR.end]} size={15} thinning={0.4} fill={theme.ink} />
            <circle cx={armR.end[0]} cy={armR.end[1]} r={12} fill={theme.paper} stroke={theme.ink} strokeWidth={4.5} />

            {/* 1-2 frame tapered perfect-freehand smear arc on fast arm snaps */}
            {pose.smearPoints && (
              <TaperedStroke points={pose.smearPoints} size={20} thinning={0.78} fill={theme.paper} opacity={0.78} />
            )}
          </g>
        </g>
      </svg>
    </div>
  );
};
