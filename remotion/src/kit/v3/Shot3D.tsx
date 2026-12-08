import React from 'react';
import {AbsoluteFill, Img, Loop, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {EmuChoreography} from './EmuChoreography';
import {EmuPuppet} from './EmuPuppet';
import {Puppet, PuppetAction, PuppetEmotion} from './Puppet';

export interface AnchorFramePoint {
  x: number;
  y: number;
  depth: number;
  scale: number;
  visible: boolean;
}

export interface AnchorsData {
  fps: number;
  width: number;
  height: number;
  total_frames: number;
  anchors: string[];
  frames: Array<Record<string, AnchorFramePoint>>;
}

export interface ShotAnchorBinding {
  name: string;
  char: string;
  emotion: PuppetEmotion;
  action: PuppetAction;
  facing?: 'left' | 'right';
  blush?: boolean;
  speaking?: boolean;
  prop_label?: string | null;
  /** Optional story-acted locomotion across shot (px/sec) */
  move_x?: number;
  move_y?: number;
}

export type SceneActionType =
  | 'none'
  | 'treaty_celebration'
  | 'cages_pop'
  | 'wild_hare_rejected'
  | 'rabbit_stare'
  | 'rabbit_charge'
  | 'rabbit_climb'
  | 'rabbit_flank'
  | 'carriage_flee'
  | 'end_card_chaos';

export interface Shot3DProps {
  platePath: string;
  fgMattePath?: string | null;
  fgOverlayPath?: string | null;
  anchorsData?: AnchorsData | null;
  bindings: ShotAnchorBinding[];
  lightingPreset: 'night_moon' | 'golden_hour' | 'lantern_night' | 'overcast';
  cameraPreset?: string;
  emphasisFrames?: number[];
  flashCutIn?: boolean;
  propGag?: string | null;
  label?: string | null;
  sceneAction?: string;
  seed?: number;
}

const LIGHTING_STYLE: Record<
  Shot3DProps['lightingPreset'],
  {tint: string; rim: string; bloom: string; vignette: string}
> = {
  night_moon: {
    tint: '#5678B8',
    rim: 'rgba(155, 200, 255, 0.7)',
    bloom: 'radial-gradient(circle at 50% 65%, rgba(255, 179, 71, 0.20), rgba(22, 50, 79, 0.08) 55%, transparent 72%)',
    vignette: 'radial-gradient(circle at 50% 48%, transparent 48%, rgba(6, 12, 26, 0.58) 100%)',
  },
  golden_hour: {
    tint: '#E6A860',
    rim: 'rgba(255, 224, 155, 0.7)',
    bloom: 'radial-gradient(circle at 78% 10%, rgba(255, 217, 160, 0.34), rgba(255, 185, 100, 0.10) 42%, transparent 68%)',
    vignette: 'radial-gradient(circle at 50% 48%, transparent 52%, rgba(26, 14, 6, 0.46) 100%)',
  },
  lantern_night: {
    tint: '#B57B42',
    rim: 'rgba(255, 185, 95, 0.78)',
    bloom: 'radial-gradient(circle at 50% 45%, rgba(255, 175, 80, 0.18), transparent 58%)',
    vignette: 'radial-gradient(circle at 50% 50%, transparent 50%, rgba(8, 6, 12, 0.56) 100%)',
  },
  overcast: {
    tint: '#94A2B0',
    rim: 'rgba(220, 232, 245, 0.5)',
    bloom: 'radial-gradient(circle at 50% 10%, rgba(220, 230, 240, 0.14), transparent 50%)',
    vignette: 'radial-gradient(circle at 50% 50%, transparent 58%, rgba(15, 20, 28, 0.38) 100%)',
  },
};

/** Acted-out animated story props/rabbits synchronized with the narration beat */
const StoryChoreographyLayer: React.FC<{
  action: SceneActionType;
  frame: number;
  fps: number;
  width: number;
  height: number;
}> = ({action, frame, fps, width, height}) => {
  if (!action || action === 'none') return null;
  const t = frame / Math.max(1, fps);

  if (action === 'treaty_celebration') {
    const bob = Math.sin(t * 4) * 10;
    return (
      <AbsoluteFill style={{pointerEvents: 'none'}}>
        <Img
          src={staticFile('vault/props_png/prop_005_french_tricolor_flag.png')}
          style={{position: 'absolute', left: 46, top: 310 + bob * 0.5, width: 155, transform: `rotate(${(-8 + Math.sin(t * 5) * 4).toFixed(1)}deg)`}}
        />
        <Img
          src={staticFile('vault/props_png/prop_003_wax_treaty_scroll.png')}
          style={{position: 'absolute', right: 44, top: 320 - bob * 0.5, width: 150, transform: `rotate(${(6 + Math.cos(t * 4) * 4).toFixed(1)}deg)`}}
        />
      </AbsoluteFill>
    );
  }

  if (action === 'cages_pop') {
    const rabbits = [0, 1, 2, 3, 4, 5];
    return (
      <AbsoluteFill style={{pointerEvents: 'none'}}>
        {rabbits.map((i) => {
          const delay = i * 0.18;
          const local = Math.max(0, t - delay);
          const side = i % 2 === 0 ? -1 : 1;
          const x = width * (0.5 + side * (0.34 - Math.min(0.24, local * 0.18)));
          const hop = Math.abs(Math.sin(local * 10)) * 34;
          const y = height * (0.58 + (i % 3) * 0.08) - hop;
          return (
            <Img
              key={i}
              src={staticFile('vault/props_png/prop_02_fluffy_rabbit.png')}
              style={{
                position: 'absolute',
                left: x - 55,
                top: y - 55,
                width: 110,
                transform: `scaleX(${side === -1 ? 1 : -1})`,
                filter: 'drop-shadow(0 6px 6px rgba(0,0,0,0.4))',
              }}
            />
          );
        })}
      </AbsoluteFill>
    );
  }

  if (action === 'wild_hare_rejected') {
    const x = width * (0.15 + Math.min(0.75, t * 0.45));
    const hop = Math.abs(Math.sin(t * 11)) * 42;
    return (
      <AbsoluteFill style={{pointerEvents: 'none'}}>
        <Img
          src={staticFile('vault/props_png/prop_03_wild_hare.png')}
          style={{position: 'absolute', left: x - 95, top: height * 0.48 - hop, width: 190, filter: 'drop-shadow(0 8px 10px rgba(0,0,0,0.45))'}}
        />
        {t > 0.6 && (
          <div
            style={{
              position: 'absolute',
              left: '50%',
              top: '44%',
              transform: 'translate(-50%, -50%) rotate(-12deg)',
              fontSize: 130,
              fontWeight: 900,
              color: '#E0322B',
              WebkitTextStroke: '8px #15151A',
              paintOrder: 'stroke fill',
              fontFamily: 'sans-serif',
            }}
          >
            ✕
          </div>
        )}
      </AbsoluteFill>
    );
  }

  if (action === 'rabbit_stare') {
    const rows = [
      {y: 0.56, count: 5, size: 95},
      {y: 0.65, count: 6, size: 118},
    ];
    return (
      <AbsoluteFill style={{pointerEvents: 'none'}}>
        {rows.map((row, ri) =>
          Array.from({length: row.count}, (_, i) => {
            const x = ((i + 0.5) / row.count) * width;
            const wiggle = Math.sin(t * 5 + i * 1.4 + ri) * 4;
            return (
              <Img
                key={`${ri}-${i}`}
                src={staticFile('vault/props_png/prop_02_fluffy_rabbit.png')}
                style={{
                  position: 'absolute',
                  left: x - row.size / 2,
                  top: row.y * height - row.size / 2 + wiggle,
                  width: row.size,
                  transform: `scaleX(${i % 2 === 0 ? 1 : -1})`,
                  filter: 'drop-shadow(0 6px 8px rgba(0,0,0,0.45))',
                }}
              />
            );
          }),
        )}
      </AbsoluteFill>
    );
  }

  if (action === 'rabbit_charge' || action === 'rabbit_climb' || action === 'end_card_chaos') {
    const count = action === 'end_card_chaos' ? 14 : 16;
    return (
      <AbsoluteFill style={{pointerEvents: 'none'}}>
        {Array.from({length: count}, (_, i) => {
          const lane = (i % 5) / 4;
          const progress = ((t * 0.72 + i * 0.13) % 1.0);
          const x = width * (0.12 + lane * 0.76) + Math.sin(t * 7 + i) * 18;
          const yBase = action === 'rabbit_climb' ? 0.42 + (i % 4) * 0.09 : 0.48 + progress * 0.34;
          const hop = Math.abs(Math.sin(t * 14 + i * 1.7)) * 38;
          const sz = 78 + progress * 76;
          return (
            <Img
              key={i}
              src={staticFile('vault/props_png/prop_02_fluffy_rabbit.png')}
              style={{
                position: 'absolute',
                left: x - sz / 2,
                top: yBase * height - sz / 2 - hop,
                width: sz,
                transform: `scaleX(${lane < 0.5 ? 1 : -1}) rotate(${(Math.sin(t * 14 + i) * 10).toFixed(1)}deg)`,
                filter: 'drop-shadow(0 6px 8px rgba(0,0,0,0.45))',
              }}
            />
          );
        })}
      </AbsoluteFill>
    );
  }

  if (action === 'rabbit_flank') {
    // Two literal flanking columns sweeping left & right around Napoleon
    return (
      <AbsoluteFill style={{pointerEvents: 'none'}}>
        {[-1, 1].map((side) =>
          Array.from({length: 6}, (_, i) => {
            const p = (t * 0.65 + i * 0.16) % 1.0;
            const x = width * (0.5 + side * (0.12 + Math.sin(p * Math.PI) * 0.34));
            const y = height * (0.34 + p * 0.48) - Math.abs(Math.sin(t * 14 + i)) * 24;
            const sz = 88 + p * 42;
            return (
              <Img
                key={`${side}-${i}`}
                src={staticFile('vault/props_png/prop_02_fluffy_rabbit.png')}
                style={{
                  position: 'absolute',
                  left: x - sz / 2,
                  top: y - sz / 2,
                  width: sz,
                  transform: `scaleX(${side === -1 ? 1 : -1})`,
                  filter: 'drop-shadow(0 6px 6px rgba(0,0,0,0.4))',
                }}
              />
            );
          }),
        )}
      </AbsoluteFill>
    );
  }

  if (action === 'carriage_flee') {
    // Rabbits leaping at carriage + Napoleon hurling spinning bunnies out the side!
    return (
      <AbsoluteFill style={{pointerEvents: 'none'}}>
        {Array.from({length: 5}, (_, i) => {
          const p = (t * 0.9 + i * 0.22) % 1.0;
          const side = i % 2 === 0 ? -1 : 1;
          const x = width * (0.5 + side * (0.06 + p * 0.44));
          const y = height * (0.54 - Math.sin(p * Math.PI) * 0.22);
          return (
            <Img
              key={i}
              src={staticFile('vault/props_png/prop_02_fluffy_rabbit.png')}
              style={{
                position: 'absolute',
                left: x - 58,
                top: y - 58,
                width: 116,
                transform: `rotate(${(side * p * 360).toFixed(0)}deg)`,
                filter: 'drop-shadow(0 8px 8px rgba(0,0,0,0.45))',
              }}
            />
          );
        })}
      </AbsoluteFill>
    );
  }

  return null;
};

export const Shot3D: React.FC<Shot3DProps> = ({
  platePath,
  fgMattePath,
  fgOverlayPath,
  anchorsData,
  bindings,
  lightingPreset,
  cameraPreset = 'dolly_in',
  emphasisFrames = [],
  flashCutIn = false,
  label,
  sceneAction = 'none',
  seed = 1,
}) => {
  const frame = useCurrentFrame();
  const {width, height, fps} = useVideoConfig();
  const light = LIGHTING_STYLE[lightingPreset] ?? LIGHTING_STYLE.golden_hour;

  let punchScale = 1.0;
  for (const ef of emphasisFrames) {
    const d = frame - ef;
    if (d >= 0 && d <= 3) {
      punchScale = Math.max(punchScale, d === 0 ? 1.06 : d === 1 ? 1.04 : d === 2 ? 1.02 : 1.005);
    }
  }

  const frameMap =
    anchorsData && anchorsData.frames.length > 0
      ? anchorsData.frames[Math.min(frame, anchorsData.frames.length - 1)]
      : null;

  const sec = frame / Math.max(1, fps);

  const placed = bindings
    .map((b, idx) => {
      const pt = frameMap?.[b.name] ?? {
        x: 0.5 + (idx - (bindings.length - 1) / 2) * 0.24,
        y: 0.62,
        depth: 4.2 + idx * 0.4,
        scale: 1.0,
        visible: true,
      };
      return {binding: b, pt, idx};
    })
    .filter((p) => p.pt.visible)
    .sort((a, b) => b.pt.depth - a.pt.depth);

  const dustParticles = Array.from({length: 14}, (_, i) => {
    const px = ((i * 97 + seed * 31 + frame * (0.45 + (i % 3) * 0.25)) % (width + 40)) - 20;
    const py = ((i * 151 + seed * 19 - frame * (0.3 + (i % 4) * 0.15)) % (height + 40) + height + 40) % (height + 40) - 20;
    return {px, py, r: 1.6 + (i % 3) * 1.1, op: 0.16 + (i % 4) * 0.08};
  });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#0A0D14',
        overflow: 'hidden',
        transform: punchScale > 1.0001 ? `scale(${punchScale.toFixed(4)})` : undefined,
        transformOrigin: '50% 50%',
      }}
    >
      {/* LAYER 1: Pixar-Grade 3D Diorama Depth-Parallax Plate (looping via <Loop>, zero black frames!) */}
      <Loop durationInFrames={anchorsData?.total_frames ?? 45}>
        <OffthreadVideo
          src={staticFile(platePath)}
          muted
          style={{width: '100%', height: '100%', objectFit: 'cover'}}
        />
      </Loop>

      {/* LAYER 2A: Reference-Scale 2D Cartoon Puppets Locked to 3D Anchors */}
      <AbsoluteFill style={{pointerEvents: 'none'}}>
        {placed.map(({binding, pt, idx}) => {
          const bgBlur = pt.depth > 7.5 ? Math.min(3.0, (pt.depth - 7.5) * 0.6) : 0;
          const lensMult =
            cameraPreset === 'face_push'
              ? 2.15
              : cameraPreset === 'aerial_tilt' || cameraPreset === 'top_down'
                ? 1.15
                : 1.65;
          const clampedScale = Math.max(0.55, Math.min(2.6, pt.scale * lensMult));
          const dx = (binding.move_x ?? 0) * sec;
          const dy = (binding.move_y ?? 0) * sec;
          const yPos = cameraPreset === 'face_push' ? height * 0.66 : Math.min(height * 0.66, pt.y * height);
          return (
            <div
              key={`${binding.name}-${idx}`}
              style={{
                position: 'absolute',
                left: pt.x * width + dx,
                top: yPos + dy,
                filter: bgBlur > 0.2 ? `blur(${bgBlur.toFixed(2)}px)` : undefined,
              }}
            >
              {binding.char === 'emu' || binding.char === 'emu_bib' || binding.char === 'emu_hat' ? (
                <EmuPuppet
                  variant={binding.char}
                  emotion={binding.emotion}
                  action={binding.action}
                  facing={binding.facing ?? 'right'}
                  scale={clampedScale}
                  seed={seed * 13 + idx}
                />
              ) : (
                <Puppet
                  character={binding.char}
                  emotion={binding.emotion}
                  action={binding.action}
                  facing={binding.facing ?? 'right'}
                  blush={binding.blush}
                  speaking={binding.speaking}
                  propLabel={binding.prop_label}
                  scale={clampedScale}
                  rimColor={light.rim}
                  seed={seed * 13 + idx}
                />
              )}
            </div>
          );
        })}

        {/* LAYER 2B: Story-Acted Choreography (no ugly floating UI pill boxes!) */}
        <StoryChoreographyLayer action={sceneAction as SceneActionType} frame={frame} fps={fps} width={width} height={height} />
        <EmuChoreography action={sceneAction} label={label} frame={frame} fps={fps} width={width} height={height} />
      </AbsoluteFill>

      {/* LAYER 3: Foreground Depth Occlusion (real shallow-DOF wheat/grass/fences passing IN FRONT of puppets!) */}
      {fgOverlayPath && (
        <Img
          src={staticFile(fgOverlayPath)}
          style={{
            position: 'absolute',
            inset: 0,
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            filter: 'blur(1.6px)',
            pointerEvents: 'none',
          }}
        />
      )}
      {fgMattePath && (
        <Loop durationInFrames={anchorsData?.total_frames ?? 45}>
          <OffthreadVideo
            src={staticFile(fgMattePath)}
            muted
            transparent
            style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', pointerEvents: 'none'}}
          />
        </Loop>
      )}

      {/* LAYER 4: Atmospheric Grade — Dust, Bloom, Vignette, 3% Grain */}
      <svg width={width} height={height} style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
        {dustParticles.map((d, i) => (
          <circle key={i} cx={d.px} cy={d.py} r={d.r} fill="#FFF7E2" opacity={d.op} />
        ))}
      </svg>
      <AbsoluteFill style={{background: light.bloom, mixBlendMode: 'screen', pointerEvents: 'none'}} />
      <AbsoluteFill style={{background: light.vignette, pointerEvents: 'none'}} />
      <AbsoluteFill
        style={{
          opacity: 0.03,
          pointerEvents: 'none',
          backgroundImage: `radial-gradient(#ffffff 0.75px, transparent 0.75px)`,
          backgroundSize: '4px 4px',
          backgroundPosition: `${(frame * 13) % 7}px ${(frame * 17) % 7}px`,
        }}
      />

      {flashCutIn && frame < 2 && (
        <AbsoluteFill style={{backgroundColor: '#FFFFFF', opacity: frame === 0 ? 0.75 : 0.35, pointerEvents: 'none'}} />
      )}
    </AbsoluteFill>
  );
};
