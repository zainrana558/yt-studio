import {Easing, interpolate, spring} from 'remotion';

export type ShotSize = 'wide' | 'medium' | 'close';

export interface CameraKeyframe {
  frame: number;
  shot: ShotSize;
  focusX?: number;
  focusY?: number;
}

export interface CameraState {
  scale: number;
  translateX: number;
  translateY: number;
}

const SHOT_SCALE: Record<ShotSize, number> = {
  wide: 0.72,
  medium: 1.0,
  close: 1.2,
};

const SHOT_Y_OFFSET: Record<ShotSize, number> = {
  wide: -40,
  medium: 0,
  close: 105,
};

const RACK_BEZIER = Easing.bezier(0.2, 0.8, 0.2, 1);

/**
 * Smooth handheld camera drift (+-5px, time-based so identical speed at 30fps or 60fps).
 */
export function handheldDrift(frame: number, fps: number, amplitudePx = 4.5): {x: number; y: number} {
  const t = frame / fps;
  const x = amplitudePx * (0.65 * Math.sin(t * 1.15 + 0.3) + 0.35 * Math.cos(t * 2.1 + 1.1));
  const y = amplitudePx * (0.6 * Math.cos(t * 0.95 + 0.8) + 0.4 * Math.sin(t * 1.85 + 2.0));
  return {x, y};
}

/**
 * Crisp ~0.10s impact camera punch (fps-normalized, restrained +4.5% punch).
 */
export function impactPunchScale(frame: number, fps: number, impactFrames: number[]): number {
  const dur = Math.max(2, Math.round(fps * 0.1));
  let boost = 0;
  for (const imp of impactFrames) {
    const d = frame - imp;
    if (d >= 0 && d <= dur) {
      boost = Math.max(boost, 0.045 * Math.sin((d / dur) * Math.PI));
    }
  }
  return 1 + boost;
}

/**
 * Smooth push-in on emphasis words (+4% subtle zoom bump, well-damped).
 */
export function emphasisPushScale(frame: number, fps: number, emphasisStartFrames: number[]): number {
  const holdF = Math.round(fps * 0.28);
  const endF = Math.round(fps * 0.6);
  let boost = 0;
  for (const sf of emphasisStartFrames) {
    const d = frame - sf;
    if (d >= 0 && d <= endF) {
      const s = spring({frame: d, fps, config: {damping: 18, stiffness: 210, mass: 0.7}});
      const decay = interpolate(d, [holdF, endF], [1, 0], {
        easing: RACK_BEZIER,
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      });
      boost = Math.max(boost, 0.04 * s * decay);
    }
  }
  return 1 + boost;
}

export function computeCamera(params: {
  frame: number;
  fps: number;
  keyframes: CameraKeyframe[];
  impactFrames?: number[];
  emphasisFrames?: number[];
  rackDurationSec?: number;
  handheldAmplitude?: number;
}): CameraState {
  const {
    frame,
    fps,
    keyframes,
    impactFrames = [],
    emphasisFrames = [],
    rackDurationSec = 0.28,
    handheldAmplitude = 4.5,
  } = params;

  const rackFrames = Math.max(4, Math.round(rackDurationSec * fps));
  const sorted = [...keyframes].sort((a, b) => a.frame - b.frame);
  let activeIdx = 0;
  for (let i = 0; i < sorted.length; i++) {
    if (frame >= sorted[i].frame) activeIdx = i;
  }

  const cur = sorted[activeIdx] ?? {frame: 0, shot: 'medium' as ShotSize};
  const prev = activeIdx > 0 ? sorted[activeIdx - 1] : cur;

  const progress =
    activeIdx > 0
      ? interpolate(frame, [cur.frame, cur.frame + rackFrames], [0, 1], {
          easing: RACK_BEZIER,
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        })
      : 1;

  const baseScale =
    SHOT_SCALE[prev.shot] + (SHOT_SCALE[cur.shot] - SHOT_SCALE[prev.shot]) * progress;
  const baseY =
    SHOT_Y_OFFSET[prev.shot] + (SHOT_Y_OFFSET[cur.shot] - SHOT_Y_OFFSET[prev.shot]) * progress;
  const baseFocusX = (prev.focusX ?? 0) + ((cur.focusX ?? 0) - (prev.focusX ?? 0)) * progress;
  const baseFocusY = (prev.focusY ?? 0) + ((cur.focusY ?? 0) - (prev.focusY ?? 0)) * progress;

  const punch = impactPunchScale(frame, fps, impactFrames);
  const push = emphasisPushScale(frame, fps, emphasisFrames);
  const drift = handheldDrift(frame, fps, handheldAmplitude);

  return {
    scale: baseScale * punch * push,
    translateX: -baseFocusX + drift.x,
    translateY: baseY - baseFocusY + drift.y,
  };
}

