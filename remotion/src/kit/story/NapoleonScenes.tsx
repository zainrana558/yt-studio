import React from 'react';
import {Easing, spring} from 'remotion';
import {STYLE} from '../v2/palette';
import {displayFont, uiFont} from '../fonts';

const INK = STYLE.ink;

function easeOutCubic(x: number): number {
  const c = Math.max(0, Math.min(1, x));
  return Easing.bezier(0.22, 1, 0.36, 1)(c);
}

/** Reusable expressive cartoon bunny (hopping, ears flopping, blush cheeks, directional cel-shadow!) */
const CartoonBunny: React.FC<{
  x: number;
  y: number;
  scale?: number;
  flipX?: boolean;
  hopPhase?: number;
  coatColor?: string;
  hungry?: boolean;
}> = ({x, y, scale = 1, flipX = false, hopPhase = 0, coatColor = STYLE.white, hungry = false}) => {
  const hop = Math.abs(Math.sin(hopPhase)) * 22;
  const earWiggle = Math.sin(hopPhase * 1.3) * 10;
  const sx = (flipX ? -1 : 1) * scale;
  return (
    <g transform={`translate(${x.toFixed(1)}, ${(y - hop).toFixed(1)}) scale(${sx.toFixed(2)}, ${scale.toFixed(2)})`}>
      {/* Ground shadow */}
      <ellipse cx={0} cy={38 + hop} rx={36 * (1 - hop / 110)} ry={10} fill={INK} opacity={0.18} />
      {/* Fluffy tail */}
      <circle cx={-34} cy={12} r={14} fill={coatColor} stroke={INK} strokeWidth={4} />
      {/* Back ear */}
      <g transform={`translate(6, -34) rotate(${(-14 + earWiggle * 0.7).toFixed(1)})`}>
        <ellipse cx={0} cy={-26} rx={10} ry={28} fill={coatColor} stroke={INK} strokeWidth={4.5} />
        <ellipse cx={0} cy={-24} rx={5} ry={18} fill="#F2A6A0" />
      </g>
      {/* Body */}
      <ellipse cx={-2} cy={12} rx={36} ry={26} fill={coatColor} stroke={INK} strokeWidth={5} />
      <path d="M 10 -10 A 36 26 0 0 1 18 34 L -12 36 Q 10 22 10 -10 Z" fill={STYLE.creamShadow} opacity={0.6} />
      <ellipse cx={-2} cy={12} rx={36} ry={26} fill="none" stroke={INK} strokeWidth={5} />
      {/* Front feet */}
      <ellipse cx={20} cy={34} rx={12} ry={7} fill={coatColor} stroke={INK} strokeWidth={4} />
      <ellipse cx={-16} cy={34} rx={14} ry={7} fill={coatColor} stroke={INK} strokeWidth={4} />
      {/* Head */}
      <circle cx={20} cy={-16} r={24} fill={coatColor} stroke={INK} strokeWidth={5} />
      {/* Front ear */}
      <g transform={`translate(18, -36) rotate(${(8 - earWiggle).toFixed(1)})`}>
        <ellipse cx={0} cy={-26} rx={10} ry={28} fill={coatColor} stroke={INK} strokeWidth={4.5} />
        <ellipse cx={0} cy={-24} rx={5} ry={18} fill="#F2A6A0" />
      </g>
      {/* Eye + determined/hungry brow */}
      <circle cx={30} cy={-18} r={5.5} fill={INK} />
      <circle cx={31.5} cy={-20} r={2} fill={STYLE.white} />
      {hungry && <line x1={22} y1={-27} x2={37} y2={-23} stroke={INK} strokeWidth={4} strokeLinecap="round" />}
      {/* Pink nose + buck tooth */}
      <ellipse cx={42} cy={-12} rx={5} ry={3.8} fill={STYLE.terracotta} stroke={INK} strokeWidth={2.5} />
      <rect x={34} y={-5} width={7} height={7} rx={2} fill={STYLE.white} stroke={INK} strokeWidth={2.5} />
    </g>
  );
};

