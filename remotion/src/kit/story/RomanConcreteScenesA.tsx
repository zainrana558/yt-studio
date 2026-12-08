import React from 'react';
import {Easing, interpolate, spring} from 'remotion';
import {STYLE, STROKE} from '../v2/palette';
import {displayFont, uiFont} from '../fonts';

const INK = STYLE.ink;

function easeOutCubic(x: number): number {
  const c = Math.max(0, Math.min(1, x));
  return Easing.bezier(0.22, 1, 0.36, 1)(c);
}

const LivingCloud: React.FC<{x: number; y: number; scale?: number; opacity?: number}> = ({
  x,
  y,
  scale = 1,
  opacity = 0.92,
}) => (
  <g transform={`translate(${x.toFixed(1)}, ${y.toFixed(1)}) scale(${scale})`} opacity={opacity}>
    <path
      d="M -78 18 Q -78 -16 -42 -16 Q -20 -44 22 -28 Q 62 -32 72 18 Z"
      fill={STYLE.white}
      stroke={INK}
      strokeWidth={4}
      strokeLinejoin="round"
    />
  </g>
);

const GlidingBird: React.FC<{x: number; y: number; flap: number; scale?: number}> = ({
  x,
  y,
  flap,
  scale = 1,
}) => {
  const wy = Math.sin(flap) * 10;
  return (
    <path
      d={`M ${x - 20 * scale} ${y + wy} Q ${x - 8 * scale} ${y - 8 * scale} ${x} ${y} Q ${x + 8 * scale} ${y - 8 * scale} ${x + 20 * scale} ${y + wy}`}
      fill="none"
      stroke={INK}
      strokeWidth={4}
      strokeLinecap="round"
    />
  );
};

const SwayingCypress: React.FC<{x: number; baseY: number; h: number; swayDeg: number}> = ({
  x,
  baseY,
  h,
  swayDeg,
}) => (
  <g transform={`translate(${x}, ${baseY}) rotate(${swayDeg.toFixed(2)})`}>
    <rect x={-7} y={-h * 0.24} width={14} height={h * 0.24} fill="#6E4E37" stroke={INK} strokeWidth={4} />
    <path
      d={`M 0 ${-h} Q ${h * 0.24} ${-h * 0.52} ${h * 0.16} ${-h * 0.18} L ${-h * 0.16} ${-h * 0.18} Q ${-h * 0.24} ${-h * 0.52} 0 ${-h} Z`}
      fill={STYLE.tealSlate}
      stroke={INK}
      strokeWidth={5}
      strokeLinejoin="round"
    />
    <path
      d={`M 0 ${-h} Q ${h * 0.24} ${-h * 0.52} ${h * 0.16} ${-h * 0.18} L 4 ${-h * 0.18} Q ${h * 0.08} ${-h * 0.55} 0 ${-h} Z`}
      fill={STYLE.tealSlateShadow}
    />
  </g>
);

/**
 * SCENE 1A (0.00s - 2.30s): LIVING MODERN CITY BRIDGE DYING!
 * Synced to: "Every bridge we build today is dying," (bridge@0.35s, dying@1.76s)
 * Enhanced: Multi-branch fracture + cracking sparks + tumbling rubble + billowing dust + vibrating rusted rebar + passing traffic!
 */
