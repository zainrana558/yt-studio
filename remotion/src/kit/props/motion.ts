import {Easing, interpolate, spring} from 'remotion';
import {PropEnterMotion, PropIdleMotion} from './types';

export interface PropTransform {
  translateX: number;
  translateY: number;
  rotateDeg: number;
  scaleX: number;
  scaleY: number;
  opacity: number;
}

const EASE_OUT = Easing.bezier(0.2, 0.8, 0.2, 1);

/**
 * Reusable 60fps Prop Entrance & Idle Motion Presets (calm, crisp, zero jelly ringing!):
 * - Entrances: 'pop', 'drop-bounce', 'slide-in', 'spin-in'
 * - Idles:     'bob', 'spin', 'pulse', 'wobble', 'flicker'
 */
export function computePropTransform(params: {
  frame: number;
  fps: number;
  enterFrame?: number;
  idle: PropIdleMotion | 'none';
  enter: PropEnterMotion | 'none';
  staticPose?: boolean;
  slideFrom?: 'left' | 'right' | 'bottom';
}): PropTransform {
  const {
    frame,
    fps,
    enterFrame = 0,
    idle,
    enter,
    staticPose = false,
    slideFrom = 'bottom',
  } = params;

  if (staticPose) {
    return {translateX: 0, translateY: 0, rotateDeg: 0, scaleX: 1, scaleY: 1, opacity: 1};
  }

  const localFrame = frame - enterFrame;
  if (enter !== 'none' && localFrame < 0) {
    return {translateX: 0, translateY: 0, rotateDeg: 0, scaleX: 0, scaleY: 0, opacity: 0};
  }

  const t = Math.max(0, localFrame) / Math.max(1, fps);

  let tx = 0;
  let ty = 0;
  let rot = 0;
  let sx = 1;
  let sy = 1;
  let opacity = 1;

  // 1. ENTRANCE PRESETS (fps-independent!)
  if (enter === 'pop') {
    const s = spring({frame: localFrame, fps, config: {damping: 14.5, stiffness: 255, mass: 0.62}});
    const squash = Math.exp(-t * 14) * Math.sin(t * 22) * 0.08;
    sx = Math.max(0.01, s / (1 + squash * 0.85));
    sy = Math.max(0.01, s * (1 + squash));
    opacity = Math.min(1, localFrame / Math.max(1, fps * 0.04));
  } else if (enter === 'drop-bounce') {
    const dropDur = Math.max(4, Math.round(fps * 0.24));
    if (localFrame < dropDur) {
      const u = localFrame / dropDur;
      ty = -140 * (1 - u * u);
      sy = 1 + 0.08 * u;
      sx = 1 / sy;
      opacity = Math.min(1, u * 3);
    } else {
      const settleT = (localFrame - dropDur) / fps;
      // Single clean damped landing impact + tiny settle (no endless bounce!)
      const sq = -0.13 * Math.exp(-settleT * 14) * Math.sin(settleT * 24);
      sy = 1 + sq;
      sx = 1 / sy;
    }
  } else if (enter === 'slide-in') {
    const dur = Math.max(5, Math.round(fps * 0.28));
    const u = interpolate(localFrame, [0, dur], [0, 1], {
      easing: EASE_OUT,
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });
    const dist = (1 - u) * 160;
    if (slideFrom === 'left') tx -= dist;
    else if (slideFrom === 'right') tx += dist;
    else ty += dist;
    opacity = Math.min(1, u * 2.2);
  } else if (enter === 'spin-in') {
    const s = spring({frame: localFrame, fps, config: {damping: 15, stiffness: 220, mass: 0.68}});
    sx = Math.max(0.01, s);
    sy = Math.max(0.01, s);
    rot += (1 - s) * -180;
    opacity = Math.min(1, localFrame / Math.max(1, fps * 0.06));
  }

  // 2. IDLE PRESETS (always-on subtle life, ramped smoothly after entrance)
  const idleRamp = enter === 'none' ? 1 : Math.min(1, t / 0.25);
  if (idle === 'bob') {
    ty += Math.sin(t * 2.8) * 6.5 * idleRamp;
  } else if (idle === 'spin') {
    rot += ((t * 48) % 360) * idleRamp;
  } else if (idle === 'pulse') {
    const p = 1 + Math.sin(t * 3.8) * 0.045 * idleRamp;
    sx *= p;
    sy *= p;
  } else if (idle === 'wobble') {
    rot += Math.sin(t * 3.2) * 5.5 * idleRamp;
  } else if (idle === 'flicker') {
    const f = (Math.sin(t * 17) * 0.04 + Math.cos(t * 27) * 0.03) * idleRamp;
    sy *= 1 + f;
    sx *= 1 - f * 0.5;
    opacity *= 0.92 + Math.abs(f) * 1.1;
  }

  return {translateX: tx, translateY: ty, rotateDeg: rot, scaleX: sx, scaleY: sy, opacity};
}
