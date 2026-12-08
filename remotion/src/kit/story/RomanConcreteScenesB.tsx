import React from 'react';
import {Easing, interpolate, spring} from 'remotion';
import {STYLE, STROKE} from '../v2/palette';
import {displayFont, uiFont} from '../fonts';

const INK = STYLE.ink;

function easeOutCubic(x: number): number {
  const c = Math.max(0, Math.min(1, x));
  return Easing.bezier(0.22, 1, 0.36, 1)(c);
}

/**
 * SCENE 5A (27.21s - 31.82s): LIVING TWILIGHT ROMAN HOT-MIXING KILN YARD!
 * Synced to: "Romans likely hot-mixed dry quicklime and volcanic ash with intense fire,"
 * - dry quicklime@28.57s -> Left wooden chute pours white quicklime chunks
 * - volcanic ash@29.59s  -> Right stone chute pours billowing dark volcanic ash
 * - intense fire@31.01s  -> Roaring flames surge + thermometer hits 200°C+
 */
export const Scene5HotMixing: React.FC<{sec: number; fps: number}> = ({sec, fps}) => {
  const localS = Math.max(0, sec - 27.21);
  const limeP = easeOutCubic((sec - 28.05) / 1.1);
  const ashP = easeOutCubic((sec - 29.3) / 1.0);
  const heatP = easeOutCubic((sec - 30.15) / 1.2);
  const vatRise = spring({frame: Math.round(localS * fps), fps, config: {damping: 14, stiffness: 200, mass: 0.7}});

  return (
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
      <defs>
        <linearGradient id="hotSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#1B192B" />
          <stop offset="52%" stopColor="#4A2731" />
          <stop offset="100%" stopColor="#943E28" />
        </linearGradient>
      </defs>
      <rect width={1080} height={1920} fill="url(#hotSky)" />

      {/* Twinkling Twilight Stars */}
      {[
        [130, 210], [310, 175], [560, 200], [820, 180], [950, 250], [220, 310],
      ].map(([sx, sy], i) => (
        <circle key={i} cx={sx} cy={sy} r={3.5 + Math.sin(localS * 5 + i) * 1.8} fill={STYLE.cream} opacity={0.75} />
      ))}

      {/* Distant Smoking Roman Volcano & Billowing Ash Plumes */}
      <g opacity={0.65}>
        <polygon points="560,1180 790,560 880,560 1120,1180" fill="#2E2230" stroke={INK} strokeWidth={5} />
        <ellipse cx={835} cy={560} rx={48} ry={14} fill={STYLE.terracotta} />
        {[0, 1, 2, 3].map((p) => {
          const t = (localS * 0.5 + p * 0.25) % 1;
          return (
            <circle
              key={p}
              cx={835 + t * 95 + Math.sin(localS * 2.2 + p) * 20}
              cy={540 - t * 230}
              r={32 + t * 50}
              fill="#463A47"
              opacity={(1 - t) * 0.65}
            />
          );
        })}
      </g>

      {/* Distant Roman Kiln Arches + Flickering Wall Torches */}
      <g opacity={0.76}>
        <path
          d="M -20 960 L 1100 960 L 1100 1360 L 950 1360 L 950 1140 A 90 90 0 0 0 770 1140 L 770 1360 L 310 1360 L 310 1140 A 90 90 0 0 0 130 1140 L 130 1360 L -20 1360 Z"
          fill="#3E2B35"
          stroke={INK}
          strokeWidth={5}
        />
        {[85, 995].map((tx, i) => {
          const fl = Math.sin(localS * 18 + i * 2) * 5;
          return (
            <g key={tx} transform={`translate(${tx}, 1050)`}>
              <rect x={-7} y={0} width={14} height={52} fill="#6E4E37" stroke={INK} strokeWidth={3} />
              <circle cx={0} cy={-16} r={26 + fl * 0.4} fill={STYLE.saffron} opacity={0.28} />
              <path d={`M -14 0 Q ${fl} -34 0 -42 Q ${-fl} -24 14 0 Z`} fill={STYLE.saffron} stroke={INK} strokeWidth={3} />
            </g>
          );
        })}
      </g>

      {/* Rising Glowing Embers */}
      {[120, 290, 480, 680, 860, 960].map((ex, i) => {
        const ey = 1400 - ((localS * (145 + i * 24) + i * 210) % 1180);
        return (
          <circle
            key={i}
            cx={ex + Math.sin(localS * 4 + i) * 26}
            cy={ey}
            r={5 + (i % 3) * 3}
            fill={i % 2 === 0 ? STYLE.saffron : STYLE.terracotta}
            opacity={0.78}
          />
        );
      })}

      {/* Cobblestone Kiln Yard Floor */}
      <rect x={-40} y={1360} width={1160} height={600} fill="#36262E" stroke={INK} strokeWidth={STROKE.hero} />

      {/* LEFT WOODEN CHUTE: DRY WHITE QUICKLIME POURING IN */}
      <g opacity={Math.min(1, limeP * 2.5)}>
        <polygon points="-20,420 280,585 235,655 -20,510" fill={STYLE.sand} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
        <rect x={98} y={405} width={248} height={54} rx={16} fill={STYLE.white} stroke={INK} strokeWidth={5} />
        <text x={222} y={441} textAnchor="middle" fill={INK} fontSize={25} fontWeight={800} fontFamily={uiFont} letterSpacing={1}>
          QUICKLIME
        </text>
        {[0, 1, 2, 3, 4].map((k) => {
          const t = (localS * 2.2 + k * 0.21) % 1;
          const x = 248 + t * 180 + Math.sin(k * 3) * 18;
          const y = 615 + t * t * 340;
          return (
            <polygon
              key={`l-${k}`}
              points={`${x - 18},${y - 8} ${x},${y - 20} ${x + 18},${y - 6} ${x + 12},${y + 16} ${x - 14},${y + 14}`}
              fill={STYLE.white}
              stroke={INK}
              strokeWidth={4}
              opacity={limeP}
            />
          );
        })}
      </g>

      {/* RIGHT STONE CHUTE: DARK VOLCANIC ASH POURING IN */}
      <g opacity={Math.min(1, ashP * 2.5)}>
        <polygon points="1100,420 800,585 845,655 1100,510" fill="#59505C" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
        <rect x={698} y={405} width={282} height={54} rx={16} fill="#463E4A" stroke={INK} strokeWidth={5} />
        <text x={839} y={441} textAnchor="middle" fill={STYLE.saffron} fontSize={23} fontWeight={800} fontFamily={uiFont} letterSpacing={1}>
          VOLCANIC ASH
        </text>
        <path
          d="M 822 615 Q 720 745 645 945"
          fill="none"
          stroke="#59505C"
          strokeWidth={34 * ashP}
          strokeLinecap="round"
          strokeDasharray="24 18"
          strokeDashoffset={-localS * 380}
        />
        {[0, 1, 2, 3, 4].map((k) => {
          const t = (localS * 2.5 + k * 0.2) % 1;
          const x = 820 - t * 185 + Math.cos(k * 5) * 20;
          const y = 620 + t * t * 330;
          return <circle key={`a-${k}`} cx={x} cy={y} r={12 + (k % 2) * 5} fill="#463E4A" stroke={INK} strokeWidth={3.5} opacity={ashP} />;
        })}
      </g>

      {/* CENTER-STAGE ROMAN HOT-MIXING KILN VAT + ROARING FLAMES */}
      <g transform={`translate(540, ${interpolate(vatRise, [0, 1], [1160, 1020]).toFixed(1)})`}>
        <g transform={`scale(1, ${(0.88 + 0.38 * heatP + 0.1 * Math.sin(localS * 22)).toFixed(3)})`}>
          {[-175, -90, 0, 90, 175].map((fx, idx) => {
            const h = (118 + (idx % 2 === 0 ? 48 : 22)) * (0.68 + 0.45 * heatP);
            const sway = Math.sin(localS * 16 + idx * 1.4) * 16;
            return (
              <g key={fx}>
                <path
                  d={`M ${fx - 52} 335 Q ${fx - 38 + sway} ${335 - h * 0.7} ${fx + sway} ${335 - h} Q ${fx + 38 + sway} ${335 - h * 0.7} ${fx + 52} 335 Z`}
                  fill={STYLE.terracotta}
                  stroke={INK}
                  strokeWidth={5}
                />
                <path
                  d={`M ${fx - 26} 335 Q ${fx - 16 + sway * 0.7} ${335 - h * 0.45} ${fx + sway * 0.7} ${335 - h * 0.65} Q ${fx + 16 + sway * 0.7} ${335 - h * 0.45} ${fx + 26} 335 Z`}
                  fill={STYLE.saffron}
                />
              </g>
            );
          })}
        </g>

        <ellipse cx={0} cy={-72} rx={255} ry={64} fill={STYLE.terracotta} stroke={INK} strokeWidth={7} />
        <ellipse cx={0} cy={-72} rx={215} ry={46} fill={STYLE.saffron} opacity={0.78 + 0.2 * Math.sin(localS * 10)} />
        <g transform={`translate(0, -72) rotate(${localS * 105})`}>
          <path d="M -140 0 Q -60 -28 0 0 Q 60 28 140 0" fill="none" stroke={STYLE.white} strokeWidth={12} strokeLinecap="round" opacity={0.88} />
          <circle cx={-85} cy={-12} r={16} fill={STYLE.white} stroke={INK} strokeWidth={4} />
          <circle cx={75} cy={14} r={14} fill="#463E4A" stroke={INK} strokeWidth={4} />
        </g>

        <path
          d="M -265 -72 L -215 195 Q 0 245 215 195 L 265 -72 Q 0 -10 -265 -72 Z"
          fill={STYLE.sandShadow}
          stroke={INK}
          strokeWidth={8}
          strokeLinejoin="round"
        />
        <path d="M -230 35 Q 0 88 230 35" fill="none" stroke={INK} strokeWidth={6} opacity={0.5} />
        <path d="M -220 115 Q 0 165 220 115" fill="none" stroke={INK} strokeWidth={6} opacity={0.5} />

        {[-120, 0, 120].map((sx, idx) => (
          <path
            key={sx}
            d={`M ${sx} -135 Q ${sx + Math.sin(localS * 8 + idx) * 28} -215 ${sx} -295`}
            fill="none"
            stroke={STYLE.cream}
            strokeWidth={8}
            strokeLinecap="round"
            opacity={0.48 * Math.max(0.35, heatP)}
          />
        ))}
      </g>

      {/* THERMOMETER SHOOTING UP TO 200°C+ */}
      <g transform="translate(155, 920)">
        <rect x={-32} y={-230} width={64} height={340} rx={32} fill={STYLE.cream} stroke={INK} strokeWidth={7} />
        <circle cx={0} cy={132} r={54} fill={STYLE.terracotta} stroke={INK} strokeWidth={7} />
        <rect x={-14} y={110 - 305 * Math.max(0.25, heatP)} width={28} height={305 * Math.max(0.25, heatP) + 20} rx={14} fill={STYLE.terracotta} />
        <circle cx={-16} cy={116} r={11} fill={STYLE.saffron} />
        {heatP > 0.5 && (
          <g transform="translate(115, -185)">
            <rect x={-76} y={-32} width={186} height={64} rx={14} fill={STYLE.terracotta} stroke={INK} strokeWidth={5} />
            <text x={17} y={11} textAnchor="middle" fill={STYLE.saffron} fontSize={32} fontWeight={900} fontFamily={displayFont} letterSpacing={1}>
              200°C+
            </text>
          </g>
        )}
      </g>
    </svg>
  );
};