export const Scene1ACrumble: React.FC<{sec: number; fps: number; frame: number; introMode?: boolean}> = ({
  sec,
  fps,
  introMode = false,
}) => {
  const tAnim = introMode ? sec - 53.65 : sec;
  const crackP = introMode ? easeOutCubic((sec - 53.7) / 0.6) * 0.25 : easeOutCubic((sec - 0.25) / 1.15);
  const crumbleP = introMode ? 0 : easeOutCubic((sec - 1.05) / 1.15);
  const badgeP = introMode
    ? 0
    : spring({frame: Math.max(0, Math.round((sec - 1.55) * fps)), fps, config: {damping: 12, stiffness: 260, mass: 0.6}});

  const chunks = [
    {x0: 470, y0: 660, vx: -175, vy: -95, rot: -125, r: 34, delay: 0.0},
    {x0: 625, y0: 715, vx: 195, vy: -65, rot: 150, r: 40, delay: 0.05},
    {x0: 440, y0: 825, vx: -225, vy: -35, rot: -185, r: 28, delay: 0.1},
    {x0: 645, y0: 875, vx: 170, vy: -115, rot: 105, r: 32, delay: 0.14},
    {x0: 540, y0: 760, vx: -75, vy: -145, rot: 210, r: 24, delay: 0.18},
    {x0: 585, y0: 960, vx: 135, vy: -45, rot: -95, r: 26, delay: 0.22},
  ];

  const carX = ((tAnim * 270 + 160) % 1340) - 140;
  const car2X = 1220 - ((tAnim * 210 + 300) % 1380);

  return (
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
      <defs>
        <linearGradient id="skyModern" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#85A4BC" />
          <stop offset="65%" stopColor="#C8DCE6" />
          <stop offset="100%" stopColor={STYLE.cream} />
        </linearGradient>
      </defs>
      <rect width={1080} height={1920} fill="url(#skyModern)" />

      {/* Living Drifting Clouds & Gliding Birds */}
      <LivingCloud x={140 + tAnim * 28} y={325} scale={1.1} />
      <LivingCloud x={850 + tAnim * 18} y={385} scale={0.85} opacity={0.82} />
      <GlidingBird x={220 + tAnim * 72} y={480 - tAnim * 14} flap={tAnim * 11} scale={0.95} />
      <GlidingBird x={285 + tAnim * 64} y={512 - tAnim * 9} flap={tAnim * 11 + 1.4} scale={0.75} />

      {/* Living Modern City Skyline */}
      <g opacity={0.74}>
        <rect x={25} y={760} width={155} height={660} fill={STYLE.tealSlate} stroke={INK} strokeWidth={5} />
        <rect x={200} y={860} width={130} height={560} fill={STYLE.cobalt} stroke={INK} strokeWidth={5} />
        <rect x={755} y={710} width={160} height={710} fill={STYLE.tealSlate} stroke={INK} strokeWidth={5} />
        <rect x={935} y={840} width={145} height={580} fill={STYLE.cobalt} stroke={INK} strokeWidth={5} />
        {[820, 890, 960, 1030].map((wy) => (
          <g key={wy}>
            <rect x={55} y={wy} width={34} height={38} rx={4} fill={STYLE.cream} opacity={0.62} />
            <rect x={115} y={wy} width={34} height={38} rx={4} fill={STYLE.saffron} opacity={0.55} />
            <rect x={785} y={wy - 40} width={36} height={38} rx={4} fill={STYLE.cream} opacity={0.62} />
            <rect x={845} y={wy - 40} width={36} height={38} rx={4} fill={STYLE.saffron} opacity={0.55} />
          </g>
        ))}
      </g>

      {/* Distant Road + Two Passing Traffic Cars */}
      <rect x={-40} y={1330} width={1160} height={95} fill="#858A94" stroke={INK} strokeWidth={5} />
      <g transform={`translate(${carX.toFixed(1)}, 1335)`}>
        <path d="M 0 0 L 18 -26 L 68 -26 L 88 0 Z" fill={STYLE.terracotta} stroke={INK} strokeWidth={4} strokeLinejoin="round" />
        <rect x={-12} y={0} width={112} height={24} rx={8} fill={STYLE.terracotta} stroke={INK} strokeWidth={4} />
        <circle cx={14} cy={26} r={11} fill={INK} />
        <circle cx={76} cy={26} r={11} fill={INK} />
      </g>
      <g transform={`translate(${car2X.toFixed(1)}, 1368) scale(0.85)`}>
        <path d="M 0 0 L 18 -24 L 68 -24 L 88 0 Z" fill={STYLE.saffron} stroke={INK} strokeWidth={4} strokeLinejoin="round" />
        <rect x={-12} y={0} width={112} height={22} rx={8} fill={STYLE.saffron} stroke={INK} strokeWidth={4} />
        <circle cx={14} cy={24} r={10} fill={INK} />
        <circle cx={76} cy={24} r={10} fill={INK} />
      </g>

      {/* Foreground Sidewalk */}
      <rect x={-60} y={1420} width={1200} height={540} fill={STYLE.creamShadow} stroke={INK} strokeWidth={STROKE.hero} />
      <line x1={-40} y1={1480} x2={1120} y2={1480} stroke={STYLE.sandShadow} strokeWidth={6} />
      <g transform={`translate(935, 1420) rotate(${Math.sin(tAnim * 3) * 1.2})`}>
        <rect x={-8} y={-520} width={16} height={520} fill={STYLE.tealSlateShadow} stroke={INK} strokeWidth={5} />
        <path d="M 0 -520 Q -55 -545 -95 -515" fill="none" stroke={INK} strokeWidth={10} strokeLinecap="round" />
        <ellipse cx={-95} cy={-505} rx={24} ry={12} fill={STYLE.saffron} stroke={INK} strokeWidth={4} />
      </g>

      {/* GIANT MODERN CONCRETE HIGHWAY BRIDGE PILLAR CRACKING & SHEDDING RUBBLE */}
      <g transform={`translate(0, ${Math.sin(sec * 30) * (crumbleP > 0.05 && crumbleP < 0.8 ? 5 : 0)})`}>
        <rect x={75} y={425} width={930} height={120} rx={12} fill="#C8C3B8" stroke={INK} strokeWidth={STROKE.hero} />
        <rect x={75} y={505} width={930} height={40} fill="#A39E93" />
        <rect x={75} y={425} width={930} height={120} rx={12} fill="none" stroke={INK} strokeWidth={STROKE.hero} />

        <g transform={`translate(${-18 * crumbleP}, 0) rotate(${-3.0 * crumbleP} 540 1420)`}>
          <path
            d="M 375 545 L 545 545 L 525 690 L 560 820 L 515 980 L 548 1140 L 520 1420 L 375 1420 Z"
            fill="#D6D1C6"
            stroke={INK}
            strokeWidth={STROKE.hero}
            strokeLinejoin="round"
          />
          <line x1={402} y1={575} x2={402} y2={1370} stroke={STYLE.white} strokeWidth={8} strokeLinecap="round" opacity={0.45} />
        </g>

        <g transform={`translate(${20 * crumbleP}, ${6 * crumbleP}) rotate(${3.6 * crumbleP} 540 1420)`}>
          <path
            d="M 545 545 L 705 545 L 705 1420 L 520 1420 L 548 1140 L 515 980 L 560 820 L 525 690 Z"
            fill="#C0BBB0"
            stroke={INK}
            strokeWidth={STROKE.hero}
            strokeLinejoin="round"
          />
          <rect x={648} y={545} width={57} height={875} fill="#9C978C" />
          <path
            d="M 545 545 L 705 545 L 705 1420 L 520 1420 L 548 1140 L 515 980 L 560 820 L 525 690 Z"
            fill="none"
            stroke={INK}
            strokeWidth={STROKE.hero}
            strokeLinejoin="round"
          />
        </g>

        {/* Exposed Vibrating Rusted Steel Rebar Rods */}
        {crackP > 0.28 && (
          <g opacity={Math.min(1, (crackP - 0.28) * 3)}>
            <path d={`M 495 740 L 575 ${725 + Math.sin(sec * 42) * 3}`} stroke={STYLE.terracotta} strokeWidth={11} strokeLinecap="round" />
            <path d={`M 488 920 L 585 ${955 - Math.sin(sec * 46) * 3}`} stroke={STYLE.terracotta} strokeWidth={11} strokeLinecap="round" />
            <path d="M 498 1085 L 572 1060" stroke={STYLE.terracottaShadow} strokeWidth={10} strokeLinecap="round" />
          </g>
        )}

        {/* Jagged Primary & Branching Cracks */}
        <path
          d="M 545 545 L 525 690 L 560 820 L 515 980 L 548 1140 L 520 1420"
          fill="none"
          stroke={INK}
          strokeWidth={10 + 9 * crumbleP}
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeDasharray={920}
          strokeDashoffset={920 * (1 - crackP)}
        />
        <path
          d="M 525 690 L 435 745 M 560 820 L 655 865 M 515 980 L 415 1035 M 548 1140 L 640 1185"
          fill="none"
          stroke={INK}
          strokeWidth={6}
          strokeLinecap="round"
          strokeDasharray={460}
          strokeDashoffset={460 * (1 - Math.max(0, (crackP - 0.3) / 0.7))}
        />
      </g>

      {/* Tumbling Rubble Chunks + Billowing Dust Clouds */}
      {chunks.map((c, idx) => {
        const t = Math.max(0, crumbleP - c.delay) / Math.max(0.2, 1 - c.delay);
        if (t <= 0) return null;
        const cx = c.x0 + c.vx * t;
        const cy = c.y0 + c.vy * t + 690 * t * t;
        return (
          <g key={idx} transform={`translate(${cx.toFixed(1)}, ${cy.toFixed(1)}) rotate(${(c.rot * t).toFixed(1)})`}>
            <polygon
              points={`${-c.r},${-c.r * 0.5} ${c.r * 0.3},${-c.r * 0.85} ${c.r},${c.r * 0.2} ${c.r * 0.2},${c.r * 0.8} ${-c.r * 0.75},${c.r * 0.55}`}
              fill={idx % 2 === 0 ? '#D6D1C6' : '#B5B0A4'}
              stroke={INK}
              strokeWidth={4}
              strokeLinejoin="round"
            />
          </g>
        );
      })}
      {crumbleP > 0.2 && (
        <g opacity={Math.min(0.85, crumbleP) * (1 - crumbleP * 0.25)}>
          <circle cx={415 - 65 * crumbleP} cy={1395} r={42 + 36 * crumbleP} fill={STYLE.cream} stroke={INK} strokeWidth={4} />
          <circle cx={665 + 68 * crumbleP} cy={1400} r={38 + 38 * crumbleP} fill={STYLE.cream} stroke={INK} strokeWidth={4} />
          <circle cx={540} cy={1412} r={30 + 28 * crumbleP} fill={STYLE.cream} stroke={INK} strokeWidth={4} />
        </g>
      )}

      {badgeP > 0.01 && (
        <g transform={`translate(760, 620) rotate(6) scale(${badgeP.toFixed(3)})`}>
          <rect x={-190} y={-50} width={380} height={100} rx={20} fill={STYLE.terracotta} stroke={INK} strokeWidth={6} />
          <text x={0} y={-8} textAnchor="middle" fill={STYLE.cream} fontSize={24} fontWeight={800} fontFamily={uiFont} letterSpacing={1}>
            MODERN BRIDGES
          </text>
          <text x={0} y={32} textAnchor="middle" fill={STYLE.saffron} fontSize={32} fontWeight={900} fontFamily={displayFont} letterSpacing={1}>
            FAIL IN DECADES
          </text>
        </g>
      )}
    </svg>
  );
};

