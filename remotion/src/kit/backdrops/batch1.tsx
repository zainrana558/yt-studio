import React from 'react';
import {BackdropProps, BACKDROP_GROUND_Y} from './types';
import {
  DaySun,
  DepthFilters,
  FlickeringFlame,
  FlyingBirds,
  NightSkyDecor,
  OutlinedCloud,
  ParallaxLayer,
  SkyGradient,
  useBackdropTime,
  WORLD_COLORS as C,
} from './shared';

/* ============================================================================
 * 1. ANCIENT ROMAN STREET (roman_street)
 * 6 Parallax Layers · 35+ Distinct Elements · Day/Night · Clouds, Birds, Flags, Flickering Braziers
 * ========================================================================== */
export const RomanStreetBackdrop: React.FC<BackdropProps> = ({
  variant = 'day',
  panX = 0,
  animate = true,
  timeSec,
}) => {
  const uid = React.useId().replace(/:/g, '');
  const t = useBackdropTime(animate, timeSec);
  const isNight = variant === 'night';

  const wallLit = isNight ? '#5C6275' : '#EFE2CC';
  const wallShade = isNight ? '#444B5E' : '#D4C1A5';
  const roofLit = isNight ? '#7E3C2B' : C.terracotta;
  const roofShade = isNight ? '#5A281D' : C.terracottaShadow;
  const stoneLit = isNight ? '#68738A' : '#E5D8C3';
  const stoneShade = isNight ? '#4B556B' : '#C3B299';
  const winGlow = isNight ? C.saffron : '#485B73';
  const flagWave = Math.sin(t * 4.2) * 8;

  return (
    <svg viewBox="0 0 1080 1920" width="100%" height="100%" style={{display: 'block'}}>
      <defs>
        <DepthFilters uid={uid} />
      </defs>

      {/* LAYER 1: FAR SKY */}
      <ParallaxLayer speed={0.08} panX={panX}>
        <SkyGradient
          uid={uid}
          top={isNight ? C.nightSkyTop : '#4F8FBF'}
          mid={isNight ? C.nightSkyMid : '#9CC9D9'}
          bottom={isNight ? C.nightSkyLow : '#F8E3C2'}
        />
        {isNight ? <NightSkyDecor t={t} moonX={845} moonY={210} /> : <DaySun x={845} y={220} t={t} warm />}
        <OutlinedCloud x={140} y={240} scale={0.95} t={t} speed={11} variant={variant} />
        <OutlinedCloud x={640} y={335} scale={0.78} t={t} speed={8} variant={variant} />
        <OutlinedCloud x={1020} y={195} scale={0.68} t={t} speed={13} variant={variant} />
        {!isNight && <FlyingBirds baseX={280} baseY={370} t={t} count={4} color={C.ink} speed={22} />}
      </ParallaxLayer>

      {/* LAYER 2: FAR VISTA — Rolling Roman Hills + Distant Aqueduct & Dome Silhouette */}
      <ParallaxLayer speed={0.2} panX={panX} filter={`url(#blur-far-${uid})`} opacity={0.92}>
        <path
          d="M -140 1120 Q 160 880 460 970 Q 780 860 1220 1050 L 1220 1480 L -140 1480 Z"
          fill={isNight ? C.farNightDeep : '#A9BDC7'}
        />
        {/* Distant Pantheon-style dome visible cleanly in the left-center sky gap */}
        <g transform="translate(340, 825)">
          <path d="M -88 45 C -88 -34 88 -34 88 45 Z" fill={isNight ? '#354863' : '#CBBAA3'} stroke={C.ink} strokeWidth={2.5} opacity={0.9} />
          <rect x={-96} y={45} width={192} height={85} fill={isNight ? '#2B3B52' : '#BBA88F'} />
        </g>
        {/* Iconic multi-arch Roman Aqueduct spanning clearly across upper midground */}
        <g fill={isNight ? '#31425B' : '#C6B196'} stroke={C.ink} strokeWidth={2.5} opacity={0.92}>
          <rect x={-100} y={885} width={1280} height={24} />
          {Array.from({length: 11}, (_, i) => {
            const ax = -40 + i * 116;
            return (
              <path
                key={i}
                d={`M ${ax} 909 L ${ax} 1180 L ${ax + 30} 1180 L ${ax + 30} 970 A 28 28 0 0 1 ${ax + 86} 970 L ${ax + 86} 1180 L ${ax + 116} 1180 L ${ax + 116} 909 Z`}
              />
            );
          })}
        </g>
      </ParallaxLayer>

      {/* LAYER 3: MIDGROUND — Forum Triumphal Arch, Tall Cypresses, Tiled Insulae */}
      <ParallaxLayer speed={0.42} panX={panX}>
        {/* Slender Italian Cypress trees */}
        {[170, 225, 860, 920].map((cx, i) => (
          <g key={i} transform={`translate(${cx}, ${1230 - (i % 2) * 35})`}>
            <path
              d="M 0 -195 C -24 -120 -30 -35 -18 40 L 18 40 C 30 -35 24 -120 0 -195 Z"
              fill={isNight ? C.foliageNight : C.foliageDay}
              stroke={C.ink}
              strokeWidth={3.2}
              strokeLinejoin="round"
            />
            <path
              d="M 4 -180 C 18 -115 22 -35 12 38 L 0 38 Z"
              fill={isNight ? C.foliageNightDark : C.foliageDayDark}
            />
          </g>
        ))}

        {/* Midground Triumphal Arch centered softly behind hero space */}
        <g transform="translate(540, 1130)">
          <rect x={-195} y={-205} width={390} height={355} fill={stoneLit} stroke={C.ink} strokeWidth={3.5} />
          <rect x={120} y={-205} width={75} height={355} fill={stoneShade} />
          {/* Attic frieze & inscription band */}
          <rect x={-210} y={-225} width={420} height={34} rx={4} fill={stoneLit} stroke={C.ink} strokeWidth={3.5} />
          <rect x={-145} y={-172} width={290} height={42} rx={3} fill={stoneShade} stroke={C.ink} strokeWidth={3} />
          <line x1={-110} y1={-151} x2={110} y2={-151} stroke={C.ink} strokeWidth={3} strokeDasharray="18 10" opacity={0.5} />
          {/* Central arched opening (reveals sky/depth behind!) */}
          <path
            d="M -78 150 L -78 -20 A 78 78 0 0 1 78 -20 L 78 150 Z"
            fill={isNight ? C.nightSkyLow : '#C9DCE2'}
            stroke={C.ink}
            strokeWidth={3.5}
          />
          {/* Side niche reliefs */}
          {[-140, 140].map((nx, j) => (
            <path
              key={j}
              d={`M ${nx - 22} 55 L ${nx - 22} -20 A 22 22 0 0 1 ${nx + 22} -20 L ${nx + 22} 55 Z`}
              fill={stoneShade}
              stroke={C.ink}
              strokeWidth={3}
            />
          ))}
        </g>
      </ParallaxLayer>

      {/* LAYER 4: NEAR STAGE — Left & Right Roman Facades, Terracotta Roofs, Awnings, Columns, Braziers */}
      <ParallaxLayer speed={0.72} panX={panX}>
        {/* LEFT ROMAN INSULA BUILDING */}
        <g transform="translate(-40, 620)">
          <rect x={0} y={130} width={310} height={735} fill={wallLit} stroke={C.ink} strokeWidth={4} />
          <rect x={245} y={130} width={65} height={735} fill={wallShade} />
          {/* Sloped terracotta barrel-tile roof */}
          <path d="M -25 140 L 145 55 L 335 140 Z" fill={roofLit} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
          <path d="M 145 55 L 335 140 L 235 140 Z" fill={roofShade} />
          {/* Roof ridge tiles */}
          {[20, 75, 130, 185, 240, 290].map((rx, i) => (
            <line key={i} x1={rx} y1={138} x2={145 + (rx - 145) * 0.35} y2={85} stroke={C.ink} strokeWidth={3} opacity={0.45} />
          ))}
          {/* Upper arched windows */}
          {[75, 185].map((wx, i) => (
            <g key={i} transform={`translate(${wx}, 250)`}>
              <path d="M -26 58 L -26 0 A 26 26 0 0 1 26 0 L 26 58 Z" fill={winGlow} stroke={C.ink} strokeWidth={4} />
              <line x1={0} y1={-24} x2={0} y2={58} stroke={C.ink} strokeWidth={3} />
              <line x1={-26} y1={24} x2={26} y2={24} stroke={C.ink} strokeWidth={3} />
              <rect x={-32} y={58} width={64} height={12} rx={3} fill={stoneShade} stroke={C.ink} strokeWidth={3} />
            </g>
          ))}
          {/* Market striped saffron/terracotta awning (no red-white candy stripes!) */}
          <path d="M 28 475 L 298 475 L 320 545 L 18 545 Z" fill={C.saffron} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
          {[75, 165, 255].map((sx, i) => (
            <path key={i} d={`M ${sx} 475 L ${sx + 45} 475 L ${sx + 52} 545 L ${sx + 4} 545 Z`} fill={roofLit} />
          ))}
          <path d="M 28 475 L 298 475 L 320 545 L 18 545 Z" fill="none" stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
          {/* Ground floor shop arch + wooden door */}
          <path d="M 65 865 L 65 620 A 65 65 0 0 1 195 620 L 195 865 Z" fill={isNight ? '#282F40' : '#4E3C34'} stroke={C.ink} strokeWidth={4} />
          {/* Terracotta amphorae beside doorway */}
          <g transform="translate(240, 815)">
            <ellipse cx={0} cy={12} rx={22} ry={34} fill={C.terracotta} stroke={C.ink} strokeWidth={4} />
            <path d="M 6 -20 A 22 34 0 0 1 7 42 Q 20 26 20 4 Z" fill={C.terracottaShadow} />
            <rect x={-11} y={-34} width={22} height={18} rx={4} fill={C.terracotta} stroke={C.ink} strokeWidth={3.5} />
            <path d="M -11 -26 Q -28 -18 -20 4 M 11 -26 Q 28 -18 20 4" fill="none" stroke={C.ink} strokeWidth={3.5} strokeLinecap="round" />
          </g>
        </g>

        {/* RIGHT ROMAN TEMPLE PORTICO & FLUTED COLUMNS */}
        <g transform="translate(790, 580)">
          <rect x={0} y={145} width={330} height={755} fill={wallLit} stroke={C.ink} strokeWidth={4} />
          <rect x={0} y={145} width={58} height={755} fill={wallShade} />
          {/* Triangular pediment & saffron roof trim */}
          <path d="M -30 145 L 165 30 L 355 145 Z" fill={stoneLit} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
          <path d="M 15 130 L 165 56 L 315 130 Z" fill={stoneShade} stroke={C.ink} strokeWidth={3} />
          <rect x={-26} y={145} width={375} height={26} fill={roofLit} stroke={C.ink} strokeWidth={4} />
          {/* Two tall fluted Ionic columns */}
          {[42, 198].map((cx, i) => (
            <g key={i} transform={`translate(${cx}, 171)`}>
              <rect x={-24} y={0} width={48} height={705} fill={stoneLit} stroke={C.ink} strokeWidth={4} />
              <rect x={6} y={0} width={18} height={705} fill={stoneShade} />
              <line x1={-10} y1={24} x2={-10} y2={680} stroke={C.ink} strokeWidth={2.5} opacity={0.35} />
              <line x1={4} y1={24} x2={4} y2={680} stroke={C.ink} strokeWidth={2.5} opacity={0.35} />
              {/* Ionic scroll capital */}
              <rect x={-32} y={0} width={64} height={22} rx={6} fill={stoneLit} stroke={C.ink} strokeWidth={4} />
              <circle cx={-24} cy={22} r={10} fill={stoneLit} stroke={C.ink} strokeWidth={3} />
              <circle cx={24} cy={22} r={10} fill={stoneShade} stroke={C.ink} strokeWidth={3} />
              {/* Plinth base */}
              <rect x={-32} y={688} width={64} height={26} rx={3} fill={stoneShade} stroke={C.ink} strokeWidth={4} />
            </g>
          ))}
          {/* Hanging Cobalt/Saffron Roman banner gently waving */}
          <g transform="translate(120, 210)">
            <line x1={-46} y1={0} x2={46} y2={0} stroke={C.ink} strokeWidth={5} strokeLinecap="round" />
            <path
              d={`M -34 0 L 34 0 L ${(34 + flagWave * 0.6).toFixed(1)} 175 L ${(flagWave).toFixed(1)} 145 L ${(-34 + flagWave * 0.6).toFixed(1)} 175 Z`}
              fill={C.cobalt}
              stroke={C.ink}
              strokeWidth={4}
              strokeLinejoin="round"
            />
            <circle cx={flagWave * 0.3} cy={66} r={18} fill={C.saffron} stroke={C.ink} strokeWidth={3} />
          </g>
        </g>

        {/* Twin bronze street braziers on pedestals with flickering fire */}
        {[292, 782].map((bx, i) => (
          <g key={i} transform={`translate(${bx}, 1315)`}>
            <rect x={-18} y={40} width={36} height={125} fill={stoneShade} stroke={C.ink} strokeWidth={4} />
            <path d="M -32 10 L 32 10 L 22 44 L -22 44 Z" fill={C.tealShadow} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
            <FlickeringFlame x={0} y={10} scale={0.95} t={t} seed={i * 2.5} variant={variant} />
          </g>
        ))}
      </ParallaxLayer>

      {/* LAYER 5: GROUND PLANE — Roman Cobblestone Via (y = 1480 hero contact plane!) */}
      <ParallaxLayer speed={0.88} panX={panX}>
        <rect x={-140} y={BACKDROP_GROUND_Y - 12} width={1360} height={470} fill={isNight ? '#394254' : '#C9B79E'} />
        <rect x={-140} y={BACKDROP_GROUND_Y - 12} width={1360} height={34} fill={isNight ? '#4A5468' : '#DFCFAF'} stroke={C.ink} strokeWidth={4} />
        {/* Perspective curb stones */}
        <line x1={260} y1={BACKDROP_GROUND_Y + 22} x2={-40} y2={1920} stroke={C.ink} strokeWidth={4} opacity={0.5} />
        <line x1={820} y1={BACKDROP_GROUND_Y + 22} x2={1120} y2={1920} stroke={C.ink} strokeWidth={4} opacity={0.5} />
        {/* Polygonal Roman basalt flagstones */}
        {[
          {x: 190, y: 1565, w: 120, h: 42},
          {x: 370, y: 1550, w: 135, h: 46},
          {x: 560, y: 1568, w: 128, h: 44},
          {x: 745, y: 1555, w: 130, h: 44},
          {x: 110, y: 1665, w: 160, h: 56},
          {x: 335, y: 1655, w: 175, h: 60},
          {x: 565, y: 1668, w: 170, h: 58},
          {x: 795, y: 1650, w: 165, h: 56},
          {x: 240, y: 1785, w: 205, h: 68},
          {x: 520, y: 1790, w: 215, h: 70},
        ].map((st, idx) => (
          <rect
            key={idx}
            x={st.x}
            y={st.y}
            width={st.w}
            height={st.h}
            rx={12}
            fill={idx % 2 === 0 ? (isNight ? '#475266' : '#D5C3AA') : (isNight ? '#313A4B' : '#B8A48A')}
            stroke={C.ink}
            strokeWidth={3.5}
            opacity={0.78}
          />
        ))}
      </ParallaxLayer>

      {/* LAYER 6: FOREGROUND FRAMING — Stone Arch Corner & Olive Leaves (subtle depth blur!) */}
      <ParallaxLayer speed={1.18} panX={panX} filter={`url(#blur-fg-${uid})`}>
        <path
          d="M -80 -40 L 230 -40 Q 95 95 25 280 L -80 280 Z"
          fill={isNight ? '#1E2534' : '#7D6A58'}
          stroke={C.ink}
          strokeWidth={5}
        />
        <path
          d="M 1160 -40 L 870 -40 Q 995 85 1065 260 L 1160 260 Z"
          fill={isNight ? '#1E2534' : '#7D6A58'}
          stroke={C.ink}
          strokeWidth={5}
        />
        {/* Lower foreground olive sprigs gently swaying */}
        <g transform={`translate(-10, 1790) rotate(${(Math.sin(t * 1.6) * 3).toFixed(1)})`}>
          <path d="M 0 140 Q 65 40 165 -20" fill="none" stroke={C.ink} strokeWidth={7} strokeLinecap="round" />
          {[
            {x: 55, y: 65, r: -30},
            {x: 95, y: 28, r: -50},
            {x: 135, y: -2, r: -20},
            {x: 105, y: 72, r: 22},
          ].map((lf, idx) => (
            <ellipse
              key={idx}
              cx={lf.x}
              cy={lf.y}
              rx={28}
              ry={12}
              transform={`rotate(${lf.r} ${lf.x} ${lf.y})`}
              fill={isNight ? C.foliageNight : C.foliageDay}
              stroke={C.ink}
              strokeWidth={4}
            />
          ))}
        </g>
        <g transform={`translate(1090, 1810) scale(-1, 1) rotate(${(Math.cos(t * 1.4) * 3).toFixed(1)})`}>
          <path d="M 0 130 Q 60 35 150 -15" fill="none" stroke={C.ink} strokeWidth={7} strokeLinecap="round" />
          {[
            {x: 52, y: 60, r: -28},
            {x: 96, y: 24, r: -46},
            {x: 132, y: -4, r: -18},
          ].map((lf, idx) => (
            <ellipse
              key={idx}
              cx={lf.x}
              cy={lf.y}
              rx={26}
              ry={11}
              transform={`rotate(${lf.r} ${lf.x} ${lf.y})`}
              fill={isNight ? C.foliageNight : C.foliageDay}
              stroke={C.ink}
              strokeWidth={4}
            />
          ))}
        </g>
      </ParallaxLayer>
    </svg>
  );
};

