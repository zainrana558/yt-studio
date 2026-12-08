import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {CameraState} from './camera';
import {useStudioTheme} from './ThemeContext';

export interface LayeredBackdropProps {
  camera?: CameraState;
  /** Optional Y horizon line in 1920px canvas coordinates (default 1240) */
  horizonY?: number;
  /** Optional sun/moon orb in sky */
  showOrb?: boolean;
  /** Optional custom midground slot (Layer 3) */
  midgroundSlot?: React.ReactNode;
  /** Optional custom foreground framing slot (Layer 5) */
  foregroundSlot?: React.ReactNode;
  /** Main stage children rendered on Layer 4 (1.0x camera) */
  children?: React.ReactNode;
}

function layerTransform(cam: CameraState, factor: number, overscan: number): React.CSSProperties {
  const s = (1 + (cam.scale - 1) * factor) * overscan;
  const tx = cam.translateX * factor;
  const ty = cam.translateY * factor;
  return {
    transform: `translate3d(${tx.toFixed(2)}px, ${ty.toFixed(2)}px, 0) scale(${s.toFixed(4)})`,
    transformOrigin: '50% 50%',
  };
}

/**
 * 5-Layer Tactile Atmospheric Backdrop:
 *   Layer 1 (0.12x): Sky gradient wash + drifting clouds/orb
 *   Layer 2 (0.30x): Far silhouette hills/horizon (subtle 1.2px DOF)
 *   Layer 3 (0.65x): Midground rolling hills / scenery slot
 *   Layer 4 (1.00x): Main action ground plane + hero stage children
 *   Layer 5 (1.35x): Foreground framing vignettes + bokeh motes (2.0px shallow DOF)
 */
export const LayeredBackdrop: React.FC<LayeredBackdropProps> = ({
  camera = {scale: 1, translateX: 0, translateY: 0},
  horizonY = 1240,
  showOrb = true,
  midgroundSlot,
  foregroundSlot,
  children,
}) => {
  const theme = useStudioTheme();
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sec = frame / Math.max(1, fps);

  return (
    <div style={{position: 'absolute', inset: 0, overflow: 'hidden'}}>
      {/* LAYER 1 (0.12x): Atmospheric Sky Wash & Sun/Moon Orb */}
      <div style={{position: 'absolute', inset: 0, ...layerTransform(camera, 0.12, 1.06), pointerEvents: 'none'}}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <defs>
            <linearGradient id={`sky-${theme.id}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={theme.skyTop} />
              <stop offset="56%" stopColor={theme.skyMid} />
              <stop offset="100%" stopColor={theme.skyBottom} />
            </linearGradient>
          </defs>
          <rect width={1080} height={1920} fill={`url(#sky-${theme.id})`} />
          {showOrb && (
            <g>
              <circle cx={885} cy={215} r={96 + Math.sin(sec * 2.2) * 5} fill={theme.highlight} opacity={0.22} />
              <circle cx={885} cy={215} r={66} fill={theme.highlight} stroke={theme.ink} strokeWidth={5} />
            </g>
          )}
          {/* Slow drifting archival clouds */}
          <g transform={`translate(${(150 + sec * 18).toFixed(1)}, 295)`} opacity={0.85}>
            <path d="M -85 18 Q -85 -18 -44 -18 Q -18 -46 24 -28 Q 68 -32 78 18 Z" fill={theme.paper} stroke={theme.ink} strokeWidth={4} />
          </g>
          <g transform={`translate(${(760 - sec * 12).toFixed(1)}, 370) scale(0.8)`} opacity={0.72}>
            <path d="M -85 18 Q -85 -18 -44 -18 Q -18 -46 24 -28 Q 68 -32 78 18 Z" fill={theme.paper} stroke={theme.ink} strokeWidth={4} />
          </g>
        </svg>
      </div>

      {/* LAYER 2 (0.30x): Far Silhouette Hills (subtle atmospheric depth) */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          ...layerTransform(camera, 0.3, 1.08),
          filter: 'blur(1.2px)',
          pointerEvents: 'none',
        }}
      >
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <path
            d={`M -60 ${horizonY - 90} Q 210 ${horizonY - 220} 510 ${horizonY - 120} Q 820 ${horizonY - 240} 1140 ${horizonY - 105} L 1140 1960 L -60 1960 Z`}
            fill={theme.horizonFar}
            opacity={0.78}
            stroke={theme.ink}
            strokeWidth={4}
          />
        </svg>
      </div>

      {/* LAYER 3 (0.65x): Midground Rolling Terrain + Optional Scenery Slot */}
      <div style={{position: 'absolute', inset: 0, ...layerTransform(camera, 0.65, 1.06), pointerEvents: 'none'}}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <path
            d={`M -60 ${horizonY + 10} Q 290 ${horizonY - 95} 620 ${horizonY - 20} Q 890 ${horizonY - 85} 1140 ${horizonY + 5} L 1140 1960 L -60 1960 Z`}
            fill={theme.midTerrain}
            stroke={theme.ink}
            strokeWidth={5}
          />
        </svg>
        {midgroundSlot}
      </div>

      {/* LAYER 4 (1.00x): Main Ground Plane & Hero Action Stage */}
      <div style={{position: 'absolute', inset: 0, ...layerTransform(camera, 1.0, 1.02)}}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
          <rect x={-60} y={horizonY + 85} width={1200} height={1920 - horizonY} fill={theme.ground} stroke={theme.ink} strokeWidth={7} />
          <line x1={-60} y1={horizonY + 135} x2={1140} y2={horizonY + 135} stroke={theme.ink} strokeWidth={3} opacity={0.18} />
        </svg>
        {children}
      </div>

      {/* LAYER 5 (1.35x): Foreground Framing Vignettes & Shallow-DOF Bokeh Motes */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          ...layerTransform(camera, 1.35, 1.0),
          filter: 'blur(2.0px)',
          pointerEvents: 'none',
        }}
      >
        <svg width={1080} height={1920} viewBox="0 0 1080 1920">
          <path d="M -60 1950 Q 55 1770 185 1950 Z" fill={theme.ink} opacity={0.18} />
          <path d="M 1140 1950 Q 1025 1765 895 1950 Z" fill={theme.ink} opacity={0.18} />
          <circle cx={(190 + sec * 32) % 1080} cy={360 + Math.sin(sec * 1.3) * 28} r={9} fill={theme.paper} opacity={0.24} />
          <circle cx={(840 - sec * 24 + 1080) % 1080} cy={1040 + Math.cos(sec * 1.1) * 34} r={11} fill={theme.highlight} opacity={0.20} />
        </svg>
        {foregroundSlot}
      </div>
    </div>
  );
};
