import React, {useEffect, useMemo, useRef} from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {deserialize, normalizeDocument, type OpenBoneDocument} from '@openbone/core';
import {Skeleton} from '@openbone/runtime';
import {CanvasRenderer} from '@openbone/render-canvas';
import {TaperedStroke} from '../InkPrimitives';
import {useStudioTheme} from '../ThemeContext';
import {evaluateMotionVerb, MotionVerb} from './motionVerbs';

export interface TwoBoneIKResult {
  mid: [number, number];
  end: [number, number];
}

/** Deterministic analytic 2-bone IK solver for open-stroke SVG limbs and fallback rendering. */
export function solveTwoBoneIK(
  root: [number, number],
  target: [number, number],
  len1: number,
  len2: number,
  bendSign: 1 | -1 = 1,
): TwoBoneIKResult {
  const dx = target[0] - root[0];
  const dy = target[1] - root[1];
  const dist = Math.max(0.001, Math.min(len1 + len2 - 0.5, Math.hypot(dx, dy)));
  const baseAngle = Math.atan2(dy, dx);
  const cosA = Math.max(-1, Math.min(1, (len1 * len1 + dist * dist - len2 * len2) / (2 * len1 * dist)));
  const angleA = baseAngle + bendSign * Math.acos(cosA);
  const mid: [number, number] = [root[0] + Math.cos(angleA) * len1, root[1] + Math.sin(angleA) * len1];
  const end: [number, number] = [
    root[0] + (dx / Math.max(0.001, Math.hypot(dx, dy))) * dist,
    root[1] + (dy / Math.max(0.001, Math.hypot(dx, dy))) * dist,
  ];
  return {mid, end};
}

export interface OpenBoneBridgeProps {
  /** Pre-parsed OpenBone document or raw `.obone` JSON string. If null/missing, uses perfect-freehand IK fallback. */
  document?: OpenBoneDocument | string | null;
  verb?: MotionVerb;
  verbStartFrame?: number;
  skinName?: string | null;
  width?: number;
  height?: number;
  /** Optional scale multiplier for body builds */
  scaleX?: number;
  scaleY?: number;
  /** Force canvas renderer (default true when document is provided) or SVG open-stroke fallback */
  preferCanvas?: boolean;
}

/**
 * Deterministic Remotion bridge for `@openbone/runtime` + `@openbone/render-canvas` (MIT).
 * Evaluates `.obone` skeletons strictly by `frame` (stepped on 2s via `evaluateMotionVerb`)
 * and automatically falls back to `perfect-freehand` open-stroke limbs + 2-bone analytic IK
 * if a rig document is absent.
 */