/**
 * SCENE 5B (31.82s - 34.72s): LIVING MICROSCOPIC CONCRETE CRYSTAL CAVERN!
 * Synced to: "locking reactive crystal pockets inside."
 */
export const Scene5TrappedCrystals: React.FC<{sec: number; fps: number}> = ({sec, fps}) => {
  const localS = Math.max(0, sec - 31.82);
  const coolP = easeOutCubic(localS / 1.4);
  const badgeP = spring({
    frame: Math.max(0, Math.round((sec - 32.15) * fps)),
    fps,
    config: {damping: 13, stiffness: 250, mass: 0.6},
  });

  const pockets = [
    {x: 340, y: 540, r: 72, delay: 0.1},
    {x: 725, y: 510, r: 62, delay: 0.25},
    {x: 555, y: 785, r: 96, delay: 0.35},
    {x: 305, y: 1025, r: 66, delay: 0.5},
    {x: 785, y: 985, r: 76, delay: 0.65},
    {x: 530, y: 1215, r: 64, delay: 0.8},
  ];

  return (
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
      <defs>
        <radialGradient id="cavernDepth" cx="50%" cy="45%" r="68%">
          <stop offset="0%" stopColor={STYLE.sand} />
          <stop offset="68%" stopColor={STYLE.sandShadow} />
          <stop offset="100%" stopColor="#7C5E3E" />
        </radialGradient>
      </defs>
      <rect width={1080} height={1920} fill="url(#cavernDepth)" />
      <rect width={1080} height={1920} fill={STYLE.terracotta} opacity={Math.max(0, 0.52 * (1 - coolP))} />

      <path d="M 0 0 L 1080 0 L 1080 280 Q 820 350 540 260 Q 260 360 0 270 Z" fill="#8C6C49" stroke={INK} strokeWidth={6} opacity={0.75} />
      <path d="M 0 1460 Q 300 1370 580 1445 Q 840 1380 1080 1450 L 1080 1920 L 0 1920 Z" fill="#7C5E3E" stroke={INK} strokeWidth={7} />

      {[
        [150, 380, 38], [890, 390, 44], [210, 740, 32], [875, 730, 40],
        [170, 1240, 46], [890, 1260, 38], [410, 370, 28], [670, 1340, 34],
      ].map(([ax, ay, ar], idx) => (
        <ellipse key={idx} cx={ax} cy={ay} rx={ar} ry={ar * 0.72} fill={idx % 2 === 0 ? STYLE.sandShadow : '#9C8265'} stroke={INK} strokeWidth={4} opacity={0.72} />
      ))}

      {[0, 1, 2, 3, 4, 5, 6, 7].map((m) => (
        <circle
          key={m}
          cx={(m * 145 + localS * 32) % 1080}
          cy={380 + ((m * 130 + Math.sin(localS * 2.5 + m) * 45) % 980)}
          r={5 + (m % 3) * 2}
          fill={STYLE.saffron}
          opacity={0.75}
        />
      ))}

      {pockets.map((p, i) => {
        const s = spring({
          frame: Math.max(0, Math.round((localS - p.delay) * fps)),
          fps,
          config: {damping: 12, stiffness: 240, mass: 0.62},
        });
        const pulse = 1 + 0.06 * Math.sin(localS * 5 + i);
        const ringP = (localS * 0.8 + i * 0.25) % 1;
        return (
          <g key={i} transform={`translate(${p.x}, ${p.y}) scale(${(s * pulse).toFixed(3)})`}>
            <circle cx={0} cy={0} r={p.r * (0.95 + 0.55 * ringP)} fill="none" stroke={STYLE.saffron} strokeWidth={6 * (1 - ringP)} opacity={(1 - ringP) * 0.85} />
            <circle cx={0} cy={0} r={p.r * 1.12} fill={STYLE.saffron} opacity={0.22} />
            <polygon
              points={`${-p.r * 0.82},${p.r * 0.16} ${-p.r * 0.68},${-p.r * 0.54} ${-p.r * 0.06},${-p.r * 0.88} ${p.r * 0.68},${-p.r * 0.56} ${p.r * 0.86},${p.r * 0.14} ${p.r * 0.44},${p.r * 0.82} ${-p.r * 0.48},${p.r * 0.78}`}
              fill={STYLE.white}
              stroke={INK}
              strokeWidth={6}
              strokeLinejoin="round"
            />
            <polygon
              points={`${p.r * 0.14},${-p.r * 0.78} ${p.r * 0.68},${-p.r * 0.56} ${p.r * 0.86},${p.r * 0.14} ${p.r * 0.44},${p.r * 0.82} ${p.r * 0.06},${p.r * 0.78} ${p.r * 0.28},${p.r * 0.08}`}
              fill={STYLE.creamShadow}
            />
            <polygon
              points={`${-p.r * 0.82},${p.r * 0.16} ${-p.r * 0.68},${-p.r * 0.54} ${-p.r * 0.06},${-p.r * 0.88} ${p.r * 0.68},${-p.r * 0.56} ${p.r * 0.86},${p.r * 0.14} ${p.r * 0.44},${p.r * 0.82} ${-p.r * 0.48},${p.r * 0.78}`}
              fill="none"
              stroke={INK}
              strokeWidth={6}
              strokeLinejoin="round"
            />
            <polygon points={`0,${-p.r * 0.42} ${p.r * 0.34},0 0,${p.r * 0.42} ${-p.r * 0.34},0`} fill={STYLE.saffron} stroke={INK} strokeWidth={3.5} opacity={0.85} />
          </g>
        );
      })}

      {badgeP > 0.01 && (
        <g transform={`translate(540, 340) scale(${badgeP.toFixed(3)})`}>
          <rect x={-325} y={-48} width={650} height={96} rx={24} fill={STYLE.cobalt} stroke={INK} strokeWidth={7} />
          <text x={0} y={12} textAnchor="middle" fill={STYLE.saffron} fontSize={32} fontWeight={800} fontFamily={uiFont} letterSpacing={1.5}>
            REACTIVE CRYSTAL POCKETS
          </text>
        </g>
      )}
    </svg>
  );
};