/** Iconic cartoon Napoleon bicorne hat + coat bust */
const NapoleonFigure: React.FC<{
  x: number;
  y: number;
  scale?: number;
  swatPhase?: number;
  panicked?: boolean;
}> = ({x, y, scale = 1, swatPhase = 0, panicked = false}) => {
  const armRot = panicked ? -45 + Math.sin(swatPhase * 18) * 48 : -15 + Math.sin(swatPhase * 4) * 6;
  return (
    <g transform={`translate(${x}, ${y}) scale(${scale})`}>
      {/* Tall black cavalry boots */}
      <rect x={-48} y={120} width={34} height={95} rx={10} fill={INK} stroke={INK} strokeWidth={5} />
      <rect x={14} y={120} width={34} height={95} rx={10} fill={INK} stroke={INK} strokeWidth={5} />
      {/* White breeches */}
      <rect x={-52} y={70} width={104} height={60} rx={12} fill={STYLE.cream} stroke={INK} strokeWidth={6} />
      {/* Royal cobalt coat + terracotta lapels + gold sash */}
      <path d="M -68 -45 L 68 -45 L 82 95 L -82 95 Z" fill={STYLE.cobalt} stroke={INK} strokeWidth={7} strokeLinejoin="round" />
      <polygon points="-24,-45 24,-45 18,72 -18,72" fill={STYLE.white} stroke={INK} strokeWidth={5} />
      <line x1={-46} y1={-42} x2={46} y2={70} stroke={STYLE.terracotta} strokeWidth={18} strokeLinecap="round" />
      {/* Gold epaulettes */}
      <ellipse cx={-66} cy={-40} rx={24} ry={12} fill={STYLE.saffron} stroke={INK} strokeWidth={5} />
      <ellipse cx={66} cy={-40} rx={24} ry={12} fill={STYLE.saffron} stroke={INK} strokeWidth={5} />
      {/* Swatting arm + riding crop */}
      <g transform={`translate(66, -28) rotate(${armRot.toFixed(1)})`}>
        <rect x={0} y={-14} width={92} height={28} rx={14} fill={STYLE.cobalt} stroke={INK} strokeWidth={6} />
        <circle cx={96} cy={0} r={14} fill={STYLE.cream} stroke={INK} strokeWidth={5} />
        <line x1={98} y1={0} x2={195} y2={-42} stroke={INK} strokeWidth={8} strokeLinecap="round" />
        <line x1={170} y1={-31} x2={195} y2={-42} stroke={STYLE.terracotta} strokeWidth={10} strokeLinecap="round" />
      </g>
      {/* Head */}
      <circle cx={0} cy={-95} r={54} fill={STYLE.cream} stroke={INK} strokeWidth={7} />
      {/* Eyes */}
      <circle cx={-18} cy={-96} r={panicked ? 11 : 7} fill={STYLE.white} stroke={INK} strokeWidth={4} />
      <circle cx={18} cy={-96} r={panicked ? 11 : 7} fill={STYLE.white} stroke={INK} strokeWidth={4} />
      <circle cx={-18} cy={-96} r={4} fill={INK} />
      <circle cx={18} cy={-96} r={4} fill={INK} />
      {/* Mouth */}
      {panicked ? (
        <ellipse cx={0} cy={-68} rx={16} ry={14} fill="#5A1E28" stroke={INK} strokeWidth={4} />
      ) : (
        <path d="M -18 -72 Q 0 -58 18 -72" fill="none" stroke={INK} strokeWidth={5} strokeLinecap="round" />
      )}
      {/* Iconic Napoleon Bicorne Hat + Tricolor Cockade */}
      <path
        d="M -120 -122 Q 0 -225 120 -122 Q 65 -110 0 -116 Q -65 -110 -120 -122 Z"
        fill={INK}
        stroke={INK}
        strokeWidth={6}
        strokeLinejoin="round"
      />
      <path d="M -110 -124 Q 0 -206 110 -124" fill="none" stroke={STYLE.saffron} strokeWidth={5} />
      <circle cx={0} cy={-152} r={14} fill={STYLE.terracotta} stroke={STYLE.white} strokeWidth={4} />
      <circle cx={0} cy={-152} r={6} fill={STYLE.cobalt} />
    </g>
  );
};

