import React from 'react';
import {BackdropProps, BACKDROP_GROUND_Y} from './types';
import {
  DaySun,
  DepthFilters,
  FlyingBirds,
  NightSkyDecor,
  OutlinedCloud,
  ParallaxLayer,
  SkyGradient,
  useBackdropTime,
  WORLD_COLORS as C,
} from './shared';

/* ============================================================================
 * 5. JUNGLE (jungle)
 * 6 Parallax Layers · 38+ Distinct Elements · Day/Night · Waterfall, Ruins, Swaying Vines, Toucan, Fireflies/Leaves
 * ========================================================================== */
export const JungleBackdrop: React.FC<BackdropProps> = ({
  variant = 'day',
  panX = 0,
  animate = true,
  timeSec,
}) => {
  const uid = React.useId().replace(/:/g, '');
  const t = useBackdropTime(animate, timeSec);
  const isNight = variant === 'night';

  const canopyFar = isNight ? '#192F3B' : '#4E8278';
  const canopyMid = isNight ? '#1E3C47' : C.foliageDay;
  const canopyNear = isNight ? C.foliageNightDark : C.foliageDayDark;
  const trunkLit = isNight ? '#3A3236' : '#7C5740';
  const trunkShade = isNight ? '#262126' : '#593D2D';
  const waterMain = isNight ? '#356E8A' : '#7BC4D1';
  const waterFoam = isNight ? '#82BDD1' : C.cream;
  const vineSway = Math.sin(t * 1.7) * 8;
  const waterFlow = (t * 95) % 80;

  return (
    <svg viewBox="0 0 1080 1920" width="100%" height="100%" style={{display: 'block'}}>
      <defs>
        <DepthFilters uid={uid} />
      </defs>

      {/* LAYER 1: FAR SKY */}
      <ParallaxLayer speed={0.08} panX={panX}>
        <SkyGradient
          uid={uid}
          top={isNight ? C.nightSkyTop : '#3E8699'}
          mid={isNight ? C.nightSkyMid : '#7DC0B5'}
          bottom={isNight ? C.nightSkyLow : '#EAE1C6'}
        />
        {isNight ? <NightSkyDecor t={t} moonX={795} moonY={215} /> : <DaySun x={795} y={215} t={t} />}
        <OutlinedCloud x={200} y={210} scale={0.92} t={t} speed={10} variant={variant} />
        <OutlinedCloud x={860} y={320} scale={0.72} t={t} speed={8} variant={variant} />
        {!isNight && <FlyingBirds baseX={320} baseY={340} t={t} count={4} color={C.ink} speed={25} />}
      </ParallaxLayer>

      {/* LAYER 2: FAR VISTA — Misty Rainforest Hills + Distant Stepped Jungle Temple Silhouette */}
      <ParallaxLayer speed={0.2} panX={panX} filter={`url(#blur-far-${uid})`}>
        <path
          d="M -140 1030 Q 140 830 430 935 Q 720 810 1220 985 L 1220 1480 L -140 1480 Z"
          fill={canopyFar}
        />
        {/* Distant stepped ancient stone pyramid peeking above misty trees on left-center */}
        <g transform="translate(310, 885)" fill={isNight ? '#334659' : '#9E9B84'} stroke={C.ink} strokeWidth={2.5} opacity={0.9}>
          <rect x={-115} y={70} width={230} height={55} />
          <rect x={-88} y={24} width={176} height={46} />
          <rect x={-62} y={-20} width={124} height={44} />
          <rect x={-36} y={-56} width={72} height={36} />
          <rect x={-12} y={-40} width={24} height={20} fill={C.ink} opacity={0.55} />
        </g>
        {/* Soft misty valley haze */}
        <path
          d="M -140 1120 Q 260 1055 580 1105 Q 900 1055 1220 1115 L 1220 1480 L -140 1480 Z"
          fill={isNight ? '#213B4B' : '#6AA092'}
          opacity={0.75}
        />
      </ParallaxLayer>

      {/* LAYER 3: MIDGROUND — Mossy Cliff + Cascading Animated Waterfall + Emerald Lagoon */}
      <ParallaxLayer speed={0.42} panX={panX}>
        {/* Mossy jungle cliff on right-mid */}
        <path
          d="M 590 925 L 1220 890 L 1220 1480 L 560 1480 Z"
          fill={isNight ? '#2B3B48' : '#7D7A68'}
          stroke={C.ink}
          strokeWidth={3.5}
        />
        <path d="M 590 925 Q 760 875 940 905 Q 1080 865 1220 895 L 1220 965 Q 920 985 590 965 Z" fill={canopyMid} stroke={C.ink} strokeWidth={3.5} />

        {/* Cascading Waterfall with animated falling foam streaks */}
        <g transform="translate(765, 935)">
          <rect x={-62} y={0} width={124} height={430} rx={14} fill={waterMain} stroke={C.ink} strokeWidth={4} />
          {/* Animated falling vertical foam streams */}
          {[-34, -8, 18, 40].map((fx, i) => (
            <line
              key={i}
              x1={fx}
              y1={12 + ((waterFlow + i * 24) % 75)}
              x2={fx}
              y2={395}
              stroke={waterFoam}
              strokeWidth={i % 2 === 0 ? 7 : 4.5}
              strokeLinecap="round"
              strokeDasharray="44 36"
              opacity={0.75}
            />
          ))}
          {/* Rising foam mist clouds at waterfall plunge pool */}
          {[
            {cx: -48, cy: 422, r: 28},
            {cx: -8, cy: 414, r: 34},
            {cx: 38, cy: 420, r: 30},
          ].map((m, i) => (
            <circle
              key={i}
              cx={m.cx}
              cy={m.cy - Math.sin(t * 3.5 + i) * 5}
              r={m.r + Math.cos(t * 4 + i) * 3}
              fill={waterFoam}
              stroke={C.ink}
              strokeWidth={3}
              opacity={0.85}
            />
          ))}
        </g>

        {/* Jungle plunge lagoon stretching across mid-back */}
        <ellipse
          cx={660}
          cy={1385}
          rx={355}
          ry={56}
          fill={isNight ? '#1D4459' : C.teal}
          stroke={C.ink}
          strokeWidth={3.5}
        />

        {/* Layered leafy mid-canopy mounds on left */}
        <path
          d="M -140 1050 Q 60 950 220 1040 Q 345 1005 430 1120 L 430 1480 L -140 1480 Z"
          fill={canopyMid}
          stroke={C.ink}
          strokeWidth={3.5}
        />

        {/* Swaying hanging jungle lianas / vines from upper canopy */}
        {[245, 345, 735, 845].map((vx, i) => (
          <path
            key={i}
            d={`M ${vx} -20 Q ${(vx + 22 + vineSway * (i % 2 === 0 ? 1 : -1)).toFixed(1)} ${240 + i * 35} ${(vx - 14 + vineSway * 1.4).toFixed(1)} ${440 + (i % 2) * 95}`}
            fill="none"
            stroke={canopyNear}
            strokeWidth={7}
            strokeLinecap="round"
          />
        ))}
      </ParallaxLayer>

      {/* LAYER 4: NEAR STAGE — Giant Mossy Trunks, Carved Totem Stone, Toucan, Tropical Flowers, Fireflies/Leaves */}
      <ParallaxLayer speed={0.72} panX={panX}>
        {/* Left rainforest tree trunk (narrower to frame ancient ruins!) + canopy crown + perched Toucan */}
        <g transform="translate(-30, 0)">
          <path d="M 0 0 L 128 0 Q 112 680 154 1490 L 0 1490 Z" fill={trunkLit} stroke={C.ink} strokeWidth={4.5} />
          <path d="M 80 0 L 128 0 Q 112 680 154 1490 L 92 1490 Z" fill={trunkShade} />
          {/* Lush leafy crown connecting trunk into upper jungle canopy */}
          <path d="M -20 260 Q 75 290 165 215 Q 230 140 245 -20 L -20 -20 Z" fill={canopyMid} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
          {/* Tree branch extending right with perched colorful Toucan! */}
          <path d="M 108 540 Q 225 510 325 555 L 312 588 Q 215 555 104 592 Z" fill={trunkLit} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
          {/* Stylized Toucan perched on branch (Style Bible colors: Ink, Saffron, Terracotta, Cream!) */}
          <g transform={`translate(255, 515) rotate(${(Math.sin(t * 2.2) * 3).toFixed(1)})`}>
            <ellipse cx={0} cy={0} rx={22} ry={30} fill={C.ink} stroke={C.ink} strokeWidth={3.5} />
            <ellipse cx={6} cy={-8} rx={14} ry={17} fill={C.saffron} />
            <path d="M 16 -18 Q 52 -24 58 -4 Q 40 2 16 -2 Z" fill={C.terracotta} stroke={C.ink} strokeWidth={3.5} strokeLinejoin="round" />
            <circle cx={10} cy={-14} r={4.5} fill={C.cream} />
            <circle cx={11} cy={-14} r={2.2} fill={C.ink} />
          </g>
        </g>

        {/* Right rainforest tree trunk + lush canopy crown */}
        <g transform="translate(955, 0)">
          <path d="M 28 0 L 165 0 L 165 1490 L -10 1490 Q 40 720 28 0 Z" fill={trunkLit} stroke={C.ink} strokeWidth={4.5} />
          <path d="M 28 0 L 68 0 Q 78 720 38 1490 L -10 1490 Q 40 720 28 0 Z" fill={trunkShade} />
          <path d="M 180 270 Q 85 295 0 215 Q -70 135 -85 -20 L 180 -20 Z" fill={canopyMid} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
        </g>

        {/* Weathered carved ancient jungle stone monolith tucked near left trunk */}
        <g transform="translate(215, 1265)">
          <rect x={-48} y={0} width={96} height={215} rx={14} fill={isNight ? '#445566' : '#A69D88'} stroke={C.ink} strokeWidth={4} />
          <rect x={14} y={0} width={34} height={215} rx={8} fill={isNight ? '#314050' : '#857D6A'} />
          {/* Carved geometric mask relief */}
          <rect x={-26} y={42} width={52} height={20} rx={4} fill={C.ink} opacity={0.45} />
          <rect x={-18} y={84} width={36} height={28} rx={5} fill={C.ink} opacity={0.45} />
          {/* Moss cap on monolith */}
          <path d="M -52 14 Q -24 -18 8 -6 Q 34 -22 52 16 Q 22 28 -52 14 Z" fill={canopyMid} stroke={C.ink} strokeWidth={3.5} />
        </g>

        {/* Tropical giant ferns & Blush Coral / Saffron jungle blossoms flanking stage */}
        {[
          {x: 165, y: 1455, color: C.blush},
          {x: 275, y: 1468, color: C.saffron},
          {x: 845, y: 1460, color: C.blush},
          {x: 930, y: 1448, color: C.terracotta},
        ].map((fl, i) => (
          <g key={i} transform={`translate(${fl.x}, ${fl.y})`}>
            <path d="M -38 15 Q -18 -42 0 -6 Q 22 -46 42 15 Z" fill={canopyNear} stroke={C.ink} strokeWidth={3.5} strokeLinejoin="round" />
            <circle cx={0} cy={-26} r={16} fill={fl.color} stroke={C.ink} strokeWidth={3.5} />
            <circle cx={0} cy={-26} r={5.5} fill={C.saffron} />
          </g>
        ))}

        {/* Ambient fireflies (night) or gently drifting leaves (day) */}
        {isNight
          ? Array.from({length: 14}, (_, i) => {
              const fx = 160 + ((i * 157) % 760) + Math.sin(t * 1.4 + i * 2.1) * 32;
              const fy = 480 + ((i * 193) % 860) + Math.cos(t * 1.8 + i) * 26;
              const pulse = 0.4 + 0.6 * (0.5 + 0.5 * Math.sin(t * 4.5 + i * 1.7));
              return (
                <g key={i} transform={`translate(${fx.toFixed(1)}, ${fy.toFixed(1)})`} opacity={pulse}>
                  <circle cx={0} cy={0} r={14} fill={C.saffron} opacity={0.28} />
                  <circle cx={0} cy={0} r={4.5} fill={C.cream} />
                </g>
              );
            })
          : Array.from({length: 6}, (_, i) => {
              const lx = (((i * 210 + t * 28) % 1160) + 1160) % 1160 - 40;
              const ly = (((i * 180 + t * 34) % 1300) + 1300) % 1300 + 120;
              const rot = (t * 45 + i * 60) % 360;
              return (
                <ellipse
                  key={i}
                  cx={lx}
                  cy={ly}
                  rx={12}
                  ry={6}
                  transform={`rotate(${rot.toFixed(0)} ${lx.toFixed(1)} ${ly.toFixed(1)})`}
                  fill={i % 2 === 0 ? C.foliageDayLight : C.saffron}
                  stroke={C.ink}
                  strokeWidth={2.5}
                  opacity={0.78}
                />
              );
            })}
      </ParallaxLayer>

      {/* LAYER 5: GROUND PLANE — Earthy Mossy Jungle Floor Trail (y = 1480!) */}
      <ParallaxLayer speed={0.88} panX={panX}>
        <path
          d={`M -140 ${BACKDROP_GROUND_Y - 12} Q 250 ${BACKDROP_GROUND_Y - 26} 540 ${BACKDROP_GROUND_Y - 10} Q 850 ${BACKDROP_GROUND_Y + 4} 1220 ${BACKDROP_GROUND_Y - 14} L 1220 1940 L -140 1940 Z`}
          fill={isNight ? '#21333B' : '#5F7358'}
          stroke={C.ink}
          strokeWidth={4.5}
        />
        {/* Warm dirt trail down center */}
        <path
          d={`M 340 ${BACKDROP_GROUND_Y - 10} Q 420 1650 220 1940 L 860 1940 Q 670 1650 740 ${BACKDROP_GROUND_Y - 10} Z`}
          fill={isNight ? '#352E32' : '#A6835C'}
          stroke={C.ink}
          strokeWidth={3.5}
          opacity={0.85}
        />
        {/* Mossy stepping stones */}
        {[
          {x: 420, y: 1555, rx: 58, ry: 20},
          {x: 615, y: 1625, rx: 68, ry: 24},
          {x: 455, y: 1730, rx: 76, ry: 26},
          {x: 645, y: 1835, rx: 84, ry: 28},
        ].map((st, idx) => (
          <ellipse
            key={idx}
            cx={st.x}
            cy={st.y}
            rx={st.rx}
            ry={st.ry}
            fill={isNight ? '#3D4D5C' : '#BDB49E'}
            stroke={C.ink}
            strokeWidth={3.5}
          />
        ))}
      </ParallaxLayer>

      {/* LAYER 6: FOREGROUND FRAMING — Giant Swaying Monstera & Palm Fronds */}
      <ParallaxLayer speed={1.18} panX={panX} filter={`url(#blur-fg-${uid})`}>
        {/* Top overhanging canopy fronds */}
        <g transform={`translate(-40, -20) rotate(${(vineSway * 0.3).toFixed(1)})`}>
          <path d="M 0 0 Q 175 18 280 145 Q 145 125 65 215 Q 12 125 0 0 Z" fill={canopyNear} stroke={C.ink} strokeWidth={5} strokeLinejoin="round" />
        </g>
        <g transform={`translate(1120, -20) scale(-1, 1) rotate(${(-vineSway * 0.3).toFixed(1)})`}>
          <path d="M 0 0 Q 190 22 295 160 Q 155 130 70 225 Q 15 130 0 0 Z" fill={canopyNear} stroke={C.ink} strokeWidth={5} strokeLinejoin="round" />
        </g>
        {/* Bottom-left & bottom-right giant jungle leaves */}
        <g transform={`translate(-35, 1750) rotate(${(vineSway * 0.4).toFixed(1)})`}>
          <path d="M 0 180 Q 45 20 215 -40 Q 180 115 130 180 Z" fill={canopyNear} stroke={C.ink} strokeWidth={5} strokeLinejoin="round" />
          <line x1={18} y1={160} x2={195} y2={-24} stroke={C.ink} strokeWidth={4} />
        </g>
        <g transform={`translate(1115, 1760) scale(-1, 1) rotate(${(-vineSway * 0.4).toFixed(1)})`}>
          <path d="M 0 180 Q 48 15 210 -45 Q 175 110 125 180 Z" fill={canopyNear} stroke={C.ink} strokeWidth={5} strokeLinejoin="round" />
          <line x1={18} y1={160} x2={190} y2={-30} stroke={C.ink} strokeWidth={4} />
        </g>
      </ParallaxLayer>
    </svg>
  );
};

