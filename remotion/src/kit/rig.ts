import {spring} from 'remotion';
import {
  evaluateGesture,
  GestureName,
  GesturePose,
  HandPose,
  WALK_SPEED_UNITS_PER_SEC,
  WALK_STEP_SEC,
} from './gestures';
import {AudioData} from '@remotion/media-utils';
import {
  EmotionPreset,
  EyeState,
  FacePose,
  LookEvent,
  MouthCue,
  MouthShape,
  resolveFacePose,
  WordTimestamp,
} from './face';

export interface Vec2 {
  x: number;
  y: number;
}

export interface NoodleArmGeometry {
  shoulder: Vec2;
  control: Vec2;
  hand: Vec2;
  handRot: number;
  handPose: HandPose;
  pathD: string;
  smearPathD: string | null;
}

export interface IKLegGeometry {
  hip: Vec2;
  knee: Vec2;
  ankle: Vec2;
  footRotDeg: number;
  planted: boolean;
  /** Boot facing direction (+1 = facing right for walk, -1 = facing left for natural standing L foot) */
  facingDir: 1 | -1;
}

export interface ScarfSegment {
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  angleDeg: number;
  width: number;
}

export interface ComputedRig {
  rootSwayDeg: number;
  rootOffsetX: number;
  rootJumpY: number;
  hipsOffsetY: number;
  hipsRotDeg: number;
  scaleX: number;
  scaleY: number;
  shadowScale: number;
  shadowOpacity: number;
  torsoTiltDeg: number;
  chestTwistX: number;
  torsoOffsetY: number;
  shoulderBreathY: number;
  breathScaleY: number;
  breathScaleX: number;
  headTiltDeg: number;
  headNodY: number;
  headTurnX: number;
  jawSquash: number;
  hairLagOffsetX: number;
  collarLagDeg: number;
  pomLagOffsetX: number;
  pomLagOffsetY: number;
  leftArm: NoodleArmGeometry;
  rightArm: NoodleArmGeometry;
  leftLeg: IKLegGeometry;
  rightLeg: IKLegGeometry;
  legStride: number;
  dustPuff: {active: boolean; ageSec: number; x: number};
  scarfSegments: ScarfSegment[];
  face: FacePose;
  motionBlurShutter: number;
}

export interface RigInput {
  frame: number;
  fps: number;
  gesture: GestureName;
  gestureStartFrame?: number;
  enterFrame?: number;
  staticPose?: boolean;
  emotion?: EmotionPreset;
  lipsyncCues?: MouthCue[] | null;
  eyeStateOverride?: EyeState | null;
  mouthOverride?: MouthShape | null;
  audioData?: AudioData | null;
  audioFrame?: number;
  words?: WordTimestamp[];
  emphasisWords?: string[];
  speechStartFrame?: number;
  emphasisBoost?: number;
  lookEvents?: LookEvent[];
}

/**
 * Calm, grounded weight shift (+-1.8 deg on a natural 1.6s cycle — zero bobblehead bounce!).
 */
function idleSwayAt(frame: number, fps: number, staticPose: boolean): number {
  if (staticPose) return 0;
  const t = frame / fps;
  return 1.8 * Math.sin((2 * Math.PI * t) / 1.6);
}

function bodyKinematicsAt(
  f: number,
  fps: number,
  gesture: GestureName,
  gestureStartFrame: number,
  staticPose: boolean,
  speechEnergy = 0,
  fromTalkBase = false,
): {
  swayDeg: number;
  chestTiltDeg: number;
  offsetX: number;
  jumpY: number;
  gesturePose: GesturePose;
} {
  const localF = f - gestureStartFrame;
  const gPose = evaluateGesture(gesture, localF, fps, {
    staticPose,
    speechEnergy,
    globalTimeSec: f / fps,
    fromTalkBase,
  });
  const swayDeg = idleSwayAt(f, fps, staticPose);
  return {
    swayDeg,
    chestTiltDeg: gPose.chestTiltDeg,
    offsetX: gPose.hipsOffsetX,
    jumpY: gPose.jumpY,
    gesturePose: gPose,
  };
}