/**
 * SCENE 6 (34.72s - 43.42s): LIVING STORMY ROMAN STREET + UNDERGROUND LIVE SELF-HEALING CONCRETE!!
 * Synced to: "So when a crack opens and rain rushes in, researchers believe the lime dissolves into calcium, growing calcite crystals that seal it shut."
 * Enhanced: Lightning flash in storm clouds, flickering street lamps, rain splashes off cobblestones, branching micro-cracks,
 * turbulent crack waterfall, visibly eroding lime clasts + Ca2+ trails, tooth-by-tooth interlocking calcite crystals -> sunlit sky!
 */
export const Scene6SelfHealing: React.FC<{sec: number; fps: number}> = ({sec, fps}) => {
  const localS = Math.max(0, sec - 34.72);

  const crackP = easeOutCubic((sec - 35.15) / 0.85);
  const waterP = easeOutCubic((sec - 36.28) / 1.4);
  const dissolveP = easeOutCubic((sec - 38.42) / 1.85);
  const growP = easeOutCubic((sec - 40.4) / 2.15);
  const sealedP = spring({
    frame: Math.max(0, Math.round((sec - 42.45) * fps)),
    fps,
    config: {damping: 11, stiffness: 290, mass: 0.55},
  });

  const crackGap = 72 * crackP * (1 - 0.14 * growP);
  const lightningOn = sec >= 35.28 && sec <= 35.46;

  const crackPts = [
    [540, 520],
    [516, 660],
    [562, 800],
    [520, 955],
    [558, 1110],
    [526, 1270],
    [545, 1440],
  ];
  const leftWallPath =
    `M 0 520 L ${crackPts[0][0] - crackGap * 0.5} 520 ` +
    crackPts
      .slice(1)
      .map(([x, y]) => `L ${(x - crackGap * 0.5).toFixed(1)} ${y}`)
      .join(' ') +
    ` L 0 1440 Z`;

  const rightWallPath =
    `M 1080 520 L ${crackPts[0][0] + crackGap * 0.5} 520 ` +
    crackPts
      .slice(1)
      .map(([x, y]) => `L ${(x + crackGap * 0.5).toFixed(1)} ${y}`)
      .join(' ') +
    ` L 1080 1440 Z`;

  const waterFillY = 520 + 920 * waterP;

  const stepLabel =
    sec < 36.3
      ? 'STEP 1: CRACK OPENS'
      : sec < 38.45
      ? 'STEP 2: RAIN RUSHES IN'
      : sec < 40.4
      ? 'STEP 3: LIME → CALCIUM'
      : sec < 42.45
      ? 'STEP 4: CALCITE GROWS'
      : 'CRACK SEALED SHUT!';

  const stepBg = sec >= 42.45 ? STYLE.saffron : sec >= 38.45 ? STYLE.cobalt : STYLE.terracotta;
  const stepText = sec >= 42.45 ? INK : STYLE.white;
  const windSway = sec >= 42.45 ? Math.sin(localS * 2) * 2 : Math.sin(localS * 9) * 8 + 6;

  return (
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
      <defs>
        <linearGradient id="healSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={lightningOn ? '#7C9EC2' : sec >= 42.45 ? '#4389C9' : '#253852'} />
          <stop offset="100%" stopColor={sec >= 42.45 ? '#A9D6EE' : '#537191'} />
        </linearGradient>
      </defs>
      <rect width={1080} height={540} fill="url(#healSky)" />

      {/* Dramatic Lightning Bolt on Crack Split! */}
      {lightningOn && (
        <path
          d="M 650 280 L 600 375 L 635 375 L 575 495"
          fill="none"
          stroke={STYLE.saffron}
          strokeWidth={12}
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      )}

      {/* Bright Sun Breaking Through When Sealed! */}
      {sealedP > 0.01 && <circle cx={885} cy={175} r={62 * sealedP} fill={STYLE.saffron} stroke={INK} strokeWidth={4} />}

      {/* Living Roman Street Villas, Warm Glowing Street Lamps & Wind-Swept Cypresses */}
      <g>
        <rect x={-15} y={355} width={225} height={165} fill={STYLE.cream} stroke={INK} strokeWidth={5} />
        <polygon points="-25,355 100,295 225,355" fill={STYLE.terracotta} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
        <rect x={45} y={405} width={44} height={60} rx={22} fill={STYLE.saffron} opacity={0.75 + Math.sin(localS * 14) * 0.15} stroke={INK} strokeWidth={4} />
        <rect x={120} y={405} width={44} height={60} rx={22} fill={STYLE.cobaltShadow} stroke={INK} strokeWidth={4} />

        <rect x={870} y={365} width={225} height={155} fill={STYLE.cream} stroke={INK} strokeWidth={5} />
        <polygon points="855,365 980,305 1105,365" fill={STYLE.terracotta} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
        <rect x={925} y={415} width={44} height={55} rx={22} fill={STYLE.saffron} opacity={0.75 + Math.cos(localS * 12) * 0.15} stroke={INK} strokeWidth={4} />

        <g transform={`translate(255, 520) rotate(${windSway.toFixed(1)})`}>
          <path d="M 0 -170 Q 34 -90 22 0 L -22 0 Q -34 -90 0 -170 Z" fill={STYLE.tealSlate} stroke={INK} strokeWidth={4} />
        </g>
        <g transform={`translate(820, 520) rotate(${(windSway * 0.9).toFixed(1)})`}>
          <path d="M 0 -155 Q 30 -80 20 0 L -20 0 Q -30 -80 0 -155 Z" fill={STYLE.tealSlate} stroke={INK} strokeWidth={4} />
        </g>
      </g>

      {/* Storm Cloud, Falling Rain & Cobblestone Rain Splashes */}
      <g opacity={sec >= 42.45 ? 0.24 : 0.96} transform={`translate(${Math.sin(localS * 1.4) * 18}, 0)`}>
        <path
          d="M 285 335 Q 285 268 370 268 Q 420 218 515 232 Q 600 202 685 250 Q 775 250 785 335 Z"
          fill={STYLE.tealSlateShadow}
          stroke={INK}
          strokeWidth={6}
          strokeLinejoin="round"
        />
        {waterP > 0.01 &&
          sec < 42.45 &&
          [340, 410, 480, 540, 600, 665, 730].map((rx, i) => {
            const ry = 335 + ((localS * 560 + i * 76) % 190);
            return <line key={rx} x1={rx} y1={ry} x2={rx - 14} y2={ry + 42} stroke="#76D0F5" strokeWidth={7} strokeLinecap="round" />;
          })}
      </g>
      {/* Rain Splash Arcs Bouncing Off Street Cobblestones */}
      {waterP > 0.05 && sec < 42.45 && (
        <g opacity={0.85}>
          {[330, 460, 620, 745].map((sx, i) => {
            const sp = (localS * 4.5 + i * 0.25) % 1;
            return (
              <path
                key={sx}
                d={`M ${sx - 14 * sp} 500 Q ${sx} ${495 - 24 * Math.sin(sp * Math.PI)} ${sx + 14 * sp} 500`}
                fill="none"
                stroke="#B9EEFF"
                strokeWidth={4}
                opacity={1 - sp}
              />
            );
          })}
        </g>
      )}

      {/* UNDERGROUND CRACK CAVERN + CASCADING WATERFALL */}
      <rect x={390} y={520} width={300} height={920} fill="#1E1721" />
      {waterP > 0.01 && (
        <g>
          <rect x={420} y={520} width={240} height={Math.max(0, waterFillY - 520)} fill="#38A8D8" opacity={0.93} />
          {[0, 1, 2, 3, 4, 5].map((w) => {
            const wy = 540 + ((localS * 410 + w * 155) % Math.max(60, waterFillY - 540));
            return (
              <line
                key={w}
                x1={528 + (w % 2 === 0 ? -12 : 12)}
                y1={wy}
                x2={528 + (w % 2 === 0 ? -12 : 12)}
                y2={wy + 46}
                stroke="#B9EEFF"
                strokeWidth={7}
                strokeLinecap="round"
                opacity={0.74}
              />
            );
          })}
        </g>
      )}

      {/* LEFT & RIGHT ROMAN CONCRETE FOUNDATION WALLS + BRANCHING HAIRLINE CRACKS */}
      <path d={leftWallPath} fill={STYLE.sand} stroke={INK} strokeWidth={8} strokeLinejoin="round" />
      <path d={rightWallPath} fill={STYLE.sandShadow} stroke={INK} strokeWidth={8} strokeLinejoin="round" />
      {crackP > 0.35 && (
        <g opacity={0.65 * (1 - growP * 0.6)}>
          <path d="M 480 660 L 410 705" stroke={INK} strokeWidth={5} strokeLinecap="round" />
          <path d="M 596 800 L 675 835" stroke={INK} strokeWidth={5} strokeLinecap="round" />
          <path d="M 484 955 L 415 995" stroke={INK} strokeWidth={5} strokeLinecap="round" />
        </g>
      )}

      <rect x={0} y={502} width={540 - crackGap * 0.5} height={28} fill={STYLE.cream} stroke={INK} strokeWidth={5} />
      <rect x={540 + crackGap * 0.5} y={502} width={540} height={28} fill={STYLE.creamShadow} stroke={INK} strokeWidth={5} />
      <rect x={0} y={1440} width={1080} height={480} fill="#8C6D46" stroke={INK} strokeWidth={7} />

      {/* EMBEDDED WHITE LIME CLASTS VISIBLY ERODING/DISSOLVING INTO CALCIUM */}
      {[
        {x: 465 - crackGap * 0.45, y: 735, r: 46},
        {x: 615 + crackGap * 0.45, y: 885, r: 52},
        {x: 472 - crackGap * 0.45, y: 1080, r: 48},
        {x: 608 + crackGap * 0.45, y: 1235, r: 44},
      ].map((cl, i) => {
        const shrink = 1 - 0.22 * dissolveP;
        return (
          <g key={i} transform={`translate(${cl.x.toFixed(1)}, ${cl.y}) scale(${shrink.toFixed(3)})`}>
            {dissolveP > 0.05 && <circle cx={0} cy={0} r={cl.r * 1.5} fill={STYLE.saffron} opacity={0.34 * dissolveP} />}
            <polygon
              points={`${-cl.r * 0.8},${cl.r * 0.15} ${-cl.r * 0.6},${-cl.r * 0.6} ${0},${-cl.r * 0.88} ${cl.r * 0.68},${-cl.r * 0.5} ${cl.r * 0.82},${cl.r * 0.2} ${cl.r * 0.35},${cl.r * 0.8} ${-cl.r * 0.45},${cl.r * 0.72}`}
              fill={STYLE.white}
              stroke={INK}
              strokeWidth={5}
              strokeLinejoin="round"
            />
          </g>
        );
      })}

      {/* SWIRLING Ca2+ CALCIUM ION TRAILS */}
      {dissolveP > 0.02 && growP < 0.92 && (
        <g opacity={dissolveP * (1 - growP * 0.78)}>
          {[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11].map((k) => {
            const cy = 1360 - ((localS * 185 + k * 76) % 780);
            const cx = 540 + Math.sin(localS * 6 + k * 1.5) * 26;
            return (
              <g key={`ca-${k}`} transform={`translate(${cx.toFixed(1)}, ${cy.toFixed(1)})`}>
                <circle cx={0} cy={0} r={k % 3 === 0 ? 18 : 10} fill={STYLE.saffron} stroke={INK} strokeWidth={3} />
                {k % 3 === 0 && (
                  <text x={0} y={5} textAnchor="middle" fill={INK} fontSize={14} fontWeight={800} fontFamily={uiFont}>
                    Ca²⁺
                  </text>
                )}
              </g>
            );
          })}
        </g>
      )}

      {/* MULTI-LAYERED INTERLOCKING CALCITE CRYSTALS GROWING SHUT TOOTH-BY-TOOTH */}
      {growP > 0.01 && (
        <g>
          {[560, 640, 720, 800, 880, 960, 1040, 1120, 1200, 1280, 1360, 1415].map((cy, i) => {
            const localGrow = easeOutCubic((growP - (i % 3) * 0.07) / 0.85);
            const reach = (crackGap * 0.65 + 14) * localGrow;
            const centerX = crackPts[Math.min(crackPts.length - 1, Math.floor((cy - 520) / 150))][0];
            const lx = centerX - crackGap * 0.5;
            const rx = centerX + crackGap * 0.5;
            return (
              <g key={`crys-${cy}`}>
                <polygon
                  points={`${lx - 4},${cy - 34} ${(lx + reach).toFixed(1)},${cy - 4} ${lx - 4},${cy + 34}`}
                  fill={i % 2 === 0 ? STYLE.white : STYLE.cream}
                  stroke={INK}
                  strokeWidth={4.5}
                  strokeLinejoin="round"
                />
                <polygon
                  points={`${rx + 4},${cy - 32} ${(rx - reach).toFixed(1)},${cy + 6} ${rx + 4},${cy + 32}`}
                  fill={i % 2 === 0 ? STYLE.saffron : STYLE.white}
                  stroke={INK}
                  strokeWidth={4.5}
                  strokeLinejoin="round"
                />
              </g>
            );
          })}
        </g>
      )}

      {/* LUMINOUS GOLDEN HEALING WAVE + SPARKLES ON SEAL! */}
      {sealedP > 0.01 && (
        <g>
          <path
            d={crackPts.map(([x, y], i) => `${i === 0 ? 'M' : 'L'} ${x} ${y}`).join(' ')}
            fill="none"
            stroke={STYLE.saffron}
            strokeWidth={24 * Math.max(0.4, 1 - (sec - 42.45) * 0.45)}
            strokeLinecap="round"
            opacity={0.8}
          />
          {[
            [540, 620], [495, 840], [585, 1020], [515, 1240],
          ].map(([sx, sy], i) => {
            const sc = sealedP * (0.8 + 0.25 * Math.sin(localS * 10 + i));
            return (
              <g key={i} transform={`translate(${sx}, ${sy}) scale(${sc.toFixed(2)})`}>
                <path d="M 0 -30 L 8 -8 L 30 0 L 8 8 L 0 30 L -8 8 L -30 0 L -8 -8 Z" fill={STYLE.saffron} stroke={INK} strokeWidth={4} />
              </g>
            );
          })}
        </g>
      )}

      {/* LIVE CHEMISTRY STEP TRACKER */}
      <g transform="translate(540, 178)">
        <rect x={-365} y={-46} width={730} height={92} rx={24} fill={stepBg} stroke={INK} strokeWidth={7} />
        <text x={0} y={13} textAnchor="middle" fill={stepText} fontSize={32} fontWeight={800} fontFamily={uiFont} letterSpacing={1.2}>
          {stepLabel}
        </text>
      </g>
    </svg>
  );
};