/** SCENE 1 (0.00 - 5.95s): 1807 EUROPE MAP -> FLUFFY RABBIT INVASION! */
export const NapoleonScene1Hook: React.FC<{sec: number; fps: number; loopMode?: boolean}> = ({sec, fps, loopMode = false}) => {
  const t = loopMode ? sec - 49.05 : sec;
  const bunnyWaveP = loopMode ? 0.3 : easeOutCubic((sec - 2.3) / 2.2);
  const badgeP = spring({frame: Math.max(0, Math.round((t - 0.15) * fps)), fps, config: {damping: 13, stiffness: 240, mass: 0.6}});

  return (
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
      <defs>
        <linearGradient id="napMapBg" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#E9D8B8" />
          <stop offset="100%" stopColor="#CBB286" />
        </linearGradient>
      </defs>
      <rect width={1080} height={1920} fill="url(#napMapBg)" />
      {/* Vintage compass rose & map grid lines */}
      {[320, 640, 960, 1280].map((y) => (
        <line key={y} x1={0} y1={y} x2={1080} y2={y} stroke={INK} strokeWidth={2.5} opacity={0.14} />
      ))}
      {[270, 540, 810].map((x) => (
        <line key={x} x1={x} y1={0} x2={x} y2={1920} stroke={INK} strokeWidth={2.5} opacity={0.14} />
      ))}

      {/* Stylized 1807 Europe Continent */}
      <path
        d="M 110 720 Q 220 520 440 490 L 660 440 Q 860 490 960 660 L 920 960 Q 780 1120 560 1090 L 320 1160 Q 150 1050 110 720 Z"
        fill={STYLE.sand}
        stroke={INK}
        strokeWidth={7}
        strokeLinejoin="round"
      />
      {/* French Empire Territory Highlight */}
      <path
        d="M 220 760 Q 340 590 540 580 Q 720 620 750 800 Q 640 970 420 960 Q 240 920 220 760 Z"
        fill={STYLE.cobalt}
        opacity={0.78}
        stroke={INK}
        strokeWidth={6}
      />

      {/* Imperial Eagle Flags */}
      {[
        [380, 740],
        [560, 680],
        [630, 830],
      ].map(([fx, fy], i) => (
        <g key={i} transform={`translate(${fx}, ${fy})`}>
          <line x1={0} y1={0} x2={0} y2={-85} stroke={INK} strokeWidth={6} />
          <path d={`M 0 -85 L 64 ${-75 + Math.sin(t * 7 + i) * 6} L 0 -52 Z`} fill={STYLE.terracotta} stroke={INK} strokeWidth={4} />
        </g>
      ))}

      {/* Pill: 1807 EUROPE */}
      <g transform={`translate(540, 260) scale(${badgeP.toFixed(3)})`}>
        <rect x={-235} y={-50} width={470} height={100} rx={24} fill={STYLE.cobalt} stroke={INK} strokeWidth={7} />
        <text x={0} y={16} textAnchor="middle" fill={STYLE.saffron} fontSize={48} fontWeight={900} fontFamily={displayFont} letterSpacing={2}>
          1807 · EUROPE
        </text>
      </g>

      {/* Fluffy Rabbits Invading Across the Map! */}
      {bunnyWaveP > 0.01 && (
        <g>
          {[
            {x0: 1160, y: 780, s: 1.25, sp: 1.0},
            {x0: 1240, y: 920, s: 1.4, sp: 1.12},
            {x0: 1190, y: 1060, s: 1.2, sp: 0.95},
            {x0: 1320, y: 840, s: 1.15, sp: 1.2},
            {x0: 1280, y: 1160, s: 1.35, sp: 1.05},
          ].map((b, i) => (
            <CartoonBunny
              key={i}
              x={b.x0 - bunnyWaveP * 880 * b.sp}
              y={b.y}
              scale={b.s}
              flipX
              hopPhase={t * 12 + i * 1.4}
              hungry
            />
          ))}
        </g>
      )}
    </svg>
  );
};

