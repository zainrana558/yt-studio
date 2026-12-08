export type ActingVerb =
  | 'idle_breathe'
  | 'explain_one_hand'
  | 'arms_crossed_smug'
  | 'chin_think'
  | 'lean_whisper'
  | 'double_take_shock'
  | 'point_reveal'
  | 'facepalm'
  | 'hands_up_panic';

export type LocomotionGagVerb =
  | 'walk_brisk'
  | 'march_proud'
  | 'panic_sprint'
  | 'hop_squash_stretch'
  | 'pop_in_overshoot'
  | 'slam_stamp';

export type MotionVerb = ActingVerb | LocomotionGagVerb;

export const ALL_MOTION_VERBS: MotionVerb[] = [
  'idle_breathe',
  'explain_one_hand',
  'arms_crossed_smug',
  'chin_think',
  'lean_whisper',
  'double_take_shock',
  'point_reveal',
  'facepalm',
  'hands_up_panic',
  'walk_brisk',
  'march_proud',
  'panic_sprint',
  'hop_squash_stretch',
  'pop_in_overshoot',
  'slam_stamp',
];

export interface MotionVerbPose {
  /** Frame stepped strictly on 2s (Math.floor(frame / 2) * 2) for snappy 2D hand-drawn feel */
  steppedFrame: number;
  rootX: number;
  rootY: number;
  torsoTiltDeg: number;
  headTiltDeg: number;
  scaleX: number;
  scaleY: number;
  /** Left & right hand target coordinates in character-local space (origin at feet y=0, up is -y) */
  leftHand: [number, number];
  rightHand: [number, number];
  /** Left & right foot target coordinates (y=0 = planted on ground) */
  leftFoot: [number, number];
  rightFoot: [number, number];
  /** Coat/robe/scarf/ear spring sway angle (deg) */
  clothSwayDeg: number;
  /** 1-2 frame tapered perfect-freehand smear arc on fast arm snaps */
  smearPoints: [number, number][] | null;
  /** Damped micro-shake (+-4px) on slams/shocks */
  shakeX: number;
  shakeY: number;
}

/** Step character animation on 2s while cameras & particles remain smooth. */
export function stepOnTwos(frame: number): number {
  return Math.floor(Math.max(0, frame) / 2) * 2;
}

/**
 * Evaluate one of 15 reusable Motion Verbs deterministically on 2s.
 * Explicitly bans the default splayed-finger "jazz hands" T-pose across all acting verbs.
 */
