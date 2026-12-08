import {Easing, interpolate, spring} from 'remotion';
import {EyeState, MouthShape, WordTimestamp} from './face';

export type GestureName =
  | 'idle'
  | 'talk'
  | 'wave'
  | 'point'
  | 'shrug'
  | 'celebrate'
  | 'shock'
  | 'think'
  | 'walk'
  | 'facepalm'
  | 'nod'
  | 'emphasize'
  | 'present'
  | 'count'
  | 'leanIn'
  | 'laugh'
  | 'idea';

export type HandPose = 'relaxed' | 'open' | 'point' | 'one' | 'two' | 'three';

export interface ArmPose {
  handX: number;
  handY: number;
  elbowBend: number;
  handRot: number;
  handPose?: HandPose;
  shoulderLiftY?: number;
  explicitElbow?: {x: number; y: number};
}

export interface GesturePose {
  leftArm: ArmPose;
  rightArm: ArmPose;
  hipsOffsetX: number;
  hipsOffsetY: number;
  hipsRotDeg: number;
  chestTiltDeg: number;
  chestTwistX: number;
  jumpY: number;
  squashY: number; // controlled volume-preserving squash (no rubbery bounce)
  headTiltDeg: number;
  headNodY: number;
  walkTimeSec: number; // continuous seconds in walk, -1 if not walking
  walkWorldX: number;
  eyeStateOverride: EyeState | null;
  mouthOverride: MouthShape | null;
  fastMotion: boolean;
  smearArm: 'none' | 'right' | 'left' | 'both';
}

export const REST_LEFT_ARM: ArmPose = {
  handX: -96,
  handY: -108,
  elbowBend: -22,
  handRot: -156,
  handPose: 'relaxed',
  shoulderLiftY: 0,
};

export const REST_RIGHT_ARM: ArmPose = {
  handX: 96,
  handY: -108,
  elbowBend: 22,
  handRot: 156,
  handPose: 'relaxed',
  shoulderLiftY: 0,
};

// Warm, engaged conversational baseline (used during speech so hands never hang rigidly at sides!)
export const TALK_BASE_LEFT_ARM: ArmPose = {
  handX: -102,
  handY: -146,
  elbowBend: -34,
  handRot: -68,
  handPose: 'open',
  shoulderLiftY: -2,
};

export const TALK_BASE_RIGHT_ARM: ArmPose = {
  handX: 108,
  handY: -158,
  elbowBend: 36,
  handRot: 66,
  handPose: 'open',
  shoulderLiftY: -3,
};

const BEZIER_SMOOTH = Easing.bezier(0.2, 0.8, 0.2, 1);

/**
 * Controlled, non-rubbery 4-phase gesture curve (FPS-independent — identical at 30fps or 60fps!):
 *  - Anticipation: 0.10s subtle pullback (-0.16)
 *  - Action whip: crisp ~0.10s raise
 *  - Tasteful overshoot: ~+8% to +14% (damping 14.5, stiffness 215, mass 0.7 -> ONE clean settle, zero jello!)
 */
export function gestureWhipCurve(
  localFrame: number,
  fps: number,
  config: {damping?: number; stiffness?: number; mass?: number; anticipation?: number} = {},
): number {
  const {damping = 14.5, stiffness = 215, mass = 0.7, anticipation = 0.16} = config;
  if (localFrame < 0) return 0;
  const antFrames = Math.max(2, Math.round(fps * 0.1)); // 3f@30, 6f@60
  if (localFrame < antFrames) {
    const t = interpolate(localFrame, [0, antFrames], [0, 1], {
      easing: BEZIER_SMOOTH,
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });
    return -anticipation * t;
  }
  const s = spring({
    frame: localFrame - antFrames,
    fps,
    config: {damping, stiffness, mass},
  });
  return -anticipation * (1 - s) + s;
}

function smoothstep(edge0: number, edge1: number, x: number): number {
  const t = Math.max(0, Math.min(1, (x - edge0) / Math.max(1e-6, edge1 - edge0)));
  return t * t * (3 - 2 * t);
}

function lerpArm(a: ArmPose, b: ArmPose, t: number): ArmPose {
  return {
    handX: a.handX + (b.handX - a.handX) * t,
    handY: a.handY + (b.handY - a.handY) * t,
    elbowBend: a.elbowBend + (b.elbowBend - a.elbowBend) * t,
    handRot: a.handRot + (b.handRot - a.handRot) * t,
    handPose: t >= 0.35 ? (b.handPose ?? a.handPose ?? 'relaxed') : (a.handPose ?? 'relaxed'),
    shoulderLiftY: (a.shoulderLiftY ?? 0) + ((b.shoulderLiftY ?? 0) - (a.shoulderLiftY ?? 0)) * t,
  };
}