/**
 * Analytical 2-bone IK solver with clean human-proportioned thigh & shin.
 * kneeDir = +1 bends knee forward (+X).
 */
function solve2BoneIK(hip: Vec2, ankle: Vec2, L1: number, L2: number, kneeDir: number): Vec2 {
  const dx = ankle.x - hip.x;
  const dy = ankle.y - hip.y;
  const dist = Math.max(8, Math.min(L1 + L2 - 0.8, Math.hypot(dx, dy)));
  const a = (L1 * L1 - L2 * L2 + dist * dist) / (2 * dist);
  const h = Math.sqrt(Math.max(0, L1 * L1 - a * a));
  const mx = hip.x + (a * dx) / dist;
  const my = hip.y + (a * dy) / dist;
  const px = (-dy / dist) * kneeDir;
  const py = (dx / dist) * kneeDir;
  return {x: mx + h * px, y: my + h * py};
}

/**
 * Proper masculine sculpted legs:
 * - Hip height y = -94, thigh = 45, shin = 45 (natural proportions below knee-length robe hem at y = -68!)
 * - Standing: athletic, grounded straight stance (NO bow-legged outward bend!)
 * - Walking: BOTH boots face forward (+1), BOTH knees bend forward (+1), planted foot stays 100% locked
 *   in world X (0.0000 sliding!) across the entire 60fps contact stance phase!
 */
function computeIKLegs(
  gPose: GesturePose,
  hipsY: number,
  swayDeg: number,
): {
  leftLeg: IKLegGeometry;
  rightLeg: IKLegGeometry;
  dustPuff: {active: boolean; ageSec: number; x: number};
} {
  const thighLen = 45;
  const shinLen = 45;
  const hipBaseY = -92 + hipsY;

  if (gPose.walkTimeSec >= 0) {
    const wt = gPose.walkTimeSec;
    const cycleSec = WALK_STEP_SEC * 2;
    const v = WALK_SPEED_UNITS_PER_SEC; // rig units/sec
    const halfSpan = v * (WALK_STEP_SEC * 0.5); // foot plants +halfSpan ahead, pushes off -halfSpan behind

    const solveWalkFoot = (phaseShiftSec: number): {foot: Vec2; rot: number; planted: boolean} => {
      const cycT = ((wt + phaseShiftSec) % cycleSec + cycleSec) % cycleSec;
      if (cycT < WALK_STEP_SEC) {
        // STANCE PHASE: worldX = hipsX(t) + localX(t) = CONST -> ZERO FOOT SLIDING at 60fps!
        const u = cycT / WALK_STEP_SEC; // 0..1
        const localX = halfSpan - cycT * v;
        // Subtle natural heel-strike -> flat -> toe push-off roll
        const rot = u < 0.2 ? -10 * (1 - u / 0.2) : u > 0.78 ? 14 * ((u - 0.78) / 0.22) : 0;
        return {foot: {x: localX, y: -11}, rot, planted: true};
      }
      // SWING PHASE: smooth knee-lifted stride forward
      const u = (cycT - WALK_STEP_SEC) / WALK_STEP_SEC; // 0..1
      const easedU = u * u * (3 - 2 * u); // smoothstep forward swing
      const localX = -halfSpan + easedU * (halfSpan * 2);
      const liftY = Math.sin(u * Math.PI) * 24;
      const rot = 12 * (1 - u) - 10 * u;
      return {foot: {x: localX, y: -11 - liftY}, rot, planted: false};
    };

    const rFoot = solveWalkFoot(0);
    const lFoot = solveWalkFoot(WALK_STEP_SEC);

    const lHip: Vec2 = {x: -10, y: hipBaseY};
    const rHip: Vec2 = {x: 10, y: hipBaseY};

    // BOTH knees bend forward (+1) in walk direction!
    const lKnee = solve2BoneIK(lHip, lFoot.foot, thighLen, shinLen, 1);
    const rKnee = solve2BoneIK(rHip, rFoot.foot, thighLen, shinLen, 1);

    const stepAgeSec = ((wt % WALK_STEP_SEC) + WALK_STEP_SEC) % WALK_STEP_SEC;
    const dustPuff = {
      active: stepAgeSec <= 0.11,
      ageSec: stepAgeSec,
      x: halfSpan - stepAgeSec * v,
    };

    return {
      leftLeg: {
        hip: lHip,
        knee: lKnee,
        ankle: lFoot.foot,
        footRotDeg: lFoot.rot,
        planted: lFoot.planted,
        facingDir: 1, // BOTH boots point forward during walk!
      },
      rightLeg: {
        hip: rHip,
        knee: rKnee,
        ankle: rFoot.foot,
        footRotDeg: rFoot.rot,
        planted: rFoot.planted,
        facingDir: 1,
      },
      dustPuff,
    };
  }

  // Grounded / jumping stance: clean athletic straight stance (ZERO bow-legged curve!)
  const shiftX = swayDeg * 0.6;
  const lHip: Vec2 = {x: -24 + shiftX * 0.3, y: hipBaseY};
  const rHip: Vec2 = {x: 24 + shiftX * 0.3, y: hipBaseY};
  const airborne = gPose.jumpY > 8;
  const footLift = airborne ? 10 : 0;
  const lAnkle: Vec2 = {x: -28, y: -11 - footLift};
  const rAnkle: Vec2 = {x: 28, y: -11 - footLift};

  // Nearly straight natural standing knees (only subtle forward bend when crouching or airborne!)
  const standBend = airborne ? 12 : Math.max(0, (1 - gPose.squashY) * 90);
  const lKnee: Vec2 = {
    x: (lHip.x + lAnkle.x) * 0.5 - standBend * 0.35,
    y: (lHip.y + lAnkle.y) * 0.5 + 2,
  };
  const rKnee: Vec2 = {
    x: (rHip.x + rAnkle.x) * 0.5 + standBend * 0.35,
    y: (rHip.y + rAnkle.y) * 0.5 + 2,
  };

  return {
    leftLeg: {
      hip: lHip,
      knee: lKnee,
      ankle: lAnkle,
      footRotDeg: airborne ? 10 : 0,
      planted: !airborne,
      facingDir: -1,
    },
    rightLeg: {
      hip: rHip,
      knee: rKnee,
      ankle: rAnkle,
      footRotDeg: airborne ? -10 : 0,
      planted: !airborne,
      facingDir: 1,
    },
    dustPuff: {active: false, ageSec: 0, x: 0},
  };
}