/* ============================================================================
 * 2. GREEK SEA CLIFF (greek_cliff)
 * 6 Parallax Layers · 35+ Distinct Elements · Day/Night · Spinning Windmill, Sea Waves, Sailboat, Gulls
 * ========================================================================== */
export const GreekCliffBackdrop: React.FC<BackdropProps> = ({
  variant = 'day',
  panX = 0,
  animate = true,
  timeSec,
}) => {
  const uid = React.useId().replace(/:/g, '');
  const t = useBackdropTime(animate, timeSec);
  const isNight = variant === 'night';

  const wallLit = isNight ? '#7E8FA6' : C.cream;
  const wallShade = isNight ? '#596A82' : '#DECBB1';
  const domeLit = isNight ? '#1E3C6B' : C.cobalt;
  const domeShade = isNight ? '#14294A' : C.cobaltShadow;
  const seaMain = isNight ? '#193252' : '#2E6FA3';
  const seaDeep = isNight ? '#12253E' : C.cobalt;
  const waveShift = (t * 26) % 160;
  const sailBob = Math.sin(t * 2.1) * 5;
  const millRot = (t * 28) % 360;

  return (
    <svg viewBox="0 0 1080 1920" width="100%" height="100%" style={{display: 'block'}}>
      <defs>
        <DepthFilters uid={uid} />
      </defs>

      {/* LAYER 1: FAR SKY */}
      <ParallaxLayer speed={0.08} panX={panX}>
        <SkyGradient
          uid={uid}
          top={isNight ? C.nightSkyTop : '#2E74B5'}
          mid={isNight ? C.nightSkyMid : '#70B5D9'}
          bottom={isNight ? C.nightSkyLow : '#EAE2CF'}
        />
        {isNight ? <NightSkyDecor t={t} moonX={255} moonY={210} /> : <DaySun x={255} y={210} t={t} />}
        <OutlinedCloud x={460} y={205} scale={0.9} t={t} speed={13} variant={variant} />
        <OutlinedCloud x={910} y={300} scale={0.74} t={t} speed={9} variant={variant} />
        <OutlinedCloud x={80} y={365} scale={0.65} t={t} speed={11} variant={variant} />
        {!isNight && <FlyingBirds baseX={560} baseY={340} t={t} count={5} color={C.ink} speed={26} />}
      </ParallaxLayer>

      {/* LAYER 2: FAR SEA & DISTANT AEGEAN ISLANDS (High Santorini cliff viewpoint -> bright sea visible!) */}
      <ParallaxLayer speed={0.2} panX={panX} filter={`url(#blur-far-${uid})`}>
        {/* Distant volcanic Aegean islands */}
        <path
          d="M -120 905 Q 110 775 320 865 Q 500 815 660 905 Z"
          fill={isNight ? C.farNightDeep : '#7FA5C2'}
        />
        <path
          d="M 690 905 Q 860 800 1060 860 Q 1160 875 1240 905 Z"
          fill={isNight ? '#21334C' : '#8EB2CC'}
        />
        {/* Deep Aegean Sea horizon raised to y = 900 so sparkling waves & sailboat shine clearly behind host! */}
        <rect x={-140} y={900} width={1360} height={600} fill={seaMain} />
        <rect x={-140} y={900} width={1360} height={58} fill={seaDeep} opacity={0.45} />
        {/* Sparkling sun/moon reflection across sea */}
        {Array.from({length: 8}, (_, i) => (
          <rect
            key={i}
            x={215 - (i % 2) * 26 + Math.sin(t * 2 + i) * 14}
            y={925 + i * 26}
            width={116 - i * 7}
            height={7}
            rx={4}
            fill={isNight ? C.cream : C.saffron}
            opacity={isNight ? 0.36 : 0.42}
          />
        ))}
        {/* Gently bobbing Aegean sailboats visible cleanly on left & right of host */}
        <g transform={`translate(${(275 + Math.sin(t * 0.4) * 24).toFixed(1)}, ${(945 + sailBob).toFixed(1)})`}>
          <path d="M -36 0 L 40 0 L 26 16 L -26 16 Z" fill={C.terracotta} stroke={C.ink} strokeWidth={3} strokeLinejoin="round" />
          <path d="M -2 0 L -2 -74 L 34 -10 Z" fill={C.cream} stroke={C.ink} strokeWidth={3} strokeLinejoin="round" />
          <path d="M -6 0 L -6 -58 L -32 -8 Z" fill={C.sand} stroke={C.ink} strokeWidth={3} strokeLinejoin="round" />
        </g>
        <g transform={`translate(${(775 - Math.sin(t * 0.35) * 20).toFixed(1)}, ${(978 - sailBob * 0.8).toFixed(1)}) scale(0.76)`}>
          <path d="M -36 0 L 40 0 L 26 16 L -26 16 Z" fill={C.saffron} stroke={C.ink} strokeWidth={3} strokeLinejoin="round" />
          <path d="M -2 0 L -2 -70 L 32 -10 Z" fill={C.cream} stroke={C.ink} strokeWidth={3} strokeLinejoin="round" />
        </g>
        {/* Rolling Aegean wave ribbons clearly visible across mid-sea */}
        {[1015, 1095, 1180, 1265].map((wy, row) => (
          <path
            key={row}
            d={`M ${-180 + waveShift * (row % 2 === 0 ? 1 : -1)} ${wy} ` +
              Array.from({length: 11}, () => `q 40 -14 80 0 t 80 0`).join(' ')}
            fill="none"
            stroke={isNight ? '#5C88B8' : C.cream}
            strokeWidth={4.5}
            strokeLinecap="round"
            opacity={isNight ? 0.42 : 0.6}
          />
        ))}
      </ParallaxLayer>

      {/* LAYER 3: MIDGROUND — Cliffside Cycladic Village, Blue Domes & Spinning Windmill */}
      <ParallaxLayer speed={0.42} panX={panX}>
        {/* Steep ochre & limestone cliff face tucked on left edge so center sea opens wide! */}
        <path
          d="M -140 940 L 210 995 L 250 1260 L 275 1480 L -140 1480 Z"
          fill={isNight ? '#3C4759' : '#C9AC87'}
          stroke={C.ink}
          strokeWidth={3.5}
        />
        <path d="M 115 975 L 210 995 L 250 1260 L 175 1300 Z" fill={isNight ? '#2B3545' : '#AE8E6A'} />

        {/* Iconic Cycladic Windmill with rotating wooden/cloth sails on left cliff */}
        <g transform="translate(125, 795)">
          <path d="M -52 190 L -42 0 L 42 0 L 52 190 Z" fill={wallLit} stroke={C.ink} strokeWidth={4} />
          <path d="M 16 0 L 42 0 L 52 190 L 18 190 Z" fill={wallShade} />
          <path d="M -50 4 L 0 -58 L 50 4 Z" fill={C.terracotta} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
          <rect x={-14} y={62} width={28} height={38} rx={4} fill={isNight ? C.saffron : C.cobalt} stroke={C.ink} strokeWidth={3.5} />
          {/* Rotating 8-spoke windmill wheel */}
          <g transform={`translate(0, -10) rotate(${millRot.toFixed(1)})`}>
            {Array.from({length: 6}, (_, k) => (
              <g key={k} transform={`rotate(${k * 60})`}>
                <line x1={0} y1={0} x2={0} y2={-112} stroke={C.ink} strokeWidth={4} strokeLinecap="round" />
                <polygon points="0,-32 22,-42 18,-102 0,-106" fill={C.cream} stroke={C.ink} strokeWidth={3} strokeLinejoin="round" />
              </g>
            ))}
            <circle cx={0} cy={0} r={12} fill={C.saffron} stroke={C.ink} strokeWidth={3.5} />
          </g>
        </g>

        {/* Right cliffside whitewashed chapel with Cobalt dome & bell tower */}
        <g transform="translate(860, 790)">
          <path d="M -120 155 L 240 155 L 240 690 L -190 690 L -160 320 Z" fill={isNight ? '#3C4759' : '#C9AC87'} stroke={C.ink} strokeWidth={3.5} />
          <rect x={-80} y={10} width={210} height={155} fill={wallLit} stroke={C.ink} strokeWidth={4} />
          <rect x={68} y={10} width={62} height={155} fill={wallShade} />
          {/* Cobalt Blue Dome + cross */}
          <path d="M -56 12 A 76 76 0 0 1 96 12 Z" fill={domeLit} stroke={C.ink} strokeWidth={4} />
          <path d="M 30 -60 A 76 76 0 0 1 96 12 L 42 12 Z" fill={domeShade} />
          <path d="M 20 -64 L 20 -94 M 8 -82 L 32 -82" stroke={C.ink} strokeWidth={4} strokeLinecap="round" />
          {/* Glowing chapel windows */}
          {[-34, 20, 74].map((wx, i) => (
            <path
              key={i}
              d={`M ${wx - 14} 110 L ${wx - 14} 68 A 14 14 0 0 1 ${wx + 14} 68 L ${wx + 14} 110 Z`}
              fill={isNight ? C.saffron : C.cobalt}
              stroke={C.ink}
              strokeWidth={3.5}
            />
          ))}
        </g>
      </ParallaxLayer>

      {/* LAYER 4: NEAR STAGE — Whitewashed Cliffside Balustrade, Stone Arches, Lanterns, Terracotta Pots & Olive Tree */}
      <ParallaxLayer speed={0.72} panX={panX}>
        {/* Left whitewashed courtyard wall & arched gate */}
        <g transform="translate(-40, 1020)">
          <rect x={0} y={70} width={280} height={395} fill={wallLit} stroke={C.ink} strokeWidth={4} />
          <rect x={225} y={70} width={55} height={395} fill={wallShade} />
          {/* Cobalt painted wooden shuttered window */}
          <rect x={65} y={145} width={96} height={110} fill={isNight ? C.saffron : '#2B4263'} stroke={C.ink} strokeWidth={4} />
          <rect x={28} y={145} width={37} height={110} fill={domeLit} stroke={C.ink} strokeWidth={3.5} />
          <rect x={161} y={145} width={37} height={110} fill={domeShade} stroke={C.ink} strokeWidth={3.5} />
          {/* Terracotta pot with lush bougainvillea coral blooms */}
          <g transform="translate(230, 405)">
            <path d="M -30 0 L 30 0 L 22 58 L -22 58 Z" fill={C.terracotta} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
            <circle cx={-12} cy={-16} r={22} fill={isNight ? C.foliageNight : C.foliageDay} stroke={C.ink} strokeWidth={3.5} />
            <circle cx={14} cy={-22} r={24} fill={isNight ? C.foliageNight : C.foliageDayLight} stroke={C.ink} strokeWidth={3.5} />
            <circle cx={-16} cy={-26} r={9} fill={C.blush} stroke={C.ink} strokeWidth={2.5} />
            <circle cx={18} cy={-32} r={10} fill={C.blush} stroke={C.ink} strokeWidth={2.5} />
            <circle cx={2} cy={-12} r={8} fill={C.blush} stroke={C.ink} strokeWidth={2.5} />
          </g>
        </g>

        {/* Low whitewashed stone parapet wall along cliff edge (keeps center behind Cyrus open!) */}
        <g transform="translate(235, 1345)">
          <rect x={0} y={12} width={610} height={125} fill={wallLit} stroke={C.ink} strokeWidth={4} />
          <rect x={-12} y={0} width={634} height={24} rx={6} fill={wallShade} stroke={C.ink} strokeWidth={4} />
          {/* Cobalt tile accents along parapet */}
          {[75, 225, 375, 525].map((px, i) => (
            <rect key={i} x={px} y={48} width={44} height={44} rx={4} fill={domeLit} stroke={C.ink} strokeWidth={3} opacity={0.85} />
          ))}
        </g>

        {/* Right cliffside stone pillar + wrought iron lantern + olive tree */}
        <g transform="translate(845, 960)">
          <rect x={0} y={120} width={285} height={405} fill={wallLit} stroke={C.ink} strokeWidth={4} />
          <rect x={0} y={120} width={48} height={405} fill={wallShade} />
          {/* Terracotta amphorae on terrace */}
          <ellipse cx={-34} cy={476} rx={24} ry={38} fill={C.terracotta} stroke={C.ink} strokeWidth={4} />
          <rect x={-46} y={425} width={24} height={18} rx={4} fill={C.terracottaShadow} stroke={C.ink} strokeWidth={3.5} />
          {/* Wall lantern glowing warmly at night */}
          <g transform="translate(-26, 260)">
            <path d="M 26 0 L 0 0 L 0 24" fill="none" stroke={C.ink} strokeWidth={4.5} strokeLinecap="round" />
            <rect x={-14} y={24} width={28} height={38} rx={6} fill={isNight ? C.saffron : C.cream} stroke={C.ink} strokeWidth={3.5} />
            {isNight && <circle cx={0} cy={43} r={44} fill={C.saffron} opacity={0.28} />}
          </g>
        </g>
      </ParallaxLayer>

      {/* LAYER 5: GROUND PLANE — Sun-baked Whitewashed Flagstone Terrace (y = 1480!) */}
      <ParallaxLayer speed={0.88} panX={panX}>
        <rect x={-140} y={BACKDROP_GROUND_Y - 10} width={1360} height={460} fill={isNight ? '#465469' : '#ECE0CE'} />
        <line x1={-140} y1={BACKDROP_GROUND_Y - 10} x2={1220} y2={BACKDROP_GROUND_Y - 10} stroke={C.ink} strokeWidth={5} />
        {/* Flagstone terrace slabs with subtle turquoise/sand grout */}
        {[
          {x: 60, y: 1520, w: 220, h: 68},
          {x: 315, y: 1515, w: 245, h: 72},
          {x: 595, y: 1522, w: 230, h: 66},
          {x: 860, y: 1518, w: 210, h: 68},
          {x: 130, y: 1625, w: 260, h: 82},
          {x: 425, y: 1620, w: 270, h: 86},
          {x: 730, y: 1630, w: 255, h: 80},
          {x: 220, y: 1750, w: 300, h: 95},
          {x: 565, y: 1755, w: 310, h: 92},
        ].map((tile, i) => (
          <rect
            key={i}
            x={tile.x}
            y={tile.y}
            width={tile.w}
            height={tile.h}
            rx={10}
            fill={i % 2 === 0 ? (isNight ? '#53647D' : C.cream) : (isNight ? '#3D4B61' : '#DFD0BA')}
            stroke={C.ink}
            strokeWidth={3.5}
            opacity={0.72}
          />
        ))}
      </ParallaxLayer>

      {/* LAYER 6: FOREGROUND FRAMING — Swaying Olive Branches & Coral Blooms */}
      <ParallaxLayer speed={1.18} panX={panX} filter={`url(#blur-fg-${uid})`}>
        <g transform={`translate(-30, 80) rotate(${(Math.sin(t * 1.4) * 2.5).toFixed(1)})`}>
          <path d="M 0 0 Q 115 70 215 170" fill="none" stroke={C.ink} strokeWidth={8} strokeLinecap="round" />
          {[
            {x: 70, y: 38, r: 22},
            {x: 125, y: 84, r: 38},
            {x: 178, y: 132, r: 18},
            {x: 88, y: 92, r: -18},
          ].map((lf, i) => (
            <ellipse
              key={i}
              cx={lf.x}
              cy={lf.y}
              rx={30}
              ry={13}
              transform={`rotate(${lf.r} ${lf.x} ${lf.y})`}
              fill={isNight ? C.foliageNight : C.foliageDay}
              stroke={C.ink}
              strokeWidth={4}
            />
          ))}
          <circle cx={155} cy={104} r={14} fill={C.blush} stroke={C.ink} strokeWidth={3} />
          <circle cx={192} cy={148} r={12} fill={C.blush} stroke={C.ink} strokeWidth={3} />
        </g>
        <g transform={`translate(1110, 1790) scale(-1, 1) rotate(${(Math.cos(t * 1.5) * 2.8).toFixed(1)})`}>
          <path d="M 0 130 Q 80 40 185 -15" fill="none" stroke={C.ink} strokeWidth={8} strokeLinecap="round" />
          {[
            {x: 68, y: 58, r: -28},
            {x: 120, y: 18, r: -42},
            {x: 165, y: -6, r: -16},
          ].map((lf, i) => (
            <ellipse
              key={i}
              cx={lf.x}
              cy={lf.y}
              rx={28}
              ry={12}
              transform={`rotate(${lf.r} ${lf.x} ${lf.y})`}
              fill={isNight ? C.foliageNight : C.foliageDay}
              stroke={C.ink}
              strokeWidth={4}
            />
          ))}
          <circle cx={136} cy={4} r={13} fill={C.blush} stroke={C.ink} strokeWidth={3} />
        </g>
      </ParallaxLayer>
    </svg>
  );
};