export const OpenBoneBridge: React.FC<OpenBoneBridgeProps> = ({
  document = null,
  verb = 'idle_breathe',
  verbStartFrame = 0,
  skinName = null,
  width = 360,
  height = 420,
  scaleX = 1,
  scaleY = 1,
  preferCanvas = true,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const theme = useStudioTheme();
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  const pose = evaluateMotionVerb(verb, frame, fps, verbStartFrame);

  const parsedDoc = useMemo<OpenBoneDocument | null>(() => {
    if (!document) return null;
    try {
      const d = typeof document === 'string' ? deserialize(document) : document;
      normalizeDocument(d);
      return d;
    } catch {
      return null;
    }
  }, [document]);

  const skeleton = useMemo(() => {
    if (!parsedDoc) return null;
    const sk = new Skeleton(parsedDoc);
    if (skinName) {
      try {
        sk.setSkin(skinName);
      } catch {
        // fall back to default skin
      }
    }
    return sk;
  }, [parsedDoc, skinName]);

  useEffect(() => {
    if (!preferCanvas || !skeleton || !canvasRef.current) return;
    const ctx = canvasRef.current.getContext('2d');
    if (!ctx) return;

    skeleton.setToSetupPose();
    // Apply deterministic on-2s pose to OpenBone bones
    const byName = new Map(skeleton.bones.map((b) => [b.name, b]));
    const pelvis = byName.get('pelvis') ?? byName.get('body');
    const torso = byName.get('torso');
    const head = byName.get('head');
    const coat = byName.get('coat_tail') ?? byName.get('tail');
    const ikHandL = byName.get('ik_hand_l');
    const ikHandR = byName.get('ik_hand_r');

    if (pelvis) {
      pelvis.x += pose.rootX;
      pelvis.y -= pose.rootY;
      pelvis.scaleX *= pose.scaleX * scaleX;
      pelvis.scaleY *= pose.scaleY * scaleY;
    }
    if (torso) torso.rotation -= pose.torsoTiltDeg;
    if (head) head.rotation -= pose.headTiltDeg;
    if (coat) coat.rotation += pose.clothSwayDeg;
    if (ikHandL) {
      ikHandL.x = pose.leftHand[0];
      ikHandL.y = -pose.leftHand[1];
    }
    if (ikHandR) {
      ikHandR.x = pose.rightHand[0];
      ikHandR.y = -pose.rightHand[1];
    }

    skeleton.update(1 / Math.max(1, fps));
    skeleton.updateWorldTransform();

    ctx.clearRect(0, 0, width, height);
    const renderer = new CanvasRenderer(ctx, () => null);
    renderer.render(skeleton, {
      clear: true,
      background: null,
      view: {x: width / 2, y: height * 0.88, zoom: Math.min(width / 460, height / 480)},
    });
  }, [preferCanvas, skeleton, pose, fps, width, height, scaleX, scaleY]);

  if (preferCanvas && skeleton) {
    return (
      <canvas
        ref={canvasRef}
        width={width}
        height={height}
        style={{
          width,
          height,
          transform: `translate(${pose.shakeX.toFixed(1)}px, ${pose.shakeY.toFixed(1)}px)`,
        }}
      />
    );
  }

  // Clean SVG fallback with perfect-freehand open-stroke limbs + 2-bone analytic IK
  const hipL: [number, number] = [-20, -145 + pose.rootY];
  const hipR: [number, number] = [20, -145 + pose.rootY];
  const shL: [number, number] = [-46, -245 + pose.rootY];
  const shR: [number, number] = [46, -245 + pose.rootY];
  const legL = solveTwoBoneIK(hipL, pose.leftFoot, 74, 74, -1);
  const legR = solveTwoBoneIK(hipR, pose.rightFoot, 74, 74, 1);
  const armL = solveTwoBoneIK(shL, pose.leftHand, 64, 62, -1);
  const armR = solveTwoBoneIK(shR, pose.rightHand, 64, 62, 1);

  return (
    <svg
      width={width}
      height={height}
      viewBox="-200 -380 400 410"
      style={{transform: `translate(${pose.shakeX.toFixed(1)}px, ${pose.shakeY.toFixed(1)}px)`}}
    >
      <g transform={`translate(${pose.rootX.toFixed(1)}, 0) scale(${(pose.scaleX * scaleX).toFixed(3)}, ${(pose.scaleY * scaleY).toFixed(3)})`}>
        {/* Open-stroke tapered IK legs */}
        <TaperedStroke points={[hipL, legL.mid, legL.end]} size={15} fill={theme.ink} />
        <TaperedStroke points={[hipR, legR.mid, legR.end]} size={15} fill={theme.ink} />
        {/* Torso & head */}
        <g transform={`translate(0, ${(-145 + pose.rootY).toFixed(1)}) rotate(${pose.torsoTiltDeg.toFixed(1)})`}>
          <rect x={-48} y={-110} width={96} height={116} rx={26} fill={theme.accentSecondary} stroke={theme.ink} strokeWidth={6} />
          <g transform={`translate(0, -122) rotate(${pose.headTiltDeg.toFixed(1)})`}>
            <circle cx={0} cy={-44} r={46} fill={theme.paper} stroke={theme.ink} strokeWidth={6} />
          </g>
        </g>
        {/* Open-stroke tapered IK arms */}
        <TaperedStroke points={[shL, armL.mid, armL.end]} size={14} fill={theme.ink} />
        <TaperedStroke points={[shR, armR.mid, armR.end]} size={14} fill={theme.ink} />
        {/* 1-2 frame tapered smear arc on fast snaps */}
        {pose.smearPoints && (
          <TaperedStroke points={pose.smearPoints} size={18} thinning={0.75} fill={theme.paper} opacity={0.72} />
        )}
      </g>
    </svg>
  );
};