function buildNoodleArm(
  shoulder: Vec2,
  hand: Vec2,
  bendAmount: number,
  handRot: number,
  handPose: HandPose,
  explicitElbow?: Vec2,
  prevHand?: Vec2,
  showSmear?: boolean,
): NoodleArmGeometry {
  let cx: number;
  let cy: number;
  if (explicitElbow) {
    cx = 2 * explicitElbow.x - 0.5 * (shoulder.x + hand.x);
    cy = 2 * explicitElbow.y - 0.5 * (shoulder.y + hand.y);
  } else {
    const mx = (shoulder.x + hand.x) * 0.5;
    const my = (shoulder.y + hand.y) * 0.5;
    const dx = hand.x - shoulder.x;
    const dy = hand.y - shoulder.y;
    const len = Math.max(1, Math.hypot(dx, dy));
    const nx = -dy / len;
    const ny = dx / len;
    cx = mx + nx * bendAmount;
    cy = my + ny * bendAmount + 12;
  }

  let smearPathD: string | null = null;
  if (showSmear && prevHand) {
    const moveDist = Math.hypot(hand.x - prevHand.x, hand.y - prevHand.y);
    if (moveDist > 6) {
      const midX = (prevHand.x + hand.x) * 0.5 + (cx - shoulder.x) * 0.14;
      const midY = (prevHand.y + hand.y) * 0.5 + (cy - shoulder.y) * 0.14;
      smearPathD = `M ${shoulder.x.toFixed(1)} ${shoulder.y.toFixed(1)} Q ${cx.toFixed(1)} ${cy.toFixed(1)} ${hand.x.toFixed(1)} ${hand.y.toFixed(1)} Q ${midX.toFixed(1)} ${midY.toFixed(1)} ${prevHand.x.toFixed(1)} ${prevHand.y.toFixed(1)} Z`;
    }
  }

  return {
    shoulder,
    control: {x: cx, y: cy},
    hand,
    handRot,
    handPose,
    pathD: `M ${shoulder.x.toFixed(1)} ${shoulder.y.toFixed(1)} Q ${cx.toFixed(1)} ${cy.toFixed(1)} ${hand.x.toFixed(1)} ${hand.y.toFixed(1)}`,
    smearPathD,
  };
}