/* ============================================================================
 * 3. EGYPTIAN DESERT WITH PYRAMIDS (egyptian_desert)
 * 6 Parallax Layers · 35+ Distinct Elements · Day/Night · Pyramids, Sphinx, Swaying Palms, Obelisk, Sand Drift
 * ========================================================================== */
export const EgyptianDesertBackdrop: React.FC<BackdropProps> = ({
  variant = 'day',
  panX = 0,
  animate = true,
  timeSec,
}) => {
  const uid = React.useId().replace(/:/g, '');
  const t = useBackdropTime(animate, timeSec);
  const isNight = variant === 'night';

  const duneFar = isNight ? '#2B3A54' : '#E3B474';
  const duneMid = isNight ? '#354866' : C.sand;
  const duneNear = isNight ? '#3E516E' : '#DEB377';
  const pyrLit = isNight ? '#5C6F8C' : '#F0C982';
  const pyrShade = isNight ? '#34435C' : '#BE8D4F';
  const palmSway = Math.sin(t * 1.8) * 5;
  const sandDrift = (t * 44) % 360;

  return (
    <svg viewBox="0 0 1080 1920" width="100%" height="100%" style={{display: 'block'}}>
      <defs>
        <DepthFilters uid={uid} />
      </defs>

      {/* LAYER 1: FAR SKY */}
      <ParallaxLayer speed={0.08} panX={panX}>
        <SkyGradient
          uid={uid}
          top={isNight ? C.nightSkyTop : '#D97B4A'}
          mid={isNight ? C.nightSkyMid : '#F2B872'}
          bottom={isNight ? C.nightSkyLow : '#FCE9C7'}
        />
        {isNight ? (
          <NightSkyDecor t={t} moonX={540} moonY={245} moonR={60} crescent={false} starCount={34} />
        ) : (
          <DaySun x={540} y={265} r={76} t={t} warm />
        )}
        <OutlinedCloud x={130} y={220} scale={0.86} t={t} speed={10} variant={variant} tint={isNight ? undefined : '#FCEAD2'} />
        <OutlinedCloud x={820} y={295} scale={0.72} t={t} speed={8} variant={variant} tint={isNight ? undefined : '#FCEAD2'} />
        {!isNight && <FlyingBirds baseX={210} baseY={420} t={t} count={4} color={C.ink} speed={20} />}
      </ParallaxLayer>

      {/* LAYER 2: FAR VISTA — Three Iconic Giza Pyramids & Far Sahara Dunes */}
      <ParallaxLayer speed={0.2} panX={panX} filter={`url(#blur-far-${uid})`}>
        {/* Great Pyramid (left-center — majestic towering silhouette above host shoulders!) */}
        <g transform="translate(305, 1085)">
          <polygon points="-285,0 0,-425 285,0" fill={pyrLit} stroke={C.ink} strokeWidth={3.5} strokeLinejoin="round" />
          <polygon points="0,-425 285,0 68,0" fill={pyrShade} />
          {/* Golden capstone */}
          <polygon points="-42,-362 0,-425 42,-362 12,-362" fill={C.saffron} stroke={C.ink} strokeWidth={3} strokeLinejoin="round" />
          {/* Limestone block rows */}
          {[-280, -210, -140, -70].map((ry, i) => (
            <line key={i} x1={-(285 * (1 + ry / 425)) * 0.85} y1={ry} x2={285 * (1 + ry / 425) * 0.85} y2={ry} stroke={C.ink} strokeWidth={2} opacity={0.22} />
          ))}
        </g>
        {/* Second Pyramid (right) */}
        <g transform="translate(805, 1095)">
          <polygon points="-205,0 0,-295 205,0" fill={pyrLit} stroke={C.ink} strokeWidth={3.5} strokeLinejoin="round" />
          <polygon points="0,-295 205,0 50,0" fill={pyrShade} />
          <polygon points="-30,-252 0,-295 30,-252" fill={C.saffronShadow} stroke={C.ink} strokeWidth={2.5} />
        </g>
        {/* Third Smaller Pyramid (far left) */}
        <g transform="translate(65, 1110)">
          <polygon points="-135,0 0,-185 135,0" fill={pyrLit} stroke={C.ink} strokeWidth={3} strokeLinejoin="round" />
          <polygon points="0,-185 135,0 32,0" fill={pyrShade} />
        </g>
        {/* Distant sweeping sand ridge */}
        <path
          d="M -140 1080 Q 180 1020 510 1090 Q 820 1030 1220 1095 L 1220 1480 L -140 1480 Z"
          fill={duneFar}
          stroke={C.ink}
          strokeWidth={3}
        />
      </ParallaxLayer>

      {/* LAYER 3: MIDGROUND — Sphinx Silhouette, Camel Caravan, Oasis Pool & Palm Trees */}
      <ParallaxLayer speed={0.42} panX={panX}>
        {/* Mid desert dune wave */}
        <path
          d="M -140 1210 Q 220 1125 580 1205 Q 920 1135 1220 1220 L 1220 1490 L -140 1490 Z"
          fill={duneMid}
          stroke={C.ink}
          strokeWidth={3.5}
        />
        {/* Iconic Sphinx silhouette on right-mid ridge */}
        <g transform="translate(835, 1165)">
          <path
            d="M -115 20 L -115 -14 Q -80 -22 -42 -18 L -28 -62 Q -12 -98 18 -96 Q 48 -94 52 -58 L 62 -28 L 94 -22 Q 112 -18 112 20 Z"
            fill={pyrShade}
            stroke={C.ink}
            strokeWidth={3.5}
            strokeLinejoin="round"
          />
          <path d="M -8 -90 L 34 -88 L 40 -52 L -16 -52 Z" fill={pyrLit} opacity={0.45} />
        </g>
        {/* Tiny distant camel caravan silhouettes unobstructed on left ridge */}
        {[175, 225, 275].map((cx, i) => (
          <g key={i} transform={`translate(${cx}, ${1166 - i * 2}) scale(0.55)`} fill={C.ink} opacity={0.78}>
            <ellipse cx={0} cy={-26} rx={22} ry={14} />
            <circle cx={-4} cy={-38} r={11} />
            <path d="M 18 -30 Q 32 -42 36 -54 L 46 -50 L 36 -26 Z" />
            <line x1={-12} y1={-14} x2={-14} y2={8} stroke={C.ink} strokeWidth={5} strokeLinecap="round" />
            <line x1={10} y1={-14} x2={12} y2={8} stroke={C.ink} strokeWidth={5} strokeLinecap="round" />
          </g>
        ))}
        {/* Shimmering Oasis pool tucked mid-left */}
        <ellipse
          cx={235}
          cy={1315}
          rx={155}
          ry={28}
          fill={isNight ? '#214569' : C.teal}
          stroke={C.ink}
          strokeWidth={3.5}
        />
        <ellipse cx={215} cy={1312} rx={92} ry={10} fill={isNight ? '#3A6A96' : '#6EB7BF'} opacity={0.55} />
      </ParallaxLayer>

      {/* LAYER 4: NEAR STAGE — Carved Sandstone Obelisk, Swaying Oasis Date Palms, Temple Ruin Blocks, Torch */}
      <ParallaxLayer speed={0.72} panX={panX}>
        {/* Left Carved Egyptian Obelisk with hieroglyph ticks */}
        <g transform="translate(125, 810)">
          <polygon points="-44,655 -28,70 0,0 28,70 44,655" fill={pyrLit} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
          <polygon points="0,0 28,70 44,655 12,655" fill={pyrShade} />
          <polygon points="-28,70 0,0 28,70" fill={C.saffron} stroke={C.ink} strokeWidth={3.5} strokeLinejoin="round" />
          {/* Hieroglyphic cartouche column */}
          {Array.from({length: 8}, (_, k) => (
            <g key={k} transform={`translate(-8, ${125 + k * 58})`} stroke={C.ink} strokeWidth={2.8} opacity={0.55}>
              {k % 2 === 0 ? (
                <rect x={-10} y={-12} width={20} height={24} rx={8} fill="none" />
              ) : (
                <path d="M -10 0 L 10 0 M 0 -10 L 0 12" strokeLinecap="round" />
              )}
            </g>
          ))}
          <rect x={-62} y={640} width={124} height={36} rx={4} fill={pyrShade} stroke={C.ink} strokeWidth={4} />
        </g>

        {/* Swaying Oasis Date Palms on Right */}
        {[
          {x: 925, y: 1475, h: 470, flip: 1},
          {x: 1015, y: 1485, h: 390, flip: -1},
        ].map((palm, idx) => (
          <g key={idx} transform={`translate(${palm.x}, ${palm.y})`}>
            <path
              d={`M -16 0 Q ${palm.flip * 35} ${-palm.h * 0.5} ${(palm.flip * 10 + palmSway * 0.6).toFixed(1)} ${-palm.h} L ${(palm.flip * 28 + palmSway * 0.6).toFixed(1)} ${-palm.h} Q ${palm.flip * 55} ${-palm.h * 0.5} 18 0 Z`}
              fill={isNight ? '#3D3738' : '#8F6341'}
              stroke={C.ink}
              strokeWidth={4}
              strokeLinejoin="round"
            />
            {/* Palm fronds swaying smoothly */}
            <g transform={`translate(${(palm.flip * 18 + palmSway * 0.6).toFixed(1)}, ${-palm.h}) rotate(${(palmSway * 0.9).toFixed(1)})`}>
              {[-135, -95, -50, -10, 32, 75].map((ang, fIdx) => (
                <path
                  key={fIdx}
                  transform={`rotate(${ang})`}
                  d="M 0 0 Q 65 -42 135 8 Q 68 -8 0 12 Z"
                  fill={fIdx % 2 === 0 ? (isNight ? C.foliageNight : C.foliageDay) : (isNight ? C.foliageNightDark : C.foliageDayLight)}
                  stroke={C.ink}
                  strokeWidth={3.5}
                  strokeLinejoin="round"
                />
              ))}
              {/* Date clusters */}
              <circle cx={-12} cy={14} r={10} fill={C.terracotta} stroke={C.ink} strokeWidth={3} />
              <circle cx={10} cy={16} r={10} fill={C.terracottaShadow} stroke={C.ink} strokeWidth={3} />
            </g>
          </g>
        ))}

        {/* Campfire / sandstone torch near obelisk */}
        <g transform="translate(238, 1345)">
          <rect x={-14} y={24} width={28} height={110} fill={pyrShade} stroke={C.ink} strokeWidth={4} />
          <path d="M -26 0 L 26 0 L 18 28 L -18 28 Z" fill={C.saffronShadow} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
          <FlickeringFlame x={0} y={0} scale={0.9} t={t} seed={4.2} variant={variant} />
        </g>
      </ParallaxLayer>

      {/* LAYER 5: GROUND PLANE — Rippled Sahara Desert Floor (y = 1480!) */}
      <ParallaxLayer speed={0.88} panX={panX}>
        <path
          d={`M -140 ${BACKDROP_GROUND_Y - 12} Q 240 ${BACKDROP_GROUND_Y - 26} 540 ${BACKDROP_GROUND_Y - 10} Q 860 ${BACKDROP_GROUND_Y + 4} 1220 ${BACKDROP_GROUND_Y - 14} L 1220 1940 L -140 1940 Z`}
          fill={duneNear}
          stroke={C.ink}
          strokeWidth={4.5}
        />
        {/* Wind-sculpted sand ripple ribbons */}
        {[1555, 1645, 1745, 1845].map((ry, i) => (
          <path
            key={i}
            d={`M ${-60 + (i % 2) * 80} ${ry} Q 260 ${ry - 22} 540 ${ry + 6} Q 840 ${ry + 28} 1160 ${ry - 14}`}
            fill="none"
            stroke={isNight ? '#586F91' : C.sandShadow}
            strokeWidth={6}
            strokeLinecap="round"
            opacity={0.75}
          />
        ))}
        {/* Scattered sandstone rocks & half-buried relic slab */}
        <path d="M 80 1560 L 168 1545 L 185 1595 L 72 1600 Z" fill={pyrShade} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
        <ellipse cx={865} cy={1565} rx={42} ry={18} fill={pyrShade} stroke={C.ink} strokeWidth={4} />
        {/* Ambient blowing sand wisps */}
        {[0, 1, 2].map((w) => (
          <path
            key={w}
            d={`M ${((w * 380 + sandDrift) % 1300) - 120} ${1510 + w * 95} Q ${((w * 380 + sandDrift) % 1300) - 20} ${1495 + w * 95} ${((w * 380 + sandDrift) % 1300) + 95} ${1512 + w * 95}`}
            fill="none"
            stroke={isNight ? C.cream : '#FFF4E4'}
            strokeWidth={3.5}
            strokeLinecap="round"
            opacity={0.32}
          />
        ))}
      </ParallaxLayer>

      {/* LAYER 6: FOREGROUND FRAMING — Sandstone Temple Corner & Desert Scrub Silhouette */}
      <ParallaxLayer speed={1.18} panX={panX} filter={`url(#blur-fg-${uid})`}>
        <path
          d="M -60 1690 L 145 1740 L 210 1940 L -60 1940 Z"
          fill={isNight ? '#1D2738' : '#966A3E'}
          stroke={C.ink}
          strokeWidth={5}
          strokeLinejoin="round"
        />
        <path
          d="M 1140 1660 L 945 1735 L 875 1940 L 1140 1940 Z"
          fill={isNight ? '#1D2738' : '#966A3E'}
          stroke={C.ink}
          strokeWidth={5}
          strokeLinejoin="round"
        />
        {/* Framing palm frond tip upper right */}
        <g transform={`translate(1110, 130) rotate(${(palmSway * 0.7).toFixed(1)})`}>
          <path d="M 20 0 Q -95 45 -185 120 Q -70 72 20 32 Z" fill={isNight ? C.foliageNightDark : C.foliageDayDark} stroke={C.ink} strokeWidth={4} />
          <path d="M 20 35 Q -80 95 -140 175 Q -45 110 20 68 Z" fill={isNight ? C.foliageNight : C.foliageDay} stroke={C.ink} strokeWidth={4} />
        </g>
      </ParallaxLayer>
    </svg>
  );
};

