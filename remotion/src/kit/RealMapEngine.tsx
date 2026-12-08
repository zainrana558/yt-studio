import React, {useMemo} from 'react';
import {geoMercator, geoPath, geoInterpolate} from 'd3-geo';
import {feature} from 'topojson-client';
import type {Topology, GeometryCollection} from 'topojson-specification';
import countriesAtlas from 'world-atlas/countries-110m.json';
import {useStudioTheme} from './ThemeContext';
import {TaperedStroke} from './InkPrimitives';
import {uiFont} from './fonts';

export type MapRegionPreset = 'europe' | 'mediterranean' | 'world';

export interface MapCityPin {
  name: string;
  /** [longitude, latitude] */
  coords: [number, number];
  /** Reveal threshold [0..1] along routeProgress */
  revealAt?: number;
}

export interface RealMapEngineProps {
  region?: MapRegionPreset;
  /** Override center [lon, lat] */
  center?: [number, number];
  /** Override Mercator scale */
  scale?: number;
  width?: number;
  height?: number;
  /** ISO 3166-1 numeric IDs (string, e.g. '250' France, '380' Italy) to highlight */
  highlightIds?: string[];
  /** Ordered [lon, lat] waypoints for animated campaign route */
  routeWaypoints?: [number, number][];
  /** Animation progress [0..1] for route drawing */
  routeProgress?: number;
  /** City markers */
  pins?: MapCityPin[];
  /** Optional smooth zoom multiplier (1.0 = base) */
  zoom?: number;
  /** Cut-paper frame border & drop shadow */
  framed?: boolean;
}

const REGION_PRESETS: Record<MapRegionPreset, {center: [number, number]; scale: number}> = {
  europe: {center: [12, 50.5], scale: 1180},
  mediterranean: {center: [15, 40.5], scale: 1350},
  world: {center: [10, 20], scale: 195},
};

/**
 * Offline real-geography vector map engine powered by `d3-geo` + `topojson-client`
 * + `world-atlas` (ISC license, zero map APIs, zero hand-coded potato blobs!).
 */