export function blendGesturePoses(a: GesturePose, b: GesturePose, t: number): GesturePose {
  const k = Math.max(0, Math.min(1, t));
  return {
    leftArm: lerpArm(a.leftArm, b.leftArm, k),
    rightArm: lerpArm(a.rightArm, b.rightArm, k),
    hipsOffsetX: a.hipsOffsetX + (b.hipsOffsetX - a.hipsOffsetX) * k,
    hipsOffsetY: a.hipsOffsetY + (b.hipsOffsetY - a.hipsOffsetY) * k,
    hipsRotDeg: a.hipsRotDeg + (b.hipsRotDeg - a.hipsRotDeg) * k,
    chestTiltDeg: a.chestTiltDeg + (b.chestTiltDeg - a.chestTiltDeg) * k,
    chestTwistX: a.chestTwistX + (b.chestTwistX - a.chestTwistX) * k,
    jumpY: a.jumpY + (b.jumpY - a.jumpY) * k,
    squashY: a.squashY + (b.squashY - a.squashY) * k,
    headTiltDeg: a.headTiltDeg + (b.headTiltDeg - a.headTiltDeg) * k,
    headNodY: a.headNodY + (b.headNodY - a.headNodY) * k,
    walkTimeSec: k > 0.5 ? b.walkTimeSec : a.walkTimeSec,
    walkWorldX: a.walkWorldX + (b.walkWorldX - a.walkWorldX) * k,
    eyeStateOverride: k > 0.35 ? b.eyeStateOverride : a.eyeStateOverride,
    mouthOverride: k > 0.35 ? b.mouthOverride : a.mouthOverride,
    fastMotion: b.fastMotion && k > 0.25,
    smearArm: k > 0.25 ? b.smearArm : a.smearArm,
  };
}

// Smooth 60fps walk constants: 0.2667s full 2-step cycle (16 frames @ 60fps = exact 8f @ 30fps)
export const WALK_CYCLE_FRAMES_30 = 8;
export const WALK_STEP_SEC = 4 / 30; // 0.1333s per step (8 frames at 60fps!)
export const WALK_SPEED_UNITS_PER_SEC = 186;