/* ============================================================================
 * 4. MEDIEVAL CASTLE (medieval_castle)
 * 6 Parallax Layers · 38+ Distinct Elements · Day/Night · Castle Keep, Flapping Banners, Drawbridge, Torches
 * ========================================================================== */
export const MedievalCastleBackdrop: React.FC<BackdropProps> = ({
  variant = 'day',
  panX = 0,
  animate = true,
  timeSec,
}) => {
  const uid = React.useId().replace(/:/g, '');
  const t = useBackdropTime(animate, timeSec);
  const isNight = variant === 'night';

  const stoneLit = isNight ? C.stoneNight : C.stoneLit;
  const stoneMid = isNight ? '#37465D' : C.stoneMid;
  const stoneDark = isNight ? C.stoneNightDark : C.stoneDark;
  const roofFill = isNight ? '#1A3459' : C.cobalt;
  const roofShade = isNight ? '#112440' : C.cobaltShadow;
  const winGlow = isNight ? C.saffron : '#3B4D66';
  const flagWave = Math.sin(t * 5.2) * 10;

  return (
    <svg viewBox="0 0 1080 1920" width="100%" height="100%" style={{display: 'block'}}>
      <defs>
        <DepthFilters uid={uid} />
      </defs>

      {/* LAYER 1: FAR SKY */}
      <ParallaxLayer speed={0.08} panX={panX}>
        <SkyGradient
          uid={uid}
          top={isNight ? C.nightSkyTop : '#4A7FA8'}
          mid={isNight ? C.nightSkyMid : '#87B5CC'}
          bottom={isNight ? C.nightSkyLow : '#EAE1CE'}
        />
        {isNight ? <NightSkyDecor t={t} moonX={210} moonY={215} /> : <DaySun x={210} y={215} t={t} />}
        <OutlinedCloud x={390} y={195} scale={0.95} t={t} speed={12} variant={variant} />
        <OutlinedCloud x={870} y={280} scale={0.8} t={t} speed={9} variant={variant} />
        <OutlinedCloud x={65} y={355} scale={0.68} t={t} speed={14} variant={variant} />
        <FlyingBirds baseX={640} baseY={310} t={t} count={4} color={isNight ? C.cream : C.ink} speed={24} />
      </ParallaxLayer>

      {/* LAYER 2: FAR VISTA — Layered Rolling Highlands & Pine Ridges */}
      <ParallaxLayer speed={0.2} panX={panX} filter={`url(#blur-far-${uid})`}>
        <path
          d="M -140 1160 Q 190 920 510 1045 Q 840 905 1220 1110 L 1220 1480 L -140 1480 Z"
          fill={isNight ? C.farNightDeep : '#7F9FB0'}
        />
        <path
          d="M -140 1245 Q 270 1085 620 1185 Q 920 1095 1220 1210 L 1220 1480 L -140 1480 Z"
          fill={isNight ? '#21344A' : '#58827B'}
        />
      </ParallaxLayer>

      {/* LAYER 3: MIDGROUND — Iconic Turreted Medieval Castle Keep + Flapping Banners (soaring cleanly above host!) */}
      <ParallaxLayer speed={0.42} panX={panX}>
        <g transform="translate(540, 1015)">
          {/* Central high keep tower (rises cleanly above Cyrus's head with clear spire & banner!) */}
          <rect x={-115} y={-505} width={230} height={660} fill={stoneLit} stroke={C.ink} strokeWidth={4} />
          <rect x={58} y={-505} width={57} height={660} fill={stoneMid} />
          {/* Pointed Cobalt turret spire + waving Saffron pennant */}
          <polygon points="-132,-505 0,-672 132,-505" fill={roofFill} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
          <polygon points="0,-672 132,-505 30,-505" fill={roofShade} />
          <line x1={0} y1={-672} x2={0} y2={-748} stroke={C.ink} strokeWidth={5} strokeLinecap="round" />
          <path
            d={`M 0 -742 Q 40 ${(-754 + flagWave).toFixed(1)} 88 ${(-730 - flagWave * 0.6).toFixed(1)} Q 42 ${(-712 + flagWave * 0.5).toFixed(1)} 0 -714 Z`}
            fill={C.saffron}
            stroke={C.ink}
            strokeWidth={3.5}
            strokeLinejoin="round"
          />

          {/* Twin flanking castle towers widened cleanly around Cyrus */}
          {[-285, 285].map((tx, i) => (
            <g key={i} transform={`translate(${tx}, -310)`}>
              <rect x={-72} y={0} width={144} height={445} fill={stoneLit} stroke={C.ink} strokeWidth={4} />
              <rect x={34} y={0} width={38} height={445} fill={stoneMid} />
              {/* Crenellations */}
              {[-76, -34, 8, 50].map((cx, c) => (
                <rect key={c} x={cx} y={-24} width={26} height={28} fill={stoneLit} stroke={C.ink} strokeWidth={3.5} />
              ))}
              <polygon points="-80,-24 0,-138 80,-24" fill={roofFill} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
              <polygon points="0,-138 80,-24 18,-24" fill={roofShade} />
              {/* Flapping Terracotta banner */}
              <line x1={0} y1={-138} x2={0} y2={-194} stroke={C.ink} strokeWidth={4} strokeLinecap="round" />
              <path
                d={`M 0 -190 Q 28 ${(-198 - flagWave).toFixed(1)} 62 ${(-178 + flagWave * 0.7).toFixed(1)} L 0 -164 Z`}
                fill={C.terracotta}
                stroke={C.ink}
                strokeWidth={3}
                strokeLinejoin="round"
              />
              {/* Lit arched arrow-slit windows */}
              {[68, 175].map((wy, w) => (
                <path
                  key={w}
                  d={`M -15 ${wy + 42} L -15 ${wy} A 15 15 0 0 1 15 ${wy} L 15 ${wy + 42} Z`}
                  fill={winGlow}
                  stroke={C.ink}
                  strokeWidth={3.5}
                />
              ))}
            </g>
          ))}

          {/* Connecting battlement curtain wall & central arched gatehouse */}
          <rect x={-195} y={-155} width={390} height={325} fill={stoneMid} stroke={C.ink} strokeWidth={4} />
          {[-175, -115, -55, 5, 65, 125].map((bx, b) => (
            <rect key={b} x={bx} y={-182} width={38} height={30} fill={stoneLit} stroke={C.ink} strokeWidth={3.5} />
          ))}
          {/* Iron portcullis gate */}
          <path
            d="M -68 170 L -68 -8 A 68 68 0 0 1 68 -8 L 68 170 Z"
            fill={isNight ? '#1D2433' : '#3C3338'}
            stroke={C.ink}
            strokeWidth={4}
          />
          {[-40, -14, 14, 40].map((gx, g) => (
            <line key={g} x1={gx} y1={-62} x2={gx} y2={165} stroke={C.ink} strokeWidth={3.5} opacity={0.7} />
          ))}
          {[15, 65, 115].map((gy, g) => (
            <line key={g} x1={-64} y1={gy} x2={64} y2={gy} stroke={C.ink} strokeWidth={3.5} opacity={0.7} />
          ))}
          {/* Central tower high windows */}
          {[-345, -245].map((wy, i) => (
            <path
              key={i}
              d={`M -20 ${wy + 52} L -20 ${wy} A 20 20 0 0 1 20 ${wy} L 20 ${wy + 52} Z`}
              fill={winGlow}
              stroke={C.ink}
              strokeWidth={3.5}
            />
          ))}
        </g>

        {/* Pine cluster behind walls */}
        {[95, 165, 925, 995].map((px, i) => (
          <g key={i} transform={`translate(${px}, ${1265 - (i % 2) * 32})`}>
            <polygon points="0,-165 -52,-40 52,-40" fill={isNight ? C.foliageNight : C.foliageDay} stroke={C.ink} strokeWidth={3.5} strokeLinejoin="round" />
            <polygon points="0,-115 -64,25 64,25" fill={isNight ? C.foliageNightDark : C.foliageDayDark} stroke={C.ink} strokeWidth={3.5} strokeLinejoin="round" />
          </g>
        ))}
      </ParallaxLayer>

      {/* LAYER 4: NEAR STAGE — Courtyard Stone Parapet Walls, Wooden Supply Barrels, Hanging Heraldic Shields & Wall Torches */}
      <ParallaxLayer speed={0.72} panX={panX}>
        {/* Left courtyard fortress tower edge */}
        <g transform="translate(-55, 865)">
          <rect x={0} y={0} width={255} height={615} fill={stoneLit} stroke={C.ink} strokeWidth={4} />
          <rect x={198} y={0} width={57} height={615} fill={stoneDark} />
          {/* Stone brick texture accents */}
          <rect x={45} y={115} width={68} height={32} rx={3} fill={stoneMid} stroke={C.ink} strokeWidth={3} opacity={0.65} />
          <rect x={125} y={245} width={58} height={30} rx={3} fill={stoneMid} stroke={C.ink} strokeWidth={3} opacity={0.65} />
          <rect x={58} y={405} width={74} height={32} rx={3} fill={stoneMid} stroke={C.ink} strokeWidth={3} opacity={0.65} />
          {/* Heraldic Cobalt & Saffron shield mounted on stone */}
          <g transform="translate(132, 320)">
            <path d="M -36 -42 L 36 -42 L 36 4 Q 32 42 0 58 Q -32 42 -36 4 Z" fill={C.cobalt} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
            <path d="M 0 -42 L 36 -42 L 36 4 Q 32 42 0 58 Z" fill={C.terracotta} />
            <path d="M -36 -42 L 36 -42 L 36 4 Q 32 42 0 58 Q -32 42 -36 4 Z" fill="none" stroke={C.ink} strokeWidth={4} />
            <circle cx={0} cy={-4} r={12} fill={C.saffron} stroke={C.ink} strokeWidth={3} />
          </g>
          {/* Wooden oak barrel at wall base */}
          <g transform="translate(262, 540)">
            <ellipse cx={0} cy={35} rx={36} ry={52} fill={isNight ? '#4F3A2F' : '#9E6840'} stroke={C.ink} strokeWidth={4} />
            <line x1={-34} y1={14} x2={34} y2={14} stroke={C.ink} strokeWidth={5} />
            <line x1={-34} y1={56} x2={34} y2={56} stroke={C.ink} strokeWidth={5} />
          </g>
        </g>

        {/* Right courtyard fortress wall edge */}
        <g transform="translate(880, 865)">
          <rect x={0} y={0} width={255} height={615} fill={stoneLit} stroke={C.ink} strokeWidth={4} />
          <rect x={0} y={0} width={52} height={615} fill={stoneDark} />
          <rect x={75} y={145} width={72} height={32} rx={3} fill={stoneMid} stroke={C.ink} strokeWidth={3} opacity={0.65} />
          <rect x={95} y={365} width={64} height={30} rx={3} fill={stoneMid} stroke={C.ink} strokeWidth={3} opacity={0.65} />
          {/* Hanging wooden tavern/smithy sign */}
          <g transform="translate(-52, 225)">
            <line x1={52} y1={0} x2={-18} y2={0} stroke={C.ink} strokeWidth={5} strokeLinecap="round" />
            <rect x={-16} y={16} width={66} height={58} rx={6} fill={isNight ? '#5C4435' : C.sand} stroke={C.ink} strokeWidth={4} />
            <circle cx={17} cy={45} r={15} fill={C.saffron} stroke={C.ink} strokeWidth={3} />
          </g>
        </g>

        {/* Iron wall torches flanking the courtyard */}
        {[218, 862].map((tx, i) => (
          <g key={i} transform={`translate(${tx}, 1225)`}>
            <path d={i === 0 ? 'M -22 36 L 0 26 L 0 0' : 'M 22 36 L 0 26 L 0 0'} fill="none" stroke={C.ink} strokeWidth={5} strokeLinecap="round" />
            <polygon points="-12,0 12,0 7,28 -7,28" fill={C.ink} />
            <FlickeringFlame x={0} y={-2} scale={1.0} t={t} seed={i * 3.7} variant={variant} />
          </g>
        ))}
      </ParallaxLayer>

      {/* LAYER 5: GROUND PLANE — Medieval Courtyard Cobbles (y = 1480!) */}
      <ParallaxLayer speed={0.88} panX={panX}>
        <rect x={-140} y={BACKDROP_GROUND_Y - 10} width={1360} height={460} fill={isNight ? '#2F394B' : '#9B9287'} />
        <rect x={-140} y={BACKDROP_GROUND_Y - 10} width={1360} height={26} fill={stoneMid} stroke={C.ink} strokeWidth={4} />
        {/* Rounded medieval cobble rows */}
        {[
          {x: 105, y: 1545, w: 125, h: 42},
          {x: 265, y: 1538, w: 145, h: 46},
          {x: 455, y: 1548, w: 135, h: 44},
          {x: 635, y: 1540, w: 150, h: 46},
          {x: 825, y: 1546, w: 130, h: 44},
          {x: 165, y: 1645, w: 165, h: 56},
          {x: 380, y: 1640, w: 180, h: 58},
          {x: 610, y: 1648, w: 170, h: 56},
          {x: 820, y: 1642, w: 160, h: 54},
          {x: 250, y: 1765, w: 210, h: 68},
          {x: 525, y: 1770, w: 225, h: 70},
        ].map((c, idx) => (
          <rect
            key={idx}
            x={c.x}
            y={c.y}
            width={c.w}
            height={c.h}
            rx={16}
            fill={idx % 2 === 0 ? stoneMid : stoneDark}
            stroke={C.ink}
            strokeWidth={3.5}
            opacity={0.78}
          />
        ))}
      </ParallaxLayer>

      {/* LAYER 6: FOREGROUND FRAMING — Pointed Gothic Stone Arch Top & Ivy Leaves */}
      <ParallaxLayer speed={1.18} panX={panX} filter={`url(#blur-fg-${uid})`}>
        <path
          d="M -60 -40 L 295 -40 Q 110 85 15 295 L -60 295 Z"
          fill={isNight ? '#192130' : '#574E4A'}
          stroke={C.ink}
          strokeWidth={5}
        />
        <path
          d="M 1140 -40 L 785 -40 Q 970 85 1065 295 L 1140 295 Z"
          fill={isNight ? '#192130' : '#574E4A'}
          stroke={C.ink}
          strokeWidth={5}
        />
        {/* Trailing ivy cluster bottom left */}
        <g transform={`translate(-10, 1795) rotate(${(Math.sin(t * 1.3) * 2.5).toFixed(1)})`}>
          {[
            {x: 42, y: 72, r: -25},
            {x: 92, y: 42, r: -45},
            {x: 142, y: 15, r: -20},
            {x: 112, y: 92, r: 22},
          ].map((lf, i) => (
            <ellipse
              key={i}
              cx={lf.x}
              cy={lf.y}
              rx={28}
              ry={16}
              transform={`rotate(${lf.r} ${lf.x} ${lf.y})`}
              fill={isNight ? C.foliageNight : C.foliageDayDark}
              stroke={C.ink}
              strokeWidth={4}
            />
          ))}
        </g>
      </ParallaxLayer>
    </svg>
  );
};