/**
 * 5-segment trailing waist sash — FPS-normalized delays (0.13s..0.53s -> 4-8f@30 / 8-16f@60),
 * strictly trails behind outside the right hip and NEVER crosses the torso!
 */
function computeTrailingSash(
  frame: number,
  fps: number,
  gesture: GestureName,
  gestureStartFrame: number,
  staticPose: boolean,
  anchor: Vec2,
): ScarfSegment[] {
  const segLen = 21;
  const baseWidth = 22;
  const segments: ScarfSegment[] = [];
  const scaleF = fps / 30;

  let curX = anchor.x;
  let curY = anchor.y;

  for (let i = 0; i < 5; i++) {
    const lagFrames = Math.round((4 + i * 3) * scaleF); // 4,7,10,13,16 @30fps -> 8,14,20,26,32 @60fps
    const sampleF = frame - lagFrames;
    const prevSampleF = sampleF - Math.round(2 * scaleF);

    const kin = bodyKinematicsAt(sampleF, fps, gesture, gestureStartFrame, staticPose);
    const prevKin = bodyKinematicsAt(prevSampleF, fps, gesture, gestureStartFrame, staticPose);

    const bodyAngle = kin.swayDeg + kin.chestTiltDeg;
    const prevAngle = prevKin.swayDeg + prevKin.chestTiltDeg;
    const angularVel = bodyAngle - prevAngle;
    const horizVel = kin.offsetX - prevKin.offsetX;
    const vertVel = kin.jumpY - prevKin.jumpY;

    const chainGain = 1 + i * 0.34;
    const swing =
      -bodyAngle * 1.5 * chainGain - angularVel * 2.4 * chainGain - horizVel * 0.8 * chainGain;

    const t = frame / fps;
    const tipWiggle = staticPose
      ? 4 * (i + 1)
      : (3.2 + i * 2.4) * Math.sin(2 * Math.PI * 1.15 * t - i * 0.78);

    const airFlare = Math.min(28, Math.max(-16, vertVel * 1.1)) * (0.4 + i * 0.14);

    const restAngleDeg = 30 + i * 4;
    const totalAngleDeg = Math.max(16, Math.min(84, restAngleDeg + swing + tipWiggle + airFlare));
    const rad = (totalAngleDeg * Math.PI) / 180;

    const nextX = curX + Math.sin(rad) * segLen;
    const nextY = curY + Math.cos(rad) * segLen;

    segments.push({
      x1: curX,
      y1: curY,
      x2: nextX,
      y2: nextY,
      angleDeg: totalAngleDeg,
      width: baseWidth - i * 1.2,
    });

    curX = nextX;
    curY = nextY;
  }

  return segments;
}

