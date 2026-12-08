import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';

export type PuppetEmotion =
  | 'neutral_lidded'
  | 'smug'
  | 'angry'
  | 'shocked'
  | 'laugh'
  | 'panic_sweat'
  | 'sad'
  | 'smirk';

export type PuppetAction =
  | 'idle'
  | 'talk'
  | 'point'
  | 'wave'
  | 'hold_prop'
  | 'shrug'
  | 'cower'
  | 'run_away'
  | 'throw_prop';

export interface PuppetCharacterSpec {
  id: string;
  label: string;
  hat: 'bicorne' | 'brodie' | 'campaign' | 'laurel' | 'engineer_cap' | 'beret' | 'slouch' | 'ragged' | 'tiny_cap' | 'none';
  hair: 'blonde_tuft' | 'brown_sweep' | 'grey_sides' | 'none';
  mustache: 'handlebar_brown' | 'walrus_grey' | 'imperial_curl' | 'upturned' | 'none';
  costume: 'uniform_blue' | 'uniform_olive' | 'roman_toga' | 'lab_coat' | 'noble_vest' | 'soldier_khaki' | 'overalls' | 'suit';
  accentColor: string;
  glasses?: boolean;
  freckles?: boolean;
}

export const PUPPET_CAST: Record<string, PuppetCharacterSpec> = {
  napoleon: {
    id: 'napoleon',
    label: 'Napoleon',
    hat: 'bicorne',
    hair: 'brown_sweep',
    mustache: 'none',
    costume: 'uniform_blue',
    accentColor: '#D64545',
  },
  berthier: {
    id: 'berthier',
    label: 'Berthier',
    hat: 'beret',
    hair: 'grey_sides',
    mustache: 'imperial_curl',
    costume: 'noble_vest',
    accentColor: '#E5B94C',
  },
  sergeant: {
    id: 'sergeant',
    label: 'Sergeant',
    hat: 'campaign',
    hair: 'none',
    mustache: 'walrus_grey',
    costume: 'uniform_olive',
    accentColor: '#C9A24D',
  },
  rookie: {
    id: 'rookie',
    label: 'Rookie',
    hat: 'brodie',
    hair: 'blonde_tuft',
    mustache: 'none',
    costume: 'soldier_khaki',
    accentColor: '#7A8A58',
  },
  senator: {
    id: 'senator',
    label: 'Vitruvius',
    hat: 'laurel',
    hair: 'grey_sides',
    mustache: 'handlebar_brown',
    costume: 'roman_toga',
    accentColor: '#B83A2D',
  },
  scientist: {
    id: 'scientist',
    label: 'MIT Engineer',
    hat: 'engineer_cap',
    hair: 'brown_sweep',
    mustache: 'none',
    costume: 'lab_coat',
    accentColor: '#2E6DA4',
  },
  meredith: {
    id: 'meredith',
    label: 'Major Meredith',
    hat: 'slouch',
    hair: 'none',
    mustache: 'upturned',
    costume: 'soldier_khaki',
    accentColor: '#E6B84C',
  },
  mcmurray: {
    id: 'mcmurray',
    label: 'Sgt McMurray',
    hat: 'tiny_cap',
    hair: 'brown_sweep',
    mustache: 'none',
    costume: 'uniform_olive',
    accentColor: '#C9A24D',
  },
  ohalloran: {
    id: 'ohalloran',
    label: "Gunner O'Halloran",
    hat: 'brodie',
    hair: 'blonde_tuft',
    mustache: 'none',
    costume: 'soldier_khaki',
    accentColor: '#8B9A62',
    glasses: true,
    freckles: true,
  },
  farmer_jack: {
    id: 'farmer_jack',
    label: 'Farmer Jack',
    hat: 'ragged',
    hair: 'grey_sides',
    mustache: 'handlebar_brown',
    costume: 'overalls',
    accentColor: '#D4A843',
  },
  farmer_2: {
    id: 'farmer_2',
    label: 'Farmer 2',
    hat: 'ragged',
    hair: 'brown_sweep',
    mustache: 'none',
    costume: 'overalls',
    accentColor: '#D4A843',
  },
  farmer_3: {
    id: 'farmer_3',
    label: 'Farmer 3',
    hat: 'ragged',
    hair: 'none',
    mustache: 'walrus_grey',
    costume: 'overalls',
    accentColor: '#D4A843',
  },
  pearce: {
    id: 'pearce',
    label: 'Minister Pearce',
    hat: 'none',
    hair: 'grey_sides',
    mustache: 'walrus_grey',
    costume: 'suit',
    accentColor: '#B83A2D',
    glasses: true,
  },
};