/* ============================================================================
 * 6. SNOWY MOUNTAIN (snowy_mountain)
 * 6 Parallax Layers · 38+ Distinct Elements · Day/Night · Alpine Peaks, Chalet + Chimney Smoke, Snowfall, Aurora
 * ========================================================================== */
export const SnowyMountainBackdrop: React.FC<BackdropProps> = ({
  variant = 'day',
  panX = 0,
  animate = true,
  timeSec,
}) => {
  const uid = React.useId().replace(/:/g, '');
  const t = useBackdropTime(animate, timeSec);
  const isNight = variant === 'night';

  const peakLit = isNight ? C.snowNight : C.snowLit;
  const peakShade = isNight ? C.snowNightShade : C.snowShade;
  const rockShade = isNight ? '#293B54' : '#738EA6';
  const pineMain = isNight ? '#1D3745' : '#2E6163';
  const pineDark = isNight ? '#132632' : '#1E464A';
  const snowGround = isNight ? '#6E8CA8' : C.snowLit;
  const snowShadow = isNight ? '#4B6985' : '#D2E0EB';

  return (
    <svg viewBox="0 0 1080 1920" width="100%" height="100%" style={{display: 'block'}}>
      <defs>
        <DepthFilters uid={uid} />
      </defs>

      {/* LAYER 1: FAR SKY */}
      <ParallaxLayer speed={0.08} panX={panX}>
        <SkyGradient
          uid={uid}
          top={isNight ? '#121B2E' : '#397BB0'}
          mid={isNight ? '#1F3654' : '#85C0DB'}
          bottom={isNight ? '#2F516E' : '#F3ECE0'}
        />
        {isNight ? (
          <>
            <NightSkyDecor t={t} moonX={845} moonY={205} starCount={30} />
            {/* Shimmering Northern Aurora ribbon across alpine night sky! */}
            <path
              d={`M -80 340 Q 220 ${(240 + Math.sin(t * 1.4) * 24).toFixed(1)} 540 ${(320 - Math.cos(t * 1.2) * 22).toFixed(1)} Q 860 ${(400 + Math.sin(t * 1.1) * 24).toFixed(1)} 1160 280`}
              fill="none"
              stroke={C.teal}
              strokeWidth={64}
              strokeLinecap="round"
              opacity={0.28}
              filter={`url(#glow-soft-${uid})`}
            />
            <path
              d={`M -60 355 Q 240 ${(265 + Math.sin(t * 1.4) * 20).toFixed(1)} 560 ${(335 - Math.cos(t * 1.2) * 18).toFixed(1)} Q 870 ${(410 + Math.sin(t * 1.1) * 20).toFixed(1)} 1140 295`}
              fill="none"
              stroke={C.saffron}
              strokeWidth={18}
              strokeLinecap="round"
              opacity={0.18}
              filter={`url(#glow-soft-${uid})`}
            />
          </>
        ) : (
          <DaySun x={845} y={210} t={t} />
        )}
        <OutlinedCloud x={180} y={245} scale={0.95} t={t} speed={10} variant={variant} />
        <OutlinedCloud x={640} y={320} scale={0.74} t={t} speed={7} variant={variant} />
      </ParallaxLayer>

      {/* LAYER 2: FAR VISTA — Towering Jagged Alpine Mountain Range */}
      <ParallaxLayer speed={0.2} panX={panX} filter={`url(#blur-far-${uid})`}>
        {/* Left massive alpine peak */}
        <g transform="translate(215, 1185)">
          <polygon points="-360,0 0,-645 340,0" fill={rockShade} stroke={C.ink} strokeWidth={3.5} strokeLinejoin="round" />
          <polygon points="-360,0 0,-645 40,0" fill={peakLit} />
          <polygon points="0,-645 128,-405 64,-365 18,-425 -45,-355 -115,-410" fill={peakLit} />
          <polygon points="0,-645 340,0 40,0" fill={peakShade} opacity={0.45} />
        </g>
        {/* Right soaring Matterhorn-like peak */}
        <g transform="translate(835, 1185)">
          <polygon points="-350,0 0,-695 360,0" fill={rockShade} stroke={C.ink} strokeWidth={3.5} strokeLinejoin="round" />
          <polygon points="-350,0 0,-695 25,0" fill={peakLit} />
          <polygon points="0,-695 360,0 25,0" fill={peakShade} opacity={0.5} />
        </g>
        {/* Mid-center distant ridge */}
        <g transform="translate(535, 1210)">
          <polygon points="-250,0 0,-420 250,0" fill={peakLit} stroke={C.ink} strokeWidth={3} strokeLinejoin="round" />
          <polygon points="0,-420 250,0 20,0" fill={peakShade} />
        </g>
      </ParallaxLayer>

      {/* LAYER 3: MIDGROUND — Rolling Snow Slopes + Timber Alpine Chalet + Rising Chimney Smoke */}
      <ParallaxLayer speed={0.42} panX={panX}>
        <path
          d="M -140 1165 Q 240 1070 540 1150 Q 860 1060 1220 1155 L 1220 1490 L -140 1490 Z"
          fill={snowGround}
          stroke={C.ink}
          strokeWidth={3.5}
        />
        <path
          d="M -140 1265 Q 320 1190 660 1265 Q 940 1210 1220 1275 L 1220 1490 L -140 1490 Z"
          fill={snowShadow}
        />

        {/* Cozy Timber A-Frame Alpine Chalet tucked mid-right with rising smoke puffs! */}
        <g transform="translate(835, 1135)">
          {/* Stone chimney + rising smoke puffs */}
          <rect x={42} y={-88} width={28} height={68} fill={isNight ? C.stoneNight : C.stoneMid} stroke={C.ink} strokeWidth={3.5} />
          {[0, 1, 2, 3].map((s) => {
            const prog = ((t * 0.45 + s * 0.25) % 1);
            const sy = -100 - prog * 135;
            const sx = 56 + Math.sin(prog * 5 + s) * 18 + prog * 28;
            return (
              <circle
                key={s}
                cx={sx.toFixed(1)}
                cy={sy.toFixed(1)}
                r={(11 + prog * 18).toFixed(1)}
                fill={C.cream}
                stroke={C.ink}
                strokeWidth={2.5}
                opacity={(1 - prog) * 0.72}
              />
            );
          })}
          {/* Wooden cabin walls */}
          <rect x={-96} y={0} width={192} height={135} fill={isNight ? '#4A362F' : '#966341'} stroke={C.ink} strokeWidth={4} />
          <rect x={36} y={0} width={60} height={135} fill={isNight ? '#342520' : '#734A2F'} />
          {/* Snow-capped steep pitched roof */}
          <polygon points="-124,14 0,-96 124,14" fill={C.terracotta} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
          <path d="M -126 14 L 0 -98 L 126 14 Q 95 26 70 8 Q 35 28 0 6 Q -38 28 -74 8 Q -102 26 -126 14 Z" fill={peakLit} stroke={C.ink} strokeWidth={3.5} strokeLinejoin="round" />
          {/* Warm glowing cabin windows & door */}
          <rect x={-64} y={38} width={44} height={44} rx={4} fill={C.saffron} stroke={C.ink} strokeWidth={3.5} />
          <line x1={-42} y1={38} x2={-42} y2={82} stroke={C.ink} strokeWidth={3} />
          <line x1={-64} y1={60} x2={-20} y2={60} stroke={C.ink} strokeWidth={3} />
          <rect x={14} y={42} width={46} height={93} rx={4} fill={isNight ? '#30221E' : '#5E3B26'} stroke={C.ink} strokeWidth={3.5} />
          {isNight && <circle cx={-42} cy={60} r={54} fill={C.saffron} opacity={0.22} />}
        </g>

        {/* Distant snow-dusted pine belt */}
        {[90, 175, 255, 670, 990].map((px, i) => (
          <g key={i} transform={`translate(${px}, ${1240 - (i % 2) * 28}) scale(0.75)`}>
            <polygon points="0,-165 -54,-35 54,-35" fill={pineMain} stroke={C.ink} strokeWidth={3.5} strokeLinejoin="round" />
            <polygon points="0,-165 -30,-95 0,-112 30,-95" fill={peakLit} />
            <polygon points="0,-95 -68,45 68,45" fill={pineDark} stroke={C.ink} strokeWidth={3.5} strokeLinejoin="round" />
          </g>
        ))}
      </ParallaxLayer>

      {/* LAYER 4: NEAR STAGE — Snow-Draped Spruce Trees, Trail Signpost, Timber Fence & Hanging Lantern */}
      <ParallaxLayer speed={0.72} panX={panX}>
        {/* Left tall snow-laden spruce tree */}
        <g transform="translate(88, 1465)">
          <rect x={-18} y={-85} width={36} height={95} fill={isNight ? '#332524' : '#6B4732'} stroke={C.ink} strokeWidth={4} />
          {[
            {y: -495, w: 78, h: 175},
            {y: -365, w: 108, h: 190},
            {y: -225, w: 132, h: 195},
          ].map((tier, idx) => (
            <g key={idx}>
              <polygon
                points={`0,${tier.y} ${-tier.w},${tier.y + tier.h} ${tier.w},${tier.y + tier.h}`}
                fill={idx % 2 === 0 ? pineMain : pineDark}
                stroke={C.ink}
                strokeWidth={4}
                strokeLinejoin="round"
              />
              <path
                d={`M 0 ${tier.y} L ${-tier.w * 0.56} ${tier.y + tier.h * 0.52} Q -18 ${tier.y + tier.h * 0.42} 0 ${tier.y + tier.h * 0.56} Q 24 ${tier.y + tier.h * 0.4} ${tier.w * 0.56} ${tier.y + tier.h * 0.52} Z`}
                fill={peakLit}
                stroke={C.ink}
                strokeWidth={3}
                strokeLinejoin="round"
              />
            </g>
          ))}
        </g>

        {/* Right wooden alpine trail signpost + glowing lantern */}
        <g transform="translate(918, 1185)">
          <rect x={-12} y={0} width={24} height={295} rx={4} fill={isNight ? '#3F2D27' : '#85583B'} stroke={C.ink} strokeWidth={4} />
          {/* Directional arrow boards */}
          <path d="M -85 38 L 62 38 L 88 64 L 62 90 L -85 90 Z" fill={isNight ? '#5C4435' : C.sand} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
          <line x1={-60} y1={64} x2={42} y2={64} stroke={C.ink} strokeWidth={4} strokeLinecap="round" opacity={0.55} />
          <path d="M 75 112 L -58 112 L -84 136 L -58 160 L 75 160 Z" fill={isNight ? '#4C382E' : C.sandShadow} stroke={C.ink} strokeWidth={4} strokeLinejoin="round" />
          {/* Snow cap on post top */}
          <ellipse cx={0} cy={-4} rx={22} ry={11} fill={peakLit} stroke={C.ink} strokeWidth={3.5} />
          {/* Hanging brass trail lantern */}
          <g transform="translate(-54, 160)">
            <line x1={0} y1={0} x2={0} y2={20} stroke={C.ink} strokeWidth={4} />
            <rect x={-15} y={20} width={30} height={42} rx={7} fill={C.saffron} stroke={C.ink} strokeWidth={3.5} />
            {isNight && <circle cx={0} cy={41} r={54} fill={C.saffron} opacity={0.3} />}
          </g>
        </g>

        {/* Low rustic timber fence posts on left */}
        <g transform="translate(175, 1365)" fill={isNight ? '#423029' : '#8A5D3E'} stroke={C.ink} strokeWidth={4}>
          <rect x={0} y={18} width={165} height={16} rx={4} />
          <rect x={0} y={62} width={165} height={16} rx={4} />
          <rect x={14} y={0} width={22} height={115} rx={4} />
          <rect x={124} y={0} width={22} height={115} rx={4} />
        </g>
      </ParallaxLayer>

      {/* LAYER 5: GROUND PLANE — Packed Alpine Snow Path (y = 1480!) */}
      <ParallaxLayer speed={0.88} panX={panX}>
        <path
          d={`M -140 ${BACKDROP_GROUND_Y - 12} Q 260 ${BACKDROP_GROUND_Y - 24} 540 ${BACKDROP_GROUND_Y - 10} Q 820 ${BACKDROP_GROUND_Y + 4} 1220 ${BACKDROP_GROUND_Y - 16} L 1220 1940 L -140 1940 Z`}
          fill={snowGround}
          stroke={C.ink}
          strokeWidth={4.5}
        />
        {/* Soft snow contour drifts */}
        <path d="M -80 1580 Q 240 1530 560 1595 Q 880 1650 1160 1575 L 1160 1940 L -80 1940 Z" fill={snowShadow} opacity={0.65} />
        {/* Wooden plank foot-step slats + snowy boulders */}
        {[1540, 1615, 1705, 1805].map((py, i) => (
          <rect
            key={i}
            x={380 - i * 18}
            y={py}
            width={320 + i * 36}
            height={28}
            rx={8}
            fill={isNight ? '#43332D' : '#966A48'}
            stroke={C.ink}
            strokeWidth={3.5}
            opacity={0.78}
          />
        ))}
        <ellipse cx={165} cy={1610} rx={54} ry={26} fill={rockShade} stroke={C.ink} strokeWidth={4} />
        <path d="M 122 1598 Q 165 1572 208 1598 Q 165 1608 122 1598 Z" fill={peakLit} />
      </ParallaxLayer>

      {/* LAYER 6: FOREGROUND FRAMING — Snow-Dusted Pine Boughs & Gently Falling Snowflakes */}
      <ParallaxLayer speed={1.18} panX={panX} filter={`url(#blur-fg-${uid})`}>
        <path d="M -60 -30 L 245 -30 Q 155 75 75 185 L -60 150 Z" fill={pineDark} stroke={C.ink} strokeWidth={5} strokeLinejoin="round" />
        <path d="M 1140 -30 L 835 -30 Q 925 75 1005 185 L 1140 150 Z" fill={pineDark} stroke={C.ink} strokeWidth={5} strokeLinejoin="round" />
        <path d="M -60 1740 L 165 1805 L 125 1940 L -60 1940 Z" fill={pineDark} stroke={C.ink} strokeWidth={5} />
        <path d="M 1140 1730 L 915 1810 L 955 1940 L 1140 1940 Z" fill={pineDark} stroke={C.ink} strokeWidth={5} />
      </ParallaxLayer>

      {/* Ambient gently falling snowflakes across full frame (crisp readable foreground snow!) */}
      <g>
        {Array.from({length: 26}, (_, i) => {
          const sx = (((i * 173 + Math.sin(t * 1.3 + i) * 34) % 1080) + 1080) % 1080;
          const sy = (((i * 149 + t * (48 + (i % 4) * 14)) % 1920) + 1920) % 1920;
          const r = i % 3 === 0 ? 8.5 : 5.5;
          return (
            <circle
              key={i}
              cx={sx.toFixed(1)}
              cy={sy.toFixed(1)}
              r={r}
              fill={C.white}
              stroke={C.ink}
              strokeWidth={2.2}
              opacity={0.86}
            />
          );
        })}
      </g>
    </svg>
  );
};