/**
 * SCENE 7 (43.42s - 49.37s): LIVING MIT LAB 2-WEEK TIME-LAPSE ROOM!
 * Synced to: "In MIT lab tests, a half-millimeter crack healed in just two weeks, using only water."
 * Enhanced: Dynamic room ambient lighting tint shifting warm/cool in sync with the Day/Sunset/Night outdoor window!
 */
export const Scene7LabTimelapse: React.FC<{sec: number; fps: number}> = ({sec}) => {
  const localS = Math.max(0, sec - 43.42);
  const healP = easeOutCubic((sec - 44.6) / 3.9);
  const gapMm = Math.max(0, 0.5 * (1 - healP));
  const dayNum = Math.min(14, Math.max(1, Math.round(1 + 13 * healP)));
  const clockAngle = healP * 360 * 6;
  const gapPx = 104 * (1 - healP);

  const cycle = (healP * 3.5) % 1;
  const isNightWin = cycle > 0.52;
  const isSunsetWin = !isNightWin && cycle > 0.4;
  const skyColor = isNightWin ? '#1E3152' : isSunsetWin ? '#E88F5A' : '#7EC0E6';
  const sunAngle = cycle * Math.PI * 2;
  const orbX = 290 - Math.cos(sunAngle) * 210;
  const orbY = 235 - Math.sin(sunAngle) * 155;
  const roomTintColor = isNightWin ? '#182A4A' : isSunsetWin ? '#F09A48' : STYLE.white;
  const roomTintOp = isNightWin ? 0.16 : isSunsetWin ? 0.11 : 0;

  return (
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
      <rect width={1080} height={1920} fill="#D9E5EE" />
      <rect x={0} y={1090} width={1080} height={310} fill="#B8C8D6" stroke={INK} strokeWidth={5} />

      {/* HUGE LIVING TIME-LAPSE LAB WINDOW */}
      <g transform="translate(80, 220)">
        <rect x={0} y={0} width={580} height={410} rx={18} fill={skyColor} stroke={INK} strokeWidth={9} />
        <clipPath id="timeWinClip">
          <rect x={8} y={8} width={564} height={394} rx={10} />
        </clipPath>
        <g clipPath="url(#timeWinClip)">
          {isNightWin &&
            [[90, 90], [210, 65], [370, 85], [490, 120], [150, 175]].map(([sx, sy], i) => (
              <circle key={i} cx={sx} cy={sy} r={4.5} fill={STYLE.cream} />
            ))}
          <circle cx={orbX} cy={orbY} r={42} fill={isNightWin ? STYLE.cream : STYLE.saffron} stroke={INK} strokeWidth={4} />
          <path d="M 0 330 Q 160 275 340 310 Q 480 285 580 325 L 580 410 L 0 410 Z" fill={isNightWin ? '#29494E' : '#8EAD72'} stroke={INK} strokeWidth={4} />
        </g>
        <line x1={290} y1={0} x2={290} y2={410} stroke={INK} strokeWidth={8} />
        <line x1={0} y1={205} x2={580} y2={205} stroke={INK} strokeWidth={8} />
      </g>

      {/* SPINNING ANALOG LAB CLOCK + DAY 1 -> DAY 14 */}
      <g transform="translate(845, 380)">
        <circle cx={0} cy={0} r={126} fill={STYLE.white} stroke={INK} strokeWidth={9} />
        <circle cx={0} cy={0} r={106} fill="none" stroke={STYLE.creamShadow} strokeWidth={5} />
        {[0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330].map((deg) => {
          const rad = (deg * Math.PI) / 180;
          return (
            <line
              key={deg}
              x1={Math.cos(rad) * 86}
              y1={Math.sin(rad) * 86}
              x2={Math.cos(rad) * 102}
              y2={Math.sin(rad) * 102}
              stroke={INK}
              strokeWidth={deg % 90 === 0 ? 7 : 4}
            />
          );
        })}
        <line
          x1={0}
          y1={0}
          x2={Math.sin((clockAngle * Math.PI) / 180) * 82}
          y2={-Math.cos((clockAngle * Math.PI) / 180) * 82}
          stroke={STYLE.terracotta}
          strokeWidth={9}
          strokeLinecap="round"
        />
        <line
          x1={0}
          y1={0}
          x2={Math.sin((clockAngle * 0.25 * Math.PI) / 180) * 56}
          y2={-Math.cos((clockAngle * 0.25 * Math.PI) / 180) * 56}
          stroke={INK}
          strokeWidth={10}
          strokeLinecap="round"
        />
        <circle cx={0} cy={0} r={10} fill={INK} />

        <rect x={-138} y={145} width={276} height={74} rx={18} fill={STYLE.cobalt} stroke={INK} strokeWidth={6} />
        <text x={0} y={196} textAnchor="middle" fill={STYLE.saffron} fontSize={38} fontWeight={900} fontFamily={displayFont} letterSpacing={1}>
          DAY {dayNum} / 14
        </text>
      </g>

      {/* REAL LAB WORKBENCH */}
      <rect x={-40} y={1330} width={1160} height={630} fill="#364B63" stroke={INK} strokeWidth={STROKE.hero} />
      <rect x={-40} y={1300} width={1160} height={46} fill={STYLE.cream} stroke={INK} strokeWidth={7} />

      {/* LAB RIG: DRIPPING PIPETTE + CLOSING BRASS CALIPER + HEALING SPECIMEN */}
      <g transform="translate(570, 1020)">
        <rect x={315} y={-290} width={26} height={575} fill={STYLE.tealSlateShadow} stroke={INK} strokeWidth={6} />
        <rect x={-20} y={-290} width={360} height={24} rx={8} fill={STYLE.tealSlate} stroke={INK} strokeWidth={6} />
        <path d="M -22 -266 L 22 -266 L 10 -195 L -10 -195 Z" fill={STYLE.white} stroke={INK} strokeWidth={5} />
        {healP < 0.97 && (
          <g transform={`translate(0, ${-175 + ((localS * 235) % 210)})`}>
            <path d="M 0 -24 C 12 -6 20 4 20 12 A 20 18 0 1 1 -20 12 C -20 4 -12 -6 0 -24 Z" fill="#38A8D8" stroke={INK} strokeWidth={4} />
          </g>
        )}

        <g transform="translate(0, -110)">
          <rect x={-290} y={-32} width={580} height={64} rx={14} fill={STYLE.saffron} stroke={INK} strokeWidth={6} />
          {[-230, -172, -115, -58, 0, 58, 115, 172, 230].map((tx, i) => (
            <line key={tx} x1={tx} y1={-32} x2={tx} y2={i % 2 === 0 ? 4 : -10} stroke={INK} strokeWidth={5} />
          ))}
          <rect x={-148} y={-106} width={296} height={68} rx={16} fill={gapMm < 0.03 ? '#2B8A6E' : INK} stroke={INK} strokeWidth={6} />
          <text x={0} y={-58} textAnchor="middle" fill={STYLE.saffron} fontSize={42} fontWeight={900} fontFamily={displayFont} letterSpacing={1}>
            {gapMm < 0.03 ? 'HEALED!' : `${gapMm.toFixed(2)} mm`}
          </text>
        </g>

        <g transform="translate(0, 155)">
          <rect x={-325} y={-110} width={325 - gapPx * 0.5} height={240} rx={12} fill={STYLE.sand} stroke={INK} strokeWidth={7} />
          <rect x={gapPx * 0.5} y={-110} width={325 - gapPx * 0.5} height={240} rx={12} fill={STYLE.sandShadow} stroke={INK} strokeWidth={7} />
          <rect
            x={-Math.max(12, gapPx * 0.5)}
            y={-110}
            width={Math.max(24, gapPx)}
            height={240}
            fill={healP > 0.15 ? STYLE.white : '#1E1721'}
            opacity={healP > 0.15 ? Math.min(1, healP * 1.4) : 1}
            stroke={INK}
            strokeWidth={5}
          />
          {gapPx > 14 && (
            <g>
              <line x1={-gapPx * 0.5 - 65} y1={10} x2={-gapPx * 0.5 - 12} y2={10} stroke={STYLE.terracotta} strokeWidth={8} strokeLinecap="round" />
              <line x1={gapPx * 0.5 + 12} y1={10} x2={gapPx * 0.5 + 65} y2={10} stroke={STYLE.terracotta} strokeWidth={8} strokeLinecap="round" />
            </g>
          )}
        </g>
      </g>

      {/* Subtle Ambient Room Lighting Tint synced to the Outdoor Day/Sunset/Night Window! */}
      {roomTintOp > 0 && <rect width={1080} height={1920} fill={roomTintColor} opacity={roomTintOp} style={{pointerEvents: 'none'}} />}
    </svg>
  );
};