export interface PuppetProps {
  character?: string | PuppetCharacterSpec;
  emotion?: PuppetEmotion;
  action?: PuppetAction;
  facing?: 'left' | 'right';
  blush?: boolean;
  speaking?: boolean;
  /** 0..1 audio amplitude driving mouth open/close when speaking */
  audioLevel?: number;
  /** Frame when emotion changed (triggers 3-frame squash-and-stretch pop) */
  emotionChangeFrame?: number;
  /** Optional prop label drawn when action === 'hold_prop' */
  propLabel?: string | null;
  /** Scale multiplier (e.g. from anchors.json) */
  scale?: number;
  /** Scene lighting tint CSS color (multiplied subtly) */
  lightTint?: string;
  /** Rim light color from scene lighting preset */
  rimColor?: string;
  /** Seed for deterministic blink & sway phase */
  seed?: number;
}

const INK = '#15151A';

function getCostumeColors(costume: PuppetCharacterSpec['costume']) {
  switch (costume) {
    case 'uniform_blue':
      return {main: '#243B6B', trim: '#E6C25A', lapel: '#F4F1EA', pants: '#F4F1EA'};
    case 'uniform_olive':
      return {main: '#5E6342', trim: '#C8A550', lapel: '#454A30', pants: '#4A4E34'};
    case 'roman_toga':
      return {main: '#EFE7D8', trim: '#A83228', lapel: '#D8CCB4', pants: '#D9CEB8'};
    case 'lab_coat':
      return {main: '#F2F4F8', trim: '#2E6DA4', lapel: '#2D3A4B', pants: '#3A4656'};
    case 'noble_vest':
      return {main: '#7A322C', trim: '#E5B94C', lapel: '#F2E7D5', pants: '#323640'};
    case 'overalls':
      return {main: '#3D5D8A', trim: '#E0B44A', lapel: '#D8C49E', pants: '#344E74'};
    case 'suit':
      return {main: '#252934', trim: '#B83A2D', lapel: '#F2F4F8', pants: '#1F222C'};
    case 'soldier_khaki':
    default:
      return {main: '#7B7451', trim: '#B89E54', lapel: '#5F593D', pants: '#5E583D'};
  }
}