// ============================================================================
// 3-PLANE PARALLAX DEPTH HELPERS & MOTIVATED TRANSITION PRESETS (Phase 2)
// ============================================================================

export type TransitionPreset = 'cut' | 'whipPan' | 'zoomPush' | 'matchCut';

export interface ParallaxStyleResult {
  transform: string;
  filter?: string;
  transformOrigin: string;
}

/**
 * Far Background Plane: 0.3x camera pan + subtle depth-of-field blur (1.5px).
 * Overscanned slightly so parallax never exposes edges.
 */
export function bgLayer(
  cam: CameraState,
  options: {blurPx?: number; overscan?: number} = {},
): ParallaxStyleResult {
  const {blurPx = 1.5, overscan = 1.08} = options;
  const tx = cam.translateX * 0.3;
  const ty = cam.translateY * 0.3;
  const sc = (1 + (cam.scale - 1) * 0.35) * overscan;
  return {
    transform: `translate(${tx.toFixed(1)}px, ${ty.toFixed(1)}px) scale(${sc.toFixed(4)})`,
    filter: blurPx > 0 ? `blur(${blurPx}px)` : undefined,
    transformOrigin: '50% 50%',
  };
}

/**
 * Main Action Midground Plane: 1.0x camera pan & zoom, razor-sharp focus.
 */
export function midLayer(
  cam: CameraState,
  options: {overscan?: number} = {},
): ParallaxStyleResult {
  const {overscan = 1.04} = options;
  const sc = cam.scale * overscan;
  return {
    transform: `translate(${cam.translateX.toFixed(1)}px, ${cam.translateY.toFixed(1)}px) scale(${sc.toFixed(4)})`,
    transformOrigin: '50% 50%',
  };
}

/**
 * Near Foreground Framing Plane: 1.35x camera pan + shallow-DOF blur (2.5px).
 */
export function fgLayer(
  cam: CameraState,
  options: {blurPx?: number} = {},
): ParallaxStyleResult {
  const {blurPx = 2.5} = options;
  const tx = cam.translateX * 1.35;
  const ty = cam.translateY * 1.35;
  const sc = 1 + (cam.scale - 1) * 1.25;
  return {
    transform: `translate(${tx.toFixed(1)}px, ${ty.toFixed(1)}px) scale(${sc.toFixed(4)})`,
    filter: blurPx > 0 ? `blur(${blurPx}px)` : undefined,
    transformOrigin: '50% 50%',
  };
}

export interface TransitionTransform {
  tx: number;
  ty: number;
  scale: number;
  opacity: number;
  motionStreakOpacity: number;
}

/**
 * Motivated Scene Transition Presets (whipPan, zoomPush, matchCut, cut).
 * Applied during the opening ~0.16s of a scene so major act shifts feel dynamic & directed.
 */
export function computeTransitionPreset(params: {
  preset: TransitionPreset;
  localFrame: number;
  fps: number;
  direction?: 'left' | 'right' | 'up';
}): TransitionTransform {
  const {preset, localFrame, fps, direction = 'right'} = params;
  if (preset === 'cut' || localFrame < 0) {
    return {tx: 0, ty: 0, scale: 1, opacity: 1, motionStreakOpacity: 0};
  }

  const durFrames = Math.max(4, Math.round(fps * 0.16));
  if (localFrame >= durFrames) {
    return {tx: 0, ty: 0, scale: 1, opacity: 1, motionStreakOpacity: 0};
  }

  const p = localFrame / durFrames;
  const rem = 1 - Easing.bezier(0.22, 1, 0.36, 1)(p);

  switch (preset) {
    case 'whipPan': {
      const sign = direction === 'left' ? -1 : 1;
      return {
        tx: direction === 'up' ? 0 : sign * rem * 96,
        ty: direction === 'up' ? rem * 84 : 0,
        scale: 1 + rem * 0.03,
        opacity: 1,
        motionStreakOpacity: rem * 0.52,
      };
    }
    case 'zoomPush': {
      return {
        tx: 0,
        ty: rem * 18,
        scale: 1 + rem * 0.14,
        opacity: Math.min(1, 0.55 + p * 0.9),
        motionStreakOpacity: rem * 0.25,
      };
    }
    case 'matchCut': {
      const s = spring({frame: localFrame, fps, config: {damping: 14, stiffness: 260, mass: 0.6}});
      return {
        tx: 0,
        ty: 0,
        scale: 0.94 + 0.06 * s,
        opacity: 1,
        motionStreakOpacity: 0,
      };
    }
    default:
      return {tx: 0, ty: 0, scale: 1, opacity: 1, motionStreakOpacity: 0};
  }
}