/**
 * SCENE 8 (49.37s - 53.65s): LIVING SUNLIT ROMAN HARBOR PIER — WATER TURNED INTO ITS SHIELD!
 * Synced to: "Water destroys our concrete. Rome turned water into its shield."
 */
export const Scene8WaterShield: React.FC<{sec: number; fps: number}> = ({sec, fps}) => {
  const localS = Math.max(0, sec - 49.37);
  const waveP = easeOutCubic((sec - 50.2) / 1.8);
  const shieldP = spring({
    frame: Math.max(0, Math.round((sec - 51.95) * fps)),
    fps,
    config: {damping: 11, stiffness: 260, mass: 0.58},
  });
  const rippleP = (localS * 0.9) % 1;

  return (
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
      <defs>
        <linearGradient id="finaleSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={STYLE.cobalt} />
          <stop offset="52%" stopColor="#589DD1" />
          <stop offset="100%" stopColor={STYLE.cream} />
        </linearGradient>
      </defs>
      <rect width={1080} height={1920} fill="url(#finaleSky)" />

      {/* Radiant Rotating Sunburst Behind the Shield */}
      <g transform={`translate(540, 640) rotate(${localS * 12})`} opacity={0.18 + 0.14 * shieldP}>
        {Array.from({length: 12}).map((_, i) => (
          <polygon key={i} points="0,0 -48,-960 48,-960" fill={STYLE.saffron} transform={`rotate(${i * 30})`} />
        ))}
      </g>

      {/* Living Drifting Clouds & Gliding Seabirds */}
      <g transform={`translate(${120 + localS * 24}, 250)`}>
        <path d="M -70 15 Q -70 -16 -36 -16 Q -18 -40 20 -26 Q 58 -30 66 15 Z" fill={STYLE.white} stroke={INK} strokeWidth={4} />
      </g>
      <g transform={`translate(${860 - localS * 18}, 295) scale(0.85)`}>
        <path d="M -70 15 Q -70 -16 -36 -16 Q -18 -40 20 -26 Q 58 -30 66 15 Z" fill={STYLE.white} stroke={INK} strokeWidth={4} />
      </g>
      {[0, 1].map((b) => {
        const bx = 220 + b * 75 + localS * 64;
        const by = 380 + b * 32 - localS * 10;
        const wy = Math.sin(localS * 10 + b * 1.5) * 9;
        return (
          <path
            key={b}
            d={`M ${bx - 18} ${by + wy} Q ${bx - 6} ${by - 8} ${bx} ${by} Q ${bx + 6} ${by - 8} ${bx + 18} ${by + wy}`}
            fill="none"
            stroke={INK}
            strokeWidth={4}
            strokeLinecap="round"
          />
        );
      })}

      {/* Living Rolling Mediterranean Harbor Sea */}
      <rect x={-40} y={1040} width={1160} height={410} fill={STYLE.tealSlate} stroke={INK} strokeWidth={5} />
      {[1090, 1175, 1265].map((wy, row) => {
        const shift = Math.sin(localS * 3 + row * 1.6) * 42;
        return (
          <path
            key={wy}
            d={`M ${-80 + shift} ${wy} Q ${120 + shift} ${wy - 22} ${320 + shift} ${wy} T ${720 + shift} ${wy} T ${1160 + shift} ${wy}`}
            fill="none"
            stroke="#7FD3EC"
            strokeWidth={8}
            strokeLinecap="round"
            opacity={0.68}
          />
        );
      })}

      {/* Sunlit Roman Stone Pier Ground */}
      <rect x={-40} y={1420} width={1160} height={540} fill={STYLE.sand} stroke={INK} strokeWidth={STROKE.hero} />
      <rect x={-40} y={1420} width={1160} height={28} fill={STYLE.cream} opacity={0.55} />

      {/* HERO ROMAN CONCRETE HARBOR ARCH + RADIANT ENERGY SHIELD DOME */}
      <g transform="translate(540, 635)">
        <path
          d="M -210 210 L -210 -120 Q 0 -220 210 -120 L 210 210 L 115 210 L 115 45 A 115 115 0 0 0 -115 45 L -115 210 Z"
          fill={STYLE.sand}
          stroke={INK}
          strokeWidth={8}
          strokeLinejoin="round"
        />
        <rect x={-230} y={-140} width={460} height={42} rx={10} fill={STYLE.terracotta} stroke={INK} strokeWidth={7} />
        <circle cx={-155} cy={-25} r={14} fill={STYLE.white} stroke={INK} strokeWidth={4} />
        <circle cx={155} cy={45} r={16} fill={STYLE.white} stroke={INK} strokeWidth={4} />
        <circle cx={-148} cy={125} r={12} fill={STYLE.white} stroke={INK} strokeWidth={4} />

        {/* Crashing Ocean Wave Sweeping Around Monument */}
        <path
          d={`M ${-560 + 280 * waveP} 185 Q ${-320 + 280 * waveP} 45 ${-120 + 280 * waveP} 145 Q ${100 + 280 * waveP} 230 ${310 + 280 * waveP} 115`}
          fill="none"
          stroke="#48BCE8"
          strokeWidth={28}
          strokeLinecap="round"
          opacity={Math.max(0.25, 1 - shieldP * 0.5)}
        />

        {/* RADIANT GOLDEN-TEAL ENERGY SHIELD DOME + EXPANDING PULSE RIPPLE */}
        {shieldP > 0.01 && (
          <g transform={`scale(${shieldP.toFixed(3)})`}>
            <circle
              cx={0}
              cy={15}
              r={260 + 95 * rippleP}
              fill="none"
              stroke={STYLE.saffron}
              strokeWidth={8 * (1 - rippleP)}
              opacity={(1 - rippleP) * 0.65}
            />
            <path d="M 0 -305 L 260 -205 L 245 75 Q 230 235 0 325 Q -230 235 -245 75 L -260 -205 Z" fill="#48BCE8" opacity={0.28} />
            <path d="M 0 -305 L 260 -205 L 245 75 Q 230 235 0 325 Q -230 235 -245 75 L -260 -205 Z" fill="none" stroke={STYLE.saffron} strokeWidth={14} strokeLinejoin="round" />
            <path d="M 0 -275 L 230 -185 L 216 68 Q 204 208 0 290 Q -204 208 -216 68 L -230 -185 Z" fill="none" stroke={STYLE.white} strokeWidth={5} strokeDasharray="24 16" />
            <rect x={-195} y={-365} width={390} height={82} rx={22} fill={STYLE.saffron} stroke={INK} strokeWidth={7} />
            <text x={0} y={-310} textAnchor="middle" fill={INK} fontSize={40} fontWeight={900} fontFamily={displayFont} letterSpacing={1}>
              WATER = SHIELD
            </text>
          </g>
        )}
      </g>
    </svg>
  );
};