/* ============================================================================
 * 7. VOLCANO LAKE (volcano_lake)
 * 6 Parallax Layers · 36+ Distinct Elements · Day/Night · Active Cone, Smoke Plume, Lava Veins, Crater Lake, Embers
 * ========================================================================== */
export const VolcanoLakeBackdrop: React.FC<BackdropProps> = ({
  variant = 'day',
  panX = 0,
  animate = true,
  timeSec,
}) => {
  const uid = React.useId().replace(/:/g, '');
  const t = useBackdropTime(animate, timeSec);
  const isNight = variant === 'night';

  const rockLit = isNight ? '#3A3A47' : '#6E6366';
  const rockMid = isNight ? '#2C2C38' : '#53494E';
  const rockDark = isNight ? '#1E1E28' : '#3C343A';
  const lakeFill = isNight ? '#212A3E' : '#386C7C';
  const lavaPulse = 0.78 + 0.22 * Math.sin(t * 4.5);
  const waveShift = (t * 20) % 140;

  return (
    <svg viewBox="0 0 1080 1920" width="100%" height="100%" style={{display: 'block'}}>
      <defs>
        <DepthFilters uid={uid} />
      </defs>

      {/* LAYER 1: FAR SKY */}
      <ParallaxLayer speed={0.08} panX={panX}>
        <SkyGradient
          uid={uid}
          top={isNight ? '#181624' : '#7D4E45'}
          mid={isNight ? '#2D2133' : '#C97B4B'}
          bottom={isNight ? '#4F2B28' : '#F2C17E'}
        />
        {isNight ? <NightSkyDecor t={t} moonX={195} moonY={195} starCount={24} /> : <DaySun x={195} y={205} t={t} warm />}
        {/* Drifting smoky ash clouds */}
        <OutlinedCloud x={140} y={285} scale={0.88} t={t} speed={11} variant={variant} tint={isNight ? '#3D3542' : '#D9B9A0'} />
        <OutlinedCloud x={860} y={230} scale={0.82} t={t} speed={13} variant={variant} tint={isNight ? '#3D3542' : '#D9B9A0'} />
      </ParallaxLayer>

      {/* LAYER 2: FAR VISTA — Active Volcanic Cone (framed cleanly right-of-center!) + Billowing Smoke Plume + Lava Veins */}
      <ParallaxLayer speed={0.2} panX={panX} filter={`url(#blur-far-${uid})`}>
        {/* Animated billowing smoke plume rising from crater */}
        <g transform="translate(650, 395)">
          {[0, 1, 2, 3, 4].map((s) => {
            const prog = (t * 0.24 + s * 0.2) % 1;
            const py = -prog * 330;
            const px = Math.sin(prog * 4 + s) * 26 + prog * 95;
            const r = 38 + prog * 64;
            return (
              <circle
                key={s}
                cx={px.toFixed(1)}
                cy={py.toFixed(1)}
                r={r.toFixed(1)}
                fill={isNight ? '#332C38' : '#857878'}
                stroke={C.ink}
                strokeWidth={3}
                opacity={(1 - prog) * 0.85}
              />
            );
          })}
        </g>

        {/* Distant flanking caldera rim */}
        <path
          d="M -140 1020 L 140 810 L 390 960 L 760 960 L 980 820 L 1220 990 L 1220 1480 L -140 1480 Z"
          fill={rockMid}
          stroke={C.ink}
          strokeWidth={3.5}
          strokeLinejoin="round"
        />

        {/* Iconic Active Volcano Stratocone (offset slightly right so crater + lava veins gleam cleanly beside host!) */}
        <g transform="translate(650, 1020)">
          <polygon
            points="-410,0 -96,-625 96,-625 410,0"
            fill={rockLit}
            stroke={C.ink}
            strokeWidth={4}
            strokeLinejoin="round"
          />
          <polygon points="12,-625 96,-625 410,0 58,0" fill={rockDark} />
          {/* Glowing magma caldera crown + bright rim glow */}
          <circle cx={0} cy={-625} r={115} fill={C.lavaHot} opacity={isNight ? 0.3 : 0.16} />
          <ellipse cx={0} cy={-625} rx={98} ry={24} fill={C.lavaHot} stroke={C.ink} strokeWidth={4} />
          <ellipse cx={0} cy={-625} rx={72} ry={14} fill={C.lavaBright} opacity={lavaPulse} />
          {/* Winding glowing lava veins running down slopes */}
          <path
            d="M -32 -612 Q -76 -485 -50 -380 Q -102 -260 -145 -125"
            fill="none"
            stroke={C.lavaHot}
            strokeWidth={15}
            strokeLinecap="round"
            opacity={lavaPulse}
          />
          <path
            d="M -32 -612 Q -76 -485 -50 -380 Q -102 -260 -145 -125"
            fill="none"
            stroke={C.lavaBright}
            strokeWidth={6}
            strokeLinecap="round"
          />
          <path
            d="M 28 -612 Q 82 -470 110 -340 Q 162 -220 198 -90"
            fill="none"
            stroke={C.lavaHot}
            strokeWidth={13}
            strokeLinecap="round"
            opacity={lavaPulse}
          />
          <path
            d="M 28 -612 Q 82 -470 110 -340 Q 162 -220 198 -90"
            fill="none"
            stroke={C.lavaBright}
            strokeWidth={5.5}
            strokeLinecap="round"
          />
        </g>
      </ParallaxLayer>

      {/* LAYER 3: MIDGROUND — Volcanic Crater Lake with Shimmering Lava Reflections */}
      <ParallaxLayer speed={0.42} panX={panX}>
        <rect x={-140} y={1005} width={1360} height={480} fill={lakeFill} stroke={C.ink} strokeWidth={4} />
        <rect x={-140} y={1005} width={1360} height={46} fill={isNight ? '#161C2B' : '#264E5C'} opacity={0.55} />
        {/* Warm molten reflection shimmering across lake water */}
        {Array.from({length: 8}, (_, i) => (
          <rect
            key={i}
            x={420 + (i % 2) * 32 + Math.sin(t * 2.5 + i) * 18}
            y={1028 + i * 32}
            width={210 - i * 16}
            height={8}
            rx={4}
            fill={i % 2 === 0 ? C.lavaBright : C.lavaHot}
            opacity={isNight ? 0.55 : 0.35}
          />
        ))}
        {/* Lake ripple waves */}
        {[1105, 1195, 1285].map((wy, row) => (
          <path
            key={row}
            d={`M ${-160 + waveShift * (row % 2 === 0 ? 1 : -1)} ${wy} ` +
              Array.from({length: 11}, () => `q 35 -10 70 0 t 70 0`).join(' ')}
            fill="none"
            stroke={isNight ? '#4F6582' : '#7CB5C2'}
            strokeWidth={3.5}
            strokeLinecap="round"
            opacity={0.48}
          />
        ))}
      </ParallaxLayer>

      {/* LAYER 4: NEAR STAGE — Dramatic Hexagonal Basalt Columns, Thermal Steam Vents & Glowing Fissures */}
      <ParallaxLayer speed={0.72} panX={panX}>
        {/* Left stacked hexagonal basalt column cliff */}
        {[
          {x: -10, y: 840, w: 72, h: 645},
          {x: 62, y: 940, w: 68, h: 545},
          {x: 130, y: 1095, w: 64, h: 390},
          {x: 194, y: 1245, w: 58, h: 240},
        ].map((col, i) => (
          <g key={`L-${i}`}>
            <rect x={col.x} y={col.y} width={col.w} height={col.h} fill={i % 2 === 0 ? rockLit : rockMid} stroke={C.ink} strokeWidth={4} />
            <rect x={col.x + col.w * 0.62} y={col.y} width={col.w * 0.38} height={col.h} fill={rockDark} />
            <polygon
              points={`${col.x},${col.y} ${col.x + col.w * 0.5},${col.y - 16} ${col.x + col.w},${col.y}`}
              fill={isNight ? '#4A4959' : '#8A7E80'}
              stroke={C.ink}
              strokeWidth={3.5}
              strokeLinejoin="round"
            />
          </g>
        ))}

        {/* Right stacked basalt columns + scorched deadwood branch */}
        {[
          {x: 1018, y: 825, w: 74, h: 660},
          {x: 948, y: 960, w: 70, h: 525},
          {x: 882, y: 1125, w: 66, h: 360},
          {x: 824, y: 1270, w: 58, h: 215},
        ].map((col, i) => (
          <g key={`R-${i}`}>
            <rect x={col.x} y={col.y} width={col.w} height={col.h} fill={i % 2 === 0 ? rockLit : rockMid} stroke={C.ink} strokeWidth={4} />
            <rect x={col.x} y={col.y} width={col.w * 0.35} height={col.h} fill={rockDark} />
            <polygon
              points={`${col.x},${col.y} ${col.x + col.w * 0.5},${col.y - 16} ${col.x + col.w},${col.y}`}
              fill={isNight ? '#4A4959' : '#8A7E80'}
              stroke={C.ink}
              strokeWidth={3.5}
              strokeLinejoin="round"
            />
          </g>
        ))}

        {/* Glowing lava fissure seam beside left basalt step */}
        <path
          d="M 180 1475 Q 230 1435 280 1475"
          fill="none"
          stroke={C.lavaHot}
          strokeWidth={12}
          strokeLinecap="round"
          opacity={lavaPulse}
        />
        <path
          d="M 185 1475 Q 230 1442 275 1475"
          fill="none"
          stroke={C.lavaBright}
          strokeWidth={5}
          strokeLinecap="round"
        />
      </ParallaxLayer>

      {/* LAYER 5: GROUND PLANE — Volcanic Obsidian & Basalt Shore (y = 1480!) */}
      <ParallaxLayer speed={0.88} panX={panX}>
        <path
          d={`M -140 ${BACKDROP_GROUND_Y - 10} Q 240 ${BACKDROP_GROUND_Y - 22} 540 ${BACKDROP_GROUND_Y - 10} Q 860 ${BACKDROP_GROUND_Y + 4} 1220 ${BACKDROP_GROUND_Y - 12} L 1220 1940 L -140 1940 Z`}
          fill={rockDark}
          stroke={C.ink}
          strokeWidth={4.5}
        />
        {/* Glowing magma crack accents on lower shore */}
        <path d="M 110 1630 L 185 1665 L 250 1648" fill="none" stroke={C.lavaHot} strokeWidth={8} strokeLinecap="round" opacity={lavaPulse} />
        <path d="M 115 1630 L 185 1665 L 245 1648" fill="none" stroke={C.lavaBright} strokeWidth={3.5} strokeLinecap="round" />
        <path d="M 815 1615 L 885 1650 L 965 1625" fill="none" stroke={C.lavaHot} strokeWidth={8} strokeLinecap="round" opacity={lavaPulse} />
        <path d="M 820 1615 L 885 1650 L 960 1625" fill="none" stroke={C.lavaBright} strokeWidth={3.5} strokeLinecap="round" />
        {/* Flat volcanic stepping stones */}
        {[
          {x: 345, y: 1555, w: 155, h: 48},
          {x: 545, y: 1568, w: 165, h: 52},
          {x: 270, y: 1690, w: 195, h: 60},
          {x: 525, y: 1705, w: 205, h: 62},
        ].map((st, idx) => (
          <rect key={idx} x={st.x} y={st.y} width={st.w} height={st.h} rx={12} fill={rockMid} stroke={C.ink} strokeWidth={3.5} />
        ))}
      </ParallaxLayer>

      {/* LAYER 6: FOREGROUND FRAMING — Jagged Lava Rocks + Rising Glowing Embers */}
      <ParallaxLayer speed={1.18} panX={panX} filter={`url(#blur-fg-${uid})`}>
        <path d="M -60 1670 L 135 1740 L 195 1940 L -60 1940 Z" fill="#18151F" stroke={C.ink} strokeWidth={5} strokeLinejoin="round" />
        <path d="M 1140 1655 L 935 1735 L 875 1940 L 1140 1940 Z" fill="#18151F" stroke={C.ink} strokeWidth={5} strokeLinejoin="round" />
      </ParallaxLayer>

      {/* Rising animated glowing embers */}
      <g>
        {Array.from({length: 18}, (_, i) => {
          const prog = (t * (0.28 + (i % 4) * 0.08) + i * 0.13) % 1;
          const ex = ((i * 191 + 65) % 980) + 50 + Math.sin(t * 3 + i) * 28;
          const ey = 1780 - prog * 1550;
          const r = i % 3 === 0 ? 5.5 : 3.5;
          return (
            <g key={i} transform={`translate(${ex.toFixed(1)}, ${ey.toFixed(1)})`} opacity={(1 - prog) * (isNight ? 0.95 : 0.72)}>
              <circle cx={0} cy={0} r={r * 2.4} fill={C.lavaHot} opacity={0.35} />
              <circle cx={0} cy={0} r={r} fill={C.lavaBright} />
            </g>
          );
        })}
      </g>
    </svg>
  );
};