export const Puppet: React.FC<PuppetProps> = ({
  character = 'napoleon',
  emotion = 'neutral_lidded',
  action = 'idle',
  facing = 'right',
  blush = false,
  speaking = false,
  audioLevel,
  emotionChangeFrame = 0,
  propLabel,
  scale = 1,
  lightTint,
  rimColor = 'rgba(255, 240, 200, 0.35)',
  seed = 1,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const spec = typeof character === 'string' ? (PUPPET_CAST[character] ?? PUPPET_CAST.napoleon) : character;
  const col = getCostumeColors(spec.costume);

  // Idle motion: subtle head bob, body sway, periodic blink every 3-5s
  const t = (frame + seed * 17) / Math.max(1, fps);
  const headBob = Math.sin(t * 4.2) * 2.2;
  const bodySwayDeg = Math.sin(t * 2.3) * 1.8;
  const blinkCycle = (frame + seed * 31) % 114; // ~3.8s at 30fps
  const isBlinking = blinkCycle >= 110 && emotion !== 'shocked' && emotion !== 'laugh';

  // 3-frame squash-and-stretch pop on emotion change
  const sincePop = Math.max(0, frame - emotionChangeFrame);
  const popScaleX =
    sincePop === 0 ? 1.12 : sincePop === 1 ? 0.93 : sincePop === 2 ? 1.03 : 1.0;
  const popScaleY =
    sincePop === 0 ? 0.89 : sincePop === 1 ? 1.08 : sincePop === 2 ? 0.98 : 1.0;

  // Talking mouth open/close driven by audioLevel or deterministic speech oscillation
  const autoAmp = speaking ? (Math.sin(frame * 1.15 + seed) * 0.5 + 0.5) * (Math.cos(frame * 0.47) > -0.3 ? 1 : 0.1) : 0;
  const mouthOpen = speaking ? (audioLevel !== undefined ? audioLevel : autoAmp) : 0;

  // Spring gesture angle
  const gestureSpring = spring({
    frame: Math.max(0, frame - emotionChangeFrame),
    fps,
    config: {damping: 11, stiffness: 170, mass: 0.7},
  });

  // Arm & leg pose calculations (origin at shoulders: left x=82,y=148; right x=118,y=148)
  let leftArmPath = `M 82 148 Q 68 176 74 196`;
  let rightArmPath = `M 118 148 Q 132 176 126 196`;
  let leftLegPath = `M 88 205 L 86 248`;
  let rightLegPath = `M 112 205 L 114 248`;
  let leftFoot = {x: 83, y: 250};
  let rightFoot = {x: 117, y: 250};
  let propPos: {x: number; y: number} | null = null;
  let cowerDrop = 0;
  let runLean = 0;

  if (action === 'point') {
    const ext = interpolate(gestureSpring, [0, 1], [0, 1]);
    rightArmPath = `M 118 148 Q ${138 + ext * 12} ${140 - ext * 8} ${156 + ext * 16} ${134 - ext * 10}`;
    leftArmPath = `M 82 148 Q 68 172 72 192`;
  } else if (action === 'wave') {
    const wag = Math.sin(t * 14) * 14;
    rightArmPath = `M 118 148 Q 144 128 ${150 + wag} 102`;
    leftArmPath = `M 82 148 Q 68 174 74 194`;
  } else if (action === 'hold_prop') {
    rightArmPath = `M 118 148 Q 142 158 152 142`;
    leftArmPath = `M 82 148 Q 70 174 75 194`;
    propPos = {x: 158, y: 128};
  } else if (action === 'shrug') {
    const lift = interpolate(gestureSpring, [0, 1], [0, 14]);
    leftArmPath = `M 82 148 Q 56 ${152 - lift} 52 ${134 - lift}`;
    rightArmPath = `M 118 148 Q 144 ${152 - lift} 148 ${134 - lift}`;
  } else if (action === 'cower') {
    cowerDrop = interpolate(gestureSpring, [0, 1], [0, 14]);
    leftArmPath = `M 82 148 Q 64 126 78 106`;
    rightArmPath = `M 118 148 Q 136 126 122 106`;
  } else if (action === 'run_away') {
    const stride = Math.sin(t * 22);
    runLean = 14;
    cowerDrop = -Math.abs(stride) * 10;
    leftArmPath = `M 82 148 Q ${62 - stride * 18} ${130 + stride * 12} ${52 - stride * 22} ${112 + stride * 14}`;
    rightArmPath = `M 118 148 Q ${140 + stride * 18} ${130 - stride * 12} ${152 + stride * 22} ${112 - stride * 14}`;
    leftLegPath = `M 88 205 Q ${76 - stride * 18} 228 ${74 - stride * 24} ${244 - Math.max(0, stride) * 14}`;
    rightLegPath = `M 112 205 Q ${124 + stride * 18} 228 ${126 + stride * 24} ${244 - Math.max(0, -stride) * 14}`;
    leftFoot = {x: 72 - stride * 24, y: 246 - Math.max(0, stride) * 14};
    rightFoot = {x: 128 + stride * 24, y: 246 - Math.max(0, -stride) * 14};
  } else if (action === 'throw_prop') {
    const swing = Math.sin(t * 13) * 26;
    rightArmPath = `M 118 148 Q ${142 + swing * 0.4} ${130 - swing * 0.5} ${156 + swing} ${110 - swing * 0.6}`;
    leftArmPath = `M 82 148 Q 64 166 58 182`;
  } else if (action === 'talk' || speaking) {
    const talkWag = Math.sin(t * 9.5) * 9;
    rightArmPath = `M 118 148 Q 140 ${160 + talkWag * 0.5} 146 ${146 + talkWag}`;
  }

  const flipX = facing === 'left' ? -1 : 1;

  return (
    <div
      style={{
        width: 200,
        height: 270,
        transform: `translate(-50%, -92%) scale(${(scale * flipX * popScaleX).toFixed(4)}, ${(scale * popScaleY).toFixed(4)})`,
        transformOrigin: '50% 92%',
        position: 'relative',
        pointerEvents: 'none',
      }}
    >
      <svg width={200} height={270} viewBox="0 0 200 270" overflow="visible">
        <defs>
          <filter id={`rim-${spec.id}-${seed}`} x="-20%" y="-20%" width="140%" height="140%">
            <feDropShadow dx="-2" dy="0" stdDeviation="2.2" floodColor={rimColor} floodOpacity="0.85" />
          </filter>
        </defs>

        {/* Ground Contact Shadow */}
        <ellipse cx={100} cy={254} rx={38} ry={10} fill="rgba(10, 10, 16, 0.42)" />

        <g transform={`translate(0, ${cowerDrop.toFixed(1)}) rotate(${(bodySwayDeg + runLean).toFixed(2)}, 100, 245)`} filter={`url(#rim-${spec.id}-${seed})`}>
          {/* Stick Legs + Tiny Rounded Shoes */}
          <path d={leftLegPath} stroke={INK} strokeWidth={5.5} strokeLinecap="round" fill="none" />
          <path d={rightLegPath} stroke={INK} strokeWidth={5.5} strokeLinecap="round" fill="none" />
          <ellipse cx={leftFoot.x} cy={leftFoot.y} rx={9} ry={5} fill="#2A2624" stroke={INK} strokeWidth={3} />
          <ellipse cx={rightFoot.x} cy={rightFoot.y} rx={9} ry={5} fill="#2A2624" stroke={INK} strokeWidth={3} />

          {/* Back / Left Stick Arm */}
          <path d={leftArmPath} stroke={INK} strokeWidth={5.2} strokeLinecap="round" fill="none" />

          {/* Compact Rounded Costume Torso */}
          <path
            d="M 76 142 Q 100 134 124 142 L 128 205 Q 100 212 72 205 Z"
            fill={col.main}
            stroke={INK}
            strokeWidth={4.5}
            strokeLinejoin="round"
          />
          {/* Costume Collar / Lapels / Belt */}
          <path d="M 88 141 L 100 160 L 112 141 Z" fill={col.lapel} stroke={INK} strokeWidth={3} />
          <rect x={74} y={184} width={52} height={9} rx={3} fill="#2B2420" stroke={INK} strokeWidth={3} />
          <rect x={95} y={183} width={10} height={11} rx={2} fill={col.trim} stroke={INK} strokeWidth={2.5} />
          {/* Buttons / Badge */}
          <circle cx={93} cy={166} r={2.8} fill={col.trim} stroke={INK} strokeWidth={1.6} />
          <circle cx={107} cy={166} r={2.8} fill={col.trim} stroke={INK} strokeWidth={1.6} />
          <rect x={108} y={152} width={10} height={6} rx={1.5} fill={spec.accentColor} stroke={INK} strokeWidth={1.6} />

          {/* Front / Right Stick Arm */}
          <path d={rightArmPath} stroke={INK} strokeWidth={5.2} strokeLinecap="round" fill="none" />

          {/* Optional Held Prop Card/Sign */}
          {propPos && (
            <g transform={`translate(${propPos.x}, ${propPos.y})`}>
              <rect x={-26} y={-20} width={52} height={36} rx={6} fill="#FFF5E1" stroke={INK} strokeWidth={3.5} />
              <text x={0} y={4} textAnchor="middle" fill={INK} fontSize={11} fontWeight={900} fontFamily="sans-serif">
                {(propLabel || 'PROP').slice(0, 7).toUpperCase()}
              </text>
            </g>
          )}

          {/* HEAD GROUP (with subtle idle bob) */}
          <g transform={`translate(0, ${headBob.toFixed(2)})`}>
            {/* Big White Circle Head + 4.5px Black Outline */}
            <ellipse
              cx={100}
              cy={94}
              rx={46}
              ry={44}
              fill={emotion === 'panic_sweat' ? '#E8F2F6' : '#FAFAFA'}
              stroke={INK}
              strokeWidth={4.5}
            />
            {/* Subtle Rim-Shade Crescent on Left Edge */}
            <path
              d="M 66 64 A 44 42 0 0 0 68 124 A 38 38 0 0 1 66 64 Z"
              fill="rgba(30, 40, 62, 0.14)"
            />

            {/* Optional Blush Cheeks */}
            {(blush || emotion === 'angry' || emotion === 'laugh') && (
              <g opacity={emotion === 'angry' ? 0.5 : 0.42}>
                <ellipse cx={78} cy={104} rx={8} ry={4.5} fill="#E86A6A" />
                <ellipse cx={122} cy={104} rx={8} ry={4.5} fill="#E86A6A" />
              </g>
            )}

            {/* HAIR LAYER */}
            {spec.hair === 'blonde_tuft' && (
              <path d="M 78 58 Q 88 46 100 56 Q 112 45 120 60 Q 104 64 92 64 Z" fill="#E8C456" stroke={INK} strokeWidth={3.2} />
            )}
            {spec.hair === 'brown_sweep' && (
              <path d="M 60 76 Q 76 48 108 52 Q 134 56 142 78 Q 124 66 96 66 Q 72 68 60 76 Z" fill="#4A3222" stroke={INK} strokeWidth={3.2} />
            )}
            {spec.hair === 'grey_sides' && (
              <g fill="#B6BCC6" stroke={INK} strokeWidth={3}>
                <path d="M 55 82 Q 52 98 62 108 Q 66 94 64 82 Z" />
                <path d="M 145 82 Q 148 98 138 108 Q 134 94 136 82 Z" />
              </g>
            )}

            {/* EYES + EYEBROWS (8 swappable expressions) */}
            {isBlinking ? (
              <g stroke={INK} strokeWidth={3.6} strokeLinecap="round">
                <line x1={80} y1={92} x2={93} y2={92} />
                <line x1={107} y1={92} x2={120} y2={92} />
              </g>
            ) : emotion === 'laugh' ? (
              <g stroke={INK} strokeWidth={4} strokeLinecap="round" fill="none">
                <path d="M 79 94 Q 86 84 93 94" />
                <path d="M 107 94 Q 114 84 121 94" />
              </g>
            ) : (
              <g>
                {/* Sclera for shocked / panic_sweat */}
                {(emotion === 'shocked' || emotion === 'panic_sweat') ? (
                  <>
                    <circle cx={86} cy={91} r={9.5} fill="#FFFFFF" stroke={INK} strokeWidth={3.2} />
                    <circle cx={114} cy={91} r={9.5} fill="#FFFFFF" stroke={INK} strokeWidth={3.2} />
                    <circle cx={87} cy={91} r={3.2} fill={INK} />
                    <circle cx={115} cy={91} r={3.2} fill={INK} />
                  </>
                ) : (
                  <>
                    <ellipse cx={86} cy={92} rx={4.2} ry={5.5} fill={INK} />
                    <ellipse cx={114} cy={92} rx={4.2} ry={5.5} fill={INK} />
                  </>
                )}
                {/* Lidded top line for neutral_lidded / smug / smirk */}
                {(emotion === 'neutral_lidded' || emotion === 'smug' || emotion === 'smirk') && (
                  <g stroke={INK} strokeWidth={3.5} strokeLinecap="round">
                    <line x1={77} y1={85} x2={95} y2={85} />
                    <line x1={105} y1={85} x2={123} y2={85} />
                  </g>
                )}
                {/* Angry V-brows */}
                {emotion === 'angry' && (
                  <g stroke={INK} strokeWidth={4.2} strokeLinecap="round">
                    <line x1={75} y1={79} x2={95} y2={87} />
                    <line x1={125} y1={79} x2={105} y2={87} />
                  </g>
                )}
                {/* Sad / worried brows */}
                {(emotion === 'sad' || emotion === 'panic_sweat') && (
                  <g stroke={INK} strokeWidth={3.5} strokeLinecap="round">
                    <line x1={76} y1={82} x2={94} y2={76} />
                    <line x1={124} y1={82} x2={106} y2={76} />
                  </g>
                )}
              </g>
            )}

            {/* Sweat drops for panic_sweat */}
            {emotion === 'panic_sweat' && (
              <g fill="#7CC8F8" stroke={INK} strokeWidth={2}>
                <path d="M 132 72 Q 137 82 132 86 Q 127 82 132 72 Z" />
                <path d="M 68 78 Q 72 86 68 89 Q 64 86 68 78 Z" />
              </g>
            )}

            {/* MOUTH (Audio-driven when talking, else emotion-driven) */}
            {mouthOpen > 0.18 ? (
              <ellipse
                cx={100}
                cy={114}
                rx={7 + mouthOpen * 6}
                ry={3.5 + mouthOpen * 7.5}
                fill="#4A1818"
                stroke={INK}
                strokeWidth={3.2}
              />
            ) : emotion === 'shocked' || emotion === 'panic_sweat' ? (
              <ellipse cx={100} cy={115} rx={7} ry={9} fill="#3A1515" stroke={INK} strokeWidth={3.2} />
            ) : emotion === 'laugh' ? (
              <path d="M 86 110 Q 100 128 114 110 Z" fill="#5A1C1C" stroke={INK} strokeWidth={3.2} />
            ) : emotion === 'smug' || emotion === 'smirk' ? (
              <path d="M 89 113 Q 103 118 115 109" stroke={INK} strokeWidth={3.6} strokeLinecap="round" fill="none" />
            ) : emotion === 'angry' || emotion === 'sad' ? (
              <path d="M 88 118 Q 100 109 112 118" stroke={INK} strokeWidth={3.6} strokeLinecap="round" fill="none" />
            ) : (
              <line x1={90} y1={114} x2={110} y2={114} stroke={INK} strokeWidth={3.6} strokeLinecap="round" />
            )}

            {/* MUSTACHE LAYER */}
            {spec.mustache === 'upturned' && (
              <path d="M 70 105 Q 84 116 100 109 Q 116 116 130 105" stroke="#4A3424" strokeWidth={5.5} strokeLinecap="round" fill="none" />
            )}
            {spec.glasses && (
              <g stroke={INK} strokeWidth={2.6} fill="rgba(220,240,255,0.22)">
                <circle cx={86} cy={91} r={10} />
                <circle cx={114} cy={91} r={10} />
                <line x1={96} y1={91} x2={104} y2={91} />
              </g>
            )}
            {spec.freckles && (
              <g fill="#B87654">
                <circle cx={75} cy={104} r={1.6} /><circle cx={80} cy={106} r={1.6} />
                <circle cx={125} cy={104} r={1.6} /><circle cx={120} cy={106} r={1.6} />
              </g>
            )}
            {spec.mustache === 'walrus_grey' && (
              <path d="M 78 112 Q 89 102 100 108 Q 111 102 122 112 Q 114 119 100 115 Q 86 119 78 112 Z" fill="#D4D2CC" stroke={INK} strokeWidth={3} />
            )}
            {spec.mustache === 'handlebar_brown' && (
              <path d="M 74 109 Q 86 102 100 108 Q 114 102 126 109 Q 118 116 100 112 Q 82 116 74 109 Z" fill="#6E472B" stroke={INK} strokeWidth={3} />
            )}
            {spec.mustache === 'imperial_curl' && (
              <path d="M 76 112 Q 88 103 100 109 Q 112 103 124 112 Q 128 106 122 105" stroke="#362820" strokeWidth={5} strokeLinecap="round" fill="none" />
            )}

            {/* HAT / HELMET LAYER */}
            {spec.hat === 'bicorne' && (
              <g>
                <path d="M 42 66 Q 100 12 158 66 Q 100 54 42 66 Z" fill="#1E2B48" stroke={INK} strokeWidth={4.2} strokeLinejoin="round" />
                <circle cx={100} cy={47} r={7} fill="#D64545" stroke={INK} strokeWidth={2.5} />
                <circle cx={100} cy={47} r={3.5} fill="#FFFFFF" />
              </g>
            )}
            {spec.hat === 'brodie' && (
              <g>
                <path d="M 46 66 Q 100 54 154 66 Q 100 74 46 66 Z" fill="#5A6242" stroke={INK} strokeWidth={4} />
                <path d="M 60 62 Q 100 22 140 62 Z" fill="#6B744E" stroke={INK} strokeWidth={4} />
              </g>
            )}
            {spec.hat === 'campaign' && (
              <g>
                <ellipse cx={100} cy={62} rx={58} ry={11} fill="#6F6344" stroke={INK} strokeWidth={4} />
                <path d="M 68 60 L 84 26 L 100 34 L 116 26 L 132 60 Z" fill="#7D704E" stroke={INK} strokeWidth={4} strokeLinejoin="round" />
              </g>
            )}
            {spec.hat === 'laurel' && (
              <path d="M 60 66 Q 100 44 140 66" stroke="#5E8C3E" strokeWidth={9} strokeLinecap="round" strokeDasharray="10 6" fill="none" />
            )}
            {spec.hat === 'engineer_cap' && (
              <g>
                <path d="M 58 64 Q 100 32 140 64 Z" fill="#2E5B9A" stroke={INK} strokeWidth={4} />
                <path d="M 96 62 L 154 62 Q 146 70 96 68 Z" fill="#1E3F6E" stroke={INK} strokeWidth={3.5} />
              </g>
            )}
            {spec.hat === 'beret' && (
              <path d="M 52 64 Q 76 34 128 42 Q 150 48 144 64 Z" fill="#6D2E2A" stroke={INK} strokeWidth={4} />
            )}
            {spec.hat === 'slouch' && (
              <g>
                <path d="M 42 64 Q 100 54 158 64 Q 120 72 52 68 Z" fill="#7D704E" stroke={INK} strokeWidth={4} />
                <path d="M 62 60 L 74 28 L 126 30 L 136 60 Z" fill="#8C7E58" stroke={INK} strokeWidth={4} strokeLinejoin="round" />
                {/* Pinned-up left brim */}
                <path d="M 46 62 L 54 36" stroke={INK} strokeWidth={5} strokeLinecap="round" />
                <circle cx={58} cy={46} r={4} fill="#E6C25A" stroke={INK} strokeWidth={2} />
              </g>
            )}
            {spec.hat === 'ragged' && (
              <g>
                <path d="M 44 66 Q 100 56 156 66 L 146 72 Q 100 66 52 72 Z" fill="#9E7E52" stroke={INK} strokeWidth={3.8} />
                <path d="M 66 62 L 78 36 L 122 40 L 134 62 Z" fill="#B08D5B" stroke={INK} strokeWidth={3.8} />
              </g>
            )}
            {spec.hat === 'tiny_cap' && (
              <path d="M 76 54 L 94 34 L 126 42 L 124 56 Z" fill="#5A6342" stroke={INK} strokeWidth={3.8} strokeLinejoin="round" />
            )}
          </g>
        </g>

        {/* Tint handled via rim light & scene grade (no bounding rect box!) */}
        {lightTint ? null : null}
      </svg>
    </div>
  );
};