export function evaluateGesture(
  gesture: GestureName,
  localFrame: number,
  fps: number,
  options: {staticPose?: boolean; speechEnergy?: number; globalTimeSec?: number; fromTalkBase?: boolean} = {},
): GesturePose {
  // On Remotion <Still>, fps = 1 -> use normalized 30fps at 0.73s so static hero poses always render fully settled!
  const effFps = options.staticPose ? 30 : fps;
  const f = options.staticPose ? 22 : Math.max(0, localFrame);
  const t = f / effFps;
  const gTime = options.globalTimeSec ?? t;
  const energy = options.speechEnergy ?? 0;

  // Natural conversational arm baseline when transitioning inside talking scenes
  const baseLeft = options.fromTalkBase ? TALK_BASE_LEFT_ARM : REST_LEFT_ARM;
  const baseRight = options.fromTalkBase ? TALK_BASE_RIGHT_ARM : REST_RIGHT_ARM;

  const base: GesturePose = {
    leftArm: {...baseLeft},
    rightArm: {...baseRight},
    hipsOffsetX: 0,
    hipsOffsetY: 0,
    hipsRotDeg: 0,
    chestTiltDeg: 0,
    chestTwistX: 0,
    jumpY: 0,
    squashY: 1,
    headTiltDeg: 0,
    headNodY: 0,
    walkTimeSec: -1,
    walkWorldX: 0,
    eyeStateOverride: null,
    mouthOverride: null,
    fastMotion: false,
    smearArm: 'none',
  };

  if (gesture === 'idle') return base;

  // Fast whip window: 0.10s..0.25s
  const inWhipWindow = !options.staticPose && t >= 0.1 && t <= 0.25;
  const inSmearWindow = !options.staticPose && t >= 0.1 && t <= 0.2;

  switch (gesture) {
    case 'talk': {
      // Calm, composed voice-synced storytelling posture: hands articulate on spoken syllables & settle during pauses!
      const rise = options.staticPose ? 1 : smoothstep(0, 0.28, t);
      const voiceDrive = 0.25 + 0.75 * Math.min(1, energy * 1.35);
      const beatR = (Math.sin(gTime * 2.8) * 7 + energy * 15) * voiceDrive;
      const beatL = (Math.cos(gTime * 2.1 + 0.8) * 5 + energy * 9) * voiceDrive;
      const swayX = Math.sin(gTime * 1.25) * 6 * voiceDrive;

      const talkL: ArmPose = {
        handX: TALK_BASE_LEFT_ARM.handX - swayX * 0.4 - energy * 6,
        handY: TALK_BASE_LEFT_ARM.handY - beatL,
        elbowBend: -32 - beatL * 0.3,
        handRot: -68 + Math.sin(gTime * 2.1) * 9 * voiceDrive - energy * 6,
        handPose: 'open',
        shoulderLiftY: -1.5 - energy * 2.0,
      };
      const talkR: ArmPose = {
        handX: TALK_BASE_RIGHT_ARM.handX + swayX * 0.6 + energy * 12,
        handY: TALK_BASE_RIGHT_ARM.handY - beatR,
        elbowBend: 34 + beatR * 0.3,
        handRot: 66 + Math.cos(gTime * 2.8) * 11 * voiceDrive + energy * 8,
        handPose: 'open',
        shoulderLiftY: -2 - energy * 2.8,
      };

      return {
        ...base,
        leftArm: lerpArm(REST_LEFT_ARM, talkL, rise),
        rightArm: lerpArm(REST_RIGHT_ARM, talkR, rise),
        hipsOffsetX: Math.sin(gTime * 0.85) * 2.5 * rise,
        chestTiltDeg: (Math.sin(gTime * 1.05) * 1.4 + energy * 1.5) * rise,
        chestTwistX: Math.sin(gTime * 1.25) * 2.2 * rise,
        headTiltDeg: (Math.cos(gTime * 1.15) * 2.2 - energy * 1.0) * rise,
        headNodY: energy * 3.6 * rise,
        squashY: 1,
        fastMotion: false,
      };
    }

    case 'present': {
      // Classic open-palm two-hand host reveal ("Here's the thing!")
      const p = gestureWhipCurve(f, effFps, {damping: 14.5, stiffness: 210, mass: 0.7});
      const decay = options.fromTalkBase && !options.staticPose ? 1 - smoothstep(0.58, 0.88, t) : 1;
      const w = p * decay;
      const presentL: ArmPose = {handX: -144, handY: -194, elbowBend: -42, handRot: -56, handPose: 'open', shoulderLiftY: -7};
      const presentR: ArmPose = {handX: 152, handY: -214, elbowBend: 44, handRot: 54, handPose: 'open', shoulderLiftY: -9};
      const float = options.staticPose ? 0 : Math.sin(t * 3.4) * 4 * decay;
      return {
        ...base,
        leftArm: lerpArm(baseLeft, {...presentL, handY: presentL.handY + float}, w),
        rightArm: lerpArm(baseRight, {...presentR, handY: presentR.handY - float}, w),
        hipsOffsetX: 5 * w,
        chestTiltDeg: 4.5 * w,
        chestTwistX: 5 * w,
        headTiltDeg: -6.5 * w,
        headNodY: -2 * w,
        squashY: 1 + Math.max(-0.025, Math.min(0.03, (p - 1) * 0.18)) * decay,
        eyeStateOverride: options.fromTalkBase ? null : 'happy',
        mouthOverride: options.fromTalkBase ? null : 'smile',
        fastMotion: inWhipWindow,
        smearArm: inSmearWindow ? 'both' : 'none',
      };
    }

    case 'count': {
      // Confident 1-2-3 beat enumeration gesture — literally raises 1 -> 2 -> 3 fingers on the beats!
      const p = gestureWhipCurve(f, effFps, {damping: 15, stiffness: 220, mass: 0.68});
      const decay = options.fromTalkBase && !options.staticPose ? 1 - smoothstep(0.68, 0.95, t) : 1;
      const w = p * decay;
      // 3 crisp rhythmic down-beats at 0.24s (1), 0.56s (2), 0.88s (3)
      const beatPulse = (center: number) => Math.exp(-Math.pow((t - center) / 0.08, 2));
      const tap = options.staticPose ? 0.5 : beatPulse(0.24) + beatPulse(0.56) + beatPulse(0.88);
      const stepX = options.staticPose ? 0 : Math.min(24, Math.max(0, (t - 0.18) * 26));
      const fingerCountPose: HandPose = options.staticPose
        ? 'three'
        : t < 0.45
          ? 'one'
          : t < 0.77
            ? 'two'
            : 'three';

      const countR: ArmPose = {
        handX: 124 + stepX,
        handY: -232 + tap * 20,
        elbowBend: 38,
        handRot: 12 + tap * 8,
        handPose: fingerCountPose,
        shoulderLiftY: -8 + tap * 3,
      };
      const supportL: ArmPose = {
        handX: -94,
        handY: -154,
        elbowBend: -36,
        handRot: -62,
        handPose: 'open',
        shoulderLiftY: -2,
      };
      return {
        ...base,
        leftArm: lerpArm(baseLeft, supportL, Math.min(1, w)),
        rightArm: lerpArm(baseRight, countR, w),
        chestTiltDeg: 3.5 * w + tap * 2.2,
        chestTwistX: 6 * w,
        headTiltDeg: -4 * w,
        headNodY: tap * 7,
        squashY: 1,
        eyeStateOverride: options.fromTalkBase ? null : 'open',
        mouthOverride: options.fromTalkBase ? null : 'wide',
        fastMotion: inWhipWindow,
        smearArm: inSmearWindow ? 'right' : 'none',
      };
    }

    case 'leanIn': {
      // Curious conspiratorial storyteller lean ("Wait until you hear this...")
      const p = gestureWhipCurve(f, effFps, {damping: 15.5, stiffness: 195, mass: 0.74});
      const decay = options.fromTalkBase && !options.staticPose ? 1 - smoothstep(0.62, 0.92, t) : 1;
      const w = p * decay;
      const beckonR: ArmPose = {
        handX: 130,
        handY: -190 + (options.staticPose ? 0 : Math.sin(t * 4.5) * 6),
        elbowBend: 48,
        handRot: 56,
        handPose: 'open',
        shoulderLiftY: -4,
      };
      const tuckedL: ArmPose = {handX: -76, handY: -136, elbowBend: -42, handRot: -140, handPose: 'relaxed', shoulderLiftY: 2};
      return {
        ...base,
        leftArm: lerpArm(baseLeft, tuckedL, w),
        rightArm: lerpArm(baseRight, beckonR, w),
        hipsOffsetX: 14 * w,
        hipsOffsetY: 6 * w,
        hipsRotDeg: 3.5 * w,
        chestTiltDeg: 9.5 * w,
        chestTwistX: 10 * w,
        headTiltDeg: -10 * w,
        headNodY: 6 * w,
        squashY: 1 - 0.025 * Math.min(1, w),
        eyeStateOverride: options.fromTalkBase ? null : 'skeptical',
        mouthOverride: options.fromTalkBase ? null : 'closed',
        fastMotion: false,
      };
    }

    case 'laugh': {
      // Genuine warm shoulder chuckle + tilted head + happy eyes (smooth, zero jelly wobble!)
      const p = gestureWhipCurve(f, effFps, {damping: 15, stiffness: 205, mass: 0.7});
      const chuckle = options.staticPose ? 0.5 : Math.sin(t * 24) * Math.exp(-Math.max(0, t - 0.2) * 1.1);
      const bellyL: ArmPose = {
        handX: -28,
        handY: -146 + chuckle * 5,
        elbowBend: -52,
        handRot: 82,
        handPose: 'open',
        shoulderLiftY: -6 + chuckle * 4,
      };
      const cheerR: ArmPose = {
        handX: 124,
        handY: -204 + chuckle * 8,
        elbowBend: 42,
        handRot: 42 + chuckle * 6,
        handPose: 'open',
        shoulderLiftY: -8 + chuckle * 4,
      };
      return {
        ...base,
        leftArm: lerpArm(baseLeft, bellyL, p),
        rightArm: lerpArm(baseRight, cheerR, p),
        hipsOffsetX: -8 * p,
        hipsOffsetY: chuckle * 3.5,
        chestTiltDeg: -7.5 * p + chuckle * 1.6,
        headTiltDeg: -9 * p - chuckle * 2.5,
        headNodY: -4 * p + chuckle * 4,
        squashY: 1 + chuckle * 0.02,
        eyeStateOverride: 'happy',
        mouthOverride: options.fromTalkBase ? null : 'bigD',
        fastMotion: inWhipWindow,
      };
    }

    case 'idea': {
      // Crisp "Aha!" eureka lift — right hand pops skyward with bright expression
      const p = gestureWhipCurve(f, effFps, {damping: 14, stiffness: 235, mass: 0.65});
      const decay = options.fromTalkBase && !options.staticPose ? 1 - smoothstep(0.55, 0.85, t) : 1;
      const w = p * decay;
      const eurekaR: ArmPose = {handX: 118, handY: -292, elbowBend: 30, handRot: 8, handPose: 'one', shoulderLiftY: -13};
      const poisedL: ArmPose = {handX: -88, handY: -142, elbowBend: -36, handRot: -142, handPose: 'relaxed', shoulderLiftY: 0};
      return {
        ...base,
        leftArm: lerpArm(baseLeft, poisedL, Math.min(1, w)),
        rightArm: lerpArm(baseRight, eurekaR, w),
        hipsOffsetX: -4 * w,
        chestTiltDeg: -4 * w,
        headTiltDeg: 8 * w,
        headNodY: -7 * w,
        squashY: 1 + Math.max(-0.025, Math.min(0.04, (p - 1) * 0.22)) * decay,
        eyeStateOverride: options.fromTalkBase ? null : 'open',
        mouthOverride: options.fromTalkBase ? null : 'wide',
        fastMotion: inWhipWindow,
        smearArm: inSmearWindow ? 'right' : 'none',
      };
    }

    case 'wave': {
      // Controlled whip + 3 decaying forearm cycles in 0.9s, cleanly angled outward away from head
      const p = gestureWhipCurve(f, effFps, {damping: 14, stiffness: 215, mass: 0.68});
      const shoulderLiftY = -14 * Math.max(-0.15, Math.min(1.12, p));
      const elbowTarget = {x: 132, y: -234};
      const forearmLen = 82;

      const waveStartSec = 0.2;
      const waveElapsed = Math.max(0, t - waveStartSec);
      const decay = options.staticPose ? 0.5 : Math.exp(-(waveElapsed / 0.9) * 0.72);
      const rampIn = Math.min(1, waveElapsed / 0.07);
      const oscDeg = options.staticPose
        ? 22
        : t >= waveStartSec
          ? 30 * Math.sin((2 * Math.PI * 3 * waveElapsed) / 0.9) * decay * rampIn
          : 0;

      const forearmAngleRad = ((16 + oscDeg) * Math.PI) / 180;
      const raisedHandX = elbowTarget.x + Math.sin(forearmAngleRad) * forearmLen;
      const raisedHandY = elbowTarget.y - Math.cos(forearmAngleRad) * forearmLen;

      const raisedRight: ArmPose = {
        handX: raisedHandX,
        handY: raisedHandY,
        elbowBend: 24,
        handRot: 16 + oscDeg * 0.9,
        handPose: 'open',
        shoulderLiftY,
      };
      const rightBlended = lerpArm(REST_RIGHT_ARM, raisedRight, p);
      if (t >= waveStartSec || options.staticPose) {
        rightBlended.explicitElbow = elbowTarget;
      }

      const hipLeft: ArmPose = {handX: -82, handY: -124, elbowBend: -36, handRot: -145, handPose: 'relaxed', shoulderLiftY: 3};
      const squash = t < 0.1 ? 1 - 0.04 * (t / 0.1) : 1 + Math.max(-0.04, Math.min(0.05, (p - 1) * 0.22));
      return {
        ...base,
        leftArm: lerpArm(REST_LEFT_ARM, hipLeft, Math.max(0, Math.min(1.08, p))),
        rightArm: rightBlended,
        hipsOffsetX: -10 * Math.max(0, Math.min(1.05, p)),
        hipsRotDeg: -2.5 * p,
        chestTiltDeg: -7.5 * p - oscDeg * 0.06,
        headTiltDeg: 9 * p + oscDeg * 0.1,
        squashY: squash,
        eyeStateOverride: 'happy',
        mouthOverride: 'smile',
        fastMotion: inWhipWindow,
        smearArm: inSmearWindow ? 'right' : 'none',
      };
    }

    case 'point': {
      const p = gestureWhipCurve(f, effFps, {damping: 14.5, stiffness: 225, mass: 0.68});
      const pointRight: ArmPose = {handX: 168, handY: -244, elbowBend: 14, handRot: 76, handPose: 'point', shoulderLiftY: -9};
      const backLeft: ArmPose = {handX: -104, handY: -116, elbowBend: -26, handRot: -152, handPose: 'relaxed', shoulderLiftY: 3};
      return {
        ...base,
        leftArm: lerpArm(REST_LEFT_ARM, backLeft, p),
        rightArm: lerpArm(REST_RIGHT_ARM, pointRight, p),
        hipsOffsetX: 12 * p,
        hipsRotDeg: 3 * p,
        chestTiltDeg: 6.5 * p,
        chestTwistX: 9 * p,
        headTiltDeg: -5 * p,
        squashY: t < 0.1 ? 0.96 : 1 + Math.max(-0.03, Math.min(0.04, (p - 1) * 0.2)),
        eyeStateOverride: 'smirk',
        mouthOverride: 'small',
        fastMotion: inWhipWindow,
        smearArm: inSmearWindow ? 'right' : 'none',
      };
    }

    case 'shrug': {
      const p = gestureWhipCurve(f, effFps, {damping: 15, stiffness: 210, mass: 0.7});
      const shrugL: ArmPose = {handX: -136, handY: -206, elbowBend: -50, handRot: -44, handPose: 'open', shoulderLiftY: -16};
      const shrugR: ArmPose = {handX: 136, handY: -206, elbowBend: 50, handRot: 44, handPose: 'open', shoulderLiftY: -16};
      return {
        ...base,
        leftArm: lerpArm(REST_LEFT_ARM, shrugL, p),
        rightArm: lerpArm(REST_RIGHT_ARM, shrugR, p),
        hipsOffsetY: -4 * p,
        chestTiltDeg: 2.5 * p,
        headTiltDeg: -11 * p,
        headNodY: 6 * p,
        squashY: 1 - 0.04 * Math.max(0, Math.min(1, p)),
        eyeStateOverride: 'skeptical',
        mouthOverride: 'wide',
        fastMotion: inWhipWindow,
        smearArm: inSmearWindow ? 'both' : 'none',
      };
    }

    case 'celebrate': {
      // Crisp single athletic hop + clean damped landing (NO endless rubbery mini-bouncing!)
      const p = gestureWhipCurve(f, effFps, {damping: 14, stiffness: 220, mass: 0.68});
      let jumpY = 0;
      let squashY = 1;
      if (options.staticPose) {
        jumpY = 52;
        squashY = 1.06;
      } else if (t < 0.12) {
        squashY = 1 - 0.09 * Math.sin((t / 0.12) * Math.PI * 0.5);
      } else if (t < 0.52) {
        const u = (t - 0.12) / 0.4;
        jumpY = 4 * u * (1 - u) * 74;
        squashY = 1 + 0.09 * Math.abs(1 - 2 * u);
      } else if (t < 0.72) {
        const u = (t - 0.52) / 0.2;
        squashY = 1 - 0.1 * Math.sin(u * Math.PI) * (1 - u * 0.5);
      }
      const upL: ArmPose = {handX: -128, handY: -318, elbowBend: -28, handRot: -22, handPose: 'open', shoulderLiftY: -14};
      const upR: ArmPose = {handX: 128, handY: -318, elbowBend: 28, handRot: 22, handPose: 'open', shoulderLiftY: -14};
      return {
        ...base,
        leftArm: lerpArm(REST_LEFT_ARM, upL, p),
        rightArm: lerpArm(REST_RIGHT_ARM, upR, p),
        jumpY,
        squashY,
        chestTiltDeg: Math.sin(t * 4.2) * 2.0,
        headTiltDeg: -Math.sin(t * 4.2) * 2.5,
        eyeStateOverride: 'happy',
        mouthOverride: 'bigD',
        fastMotion: !options.staticPose && t >= 0.1 && t <= 0.28,
        smearArm: inSmearWindow ? 'both' : 'none',
      };
    }

    case 'shock': {
      const p = gestureWhipCurve(f, effFps, {damping: 14, stiffness: 245, mass: 0.62});
      const hopBack = options.staticPose
        ? 22
        : t >= 0.1 && t <= 0.4
          ? Math.sin(((t - 0.1) / 0.3) * Math.PI) * 38
          : 0;
      const squashY = options.staticPose
        ? 0.93
        : t < 0.1
          ? 0.95
          : t < 0.22
            ? 1.09
            : t < 0.48
              ? 0.9 + 0.08 * ((t - 0.22) / 0.26)
              : 0.98;
      const jitterX = !options.staticPose && t >= 0.14 && t <= 0.36 ? Math.sin(t * 75) * 3.5 : 0;
      const shockL: ArmPose = {handX: -162, handY: -246, elbowBend: -20, handRot: -52, handPose: 'open', shoulderLiftY: -14};
      const shockR: ArmPose = {handX: 162, handY: -246, elbowBend: 20, handRot: 52, handPose: 'open', shoulderLiftY: -14};
      return {
        ...base,
        leftArm: lerpArm(REST_LEFT_ARM, shockL, p),
        rightArm: lerpArm(REST_RIGHT_ARM, shockR, p),
        hipsOffsetX: -28 * Math.min(1.12, p) + jitterX,
        hipsRotDeg: -4 * p,
        chestTiltDeg: -10 * Math.min(1.1, p),
        jumpY: hopBack,
        squashY,
        headTiltDeg: 7 * Math.min(1.05, p),
        eyeStateOverride: 'shock',
        mouthOverride: 'shockO',
        fastMotion: !options.staticPose && t >= 0.1 && t <= 0.26,
        smearArm: inSmearWindow ? 'both' : 'none',
      };
    }

    case 'think': {
      const p = gestureWhipCurve(f, effFps, {damping: 16, stiffness: 200, mass: 0.72});
      const chinRight: ArmPose = {handX: 28, handY: -222, elbowBend: 58, handRot: -24, handPose: 'relaxed', shoulderLiftY: -5};
      const crossedLeft: ArmPose = {handX: 16, handY: -152, elbowBend: -44, handRot: 86, handPose: 'relaxed', shoulderLiftY: 2};
      return {
        ...base,
        leftArm: lerpArm(REST_LEFT_ARM, crossedLeft, p),
        rightArm: lerpArm(REST_RIGHT_ARM, chinRight, p),
        chestTiltDeg: -4.5 * p,
        headTiltDeg: 10 * p + (options.staticPose ? 0 : Math.sin(t * 1.8) * 1.5),
        headNodY: 3.5 * p,
        squashY: 1,
        eyeStateOverride: 'skeptical',
        mouthOverride: 'closed',
        fastMotion: inWhipWindow,
      };
    }

    case 'walk': {
      const wt = options.staticPose ? 0.067 : t;
      const cycleSec = WALK_STEP_SEC * 2;
      const phaseRad = (wt / cycleSec) * 2 * Math.PI;
      const stride = Math.cos(phaseRad);
      const bobY = -6.5 * Math.sin(2 * phaseRad);

      const leftArm: ArmPose = {
        handX: -72 + stride * 44,
        handY: -120 - Math.max(0, stride) * 18,
        elbowBend: -20 + stride * 12,
        handRot: -162 - stride * 26,
        handPose: 'relaxed',
        shoulderLiftY: -stride * 3,
      };
      const rightArm: ArmPose = {
        handX: 72 - stride * 44,
        handY: -120 - Math.max(0, -stride) * 18,
        elbowBend: 20 + stride * 12,
        handRot: 162 + stride * 26,
        handPose: 'relaxed',
        shoulderLiftY: stride * 3,
      };

      const walkWorldX = options.staticPose ? 0 : (wt - 0.68) * WALK_SPEED_UNITS_PER_SEC;

      return {
        ...base,
        leftArm,
        rightArm,
        hipsOffsetX: walkWorldX,
        hipsOffsetY: -bobY,
        hipsRotDeg: -stride * 3.2,
        chestTiltDeg: 5 + stride * 3.0,
        chestTwistX: -stride * 5.5,
        jumpY: 0,
        squashY: 1,
        headTiltDeg: -stride * 3.0,
        headNodY: -bobY * 0.35,
        walkTimeSec: wt,
        walkWorldX,
        eyeStateOverride: 'open',
        mouthOverride: 'smile',
        fastMotion: false,
      };
    }

    case 'facepalm': {
      const p = gestureWhipCurve(f, effFps, {damping: 15, stiffness: 215, mass: 0.7});
      const palmRight: ArmPose = {handX: 12, handY: -278, elbowBend: 62, handRot: -16, handPose: 'open', shoulderLiftY: -10};
      const droopLeft: ArmPose = {handX: -90, handY: -92, elbowBend: -14, handRot: -166, handPose: 'relaxed', shoulderLiftY: 5};
      const shake = !options.staticPose && t >= 0.4 ? Math.sin((t - 0.4) * 14) * 3.5 : 0;
      return {
        ...base,
        leftArm: lerpArm(REST_LEFT_ARM, droopLeft, p),
        rightArm: lerpArm(REST_RIGHT_ARM, palmRight, p),
        chestTiltDeg: -5 * p,
        headTiltDeg: -10 * p + shake,
        headNodY: 8 * p,
        squashY: 1 - 0.03 * Math.min(1, p),
        eyeStateOverride: 'smirk',
        mouthOverride: 'closed',
        fastMotion: inWhipWindow,
        smearArm: inSmearWindow ? 'right' : 'none',
      };
    }

    case 'nod': {
      const p = gestureWhipCurve(f, effFps, {damping: 16, stiffness: 220, mass: 0.68});
      const decay = options.staticPose ? 1 : Math.exp(-Math.max(0, t - 0.14) * 4.2);
      const liftR: ArmPose = {handX: 118, handY: -178, elbowBend: 38, handRot: 58, handPose: 'open', shoulderLiftY: -4};
      return {
        ...base,
        rightArm: lerpArm(baseRight, liftR, Math.min(1, p) * decay),
        headNodY: 14 * p * decay,
        headTiltDeg: 6 * p * decay,
        chestTiltDeg: 3 * p * decay,
        squashY: 1,
        fastMotion: false,
      };
    }

    case 'emphasize': {
      const p = gestureWhipCurve(f, effFps, {damping: 14.5, stiffness: 230, mass: 0.66});
      const decay = options.staticPose ? 1 : 1 - smoothstep(0.42, 0.74, t);
      const punchRight: ArmPose = {handX: 158, handY: -236, elbowBend: 28, handRot: 70, handPose: 'point', shoulderLiftY: -10};
      const counterLeft: ArmPose = {handX: -116, handY: -156, elbowBend: -36, handRot: -64, handPose: 'open', shoulderLiftY: -2};
      return {
        ...base,
        leftArm: lerpArm(baseLeft, counterLeft, Math.min(1, p) * decay),
        rightArm: lerpArm(baseRight, punchRight, p * decay),
        hipsOffsetX: 6 * p * decay,
        chestTiltDeg: 6 * p * decay,
        chestTwistX: 6 * p * decay,
        headNodY: 5 * p * decay,
        squashY: 1 + Math.max(-0.03, Math.min(0.04, (p - 1) * 0.2)) * decay,
        fastMotion: inWhipWindow,
        smearArm: inSmearWindow ? 'right' : 'none',
      };
    }
  }
}