export function computeRig(input: RigInput): ComputedRig {
  const {
    frame,
    fps,
    gesture,
    gestureStartFrame = 0,
    enterFrame,
    staticPose = false,
    emotion,
    lipsyncCues = null,
    eyeStateOverride = null,
    mouthOverride = null,
    audioData = null,
    audioFrame = -1,
    words = [],
    emphasisWords = [],
    speechStartFrame = 0,
    emphasisBoost = 0,
    lookEvents = [],
  } = input;

  const t = frame / fps;
  const scaleF = fps / 30;
  const isSpeakingContext = Boolean((audioData || (lipsyncCues && lipsyncCues.length > 0)) && audioFrame >= 0);

  // Resolve face FIRST so live speechEnergy can organically drive conversational hands, brows & head phrasing!
  const prelimGesture = evaluateGesture(gesture, frame - gestureStartFrame, fps, {
    staticPose,
    globalTimeSec: t,
    fromTalkBase: isSpeakingContext,
  });

  const face = resolveFacePose({
    frame,
    fps,
    emotion,
    lipsyncCues,
    eyeStateOverride: eyeStateOverride ?? (emotion ? null : prelimGesture.eyeStateOverride),
    mouthOverride: mouthOverride ?? prelimGesture.mouthOverride,
    audioData,
    audioFrame,
    words,
    emphasisWords,
    speechStartFrame,
    emphasisBoost,
    lookEvents,
    forceNoBlink: staticPose,
  });

  const curKin = bodyKinematicsAt(
    frame,
    fps,
    gesture,
    gestureStartFrame,
    staticPose,
    face.speechEnergy,
    isSpeakingContext,
  );
  const gPose = curKin.gesturePose;

  // Calm, natural breathing in shoulders (~0.55 Hz, zero bounce!)
  const breathWave = staticPose ? 0 : Math.sin(2 * Math.PI * 0.55 * t);
  const breathScaleY = 1 + 0.01 * breathWave;
  const breathScaleX = 1 / breathScaleY;
  const shoulderBreathY = -2.6 * breathWave;

  // Spring squash-and-stretch (damping: 11, stiffness: 190) on pose swaps, entrances & emphasis beats!
  let springSquashY = 1;
  if (!staticPose) {
    const swapAge = frame - gestureStartFrame;
    if (swapAge >= 0 && swapAge < Math.round(fps * 0.45) && gesture !== 'idle') {
      const s = spring({frame: swapAge, fps, config: {damping: 11, stiffness: 190}});
      // Subtle anticipation dip -> stretch overshoot -> settle to 1.0 (volume-preserving!)
      springSquashY *= 0.94 + 0.06 * s;
    }
    if (enterFrame !== undefined) {
      const entAge = frame - enterFrame;
      if (entAge >= 0 && entAge < Math.round(fps * 0.5)) {
        const es = spring({frame: entAge, fps, config: {damping: 11, stiffness: 190}});
        springSquashY *= 0.9 + 0.1 * es;
      }
    }
    if (emphasisBoost > 0.05) {
      springSquashY *= 1 + Math.min(0.045, emphasisBoost * 0.04);
    }
  }

  const scaleY = gPose.squashY * springSquashY;
  const scaleX = 1 / scaleY;

  // Calm head counter-tilt (~0.13s lag) + eye-led head turn + emotion head tilt + subtle speech phrasing nod
  const laggedSway = idleSwayAt(frame - Math.round(4 * scaleF), fps, staticPose);
  const headTiltDeg =
    gPose.headTiltDeg - laggedSway * 0.55 + face.headLookYaw * 8 + face.emotionHeadTiltDeg;
  const headNodY =
    gPose.headNodY + emphasisBoost * 4.5 + face.headLookPitch * 7 + (isSpeakingContext ? face.speechEnergy * 2.2 : 0);
  const headTurnX = face.headLookYaw * 8.5;

  // Overlapping clothing / hair / collar drag (~0.10s = 3f@30 / 6f@60)
  const dragKin = bodyKinematicsAt(
    frame - Math.round(3 * scaleF),
    fps,
    gesture,
    gestureStartFrame,
    staticPose,
    face.speechEnergy,
    isSpeakingContext,
  );
  const hairLagOffsetX =
    -(curKin.swayDeg - dragKin.swayDeg) * 1.8 - (curKin.offsetX - dragKin.offsetX) * 0.25;
  const collarLagDeg = -(curKin.chestTiltDeg - dragKin.chestTiltDeg) * 0.45;
  const pomLagOffsetX = hairLagOffsetX;
  const pomLagOffsetY = (curKin.jumpY - dragKin.jumpY) * 0.35;

  const leftShoulder: Vec2 = {
    x: -48 + gPose.chestTwistX * 0.5,
    y: -206 + shoulderBreathY + (gPose.leftArm.shoulderLiftY ?? 0),
  };
  const rightShoulder: Vec2 = {
    x: 48 + gPose.chestTwistX * 0.5,
    y: -206 + shoulderBreathY + (gPose.rightArm.shoulderLiftY ?? 0),
  };

  // Asymmetric golden-ratio organic micro-drift so hands NEVER look like mirrored robots!
  const leftDriftY = staticPose ? 0 : Math.sin(2 * Math.PI * 0.55 * t + 0.4) * 2.2;
  const leftDriftX = staticPose ? 0 : Math.cos(2 * Math.PI * 0.41 * t + 1.1) * 2.0;
  const rightDriftY = staticPose ? 0 : Math.sin(2 * Math.PI * 0.63 * t + 1.9) * 2.4;
  const rightDriftX = staticPose ? 0 : Math.cos(2 * Math.PI * 0.48 * t + 0.3) * 2.2;

  const prevStep = Math.max(1, Math.round(scaleF));
  const prevKin = bodyKinematicsAt(
    frame - prevStep,
    fps,
    gesture,
    gestureStartFrame,
    staticPose,
    face.speechEnergy,
    isSpeakingContext,
  );
  const leftHandVelY = gPose.leftArm.handY - prevKin.gesturePose.leftArm.handY;
  const rightHandVelY = gPose.rightArm.handY - prevKin.gesturePose.rightArm.handY;

  const leftArm = buildNoodleArm(
    leftShoulder,
    {x: gPose.leftArm.handX - leftDriftX, y: gPose.leftArm.handY + leftDriftY},
    gPose.leftArm.elbowBend - leftHandVelY * 0.32,
    gPose.leftArm.handRot,
    gPose.leftArm.handPose ?? 'relaxed',
    gPose.leftArm.explicitElbow,
    {x: prevKin.gesturePose.leftArm.handX, y: prevKin.gesturePose.leftArm.handY},
    gPose.smearArm === 'left' || gPose.smearArm === 'both',
  );

  const rightArm = buildNoodleArm(
    rightShoulder,
    {x: gPose.rightArm.handX + rightDriftX, y: gPose.rightArm.handY + rightDriftY},
    gPose.rightArm.elbowBend + rightHandVelY * 0.32,
    gPose.rightArm.handRot,
    gPose.rightArm.handPose ?? 'relaxed',
    gPose.rightArm.explicitElbow,
    {x: prevKin.gesturePose.rightArm.handX, y: prevKin.gesturePose.rightArm.handY},
    gPose.smearArm === 'right' || gPose.smearArm === 'both',
  );

  const {leftLeg, rightLeg, dustPuff} = computeIKLegs(gPose, gPose.hipsOffsetY, curKin.swayDeg);

  // 5-segment trailing waist sash anchored at outer right hip (56, -118)
  const scarfSegments = computeTrailingSash(
    frame,
    fps,
    gesture,
    gestureStartFrame,
    staticPose,
    {x: 56, y: -118},
  );

  const shadowScale = Math.max(0.45, Math.min(1.06, 1 - curKin.jumpY / 260));
  const shadowOpacity = Math.max(0.14, Math.min(0.3, 0.24 - curKin.jumpY / 450));
  const motionBlurShutter = gPose.fastMotion ? 220 : 0;
  const torsoTiltDeg = curKin.chestTiltDeg + face.bodyLookLean * 4.5;

  return {
    rootSwayDeg: curKin.swayDeg,
    rootOffsetX: curKin.offsetX,
    rootJumpY: curKin.jumpY,
    hipsOffsetY: gPose.hipsOffsetY,
    hipsRotDeg: gPose.hipsRotDeg,
    scaleX,
    scaleY,
    shadowScale,
    shadowOpacity,
    torsoTiltDeg,
    chestTwistX: gPose.chestTwistX,
    torsoOffsetY: gPose.hipsOffsetY,
    shoulderBreathY,
    breathScaleY,
    breathScaleX,
    headTiltDeg,
    headNodY,
    headTurnX,
    jawSquash: face.jawSquash,
    hairLagOffsetX,
    collarLagDeg,
    pomLagOffsetX,
    pomLagOffsetY,
    leftArm,
    rightArm,
    leftLeg,
    rightLeg,
    legStride:
      gPose.walkTimeSec >= 0
        ? Math.cos((gPose.walkTimeSec / (WALK_STEP_SEC * 2)) * 2 * Math.PI)
        : 0,
    dustPuff,
    scarfSegments,
    face,
    motionBlurShutter,
  };
}