/** SCENE 2 (5.95 - 12.60s): TREATIES OF TILSIT & GRAND HUNT ANNOUNCEMENT */
export const NapoleonScene2Treaty: React.FC<{sec: number; fps: number}> = ({sec, fps}) => {
  const localS = Math.max(0, sec - 5.95);
  const scrollP = spring({frame: Math.round(localS * fps), fps, config: {damping: 14, stiffness: 190, mass: 0.7}});
  const hornP = spring({frame: Math.max(0, Math.round((sec - 8.4) * fps)), fps, config: {damping: 12, stiffness: 260, mass: 0.58}});

  return (
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
      <defs>
        <linearGradient id="tilsitSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#3B75B0" />
          <stop offset="62%" stopColor="#93C7E6" />
          <stop offset="100%" stopColor={STYLE.cream} />
        </linearGradient>
      </defs>
      <rect width={1080} height={1920} fill="url(#tilsitSky)" />
      {/* Sun */}
      <circle cx={910} cy={210} r={72} fill={STYLE.saffron} stroke={INK} strokeWidth={5} />
      {/* River & Meadow */}
      <rect x={0} y={1080} width={1080} height={260} fill="#4D9AD0" stroke={INK} strokeWidth={6} />
      <rect x={0} y={1320} width={1080} height={600} fill="#7CA361" stroke={INK} strokeWidth={7} />

      {/* Fluttering French Tricolor Banners */}
      {[140, 940].map((bx, i) => (
        <g key={bx} transform={`translate(${bx}, 1100)`}>
          <line x1={0} y1={0} x2={0} y2={-480} stroke={INK} strokeWidth={10} />
          <g transform={`translate(0, -480) skewY(${(Math.sin(localS * 6 + i) * 5).toFixed(1)})`}>
            <rect x={0} y={0} width={45} height={100} fill={STYLE.cobalt} stroke={INK} strokeWidth={4} />
            <rect x={45} y={0} width={45} height={100} fill={STYLE.white} stroke={INK} strokeWidth={4} />
            <rect x={90} y={0} width={45} height={100} fill={STYLE.terracotta} stroke={INK} strokeWidth={4} />
          </g>
        </g>
      ))}

      {/* Giant Unrolling Treaty of Tilsit Parchment Scroll */}
      <g transform={`translate(540, 690) scale(${scrollP.toFixed(3)})`}>
        <rect x={-320} y={-230} width={640} height={460} rx={24} fill={STYLE.cream} stroke={INK} strokeWidth={8} />
        <rect x={-350} y={-255} width={700} height={48} rx={20} fill={STYLE.sandShadow} stroke={INK} strokeWidth={6} />
        <rect x={-350} y={205} width={700} height={48} rx={20} fill={STYLE.sandShadow} stroke={INK} strokeWidth={6} />
        <text x={0} y={-115} textAnchor="middle" fill={INK} fontSize={44} fontWeight={900} fontFamily={displayFont} letterSpacing={1.5}>
          TREATIES OF TILSIT
        </text>
        <text x={0} y={-68} textAnchor="middle" fill={STYLE.terracotta} fontSize={26} fontWeight={800} fontFamily={uiFont} letterSpacing={2}>
          JULY 1807 · GRAND CELEBRATION
        </text>
        {[0, 50, 100].map((ly) => (
          <line key={ly} x1={-220} y1={ly - 15} x2={220} y2={ly - 15} stroke={INK} strokeWidth={6} opacity={0.3} strokeLinecap="round" />
        ))}
        {/* Red Wax Seal */}
        <circle cx={190} cy={135} r={44} fill={STYLE.terracotta} stroke={INK} strokeWidth={6} />
        <text x={190} y={148} textAnchor="middle" fill={STYLE.saffron} fontSize={36} fontWeight={900} fontFamily={displayFont}>
          N
        </text>
      </g>

      {/* Golden Hunting Horn Pop-in */}
      {hornP > 0.01 && (
        <g transform={`translate(540, 1045) scale(${hornP.toFixed(3)})`}>
          <rect x={-265} y={-46} width={530} height={92} rx={22} fill={STYLE.cobalt} stroke={INK} strokeWidth={7} />
          <text x={0} y={13} textAnchor="middle" fill={STYLE.saffron} fontSize={34} fontWeight={800} fontFamily={uiFont} letterSpacing={1.5}>
            ROYAL RABBIT HUNT!
          </text>
        </g>
      )}
    </svg>
  );
};