/**
 * Clean, single-beat squash-stretch pop-in (NO jelly/rubbery multi-bounce!).
 */
export function computePopIn(
  localFrame: number,
  fps: number,
): {scaleX: number; scaleY: number; whiteFlashOpacity: number; cameraPunchScale: number} {
  if (localFrame < 0) {
    return {scaleX: 0, scaleY: 0, whiteFlashOpacity: 0, cameraPunchScale: 1};
  }
  const t = localFrame / fps;
  const s = spring({
    frame: localFrame,
    fps,
    config: {damping: 15, stiffness: 260, mass: 0.62},
  });
  const squashPulse = Math.exp(-t * 14) * Math.sin(t * 22) * 0.08;
  const scaleY = Math.max(0.01, s * (1 + squashPulse));
  const scaleX = Math.max(0.01, s / (1 + squashPulse * 0.85));

  const whiteFlashOpacity = localFrame === 0 ? 0.78 : localFrame === 1 && fps >= 50 ? 0.35 : 0;
  const punchDur = Math.max(2, Math.round(fps * 0.1));
  const cameraPunchScale =
    localFrame >= 0 && localFrame <= punchDur
      ? 1 + 0.045 * Math.sin((localFrame / punchDur) * Math.PI)
      : 1;

  return {scaleX, scaleY, whiteFlashOpacity, cameraPunchScale};
}