/**
 * SCENE 1B (2.30s - 6.26s): LIVING SUNLIT ANCIENT ROME AQUEDUCT VALLEY!
 * Synced to: "while Rome's concrete still heals itself after 2,000 years."
 * Enhanced: Animated shimmering blue water flowing along the top aqueduct channel + fluttering banners + 0->2,000 YEARS!
 */
export const Scene1BRomanArch: React.FC<{sec: number; fps: number}> = ({sec, fps}) => {
  const localS = Math.max(0, sec - 2.3);
  const rise = spring({frame: Math.round(localS * fps), fps, config: {damping: 15, stiffness: 190, mass: 0.75}});
  const countP = easeOutCubic((sec - 4.1) / 1.5);
  const displayYears = Math.round(2000 * countP);
  const pillScale = spring({
    frame: Math.max(0, Math.round((sec - 4.05) * fps)),
    fps,
    config: {damping: 13, stiffness: 250, mass: 0.6},
  });

  return (
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
      <defs>
        <linearGradient id="skyRomeWarm" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#4A8BC2" />
          <stop offset="65%" stopColor="#A5D2EA" />
          <stop offset="100%" stopColor={STYLE.cream} />
        </linearGradient>
      </defs>
      <rect width={1080} height={1920} fill="url(#skyRomeWarm)" />

      <circle cx={925} cy={195} r={70} fill={STYLE.saffron} stroke={INK} strokeWidth={STROKE.prop} />
      <circle cx={925} cy={195} r={96 + Math.sin(localS * 3) * 6} fill={STYLE.saffron} opacity={0.22} />

      <LivingCloud x={140 + localS * 24} y={330} scale={1.05} />
      <LivingCloud x={640 + localS * 16} y={240} scale={0.78} />
      <GlidingBird x={160 + localS * 62} y={440 - localS * 8} flap={localS * 10} scale={0.9} />
      <GlidingBird x={225 + localS * 56} y={470 - localS * 6} flap={localS * 10 + 1.5} scale={0.75} />

      <path d="M -40 1310 Q 260 1160 580 1260 Q 860 1340 1120 1210 L 1120 1920 L -40 1920 Z" fill="#8EAD72" stroke={INK} strokeWidth={5} />
      <SwayingCypress x={92} baseY={1380} h={240} swayDeg={Math.sin(localS * 2.2) * 2.5} />
      <SwayingCypress x={985} baseY={1350} h={270} swayDeg={Math.sin(localS * 2.1 + 1.2) * 2.8} />

      <rect x={-40} y={1420} width={1160} height={540} fill={STYLE.sand} stroke={INK} strokeWidth={STROKE.hero} />
      {[1465, 1540].map((cy, r) =>
        [40, 220, 410, 600, 790, 960].map((cx) => (
          <rect
            key={`${r}-${cx}`}
            x={cx + (r % 2) * 70}
            y={cy}
            width={130}
            height={42}
            rx={10}
            fill={STYLE.sandShadow}
            opacity={0.45}
            stroke={INK}
            strokeWidth={3}
          />
        )),
      )}

      {/* MONUMENTAL 3-ARCH ROMAN AQUEDUCT WITH SHIMMERING FLOWING WATER CHANNEL ON TOP! */}
      <g transform={`translate(0, ${interpolate(rise, [0, 1], [150, 0]).toFixed(1)})`}>
        {/* Flowing Blue Water Ribbon in the Top Aqueduct Channel */}
        <rect x={36} y={548} width={1008} height={24} rx={6} fill="#38A8D8" stroke={INK} strokeWidth={4} />
        <line
          x1={40}
          y1={558}
          x2={1040}
          y2={558}
          stroke="#B9EEFF"
          strokeWidth={6}
          strokeDasharray="36 28"
          strokeDashoffset={-localS * 190}
          strokeLinecap="round"
        />

        <path
          d="M 40 610 L 1040 610 L 1040 1420 L 940 1420 L 940 1010 A 110 110 0 0 0 720 1010 L 720 1420 L 650 1420 L 650 1010 A 110 110 0 0 0 430 1010 L 430 1420 L 360 1420 L 360 1010 A 110 110 0 0 0 140 1010 L 140 1420 L 40 1420 Z"
          fill={STYLE.sand}
          stroke={INK}
          strokeWidth={STROKE.hero}
          strokeLinejoin="round"
        />
        <rect x={975} y={670} width={65} height={750} fill={STYLE.sandShadow} />
        <rect x={685} y={880} width={35} height={540} fill={STYLE.sandShadow} />
        <rect x={395} y={880} width={35} height={540} fill={STYLE.sandShadow} />
        <rect x={24} y={568} width={1032} height={44} rx={8} fill={STYLE.terracotta} stroke={INK} strokeWidth={STROKE.hero} />
        <rect x={40} y={613} width={1000} height={24} fill={STYLE.cream} stroke={INK} strokeWidth={4} />
        {[720, 810].map((y) => (
          <line key={y} x1={48} y1={y} x2={1032} y2={y} stroke={INK} strokeWidth={3.5} opacity={0.42} />
        ))}
        {[395, 685].map((bx, i) => {
          const flutter = Math.sin(localS * 7 + i * 1.4) * 14;
          return (
            <path
              key={bx}
              d={`M ${bx - 22} 660 L ${bx + 22} 660 L ${bx + 22 + flutter} 820 L ${bx + flutter * 0.7} 790 L ${bx - 22 + flutter} 820 Z`}
              fill={STYLE.terracotta}
              stroke={INK}
              strokeWidth={4}
              strokeLinejoin="round"
            />
          );
        })}
        <path
          d="M 40 610 L 1040 610 L 1040 1420 L 940 1420 L 940 1010 A 110 110 0 0 0 720 1010 L 720 1420 L 650 1420 L 650 1010 A 110 110 0 0 0 430 1010 L 430 1420 L 360 1420 L 360 1010 A 110 110 0 0 0 140 1010 L 140 1420 L 40 1420 Z"
          fill="none"
          stroke={INK}
          strokeWidth={STROKE.hero}
          strokeLinejoin="round"
        />

        {/* Healing Golden Sparkles Along the Roman Concrete */}
        {[
          {x: 180, y: 505, ph: 0},
          {x: 540, y: 485, ph: 1.4},
          {x: 890, y: 515, ph: 2.7},
        ].map((sp, i) => {
          const s = 0.65 + 0.35 * Math.sin(localS * 6 + sp.ph);
          return (
            <g key={i} transform={`translate(${sp.x}, ${sp.y}) scale(${s.toFixed(2)})`}>
              <path d="M 0 -22 L 6 -6 L 22 0 L 6 6 L 0 22 L -6 6 L -22 0 L -6 -6 Z" fill={STYLE.saffron} stroke={INK} strokeWidth={3.5} />
            </g>
          );
        })}
      </g>

      {pillScale > 0.01 && (
        <g transform={`translate(430, 415) scale(${pillScale.toFixed(3)})`}>
          <rect x={-265} y={-70} width={530} height={140} rx={26} fill={STYLE.cobalt} stroke={INK} strokeWidth={7} />
          <text x={0} y={14} textAnchor="middle" fill={STYLE.saffron} fontSize={74} fontWeight={900} fontFamily={displayFont} letterSpacing={1.5}>
            {displayYears.toLocaleString()} YEARS
          </text>
          <text x={0} y={50} textAnchor="middle" fill={STYLE.cream} fontSize={22} fontWeight={800} fontFamily={uiFont} letterSpacing={2.5}>
            STILL HEALING ITSELF
          </text>
        </g>
      )}
    </svg>
  );
};