export const RealMapEngine: React.FC<RealMapEngineProps> = ({
  region = 'europe',
  center,
  scale,
  width = 960,
  height = 760,
  highlightIds = [],
  routeWaypoints = [],
  routeProgress = 1,
  pins = [],
  zoom = 1,
  framed = true,
}) => {
  const theme = useStudioTheme();
  const preset = REGION_PRESETS[region];
  const mapCenter = center ?? preset.center;
  const mapScale = (scale ?? preset.scale) * zoom;

  const {countryPaths, projection} = useMemo(() => {
    const topo = countriesAtlas as unknown as Topology<{countries: GeometryCollection}>;
    const fc = feature(topo, topo.objects.countries);
    const proj = geoMercator()
      .center(mapCenter)
      .scale(mapScale)
      .translate([width / 2, height / 2]);
    const pathGen = geoPath(proj);
    const items = fc.features.map((f, idx) => ({
      id: String(f.id ?? idx),
      d: pathGen(f) ?? '',
    }));
    return {countryPaths: items, projection: proj};
  }, [mapCenter[0], mapCenter[1], mapScale, width, height]);

  // Sample smooth great-circle points across waypoints for TaperedStroke route
  const routePoints = useMemo<[number, number][]>(() => {
    if (routeWaypoints.length < 2) return [];
    const pts: [number, number][] = [];
    const segSamples = 28;
    for (let i = 0; i < routeWaypoints.length - 1; i++) {
      const interp = geoInterpolate(routeWaypoints[i], routeWaypoints[i + 1]);
      for (let s = 0; s <= segSamples; s++) {
        if (i > 0 && s === 0) continue;
        const p = projection(interp(s / segSamples));
        if (p) pts.push([p[0], p[1]]);
      }
    }
    return pts;
  }, [routeWaypoints, projection]);

  const highlightSet = useMemo(() => new Set(highlightIds), [highlightIds]);
  const clampedP = Math.max(0, Math.min(1, routeProgress));
  const headIdx = routePoints.length > 0 ? Math.min(routePoints.length - 1, Math.floor((routePoints.length - 1) * clampedP)) : -1;
  const headPt = headIdx >= 0 ? routePoints[headIdx] : null;
  const clipId = `map-clip-${region}-${width}x${height}`;

  return (
    <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} style={{overflow: 'visible'}}>
      <defs>
        <clipPath id={clipId}>
          <rect x={0} y={0} width={width} height={height} rx={framed ? 24 : 0} />
        </clipPath>
      </defs>

      {/* Cut-paper drop shadow */}
      {framed && (
        <rect x={10} y={14} width={width} height={height} rx={24} fill={theme.ink} opacity={0.18} />
      )}

      <g clipPath={`url(#${clipId})`}>
        {/* Ocean fill + archival cartography graticule lines */}
        <rect x={0} y={0} width={width} height={height} fill={theme.mapOcean} />
        {[0.2, 0.4, 0.6, 0.8].map((f) => (
          <g key={f} opacity={0.18}>
            <line x1={0} y1={height * f} x2={width} y2={height * f} stroke={theme.ink} strokeWidth={1.5} strokeDasharray="8 8" />
            <line x1={width * f} y1={0} x2={width * f} y2={height} stroke={theme.ink} strokeWidth={1.5} strokeDasharray="8 8" />
          </g>
        ))}

        {/* Real world-atlas country polygons */}
        {countryPaths.map((c) => {
          if (!c.d) return null;
          const isHL = highlightSet.has(c.id);
          return (
            <path
              key={c.id}
              d={c.d}
              fill={isHL ? theme.mapLandHighlight : theme.mapLand}
              fillOpacity={isHL ? 0.85 : 0.96}
              stroke={theme.ink}
              strokeWidth={isHL ? 2.6 : 1.5}
              strokeLinejoin="round"
            />
          );
        })}

        {/* Animated Tapered Ink Campaign Route (perfect-freehand) */}
        {routePoints.length >= 2 && clampedP > 0.01 && (
          <TaperedStroke
            points={routePoints}
            progress={clampedP}
            size={12}
            thinning={0.45}
            fill={theme.mapRoute}
          />
        )}

        {/* Active route head pulse */}
        {headPt && clampedP > 0.02 && (
          <g transform={`translate(${headPt[0].toFixed(1)}, ${headPt[1].toFixed(1)})`}>
            <circle cx={0} cy={0} r={14} fill={theme.highlight} opacity={0.45} />
            <circle cx={0} cy={0} r={8} fill={theme.mapRoute} stroke={theme.paper} strokeWidth={3} />
          </g>
        )}

        {/* City pins */}
        {pins.map((pin) => {
          if (pin.revealAt !== undefined && clampedP < pin.revealAt) return null;
          const pt = projection(pin.coords);
          if (!pt) return null;
          return (
            <g key={pin.name} transform={`translate(${pt[0].toFixed(1)}, ${pt[1].toFixed(1)})`}>
              <circle cx={0} cy={0} r={8} fill={theme.highlight} stroke={theme.ink} strokeWidth={3.5} />
              <rect x={12} y={-20} width={Math.max(88, pin.name.length * 14 + 24)} height={34} rx={10} fill={theme.paper} stroke={theme.ink} strokeWidth={3} />
              <text x={24} y={3} fill={theme.ink} fontSize={20} fontWeight={800} fontFamily={uiFont}>
                {pin.name}
              </text>
            </g>
          );
        })}
      </g>

      {/* Archival cut-paper frame border */}
      {framed && (
        <rect
          x={0}
          y={0}
          width={width}
          height={height}
          rx={24}
          fill="none"
          stroke={theme.ink}
          strokeWidth={7}
        />
      )}
    </svg>
  );
};