/**
 * Alive conversational Emphasis Director:
 * - Uses organic 'talk' posture as the lively speaking baseline (never dead idle!)
 * - Cycles naturally through expressive host gestures ('present', 'emphasize', 'count', 'idea', 'nod')
 *   with smooth ease-out back to 'talk' so there are ZERO hard 1-frame hand snaps!
 */
export function computeEmphasisDirector(params: {
  frame: number;
  fps: number;
  speechStartFrame: number;
  words: WordTimestamp[];
  emphasisWords: string[];
}): {gesture: GestureName; localFrame: number; boost: number} {
  const {frame, fps, speechStartFrame, words, emphasisWords} = params;
  const relFrame = frame - speechStartFrame;
  if (relFrame < 0) {
    return {gesture: 'idle', localFrame: 0, boost: 0};
  }
  if (!words.length || !emphasisWords.length) {
    return {gesture: 'talk', localFrame: relFrame, boost: 0};
  }

  const normalizedSet = emphasisWords.map((w) => w.toLowerCase().replace(/[^a-z0-9]/g, ''));
  const preLead = Math.round(fps * 0.08);
  const windowLen = Math.round(fps * 0.82);
  const palette: GestureName[] = ['present', 'emphasize', 'count', 'idea', 'nod'];
  let matchCount = 0;
  let active: {gesture: GestureName; localFrame: number; boost: number} = {
    gesture: 'talk',
    localFrame: relFrame,
    boost: 0,
  };

  for (const w of words) {
    const clean = w.word.toLowerCase().replace(/[^a-z0-9]/g, '');
    if (!normalizedSet.includes(clean)) continue;
    const startF = Math.round(w.start * fps);
    const localF = relFrame - startF;
    if (localF >= -preLead && localF <= windowLen) {
      const gesture = palette[matchCount % palette.length];
      const boost = Math.max(0, 1 - Math.abs(localF - Math.round(fps * 0.1)) / Math.round(fps * 0.34));
      active = {gesture, localFrame: localF + preLead, boost};
    }
    matchCount++;
  }

  return active;
}
