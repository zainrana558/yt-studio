import React, {useMemo} from 'react';
import {getStroke, StrokeOptions} from 'perfect-freehand';
import rough from 'roughjs';
import type {Drawable, Options as RoughOptions} from 'roughjs/bin/core';
import {interpolate as flubberInterpolate} from 'flubber';
import {useStudioTheme} from './ThemeContext';

/** Convert perfect-freehand polygon points into a smooth closed SVG path string. */
export function getSvgPathFromStroke(points: number[][]): string {
  if (!points.length) return '';
  const d: (string | number)[] = ['M', points[0][0].toFixed(2), points[0][1].toFixed(2), 'Q'];
  for (let i = 0; i < points.length; i++) {
    const [x0, y0] = points[i];
    const [x1, y1] = points[(i + 1) % points.length];
    d.push(x0.toFixed(2), y0.toFixed(2), ((x0 + x1) / 2).toFixed(2), ((y0 + y1) / 2).toFixed(2));
  }
  d.push('Z');
  return d.join(' ');
}

export interface TaperedStrokeProps {
  /** Input polyline as [x, y] or [x, y, pressure] */
  points: [number, number][] | [number, number, number][];
  /** Fraction [0..1] of stroke to reveal (animated draw-on) */
  progress?: number;
  size?: number;
  thinning?: number;
  smoothing?: number;
  streamline?: number;
  fill?: string;
  opacity?: number;
  options?: StrokeOptions;
}

/**
 * Variable-width hand-drawn ink stroke powered by `perfect-freehand` (MIT).
 * Produces organic tapered calligraphy/ink lines instead of uniform-width vectors.
 */
export const TaperedStroke: React.FC<TaperedStrokeProps> = ({
  points,
  progress = 1,
  size = 12,
  thinning = 0.62,
  smoothing = 0.55,
  streamline = 0.5,
  fill,
  opacity = 1,
  options,
}) => {
  const theme = useStudioTheme();
  const clamped = Math.max(0, Math.min(1, progress));

  const pathData = useMemo(() => {
    if (points.length < 2 || clamped <= 0.01) return '';
    const count = Math.max(2, Math.round(points.length * clamped));
    const slice = points.slice(0, count);
    const outline = getStroke(slice, {
      size,
      thinning,
      smoothing,
      streamline,
      simulatePressure: true,
      ...options,
    });
    return getSvgPathFromStroke(outline);
  }, [points, clamped, size, thinning, smoothing, streamline, options]);

  if (!pathData) return null;
  return <path d={pathData} fill={fill ?? theme.ink} opacity={opacity} />;
};

/** Render a Rough.js Drawable into deterministic React SVG <path> elements. */
const RoughDrawable: React.FC<{drawable: Drawable; opacity?: number}> = ({drawable, opacity = 1}) => {
  const gen = useMemo(() => rough.generator(), []);
  const paths = useMemo(() => gen.toPaths(drawable), [gen, drawable]);
  return (
    <g opacity={opacity}>
      {paths.map((p, idx) => (
        <path
          key={idx}
          d={p.d}
          stroke={p.stroke === 'none' ? 'none' : p.stroke}
          strokeWidth={p.strokeWidth}
          fill={p.fill === 'none' ? 'none' : p.fill}
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      ))}
    </g>
  );
};

export interface RoughCardProps {
  x: number;
  y: number;
  width: number;
  height: number;
  fill?: string;
  stroke?: string;
  fillStyle?: RoughOptions['fillStyle'];
  roughness?: number;
  strokeWidth?: number;
  seed?: number;
  opacity?: number;
}

/** Sketchy hand-inked rectangle/card powered by `roughjs` (MIT). */
export const RoughRect: React.FC<RoughCardProps> = ({
  x,
  y,
  width,
  height,
  fill,
  stroke,
  fillStyle = 'hachure',
  roughness = 1.6,
  strokeWidth = 4.5,
  seed = 42,
  opacity = 1,
}) => {
  const theme = useStudioTheme();
  const drawable = useMemo(() => {
    const gen = rough.generator();
    return gen.rectangle(x, y, width, height, {
      fill: fill ?? theme.paper,
      stroke: stroke ?? theme.ink,
      fillStyle,
      fillWeight: 2.2,
      hachureGap: 10,
      roughness,
      strokeWidth,
      seed,
    });
  }, [x, y, width, height, fill, stroke, fillStyle, roughness, strokeWidth, seed, theme]);

  return <RoughDrawable drawable={drawable} opacity={opacity} />;
};

export interface RoughCircleProps {
  cx: number;
  cy: number;
  diameter: number;
  fill?: string;
  stroke?: string;
  fillStyle?: RoughOptions['fillStyle'];
  roughness?: number;
  strokeWidth?: number;
  seed?: number;
  opacity?: number;
}

/** Sketchy hand-inked circle/badge powered by `roughjs` (MIT). */
export const RoughCircle: React.FC<RoughCircleProps> = ({
  cx,
  cy,
  diameter,
  fill,
  stroke,
  fillStyle = 'cross-hatch',
  roughness = 1.5,
  strokeWidth = 4.5,
  seed = 77,
  opacity = 1,
}) => {
  const theme = useStudioTheme();
  const drawable = useMemo(() => {
    const gen = rough.generator();
    return gen.circle(cx, cy, diameter, {
      fill: fill ?? theme.highlight,
      stroke: stroke ?? theme.ink,
      fillStyle,
      fillWeight: 2,
      hachureGap: 9,
      roughness,
      strokeWidth,
      seed,
    });
  }, [cx, cy, diameter, fill, stroke, fillStyle, roughness, strokeWidth, seed, theme]);

  return <RoughDrawable drawable={drawable} opacity={opacity} />;
};

export interface FlubberMorphProps {
  /** Starting SVG path `d` string */
  fromPath: string;
  /** Target SVG path `d` string */
  toPath: string;
  /** Morph progress in [0..1] */
  progress: number;
  fill?: string;
  stroke?: string;
  strokeWidth?: number;
  maxSegmentLength?: number;
  transform?: string;
  opacity?: number;
}

/**
 * Smooth SVG shape-to-shape comic gag morph powered by `flubber` (MIT).
 * Pre-computes the flubber interpolator once via useMemo for fast 60fps renders.
 */
export const FlubberMorph: React.FC<FlubberMorphProps> = ({
  fromPath,
  toPath,
  progress,
  fill,
  stroke,
  strokeWidth = 6,
  maxSegmentLength = 6,
  transform,
  opacity = 1,
}) => {
  const theme = useStudioTheme();
  const interpolator = useMemo(
    () => flubberInterpolate(fromPath, toPath, {maxSegmentLength}),
    [fromPath, toPath, maxSegmentLength],
  );
  const t = Math.max(0, Math.min(1, progress));
  const d = interpolator(t);

  return (
    <path
      d={d}
      fill={fill ?? theme.accentPrimary}
      stroke={stroke ?? theme.ink}
      strokeWidth={strokeWidth}
      strokeLinejoin="round"
      strokeLinecap="round"
      transform={transform}
      opacity={opacity}
    />
  );
};