/* ============================================================================
 * 8. DEEP OCEAN FLOOR (ocean_floor)
 * 6 Parallax Layers · 40+ Distinct Elements · Day/Night · Light Rays / Bioluminescence, Ruins, Coral, Kelp, Fish, Bubbles
 * ========================================================================== */
export const OceanFloorBackdrop: React.FC<BackdropProps> = ({
  variant = 'day',
  panX = 0,
  animate = true,
  timeSec,
}) => {
  const uid = React.useId().replace(/:/g, '');
  const t = useBackdropTime(animate, timeSec);
  const isNight = variant === 'night';

  const canyonFar = isNight ? '#14273D' : '#25607D';
  const canyonMid = isNight ? '#1B344F' : '#2B6E8A';
  const sandMain = isNight ? '#39526B' : '#DFC394';
  const sandShade = isNight ? '#293D52' : '#C2A270';
  const kelpLit = isNight ? '#215B66' : '#3C8574';
  const kelpDark = isNight ? '#163D47' : '#275E54';
  const kelpSway = Math.sin(t * 2.1) * 16;

  return (
    <svg viewBox="0 0 1080 1920" width="100%" height="100%" style={{display: 'block'}}>
      <defs>
        <DepthFilters uid={uid} />
      </defs>

      {/* LAYER 1: FAR WATER DEPTH + SUNBEAMS (DAY) OR BIOLUMINESCENT DEEP GLOW (NIGHT) */}
      <ParallaxLayer speed={0.08} panX={panX}>
        <SkyGradient
          uid={uid}
          top={isNight ? '#0D1A2B' : '#2979A6'}
          mid={isNight ? '#152C47' : '#3C93A8'}
          bottom={isNight ? '#1D3E59' : '#6CB5B5'}
          height={1600}
        />
        {/* Animated water surface shimmer at top */}
        <path
          d={`M -140 58 ` + Array.from({length: 12}, (_, i) => `q 65 ${(Math.sin(t * 2 + i) * 14).toFixed(1)} 130 0`).join(' ')}
          fill="none"
          stroke={isNight ? '#3C6E96' : '#B8EAEB'}
          strokeWidth={10}
          opacity={0.55}
        />
        {!isNight ? (
          /* Shimmering underwater god-rays */
          <g opacity={0.22}>
            {[160, 420, 710, 940].map((rx, i) => (
              <polygon
                key={i}
                points={`${rx + Math.sin(t + i) * 18},0 ${rx + 95 + Math.sin(t + i) * 18},0 ${rx - 140},1520 ${rx - 295},1520`}
                fill={C.cream}
              />
            ))}
          </g>
        ) : (
          /* Glowing bioluminescent deep-sea jellyfish & plankton specks */
          <g>
            {[
              {x: 245, y: 310, s: 0.9},
              {x: 825, y: 245, s: 0.72},
            ].map((jf, i) => {
              const jy = jf.y + Math.sin(t * 1.6 + i * 2) * 18;
              return (
                <g key={i} transform={`translate(${jf.x}, ${jy.toFixed(1)}) scale(${jf.s})`}>
                  <circle cx={0} cy={0} r={58} fill={C.blush} opacity={0.18} />
                  <path d="M -34 10 C -36 -32 36 -32 34 10 Z" fill={C.blush} stroke={C.ink} strokeWidth={3} opacity={0.85} />
                  {[-18, -4, 10, 22].map((tx, k) => (
                    <path
                      key={k}
                      d={`M ${tx} 10 Q ${(tx + Math.sin(t * 3 + k) * 10).toFixed(1)} 42 ${(tx - Math.sin(t * 3 + k) * 8).toFixed(1)} 72`}
                      fill="none"
                      stroke={C.saffron}
                      strokeWidth={3}
                      strokeLinecap="round"
                      opacity={0.78}
                    />
                  ))}
                </g>
              );
            })}
          </g>
        )}
      </ParallaxLayer>

      {/* LAYER 2: FAR VISTA — Deep Sea Canyon Trenches + Silhouetted Gliding Manta Ray */}
      <ParallaxLayer speed={0.2} panX={panX} filter={`url(#blur-far-${uid})`}>
        <path
          d="M -140 1050 Q 150 865 390 1020 Q 670 1120 920 885 L 1220 970 L 1220 1480 L -140 1480 Z"
          fill={canyonFar}
        />
        {/* Distant gliding manta ray silhouette */}
        <g transform={`translate(${(((260 + t * 24) % 1360) - 140).toFixed(1)}, ${(520 + Math.sin(t * 1.5) * 16).toFixed(1)})`}>
          <path
            d="M -78 4 Q -24 -28 24 -8 Q 52 -4 72 0 Q 24 14 -14 28 Q -42 16 -78 4 Z"
            fill={isNight ? '#0F2236' : '#1E526E'}
            opacity={0.75}
          />
          <path d="M -76 4 Q -112 10 -138 4" fill="none" stroke={isNight ? '#0F2236' : '#1E526E'} strokeWidth={4} strokeLinecap="round" />
        </g>
      </ParallaxLayer>

      {/* LAYER 3: MIDGROUND — Sunken Ancient Marble Ruins, Shipwreck Ribs & Swimming Fish School */}
      <ParallaxLayer speed={0.42} panX={panX}>
        <path
          d="M -140 1190 Q 210 1090 540 1200 Q 860 1105 1220 1195 L 1220 1490 L -140 1490 Z"
          fill={canyonMid}
          stroke={C.ink}
          strokeWidth={3.5}
        />

        {/* Sunken Ancient Temple Columns on left-mid ridge */}
        <g transform="translate(215, 965)" fill={isNight ? '#4E6A80' : '#B8C4BA'} stroke={C.ink} strokeWidth={3.5}>
          <rect x={-78} y={60} width={38} height={295} />
          <rect x={-86} y={48} width={54} height={18} rx={4} />
          <rect x={28} y={135} width={38} height={220} />
          {/* Tilted broken stone lintel */}
          <rect x={-96} y={24} width={128} height={26} rx={4} transform="rotate(-8 -30 36)" />
        </g>

        {/* Weathered Wooden Shipwreck Ribs on right-mid ridge */}
        <g transform="translate(835, 1110)" stroke={C.ink} strokeWidth={4}>
          <path d="M -85 215 Q -72 60 -28 15 L 4 28 Q -34 90 -42 215 Z" fill={isNight ? '#3C3236' : '#7C5840'} />
          <path d="M -18 215 Q 2 90 48 45 L 74 62 Q 34 115 24 215 Z" fill={isNight ? '#30282C' : '#634432'} />
          <path d="M 48 215 Q 72 115 112 75 L 136 92 Q 98 135 88 215 Z" fill={isNight ? '#3C3236' : '#7C5840'} />
        </g>

        {/* Animated School of Stylized Saffron & Blush Fish swimming across mid-water! */}
        {[
          {x: 190, y: 745, s: 1.18, c: C.saffron},
          {x: 275, y: 795, s: 0.94, c: C.blush},
          {x: 345, y: 725, s: 1.0, c: C.saffron},
          {x: 780, y: 650, s: 1.12, c: C.blush},
          {x: 865, y: 705, s: 0.9, c: C.saffron},
        ].map((f, i) => {
          const fx = (((f.x + t * (34 + (i % 3) * 8) + 120) % 1320) + 1320) % 1320 - 120;
          const fy = f.y + Math.sin(t * 3 + i * 1.4) * 10;
          return (
            <g key={i} transform={`translate(${fx.toFixed(1)}, ${fy.toFixed(1)}) scale(${f.s})`}>
              <polygon points="-22,0 -40,-14 -36,0 -40,14" fill={f.c} stroke={C.ink} strokeWidth={3} strokeLinejoin="round" />
              <ellipse cx={0} cy={0} rx={24} ry={13} fill={f.c} stroke={C.ink} strokeWidth={3} />
              <circle cx={12} cy={-3} r={3} fill={C.ink} />
            </g>
          );
        })}
      </ParallaxLayer>

      {/* LAYER 4: NEAR STAGE — Vibrant Coral Reefs, Swaying Kelp Forest, Rusty Anchor & Treasure Chest */}
      <ParallaxLayer speed={0.72} panX={panX}>
        {/* Swaying tall kelp ribbons left & right */}
        {[72, 138, 945, 1005].map((kx, i) => (
          <g key={i}>
            <path
              d={`M ${kx} 1485 Q ${(kx + kelpSway * (i % 2 === 0 ? 1 : -1)).toFixed(1)} 1140 ${(kx - kelpSway * 0.7).toFixed(1)} 820 Q ${(kx + kelpSway).toFixed(1)} 580 ${(kx + (i % 2 === 0 ? -15 : 15)).toFixed(1)} 420`}
              fill="none"
              stroke={i % 2 === 0 ? kelpLit : kelpDark}
              strokeWidth={18}
              strokeLinecap="round"
            />
            <path
              d={`M ${kx} 1485 Q ${(kx + kelpSway * (i % 2 === 0 ? 1 : -1)).toFixed(1)} 1140 ${(kx - kelpSway * 0.7).toFixed(1)} 820 Q ${(kx + kelpSway).toFixed(1)} 580 ${(kx + (i % 2 === 0 ? -15 : 15)).toFixed(1)} 420`}
              fill="none"
              stroke={C.ink}
              strokeWidth={4}
              strokeLinecap="round"
              opacity={0.65}
            />
          </g>
        ))}

        {/* Left Terracotta Staghorn Coral + Saffron Brain Coral */}
        <g transform="translate(155, 1465)">
          <path
            d="M -45 10 Q -55 -75 -95 -115 M -45 -35 Q -25 -95 -18 -140 M -20 10 Q 5 -55 45 -95"
            fill="none"
            stroke={C.terracotta}
            strokeWidth={22}
            strokeLinecap="round"
          />
          <path
            d="M -45 10 Q -55 -75 -95 -115 M -45 -35 Q -25 -95 -18 -140 M -20 10 Q 5 -55 45 -95"
            fill="none"
            stroke={C.ink}
            strokeWidth={4}
            strokeLinecap="round"
          />
          <ellipse cx={68} cy={-24} rx={56} ry={40} fill={C.saffron} stroke={C.ink} strokeWidth={4} />
          <path d="M 35 -32 Q 55 -48 75 -32 Q 95 -18 108 -34" fill="none" stroke={C.saffronShadow} strokeWidth={4} strokeLinecap="round" />
          <path d="M 30 -12 Q 60 -24 98 -10" fill="none" stroke={C.saffronShadow} strokeWidth={4} strokeLinecap="round" />
          {isNight && <circle cx={68} cy={-24} r={68} fill={C.saffron} opacity={0.18} />}
        </g>

        {/* Right Coral Cluster + Sunken Iron Anchor & Treasure Chest */}
        <g transform="translate(885, 1455)">
          {/* Blush Coral branching sea fan */}
          <path
            d="M 15 15 Q 35 -65 78 -118 M 32 -28 Q 5 -85 -14 -132"
            fill="none"
            stroke={C.blush}
            strokeWidth={20}
            strokeLinecap="round"
          />
          <path
            d="M 15 15 Q 35 -65 78 -118 M 32 -28 Q 5 -85 -14 -132"
            fill="none"
            stroke={C.ink}
            strokeWidth={4}
            strokeLinecap="round"
          />
          {/* Sunken iron anchor leaning against coral */}
          <g transform="translate(-75, -55) rotate(-18)" stroke={C.ink} strokeWidth={4}>
            <line x1={0} y1={-48} x2={0} y2={62} stroke={isNight ? '#5C6C7D' : '#6B727A'} strokeWidth={12} strokeLinecap="round" />
            <line x1={-32} y1={-24} x2={32} y2={-24} stroke={isNight ? '#5C6C7D' : '#6B727A'} strokeWidth={10} strokeLinecap="round" />
            <path d="M -42 36 Q 0 82 42 36" fill="none" stroke={isNight ? '#5C6C7D' : '#6B727A'} strokeWidth={12} strokeLinecap="round" />
            <circle cx={0} cy={-56} r={11} fill="none" stroke={C.ink} strokeWidth={4} />
          </g>
          {/* Sunken treasure chest with Saffron gold bands */}
          <g transform="translate(45, -18)">
            <rect x={-46} y={-28} width={92} height={58} rx={8} fill={isNight ? '#4A332B' : '#8F5838'} stroke={C.ink} strokeWidth={4} />
            <line x1={-46} y1={-4} x2={46} y2={-4} stroke={C.saffron} strokeWidth={7} />
            <rect x={-10} y={-12} width={20} height={22} rx={4} fill={C.saffron} stroke={C.ink} strokeWidth={3.5} />
          </g>
        </g>
      </ParallaxLayer>

      {/* LAYER 5: GROUND PLANE — Rippled Sandy Ocean Floor with Starfish & Shells (y = 1480!) */}
      <ParallaxLayer speed={0.88} panX={panX}>
        <path
          d={`M -140 ${BACKDROP_GROUND_Y - 12} Q 250 ${BACKDROP_GROUND_Y - 26} 540 ${BACKDROP_GROUND_Y - 10} Q 860 ${BACKDROP_GROUND_Y + 6} 1220 ${BACKDROP_GROUND_Y - 14} L 1220 1940 L -140 1940 Z`}
          fill={sandMain}
          stroke={C.ink}
          strokeWidth={4.5}
        />
        {[1565, 1665, 1775].map((ry, i) => (
          <path
            key={i}
            d={`M -80 ${ry} Q 270 ${ry - 24} 540 ${ry + 8} Q 820 ${ry + 32} 1160 ${ry - 16}`}
            fill="none"
            stroke={sandShade}
            strokeWidth={7}
            strokeLinecap="round"
            opacity={0.75}
          />
        ))}
        {/* Cute Coral Starfish & Spiral Seashell on sandy floor */}
        <g transform="translate(265, 1595) rotate(-14)">
          <polygon
            points="0,-24 7,-8 24,-8 10,4 16,22 0,12 -16,22 -10,4 -24,-8 -7,-8"
            fill={C.blush}
            stroke={C.ink}
            strokeWidth={3.5}
            strokeLinejoin="round"
          />
        </g>
        <g transform="translate(795, 1625)">
          <ellipse cx={0} cy={0} rx={24} ry={17} fill={C.cream} stroke={C.ink} strokeWidth={3.5} />
          <path d="M -14 0 Q 0 -10 14 0" fill="none" stroke={C.ink} strokeWidth={2.5} />
        </g>
      </ParallaxLayer>

      {/* LAYER 6: FOREGROUND FRAMING — Swaying Seaweed Silhouettes + Rising Bubble Columns */}
      <ParallaxLayer speed={1.18} panX={panX} filter={`url(#blur-fg-${uid})`}>
        <path
          d={`M -40 1940 Q ${(45 + kelpSway).toFixed(1)} 1720 ${(125 + kelpSway * 1.2).toFixed(1)} 1540 Q 95 1740 145 1940 Z`}
          fill={kelpDark}
          stroke={C.ink}
          strokeWidth={5}
        />
        <path
          d={`M 1120 1940 Q ${(1035 - kelpSway).toFixed(1)} 1700 ${(955 - kelpSway * 1.2).toFixed(1)} 1520 Q 985 1730 935 1940 Z`}
          fill={kelpDark}
          stroke={C.ink}
          strokeWidth={5}
        />
      </ParallaxLayer>

      {/* Crisp rising underwater bubble streams */}
      <g>
        {Array.from({length: 20}, (_, i) => {
          const prog = (t * (0.22 + (i % 4) * 0.06) + i * 0.14) % 1;
          const bx = (i % 2 === 0 ? 155 : 915) + ((i * 53) % 140) - 70 + Math.sin(t * 3.2 + i) * 16;
          const by = 1520 - prog * 1450;
          const r = 6 + (i % 4) * 4.5;
          return (
            <g key={i} transform={`translate(${bx.toFixed(1)}, ${by.toFixed(1)})`} opacity={0.78}>
              <circle cx={0} cy={0} r={r} fill={isNight ? C.teal : C.cream} fillOpacity={0.28} stroke={isNight ? '#82E0EB' : C.cream} strokeWidth={2.6} />
              <circle cx={-r * 0.32} cy={-r * 0.32} r={r * 0.25} fill={C.white} />
            </g>
          );
        })}
      </g>
    </svg>
  );
};