export function evaluateMotionVerb(
  verb: MotionVerb,
  frame: number,
  fps: number,
  startFrame = 0,
): MotionVerbPose {
  const localRaw = Math.max(0, frame - startFrame);
  // Step character pose on 2s (at 30fps every 2f = 15fps; at 60fps every 4f = 15fps, matching hand-drawn 2s!)
  const stepDiv = fps >= 50 ? 4 : 2;
  const steppedLocal = Math.floor(localRaw / stepDiv) * stepDiv;
  const t = steppedLocal / Math.max(1, fps);
  const breathe = Math.sin(t * 2.6);

  // Clean grounded resting baseline (hands relaxed near waist/hips — NEVER splayed jazz hands!)
  let rootX = 0;
  let rootY = 0;
  let torsoTiltDeg = breathe * 1.4;
  let headTiltDeg = -breathe * 1.2;
  let scaleX = 1 - breathe * 0.012;
  let scaleY = 1 + breathe * 0.012;
  let leftHand: [number, number] = [-62, -165];
  let rightHand: [number, number] = [64, -168];
  let leftFoot: [number, number] = [-26, 0];
  let rightFoot: [number, number] = [26, 0];
  let clothSwayDeg = Math.sin(t * 2.6 - 0.5) * 4;
  let smearPoints: [number, number][] | null = null;
  let shakeX = 0;
  let shakeY = 0;

  switch (verb) {
    case 'idle_breathe':
      break;

    case 'explain_one_hand': {
      // One hand stays calmly tucked; right hand makes conversational explainer beats
      const beat = Math.sin(t * 6.2);
      torsoTiltDeg = 3 + beat * 2.2;
      headTiltDeg = -2 + Math.cos(t * 5.0) * 3;
      leftHand = [-52, -172];
      rightHand = [96 + beat * 18, -238 + Math.abs(beat) * -22];
      clothSwayDeg = -4 - beat * 5;
      break;
    }

    case 'arms_crossed_smug': {
      torsoTiltDeg = -4 + breathe * 1.2;
      headTiltDeg = 6 + Math.sin(t * 1.8) * 2;
      // Both forearms tucked across chest
      leftHand = [24, -215];
      rightHand = [-24, -210];
      clothSwayDeg = 3;
      break;
    }

    case 'chin_think': {
      torsoTiltDeg = 4;
      headTiltDeg = -7 + Math.sin(t * 1.6) * 2;
      leftHand = [-44, -182];
      rightHand = [18, -278]; // hand resting on chin
      break;
    }

    case 'lean_whisper': {
      torsoTiltDeg = 11 + breathe * 1.5;
      headTiltDeg = -5;
      rootX = 14;
      leftHand = [-45, -180];
      rightHand = [36, -268]; // cupped beside mouth
      scaleX = 0.98;
      scaleY = 1.02;
      clothSwayDeg = -10;
      break;
    }

    case 'double_take_shock': {
      const snap = Math.min(1, t / 0.16);
      const recoil = t < 0.25 ? Math.sin((t / 0.25) * Math.PI) : 0;
      rootY = -recoil * 26;
      torsoTiltDeg = -12 * snap;
      headTiltDeg = 9 * snap;
      scaleX = 1 - recoil * 0.11;
      scaleY = 1 + recoil * 0.13;
      leftHand = [-86, -245 - recoil * 25];
      rightHand = [88, -255 - recoil * 28];
      clothSwayDeg = 16 * snap;
      if (t >= 0.04 && t <= 0.15) {
        smearPoints = [
          [64, -170],
          [94, -212],
          [96, -255],
          [88, -280],
        ];
      }
      if (t < 0.22) {
        const decay = 1 - t / 0.22;
        shakeX = Math.sin(localRaw * 2.7) * 4 * decay;
        shakeY = Math.cos(localRaw * 3.1) * 3 * decay;
      }
      break;
    }

    case 'point_reveal': {
      const whip = Math.min(1, t / 0.18);
      const overshoot = t < 0.28 ? Math.sin((t / 0.28) * Math.PI) * 14 : 0;
      torsoTiltDeg = 7 * whip;
      headTiltDeg = -4 * whip;
      leftHand = [-52, -172];
      rightHand = [64 + (72 + overshoot) * whip, -170 - (95 + overshoot * 0.6) * whip];
      clothSwayDeg = -9 * whip;
      if (t >= 0.04 && t <= 0.14) {
        smearPoints = [
          [68, -172],
          [104, -205],
          [134, -248],
          [148, -268],
        ];
      }
      break;
    }

    case 'facepalm': {
      const p = Math.min(1, t / 0.22);
      torsoTiltDeg = 8 * p;
      headTiltDeg = 12 * p;
      leftHand = [-52, -168];
      rightHand = [12, -310 * p - 168 * (1 - p)];
      break;
    }

    case 'hands_up_panic': {
      const flail = Math.sin(t * 16);
      torsoTiltDeg = flail * 7;
      headTiltDeg = -flail * 8;
      rootY = -Math.abs(Math.sin(t * 10)) * 18;
      leftHand = [-92 + flail * 16, -328 + flail * 14];
      rightHand = [92 + flail * 16, -332 - flail * 14];
      clothSwayDeg = -flail * 16;
      if (Math.abs(flail) > 0.85) {
        smearPoints = [
          [82, -290],
          [102, -318],
          [94, -342],
        ];
      }
      break;
    }

    case 'walk_brisk': {
      const cyc = t * 8.5;
      const s = Math.sin(cyc);
      const c = Math.cos(cyc);
      rootY = -Math.abs(c) * 14;
      torsoTiltDeg = 6 + s * 3;
      leftHand = [-54 + s * 36, -174 - Math.max(0, s) * 14];
      rightHand = [54 - s * 36, -174 - Math.max(0, -s) * 14];
      leftFoot = [-20 - s * 34, -Math.max(0, -c) * 22];
      rightFoot = [20 + s * 34, -Math.max(0, c) * 22];
      clothSwayDeg = -12 - s * 6;
      break;
    }

    case 'march_proud': {
      const cyc = t * 7.2;
      const s = Math.sin(cyc);
      const c = Math.cos(cyc);
      rootY = -Math.abs(c) * 18;
      torsoTiltDeg = -5;
      headTiltDeg = -4;
      leftHand = [-58 + s * 46, -185 - Math.max(0, s) * 28];
      rightHand = [58 - s * 46, -185 - Math.max(0, -s) * 28];
      leftFoot = [-22 - s * 38, -Math.max(0, -c) * 36];
      rightFoot = [22 + s * 38, -Math.max(0, c) * 36];
      clothSwayDeg = -10;
      break;
    }

    case 'panic_sprint': {
      const cyc = t * 15.0;
      const s = Math.sin(cyc);
      const c = Math.cos(cyc);
      rootY = -Math.abs(c) * 24;
      torsoTiltDeg = 16 + s * 5;
      headTiltDeg = -8;
      scaleX = 1.04;
      scaleY = 0.96;
      leftHand = [-68 + s * 56, -210 - Math.max(0, s) * 30];
      rightHand = [68 - s * 56, -210 - Math.max(0, -s) * 30];
      leftFoot = [-24 - s * 48, -Math.max(0, -c) * 44];
      rightFoot = [24 + s * 48, -Math.max(0, c) * 44];
      clothSwayDeg = -26 - s * 8;
      break;
    }

    case 'hop_squash_stretch': {
      const cyc = (t * 2.6) % 1;
      const inAir = cyc > 0.22 && cyc < 0.85;
      const airU = inAir ? (cyc - 0.22) / 0.63 : 0;
      const jump = inAir ? Math.sin(airU * Math.PI) : 0;
      rootY = -jump * 64;
      if (!inAir) {
        // Anticipation / landing squash
        scaleX = 1.14;
        scaleY = 0.86;
      } else {
        // Mid-air stretch
        scaleX = 0.9 + (1 - jump) * 0.08;
        scaleY = 1.12 - (1 - jump) * 0.08;
      }
      leftHand = [-64, -180 - jump * 40];
      rightHand = [64, -180 - jump * 40];
      clothSwayDeg = jump * 14;
      break;
    }

    case 'pop_in_overshoot': {
      const p = Math.min(1, t / 0.28);
      const ov = p < 1 ? Math.sin(p * Math.PI) * 0.16 : 0;
      scaleX = Math.max(0.05, p + ov);
      scaleY = Math.max(0.05, p + ov * 1.15);
      rootY = (1 - p) * 90;
      break;
    }

    case 'slam_stamp': {
      const hit = t >= 0.12;
      const dt = Math.max(0, t - 0.12);
      if (!hit) {
        // Wind-up anticipation
        rootY = -28;
        scaleX = 0.92;
        scaleY = 1.09;
        rightHand = [82, -315];
      } else {
        const settle = Math.exp(-dt * 12);
        scaleX = 1 + 0.16 * settle;
        scaleY = 1 - 0.14 * settle;
        rightHand = [96, -155];
        if (dt < 0.08) {
          smearPoints = [
            [86, -310],
            [98, -235],
            [96, -165],
          ];
        }
        if (dt < 0.24) {
          const decay = 1 - dt / 0.24;
          shakeX = Math.sin(localRaw * 3.1) * 4 * decay;
          shakeY = Math.cos(localRaw * 2.5) * 4 * decay;
        }
      }
      break;
    }
  }

  return {
    steppedFrame: steppedLocal,
    rootX,
    rootY,
    torsoTiltDeg,
    headTiltDeg,
    scaleX,
    scaleY,
    leftHand,
    rightHand,
    leftFoot,
    rightFoot,
    clothSwayDeg,
    smearPoints,
    shakeX,
    shakeY,
  };
}