/** SCENE 3 (12.60 - 19.50s): BERTHIER'S WOODEN CAGES ACROSS THE MEADOW */
export const NapoleonScene3Cages: React.FC<{sec: number; fps: number}> = ({sec, fps}) => {
  const localS = Math.max(0, sec - 12.6);
  const countP = easeOutCubic((sec - 15.2) / 2.2);
  const rabbitCount = Math.round(1000 * countP);
  const pillP = spring({frame: Math.max(0, Math.round((sec - 15.0) * fps)), fps, config: {damping: 12, stiffness: 250, mass: 0.6}});

  return (
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
      <defs>
        <linearGradient id="meadowSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#589DD1" />
          <stop offset="68%" stopColor="#C1E1F2" />
          <stop offset="100%" stopColor={STYLE.cream} />
        </linearGradient>
      </defs>
      <rect width={1080} height={1920} fill="url(#meadowSky)" />
      {/* Rolling French hills */}
      <path d="M 0 1020 Q 280 900 560 980 Q 840 1060 1080 940 L 1080 1920 L 0 1920 Z" fill="#8EAD72" stroke={INK} strokeWidth={6} />
      <rect x={0} y={1280} width={1080} height={640} fill="#769959" stroke={INK} strokeWidth={7} />

      {/* Rows of Rattling Wooden Rabbit Cages with Ears Poking Out! */}
      {[
        {x: 190, y: 920},
        {x: 540, y: 920},
        {x: 890, y: 920},
        {x: 340, y: 1120},
        {x: 740, y: 1120},
      ].map((c, idx) => {
        const rattle = Math.sin(localS * 20 + idx * 1.9) * 3.5;
        return (
          <g key={idx} transform={`translate(${c.x}, ${c.y}) rotate(${rattle.toFixed(1)})`}>
            {/* Twitching rabbit ears poking out top */}
            <ellipse cx={-35} cy={-95} rx={11} ry={34} fill={STYLE.white} stroke={INK} strokeWidth={4.5} />
            <ellipse cx={-12} cy={-98} rx={11} ry={34} fill={STYLE.white} stroke={INK} strokeWidth={4.5} />
            <ellipse cx={40} cy={-90} rx={11} ry={30} fill={STYLE.cream} stroke={INK} strokeWidth={4.5} />
            {/* Wooden crate */}
            <rect x={-125} y={-75} width={250} height={155} rx={12} fill="#B88754" stroke={INK} strokeWidth={7} />
            {/* Dark interior + glowing bunny eyes */}
            <rect x={-105} y={-55} width={210} height={115} fill="#362519" />
            <circle cx={-50} cy={0} r={8} fill={STYLE.white} />
            <circle cx={-30} cy={0} r={8} fill={STYLE.white} />
            <circle cx={32} cy={12} r={8} fill={STYLE.white} />
            <circle cx={52} cy={12} r={8} fill={STYLE.white} />
            {/* Vertical wooden slats */}
            {[-70, -25, 25, 70].map((sx) => (
              <rect key={sx} x={sx - 8} y={-75} width={16} height={155} fill="#C99A67" stroke={INK} strokeWidth={4.5} />
            ))}
          </g>
        );
      })}

      {/* Pill Counter */}
      {pillP > 0.01 && (
        <g transform={`translate(540, 320) scale(${pillP.toFixed(3)})`}>
          <rect x={-310} y={-68} width={620} height={136} rx={26} fill={STYLE.cobalt} stroke={INK} strokeWidth={7} />
          <text x={0} y={8} textAnchor="middle" fill={STYLE.saffron} fontSize={62} fontWeight={900} fontFamily={displayFont} letterSpacing={1.5}>
            {Math.max(100, rabbitCount).toLocaleString()}+ RABBITS
          </text>
          <text x={0} y={46} textAnchor="middle" fill={STYLE.cream} fontSize={22} fontWeight={800} fontFamily={uiFont} letterSpacing={2}>
            LINED UP IN WOODEN CAGES
          </text>
        </g>
      )}
    </svg>
  );
};