/**
 * SCENE 2 (6.26s - 14.49s): LIVING PANTHEON PIAZZA & ARCHITECTURAL CUTAWAY!
 * Synced to: "Look at Rome's Pantheon. The world's largest unreinforced concrete dome, zero steel, standing since 125 AD."
 * Enhanced: Sweeping oculus sunbeam + illuminated coffered ribs + X-ray scan + "ZERO STEEL · 125 AD" stamp!
 */
export const Scene2Pantheon: React.FC<{sec: number; fps: number}> = ({sec, fps}) => {
  const localS = Math.max(0, sec - 6.26);
  const buildP = spring({frame: Math.round(localS * fps), fps, config: {damping: 14, stiffness: 200, mass: 0.7}});
  const xrayP = easeOutCubic((sec - 9.4) / 1.4);
  const zeroStamp = spring({
    frame: Math.max(0, Math.round((sec - 10.68) * fps)),
    fps,
    config: {damping: 11, stiffness: 300, mass: 0.58},
  });
  const adBadge = spring({
    frame: Math.max(0, Math.round((sec - 13.0) * fps)),
    fps,
    config: {damping: 13, stiffness: 260, mass: 0.6},
  });
  const beamShift = Math.sin(localS * 0.7) * 55;

  return (
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
      <defs>
        <linearGradient id="skyPantheon" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={STYLE.cobalt} />
          <stop offset="55%" stopColor="#5C8EC4" />
          <stop offset="100%" stopColor={STYLE.cream} />
        </linearGradient>
      </defs>
      <rect width={1080} height={1920} fill="url(#skyPantheon)" />

      <LivingCloud x={140 + localS * 22} y={320} scale={0.95} opacity={0.85} />
      <LivingCloud x={910 - localS * 16} y={350} scale={0.8} opacity={0.75} />
      <GlidingBird x={840 - localS * 60} y={455 + Math.sin(localS * 2) * 14} flap={localS * 11} scale={0.85} />
      <GlidingBird x={900 - localS * 54} y={485 + Math.sin(localS * 2 + 1) * 12} flap={localS * 11 + 1.3} scale={0.7} />

      <SwayingCypress x={76} baseY={1420} h={320} swayDeg={Math.sin(localS * 2.4) * 2.5} />
      <SwayingCypress x={1004} baseY={1420} h={340} swayDeg={Math.sin(localS * 2.2 + 1) * 2.6} />

      <rect x={-40} y={1420} width={1160} height={540} fill={STYLE.cream} stroke={INK} strokeWidth={STROKE.hero} />
      <rect x={-40} y={1420} width={1160} height={28} fill={STYLE.creamShadow} />

      <g transform={`translate(540, 1420) scale(${(0.88 + 0.12 * buildP).toFixed(3)}) translate(-540, -1420)`}>
        <path
          d="M 165 760 A 375 340 0 0 1 915 760 L 915 1370 L 165 1370 Z"
          fill={STYLE.sand}
          stroke={INK}
          strokeWidth={STROKE.hero}
          strokeLinejoin="round"
        />
        <path
          d="M 225 785 A 315 280 0 0 1 855 785 L 855 1370 L 225 1370 Z"
          fill={STYLE.cobaltShadow}
          stroke={INK}
          strokeWidth={5}
        />
        {/* Sequentially illuminated coffered dome rings */}
        <path d="M 245 730 Q 540 615 835 730" fill="none" stroke={STYLE.saffron} strokeWidth={5} opacity={0.45 + 0.25 * Math.sin(localS * 3)} />
        <path d="M 300 635 Q 540 555 780 635" fill="none" stroke={STYLE.saffron} strokeWidth={5} opacity={0.45 + 0.25 * Math.sin(localS * 3 + 1)} />
        <path d="M 380 560 Q 540 515 700 560" fill="none" stroke={STYLE.saffron} strokeWidth={5} opacity={0.45 + 0.25 * Math.sin(localS * 3 + 2)} />

        {/* Oculus & Slowly Sweeping Sunbeam with Floating Golden Dust Motes */}
        <ellipse cx={540} cy={432} rx={68} ry={22} fill={STYLE.saffron} stroke={INK} strokeWidth={5} />
        <polygon
          points={`480,440 600,440 ${(770 + beamShift).toFixed(1)},1370 ${(390 + beamShift).toFixed(1)},1370`}
          fill={STYLE.saffron}
          opacity={0.21 + 0.04 * Math.sin(localS * 4)}
        />
        {[0, 1, 2, 3, 4, 5].map((m) => (
          <circle
            key={m}
            cx={500 + m * 22 + beamShift * 0.4 + Math.sin(localS * 2 + m) * 18}
            cy={500 + ((localS * 54 + m * 85) % 360)}
            r={5}
            fill={STYLE.cream}
            opacity={0.78}
          />
        ))}

        <polygon points="180,840 540,690 900,840" fill={STYLE.terracotta} stroke={INK} strokeWidth={STROKE.hero} strokeLinejoin="round" />
        <polygon points="235,826 540,715 845,826" fill={STYLE.cream} stroke={INK} strokeWidth={4} strokeLinejoin="round" />
        <rect x={170} y={840} width={740} height={46} fill={STYLE.cream} stroke={INK} strokeWidth={STROKE.hero} />

        {[220, 348, 476, 604, 732, 860].map((cx) => (
          <g key={cx}>
            <rect x={cx - 24} y={886} width={48} height={484} fill={STYLE.cream} stroke={INK} strokeWidth={5} />
            <rect x={cx + 6} y={886} width={18} height={484} fill={STYLE.creamShadow} />
            <rect x={cx - 24} y={886} width={48} height={484} fill="none" stroke={INK} strokeWidth={5} />
            <rect x={cx - 32} y={882} width={64} height={22} rx={4} fill={STYLE.sand} stroke={INK} strokeWidth={4} />
            <rect x={cx - 32} y={1352} width={64} height={22} rx={4} fill={STYLE.sand} stroke={INK} strokeWidth={4} />
          </g>
        ))}

        <rect x={140} y={1370} width={800} height={26} fill={STYLE.cream} stroke={INK} strokeWidth={5} />
        <rect x={115} y={1396} width={850} height={26} fill={STYLE.creamShadow} stroke={INK} strokeWidth={5} />

        {xrayP > 0.01 && xrayP < 0.99 && (
          <g>
            <rect x={140} y={420 + 820 * xrayP} width={800} height={14} rx={7} fill={STYLE.saffron} />
            <rect x={140} y={420 + 820 * xrayP - 32} width={800} height={78} fill={STYLE.saffron} opacity={0.16} />
          </g>
        )}
      </g>

      {/* "ZERO STEEL" STAMP on 10.74s */}
      {zeroStamp > 0.01 && (
        <g transform={`translate(540, 625) rotate(-7) scale(${zeroStamp.toFixed(3)})`}>
          <rect x={-235} y={-80} width={470} height={160} rx={24} fill={STYLE.terracotta} stroke={INK} strokeWidth={8} />
          <rect x={-218} y={-64} width={436} height={128} rx={16} fill="none" stroke={STYLE.cream} strokeWidth={4} strokeDasharray="14 10" />
          <line x1={-195} y1={-12} x2={-135} y2={22} stroke={STYLE.tealSlate} strokeWidth={11} strokeLinecap="round" />
          <line x1={-195} y1={22} x2={-135} y2={-12} stroke={STYLE.cream} strokeWidth={8.5} strokeLinecap="round" />
          <text x={46} y={14} textAnchor="middle" fill={STYLE.saffron} fontSize={56} fontWeight={900} fontFamily={displayFont} letterSpacing={1}>
            0% STEEL
          </text>
          <text x={46} y={48} textAnchor="middle" fill={STYLE.cream} fontSize={18} fontWeight={800} fontFamily={uiFont} letterSpacing={1.5}>
            UNREINFORCED CONCRETE
          </text>
        </g>
      )}

      {/* "BUILT 125 AD" Badge on 13.12s */}
      {adBadge > 0.01 && (
        <g transform={`translate(690, 815) rotate(5) scale(${adBadge.toFixed(3)})`}>
          <rect x={-165} y={-40} width={330} height={80} rx={18} fill={STYLE.cobalt} stroke={INK} strokeWidth={6} />
          <text x={0} y={14} textAnchor="middle" fill={STYLE.saffron} fontSize={38} fontWeight={900} fontFamily={displayFont} letterSpacing={1}>
            SINCE 125 AD
          </text>
        </g>
      )}
    </svg>
  );
};

