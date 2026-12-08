import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {PropComponentProps, PropManifestEntry} from './types';
import {computePropTransform} from './motion';
import {HISTORY_PROP_MANIFEST, HISTORY_PROP_RENDERERS} from './batch1_history';
import {SCIENCE_PROP_MANIFEST, SCIENCE_PROP_RENDERERS} from './batch2_science';
import {NATURE_PROP_MANIFEST, NATURE_PROP_RENDERERS} from './batch3_nature';
import {GENERATED_PROP_MANIFEST, GENERATED_PROP_RENDERERS} from './generated_props';

export * from './types';
export * from './motion';
export * from './batch1_history';
export * from './batch2_science';
export * from './batch3_nature';
export * from './generated_props';

export const PROP_MANIFEST: PropManifestEntry[] = [
  ...HISTORY_PROP_MANIFEST,
  ...SCIENCE_PROP_MANIFEST,
  ...NATURE_PROP_MANIFEST,
  ...GENERATED_PROP_MANIFEST,
];

export const PROP_RENDERERS: Record<string, React.FC> = {
  ...HISTORY_PROP_RENDERERS,
  ...SCIENCE_PROP_RENDERERS,
  ...NATURE_PROP_RENDERERS,
  ...GENERATED_PROP_RENDERERS,
};

export const Prop: React.FC<PropComponentProps> = ({
  id,
  sizePx = 160,
  idle,
  enter,
  enterFrame = 0,
  staticPose = false,
  slideFrom = 'bottom',
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const entry = PROP_MANIFEST.find((p) => p.id === id);
  const Renderer = PROP_RENDERERS[id];
  if (!Renderer) return null;

  const activeIdle = idle ?? (staticPose ? 'none' : entry?.idle[0] ?? 'bob');
  const activeEnter = enter ?? (staticPose ? 'none' : entry?.enter[0] ?? 'pop');

  const tr = computePropTransform({
    frame,
    fps,
    enterFrame,
    idle: activeIdle,
    enter: activeEnter,
    staticPose,
    slideFrom,
  });

  const origin = entry?.anchor === 'bottom' ? '50% 90%' : '50% 50%';

  return (
    <div
      style={{
        width: sizePx,
        height: sizePx,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        transform: `translate(${tr.translateX.toFixed(1)}px, ${tr.translateY.toFixed(1)}px) rotate(${tr.rotateDeg.toFixed(1)}deg) scale(${tr.scaleX.toFixed(3)}, ${tr.scaleY.toFixed(3)})`,
        transformOrigin: origin,
        opacity: tr.opacity,
      }}
    >
      <svg viewBox="-80 -80 160 160" width="100%" height="100%" style={{overflow: 'visible'}}>
        <Renderer />
      </svg>
    </div>
  );
};