/** SCENE 4 (19.50 - 26.35s): THE TWIST — WILD HARE vs. TAME FARM RABBIT! */
export const NapoleonScene4Twist: React.FC<{sec: number; fps: number}> = ({sec, fps}) => {
  const localS = Math.max(0, sec - 19.5);
  const stampP = spring({frame: Math.max(0, Math.round((sec - 20.1) * fps)), fps, config: {damping: 10, stiffness: 300, mass: 0.56}});

  return (
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
      {/* Left half: Wild Hare (runs away) */}
      <rect x={0} y={0} width={540} height={1920} fill="#2A425E" />
      {/* Right half: Tame Farm Rabbit (thinks dinner!) */}
      <rect x={540} y={0} width={540} height={1920} fill="#4A2B36" />
      <line x1={540} y1={0} x2={540} y2={1920} stroke={INK} strokeWidth={10} />

      {/* Left Panel: Wild Hare */}
      <g transform="translate(270, 860)">
        <rect x={-210} y={-230} width={420} height={84} rx={20} fill={STYLE.tealSlate} stroke={INK} strokeWidth={6} />
        <text x={0} y={-176} textAnchor="middle" fill={STYLE.white} fontSize={32} fontWeight={800} fontFamily={uiFont}>
          WILD HARE
        </text>
        <CartoonBunny x={-30 - Math.sin(localS * 5) * 45} y={30} scale={1.9} flipX hopPhase={localS * 14} coatColor="#B38A62" />
        <text x={0} y={175} textAnchor="middle" fill={STYLE.cream} fontSize={34} fontWeight={900} fontFamily={displayFont} letterSpacing={1.5}>
          RUNS AWAY! →
        </text>
      </g>

      {/* Right Panel: Tame Farm Rabbit */}
      <g transform="translate(810, 860)">
        <rect x={-210} y={-230} width={420} height={84} rx={20} fill={STYLE.terracotta} stroke={INK} strokeWidth={6} />
        <text x={0} y={-176} textAnchor="middle" fill={STYLE.saffron} fontSize={32} fontWeight={800} fontFamily={uiFont}>
          TAME RABBIT
        </text>
        <CartoonBunny x={0} y={30} scale={2.05} hopPhase={localS * 10} coatColor={STYLE.white} hungry />
        {/* Floating Carrot Icon */}
        <g transform={`translate(115, ${(-45 + Math.sin(localS * 7) * 12).toFixed(1)}) rotate(25)`}>
          <polygon points="0,-36 16,32 -16,32" fill="#F27A24" stroke={INK} strokeWidth={4.5} strokeLinejoin="round" />
          <path d="M 0 -36 L -12 -56 M 0 -36 L 0 -60 M 0 -36 L 12 -56" stroke="#5FA84D" strokeWidth={6} strokeLinecap="round" />
        </g>
        <text x={0} y={175} textAnchor="middle" fill={STYLE.saffron} fontSize={34} fontWeight={900} fontFamily={displayFont} letterSpacing={1.5}>
          DINNER TIME!
        </text>
      </g>

      {/* Slammed Stamp */}
      {stampP > 0.01 && (
        <g transform={`translate(540, 360) rotate(-6) scale(${stampP.toFixed(3)})`}>
          <rect x={-295} y={-68} width={590} height={136} rx={24} fill={STYLE.terracotta} stroke={INK} strokeWidth={8} />
          <rect x={-277} y={-52} width={554} height={104} rx={16} fill="none" stroke={STYLE.cream} strokeWidth={4} strokeDasharray="14 10" />
          <text x={0} y={18} textAnchor="middle" fill={STYLE.saffron} fontSize={52} fontWeight={900} fontFamily={displayFont} letterSpacing={1.5}>
            HILARIOUS MISTAKE!
          </text>
        </g>
      )}
    </svg>
  );
};