/**
 * SCENE 3 (14.49s - 20.36s): LIVING ROMAN WALL + OPTICAL MAGNIFIER -> SLOPPY MIXING MYTH!
 * Synced to: "For decades, scientists saw white lime chunks inside Roman walls, and blamed sloppy mixing."
 */
export const Scene3WallAndMyth: React.FC<{sec: number; fps: number}> = ({sec, fps}) => {
  const localS = Math.max(0, sec - 14.49);
  const zoomP = easeOutCubic(localS / 3.8);
  const magX = interpolate(easeOutCubic((sec - 15.0) / 3.2), [0, 1], [235, 700]);
  const magY = 820 + Math.sin(localS * 2.5) * 48;
  const labelP = easeOutCubic((sec - 16.1) / 0.5);
  const mythP = spring({
    frame: Math.max(0, Math.round((sec - 18.62) * fps)),
    fps,
    config: {damping: 10, stiffness: 320, mass: 0.55},
  });

  const clasts = [
    {x: 240, y: 710, r: 22},
    {x: 455, y: 790, r: 28},
    {x: 675, y: 730, r: 24},
    {x: 335, y: 970, r: 26},
    {x: 585, y: 930, r: 30},
    {x: 785, y: 900, r: 22},
    {x: 430, y: 1150, r: 24},
    {x: 685, y: 1130, r: 26},
  ];

  return (
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
      <defs>
        <clipPath id="magLensClip">
          <circle cx={magX} cy={magY} r={168} />
        </clipPath>
        <linearGradient id="wallSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#5D9AC9" />
          <stop offset="100%" stopColor={STYLE.cream} />
        </linearGradient>
      </defs>

      <g transform={`translate(540, 860) scale(${(1 + 0.14 * zoomP).toFixed(3)}) translate(-540, -860)`}>
        <rect width={1080} height={520} fill="url(#wallSky)" />
        <LivingCloud x={180 + localS * 20} y={220} scale={0.9} />
        <LivingCloud x={820 + localS * 14} y={270} scale={0.75} />
        <SwayingCypress x={920} baseY={520} h={210} swayDeg={Math.sin(localS * 2.5) * 3} />

        <rect x={-40} y={480} width={1160} height={950} fill={STYLE.sand} stroke={INK} strokeWidth={STROKE.hero} />
        <rect x={-40} y={455} width={1160} height={42} fill={STYLE.terracotta} stroke={INK} strokeWidth={STROKE.hero} />

        {[610, 740, 870, 1000, 1130, 1260].map((y, row) => (
          <g key={y}>
            <line x1={-40} y1={y} x2={1120} y2={y} stroke={INK} strokeWidth={5} opacity={0.5} />
            {[0, 250, 500, 750, 1000].map((x) => {
              const bx = x + (row % 2 === 0 ? 0 : 125);
              return (
                <g key={`${y}-${bx}`}>
                  <rect x={bx} y={y} width={250} height={130} fill={(row + bx) % 3 === 0 ? STYLE.sandShadow : STYLE.sand} opacity={0.32} />
                  <line x1={bx} y1={y} x2={bx} y2={y + 130} stroke={INK} strokeWidth={4.5} opacity={0.42} />
                </g>
              );
            })}
          </g>
        ))}

        {/* Living Swaying Ivy Vines Draped Over the Wall */}
        {[120, 340, 860].map((vx, i) => (
          <g key={vx} transform={`translate(${vx}, 495) rotate(${Math.sin(localS * 3 + i) * 4})`}>
            <path d="M 0 0 Q 16 55 -8 125" fill="none" stroke={STYLE.tealSlateShadow} strokeWidth={6} strokeLinecap="round" />
            <ellipse cx={-12} cy={42} rx={16} ry={10} fill={STYLE.tealSlate} stroke={INK} strokeWidth={3} />
            <ellipse cx={16} cy={78} rx={16} ry={10} fill={STYLE.tealSlate} stroke={INK} strokeWidth={3} />
            <ellipse cx={-14} cy={112} rx={14} ry={9} fill={STYLE.tealSlate} stroke={INK} strokeWidth={3} />
          </g>
        ))}

        <rect x={-40} y={1420} width={1160} height={540} fill={STYLE.creamShadow} stroke={INK} strokeWidth={STROKE.hero} />
        {[120, 480, 960].map((gx, i) => (
          <g key={gx} transform={`translate(${gx}, 1420) rotate(${Math.sin(localS * 3.2 + i) * 5})`}>
            <path d="M -18 0 Q -24 -36 -8 -44 Q 0 -18 0 0 M 0 0 Q 14 -38 24 -32 Q 16 -12 10 0" fill={STYLE.tealSlate} stroke={INK} strokeWidth={3.5} />
          </g>
        ))}

        {clasts.map((c, i) => (
          <g key={i} transform={`translate(${c.x}, ${c.y})`}>
            <polygon
              points={`${-c.r * 0.7},${-c.r * 0.4} ${0},${-c.r * 0.85} ${c.r * 0.75},${-c.r * 0.3} ${c.r * 0.55},${c.r * 0.65} ${-c.r * 0.5},${c.r * 0.7}`}
              fill={STYLE.white}
              stroke={INK}
              strokeWidth={4}
              strokeLinejoin="round"
            />
          </g>
        ))}
      </g>

      {/* OPTICAL MAGNIFYING LENS WITH ROTATING FOCUS RING */}
      <g clipPath="url(#magLensClip)">
        <circle cx={magX} cy={magY} r={168} fill={STYLE.cream} />
        <g transform={`translate(${magX}, ${magY}) scale(1.72) translate(${-magX}, ${-magY})`}>
          <rect width={1080} height={1920} fill={STYLE.sand} />
          {[610, 740, 870, 1000, 1130].map((y) => (
            <line key={y} x1={0} y1={y} x2={1080} y2={y} stroke={INK} strokeWidth={5} opacity={0.45} />
          ))}
          {clasts.map((c, i) => (
            <g key={i} transform={`translate(${c.x}, ${c.y})`}>
              <circle cx={0} cy={0} r={c.r * 1.5} fill={STYLE.saffron} opacity={0.38} />
              <polygon
                points={`${-c.r * 0.7},${-c.r * 0.4} ${0},${-c.r * 0.85} ${c.r * 0.75},${-c.r * 0.3} ${c.r * 0.55},${c.r * 0.65} ${-c.r * 0.5},${c.r * 0.7}`}
                fill={STYLE.white}
                stroke={INK}
                strokeWidth={4}
                strokeLinejoin="round"
              />
              <circle cx={-c.r * 0.15} cy={-c.r * 0.15} r={5} fill={STYLE.saffron} />
            </g>
          ))}
        </g>
        <circle
          cx={magX}
          cy={magY}
          r={148}
          fill="none"
          stroke={STYLE.saffron}
          strokeWidth={4}
          strokeDasharray="24 18"
          transform={`rotate(${localS * 28} ${magX} ${magY})`}
          opacity={0.75}
        />
        <path d={`M ${magX - 105} ${magY - 85} A 130 130 0 0 1 ${magX + 45} ${magY - 125}`} fill="none" stroke={STYLE.white} strokeWidth={14} strokeLinecap="round" opacity={0.55} />
      </g>

      <g>
        <line x1={magX + 122} y1={magY + 122} x2={magX + 245} y2={magY + 245} stroke={INK} strokeWidth={44} strokeLinecap="round" />
        <line x1={magX + 122} y1={magY + 122} x2={magX + 245} y2={magY + 245} stroke={STYLE.terracotta} strokeWidth={30} strokeLinecap="round" />
        <circle cx={magX} cy={magY} r={172} fill="none" stroke={INK} strokeWidth={24} />
        <circle cx={magX} cy={magY} r={172} fill="none" stroke={STYLE.saffron} strokeWidth={12} />
      </g>

      {labelP > 0.01 && mythP < 0.1 && (
        <g transform={`translate(${Math.min(700, Math.max(380, magX))}, ${magY - 245}) scale(${labelP.toFixed(3)})`}>
          <rect x={-245} y={-44} width={490} height={88} rx={22} fill={STYLE.cobalt} stroke={INK} strokeWidth={6} />
          <text x={0} y={12} textAnchor="middle" fill={STYLE.saffron} fontSize={34} fontWeight={800} fontFamily={uiFont} letterSpacing={1}>
            WHITE LIME CLASTS
          </text>
        </g>
      )}

      {/* "SLOPPY MIXING" STAMP SLAMMING RIGHT ON "blamed sloppy mixing." (18.69s!) */}
      {mythP > 0.01 && (
        <g transform={`translate(540, 620) rotate(-8) scale(${mythP.toFixed(3)})`}>
          <rect x={-265} y={-76} width={530} height={152} rx={22} fill={STYLE.terracotta} stroke={INK} strokeWidth={8} />
          <rect x={-247} y={-60} width={494} height={120} rx={15} fill="none" stroke={STYLE.cream} strokeWidth={4} strokeDasharray="14 10" />
          <text x={0} y={20} textAnchor="middle" fill={STYLE.saffron} fontSize={54} fontWeight={900} fontFamily={displayFont} letterSpacing={1.5}>
            SLOPPY MIXING?
          </text>
        </g>
      )}
    </svg>
  );
};