/** SCENE 5 (26.35 - 33.30s): CAGES OPEN -> THE HUNGRY BUNNY CHARGE! */
export const NapoleonScene5Charge: React.FC<{sec: number; fps: number}> = ({sec}) => {
  const localS = Math.max(0, sec - 26.35);
  const chargeP = easeOutCubic((sec - 28.0) / 4.2);

  return (
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
      <defs>
        <linearGradient id="chargeSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#D96B43" />
          <stop offset="55%" stopColor="#F2B866" />
          <stop offset="100%" stopColor={STYLE.cream} />
        </linearGradient>
      </defs>
      <rect width={1080} height={1920} fill="url(#chargeSky)" />
      {/* Dynamic Speed Lines Behind Charge */}
      <g opacity={0.28}>
        {Array.from({length: 12}).map((_, i) => (
          <line key={i} x1={540} y1={720} x2={540 + Math.cos((i * Math.PI) / 6) * 900} y2={720 + Math.sin((i * Math.PI) / 6) * 900} stroke={STYLE.white} strokeWidth={10} />
        ))}
      </g>
      <rect x={0} y={1180} width={1080} height={740} fill="#7CA361" stroke={INK} strokeWidth={7} />

      {/* Open Wooden Cage Doors in Background */}
      {[210, 540, 870].map((cx) => (
        <g key={cx} transform={`translate(${cx}, 1090)`}>
          <rect x={-95} y={-70} width={190} height={130} rx={10} fill="#362519" stroke={INK} strokeWidth={6} />
          <rect x={-145} y={-70} width={52} height={130} rx={6} fill="#C99A67" stroke={INK} strokeWidth={5} />
          <rect x={93} y={-70} width={52} height={130} rx={6} fill="#C99A67" stroke={INK} strokeWidth={5} />
        </g>
      ))}

      {/* Giant Surging Wave of Hungry Bunnies! */}
      {[
        {x: 180, y: 1180, s: 1.1},
        {x: 420, y: 1160, s: 1.2},
        {x: 680, y: 1170, s: 1.15},
        {x: 900, y: 1180, s: 1.1},
        {x: 280, y: 1020, s: 1.55},
        {x: 560, y: 980, s: 1.75},
        {x: 820, y: 1030, s: 1.5},
      ].map((b, i) => (
        <CartoonBunny
          key={i}
          x={b.x + Math.sin(localS * 6 + i) * 18}
          y={b.y - chargeP * 140}
          scale={b.s * (0.8 + 0.45 * chargeP)}
          hopPhase={localS * 15 + i * 1.1}
          hungry
        />
      ))}

      {/* Banner */}
      <g transform="translate(540, 290)">
        <rect x={-265} y={-48} width={530} height={96} rx={24} fill={STYLE.terracotta} stroke={INK} strokeWidth={7} />
        <text x={0} y={14} textAnchor="middle" fill={STYLE.saffron} fontSize={44} fontWeight={900} fontFamily={displayFont} letterSpacing={2}>
          DINNER CHARGE!!
        </text>
      </g>
    </svg>
  );
};

/** SCENE 6 (33.30 - 41.70s): NAPOLEON SWARMED & SWATTING WITH RIDING CROP! */
export const NapoleonScene6Swarm: React.FC<{sec: number; fps: number}> = ({sec}) => {
  const localS = Math.max(0, sec - 33.3);
  const panicked = sec >= 35.6;
  const swarmP = easeOutCubic((sec - 35.6) / 3.0);

  return (
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
      <rect width={1080} height={1920} fill={panicked ? '#F2D5A7' : '#A9D6EE'} />
      <rect x={0} y={1240} width={1080} height={680} fill="#769959" stroke={INK} strokeWidth={7} />

      {/* Center Stage Napoleon */}
      <NapoleonFigure x={540} y={890} scale={1.85} swatPhase={localS} panicked={panicked} />

      {/* Swarming Bunnies Climbing Boots & Coat! */}
      {swarmP > 0.01 && (
        <g>
          {[
            {x: 340, y: 1180, s: 1.35, flip: false},
            {x: 720, y: 1180, s: 1.35, flip: true},
            {x: 455, y: 1120, s: 1.25, flip: false},
            {x: 625, y: 1110, s: 1.25, flip: true},
            {x: 420, y: 960, s: 1.15, flip: false},
            {x: 660, y: 950, s: 1.15, flip: true},
            {x: 540, y: 1040, s: 1.3, flip: false},
          ].map((b, i) => (
            <CartoonBunny
              key={i}
              x={b.x + Math.sin(localS * 8 + i) * 16}
              y={b.y + (1 - swarmP) * 260}
              scale={b.s}
              flipX={b.flip}
              hopPhase={localS * 14 + i * 0.9}
              hungry
            />
          ))}
        </g>
      )}
    </svg>
  );
};

/** SCENE 7 (41.70 - 49.70s): IMPERIAL CARRIAGE RETREAT! */
export const NapoleonScene7Retreat: React.FC<{sec: number; fps: number}> = ({sec}) => {
  const localS = Math.max(0, sec - 41.7);
  const driveP = easeOutCubic((sec - 45.0) / 4.2);
  const carX = 280 + driveP * 440;
  const wheelRot = localS * 360;

  return (
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
      <defs>
        <linearGradient id="retreatSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={STYLE.cobalt} />
          <stop offset="55%" stopColor="#6AA5D8" />
          <stop offset="100%" stopColor={STYLE.cream} />
        </linearGradient>
      </defs>
      <rect width={1080} height={1920} fill="url(#retreatSky)" />
      <circle cx={190} cy={220} r={70} fill={STYLE.saffron} stroke={INK} strokeWidth={5} />
      <rect x={0} y={1200} width={1080} height={720} fill="#7CA361" stroke={INK} strokeWidth={7} />
      <rect x={0} y={1250} width={1080} height={140} fill={STYLE.sand} stroke={INK} strokeWidth={6} />

      {/* Imperial Carriage Speeding Away + Bunnies Flinging Out Window! */}
      <g transform={`translate(${carX.toFixed(1)}, ${(1050 + Math.sin(localS * 18) * 6).toFixed(1)})`}>
        {/* Dust clouds */}
        {[0, 1, 2].map((d) => (
          <circle key={d} cx={-230 - d * 55} cy={180} r={34 + d * 12} fill={STYLE.cream} stroke={INK} strokeWidth={4} opacity={0.75 - d * 0.18} />
        ))}
        {/* Carriage Body */}
        <path d="M -185 -120 Q 0 -170 185 -120 L 165 110 L -165 110 Z" fill={STYLE.cobalt} stroke={INK} strokeWidth={8} strokeLinejoin="round" />
        <rect x={-175} y={-125} width={350} height={24} rx={8} fill={STYLE.saffron} stroke={INK} strokeWidth={5} />
        {/* Window */}
        <rect x={-70} y={-85} width={140} height={105} rx={14} fill={STYLE.cream} stroke={INK} strokeWidth={6} />
        {/* Napoleon's Bicorne Hat peeking out */}
        <path d="M -55 -25 Q 0 -75 55 -25 Z" fill={INK} />
        {/* Spinning Spoked Wheels */}
        {[-115, 115].map((wx) => (
          <g key={wx} transform={`translate(${wx}, 125) rotate(${wheelRot.toFixed(1)})`}>
            <circle cx={0} cy={0} r={76} fill="none" stroke={INK} strokeWidth={14} />
            <circle cx={0} cy={0} r={66} fill="none" stroke={STYLE.saffron} strokeWidth={6} />
            {[0, 45, 90, 135].map((deg) => (
              <line key={deg} x1={-66} y1={0} x2={66} y2={0} stroke={INK} strokeWidth={6} transform={`rotate(${deg})`} />
            ))}
            <circle cx={0} cy={0} r={14} fill={STYLE.saffron} stroke={INK} strokeWidth={4} />
          </g>
        ))}
      </g>

      {/* Bouncing Bunny Flung Out Window */}
      <CartoonBunny
        x={carX - 180 - ((localS * 210) % 240)}
        y={920 + Math.abs(Math.sin(localS * 7)) * 120}
        scale={1.15}
        flipX
        hopPhase={localS * 14}
        hungry
      />

      {/* Triumphant Pill */}
      <g transform="translate(540, 320)">
        <rect x={-290} y={-50} width={580} height={100} rx={24} fill={STYLE.terracotta} stroke={INK} strokeWidth={7} />
        <text x={0} y={16} textAnchor="middle" fill={STYLE.saffron} fontSize={44} fontWeight={900} fontFamily={displayFont} letterSpacing={1.5}>
          RABBITS: 1 · NAPOLEON: 0
        </text>
      </g>
    </svg>
  );
};