/**
 * SCENE 4 (20.36s - 27.21s): LIVING MIT 2023 LAB BREAKTHROUGH!
 * Synced to: "They were completely wrong. In 2023, MIT researchers discovered those mistakes were a superpower."
 * Enhanced: "SLOPPY MIXING?" SHATTERS into 6 tumbling physics shards on "completely wrong"!
 * Rotating holographic molecular orbit rings around the glowing lime clast + dual bubbling flasks + live spectrometer!
 */
export const Scene4MitLab: React.FC<{sec: number; fps: number}> = ({sec, fps}) => {
  const localS = Math.max(0, sec - 20.36);
  const shatterP = easeOutCubic((sec - 20.82) / 1.15);
  const badgeP = spring({frame: Math.max(0, Math.round((sec - 22.05) * fps)), fps, config: {damping: 12, stiffness: 260, mass: 0.6}});
  const scopeP = spring({frame: Math.max(0, Math.round((sec - 22.4) * fps)), fps, config: {damping: 14, stiffness: 200, mass: 0.7}});
  const superP = spring({frame: Math.max(0, Math.round((sec - 25.9) * fps)), fps, config: {damping: 12, stiffness: 270, mass: 0.58}});

  // 6 shattering stamp shards exploding outward with gravity!
  const shards = [
    {pts: '-260,-75 -70,-75 -110,5 -260,15', vx: -360, vy: -220, rot: -140},
    {pts: '-70,-75 110,-75 80,0 -110,5', vx: -40, vy: -310, rot: 95},
    {pts: '110,-75 260,-75 260,20 80,0', vx: 370, vy: -210, rot: 155},
    {pts: '-260,15 -110,5 -80,75 -260,75', vx: -320, vy: 80, rot: -115},
    {pts: '-110,5 80,0 100,75 -80,75', vx: 30, vy: 130, rot: -75},
    {pts: '80,0 260,20 260,75 100,75', vx: 340, vy: 110, rot: 130},
  ];

  return (
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
      <rect width={1080} height={1920} fill="#253C5C" />
      <rect x={0} y={1080} width={1080} height={280} fill="#1C2E47" />
      <line x1={0} y1={1080} x2={1080} y2={1080} stroke={INK} strokeWidth={6} />

      {/* Lab Window showing living sky & drifting clouds */}
      <g transform="translate(55, 420)">
        <rect x={0} y={0} width={330} height={410} rx={16} fill="#76B6DB" stroke={INK} strokeWidth={8} />
        <clipPath id="mitWinClip">
          <rect x={8} y={8} width={314} height={394} rx={10} />
        </clipPath>
        <g clipPath="url(#mitWinClip)">
          <LivingCloud x={90 + localS * 26} y={140} scale={0.75} />
          <LivingCloud x={250 + localS * 16} y={230} scale={0.6} />
          <rect x={0} y={320} width={330} height={90} fill="#8EAD72" />
        </g>
        <line x1={165} y1={0} x2={165} y2={410} stroke={INK} strokeWidth={6} />
        <line x1={0} y1={205} x2={330} y2={205} stroke={INK} strokeWidth={6} />
      </g>

      {/* Swaying Ceiling Lab Lamp */}
      <g transform={`translate(540, 0) rotate(${Math.sin(localS * 2.1) * 1.8})`}>
        <line x1={0} y1={0} x2={0} y2={185} stroke={INK} strokeWidth={8} />
        <polygon points="-240,185 240,185 380,1080 -380,1080" fill={STYLE.saffron} opacity={0.07} />
        <path d="M -95 190 Q 0 130 95 190 Z" fill={STYLE.saffron} stroke={INK} strokeWidth={6} />
      </g>

      {/* Wall Live Spectrometer Monitor */}
      <g transform="translate(455, 430)">
        <rect x={0} y={0} width={565} height={110} rx={16} fill="#102036" stroke={INK} strokeWidth={6} />
        <path
          d={`M 25 55 Q 85 ${18 + Math.sin(localS * 10) * 24} 145 55 T 265 55 T 385 ${55 + Math.cos(localS * 9) * 26} T 535 55`}
          fill="none"
          stroke={STYLE.saffron}
          strokeWidth={5}
          strokeLinecap="round"
        />
      </g>

      {/* Lab Workbench */}
      <rect x={-40} y={1360} width={1160} height={600} fill="#182840" stroke={INK} strokeWidth={STROKE.hero} />
      <rect x={-40} y={1340} width={1160} height={44} fill={STYLE.cream} stroke={INK} strokeWidth={6} />

      {/* MIT · 2023 Header Sign */}
      {badgeP > 0.01 && (
        <g transform={`translate(540, 295) scale(${badgeP.toFixed(3)})`}>
          <rect x={-230} y={-54} width={460} height={108} rx={24} fill={STYLE.saffron} stroke={INK} strokeWidth={7} />
          <text x={0} y={18} textAnchor="middle" fill={INK} fontSize={58} fontWeight={900} fontFamily={displayFont} letterSpacing={1.5}>
            MIT · 2023
          </text>
        </g>
      )}

      {/* MICROSCOPE + ORBITING MOLECULAR HOLOGRAM + DUAL BUBBLING FLASKS */}
      <g transform={`translate(0, ${interpolate(scopeP, [0, 1], [150, 0]).toFixed(1)})`}>
        <polygon points="415,1035 480,620 885,920 455,1120" fill={STYLE.saffron} opacity={0.12} />

        {/* Live Circular Microscope Reticle + Orbiting Molecular Energy Rings! */}
        <g transform="translate(675, 815)">
          <circle cx={0} cy={0} r={225} fill="#0F223D" stroke={INK} strokeWidth={10} />
          <circle
            cx={0}
            cy={0}
            r={206}
            fill="none"
            stroke={STYLE.tealSlate}
            strokeWidth={5}
            strokeDasharray="18 12"
            transform={`rotate(${localS * 22})`}
          />
          <ellipse
            cx={0}
            cy={0}
            rx={172}
            ry={62}
            fill="none"
            stroke={STYLE.saffron}
            strokeWidth={4}
            opacity={0.55}
            transform={`rotate(${35 + localS * 38})`}
          />
          <ellipse
            cx={0}
            cy={0}
            rx={172}
            ry={62}
            fill="none"
            stroke="#76D0F5"
            strokeWidth={4}
            opacity={0.55}
            transform={`rotate(${-35 - localS * 32})`}
          />
          <g transform={`rotate(${localS * 16}) scale(${(0.95 + 0.08 * Math.sin(localS * 6)).toFixed(3)})`}>
            <circle cx={0} cy={0} r={125} fill={STYLE.saffron} opacity={0.24} />
            <polygon
              points="-85,20 -68,-58 -8,-98 72,-64 96,15 44,90 -54,84"
              fill={STYLE.white}
              stroke={INK}
              strokeWidth={7}
              strokeLinejoin="round"
            />
            <polygon points="16,-86 72,-64 96,15 44,90 6,86 30,8" fill={STYLE.creamShadow} />
            <circle cx={-24} cy={-22} r={20} fill={STYLE.saffron} stroke={INK} strokeWidth={4} />
            <circle cx={26} cy={30} r={13} fill={STYLE.tealSlate} stroke={INK} strokeWidth={4} />
          </g>
          <text x={0} y={178} textAnchor="middle" fill={STYLE.saffron} fontSize={23} fontWeight={800} fontFamily={uiFont} letterSpacing={1.5}>
            {superP > 0.2 ? 'SELF-HEALING POWER!' : 'REACTIVE LIME CLAST'}
          </text>
        </g>

        {/* Microscope on Bench */}
        <g transform="translate(425, 1085)">
          <rect x={-88} y={220} width={205} height={38} rx={12} fill={STYLE.tealSlate} stroke={INK} strokeWidth={6} />
          <path d="M 60 220 C 118 130 112 20 32 -50" fill="none" stroke={STYLE.cream} strokeWidth={34} strokeLinecap="round" />
          <g transform="rotate(-24 10 -42)">
            <rect x={-24} y={-155} width={48} height={185} rx={12} fill={STYLE.cream} stroke={INK} strokeWidth={6} />
            <rect x={-30} y={-170} width={60} height={26} rx={6} fill={STYLE.saffron} stroke={INK} strokeWidth={5} />
            <rect x={-18} y={24} width={36} height={34} rx={6} fill={STYLE.cobalt} stroke={INK} strokeWidth={5} />
          </g>
          <rect x={-64} y={125} width={142} height={20} rx={6} fill={STYLE.saffron} stroke={INK} strokeWidth={5} />
        </g>

        {/* Bubbling Flask + Rising Steam Wisps */}
        <g transform="translate(905, 1175)">
          <path d="M -28 -110 L 28 -110 L 28 -35 L 92 155 Q 96 175 72 175 L -72 175 Q -96 175 -92 155 L -28 -35 Z" fill={STYLE.cream} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
          <path d="M -56 58 L 56 58 L 88 155 Q 92 170 70 170 L -70 170 Q -92 170 -88 155 Z" fill={STYLE.tealSlate} stroke={INK} strokeWidth={4} />
          {[0, 1, 2, 3].map((b) => {
            const by = 148 - ((localS * 105 + b * 44) % 135);
            const bx = (b - 1.5) * 20 + Math.sin(localS * 6 + b) * 8;
            return <circle key={b} cx={bx} cy={by} r={8 + (b % 2) * 4} fill={STYLE.saffron} stroke={INK} strokeWidth={3} />;
          })}
          <path
            d={`M 0 -132 Q ${Math.sin(localS * 6) * 18} -180 0 -225`}
            fill="none"
            stroke={STYLE.cream}
            strokeWidth={6}
            strokeLinecap="round"
            opacity={0.5}
          />
          <rect x={-38} y={-125} width={76} height={22} rx={7} fill={STYLE.terracotta} stroke={INK} strokeWidth={5} />
        </g>
      </g>

      {/* SHATTERING "SLOPPY MIXING?" SHARDS ON "They were completely wrong." (20.86s!) */}
      {shatterP < 0.99 && (
        <g transform="translate(540, 620)" opacity={1 - shatterP}>
          {shatterP < 0.08 ? (
            <g transform="rotate(-8)">
              <rect x={-250} y={-76} width={500} height={152} rx={22} fill={STYLE.terracotta} stroke={INK} strokeWidth={8} />
              <text x={0} y={20} textAnchor="middle" fill={STYLE.saffron} fontSize={54} fontWeight={900} fontFamily={displayFont} letterSpacing={1.5}>
                SLOPPY MIXING?
              </text>
            </g>
          ) : (
            shards.map((sh, i) => (
              <g
                key={i}
                transform={`translate(${(sh.vx * shatterP).toFixed(1)}, ${(sh.vy * shatterP + 520 * shatterP * shatterP).toFixed(1)}) rotate(${(sh.rot * shatterP).toFixed(1)})`}
              >
                <polygon points={sh.pts} fill={STYLE.terracotta} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
              </g>
            ))
          )}
        </g>
      )}
    </svg>
  );
};
