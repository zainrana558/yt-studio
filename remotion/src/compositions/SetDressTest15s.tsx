import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Img,
  interpolate,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {useAudioData} from '@remotion/media-utils';
import {loadFont as loadLilita} from '@remotion/google-fonts/LilitaOne';
import {loadFont as loadPoppins} from '@remotion/google-fonts/Poppins';
import {z} from 'zod';
import {Backdrop, BACKDROP_GROUND_Y} from '../kit/backdrops';
import {Prop, PROP_MANIFEST} from '../kit/props';
import {RiggedAnimal} from '../kit/animals';
import {CrowdExtras} from '../kit/extras';
import {AmbientFxLayer} from '../kit/ambientFx';
import {HostRobes} from '../kit/v2/HostRobes';
import {Sidekick} from '../kit/v2/Sidekick';
import {STYLE} from '../kit/v2/palette';
import {GestureName} from '../kit/gestures';
import {LookEvent, WordTimestamp} from '../kit/face';
import {BeatSpec, StoryboardDoc, StoryboardProp} from '../kit/storyboard';
import storyboardRaw from '../../../assets/library/setdress_test_15s.json';
import voWordsRaw from '../../public/setdress_vo.json';

const {fontFamily: displayFont} = loadLilita();
const {fontFamily: captionFont} = loadPoppins('normal', {weights: ['700', '800']});

export const SetDressTest15sSchema = z.object({
  useCachedSprites: z.boolean().default(true),
  enableMotionBlur: z.boolean().default(false),
});

const STORYBOARD = storyboardRaw as unknown as StoryboardDoc;
const VO_WORDS = voWordsRaw as WordTimestamp[];
export const SETDRESS_FPS = 30;
export const SETDRESS_DURATION_FRAMES = Math.ceil(STORYBOARD.durationSec * SETDRESS_FPS); // 479 frames = 15.97s

function resolvePropTimeSec(prop: StoryboardProp): number {
  if (typeof prop.at === 'number') {
    const w = VO_WORDS[prop.at];
    return w ? w.start : 0;
  }
  return prop.at.time;
}

function propSizeToPx(propId: string, scaleOverride = 1): number {
  const entry = PROP_MANIFEST.find((p) => p.id === propId);
  // Style Bible proportional scale: Host = 1.00u (~980px), floating props 0.22u..0.72u -> 145px..245px!
  const u = entry?.size ?? 0.30;
  const px = Math.max(135, Math.min(245, Math.round((78 + u * 270) * scaleOverride)));
  return px;
}

function computeBeatCamera(beat: BeatSpec, localFrame: number, beatFrames: number, fps: number) {
  const u = Math.max(0, Math.min(1, localFrame / Math.max(1, beatFrames)));
  const t = localFrame / Math.max(1, fps);
  const baseScale = beat.camera.shot === 'wide' ? 0.96 : beat.camera.shot === 'close' ? 1.13 : 1.03;

  let moveScale = 1;
  let tx = 0;
  let ty = beat.camera.focusY ?? 0;

  switch (beat.camera.move) {
    case 'push':
      moveScale = 1 + 0.06 * u;
      break;
    case 'pull':
      moveScale = 1.06 - 0.06 * u;
      break;
    case 'pan_right':
      tx = 24 - 48 * u;
      break;
    case 'pan_left':
      tx = -24 + 48 * u;
      break;
    case 'rack_close': {
      const s = spring({frame: localFrame, fps, config: {damping: 16, stiffness: 180, mass: 0.7}});
      moveScale = 0.94 + 0.12 * s;
      break;
    }
    case 'static':
    default:
      break;
  }

  // Subtle handheld drift (+-3.5px)
  tx += Math.sin(t * 1.9) * 3.5;
  ty += Math.cos(t * 1.4) * 2.5;

  return {scale: baseScale * moveScale, tx, ty};
}

const CaptionsBar: React.FC<{frame: number; fps: number; keyWordIndices: Set<number>}> = ({
  frame,
  fps,
  keyWordIndices,
}) => {
  const sec = frame / Math.max(1, fps);
  const activeIdx = VO_WORDS.findIndex((w) => sec >= w.start && sec <= w.end + 0.12);
  if (activeIdx < 0) return null;

  const chunkStart = Math.floor(activeIdx / 2) * 2;
  const chunk = VO_WORDS.slice(chunkStart, chunkStart + 2);
  const firstFrame = Math.round(chunk[0].start * fps);
  const pop = spring({
    frame: Math.max(0, frame - firstFrame),
    fps,
    config: {damping: 15, stiffness: 280, mass: 0.55},
  });
  const scale = interpolate(pop, [0, 1], [0.86, 1]);

  return (
    <div
      style={{
        position: 'absolute',
        top: '79.2%',
        left: 60,
        right: 145, // Respects bottom safe zone & right 12% rail — zero overlap with props (all y <= 1380)!
        display: 'flex',
        justifyContent: 'center',
        gap: 16,
        flexWrap: 'wrap',
        transform: `scale(${scale.toFixed(3)})`,
      }}
    >
      {chunk.map((w, i) => {
        const isKey = keyWordIndices.has(chunkStart + i);
        return (
          <span
            key={`${chunkStart}-${i}`}
            style={{
              fontFamily: captionFont,
              fontSize: 64,
              fontWeight: 800,
              color: isKey ? STYLE.saffron : STYLE.white,
              WebkitTextStroke: `6px ${STYLE.ink}`,
              paintOrder: 'stroke fill',
              textShadow: `5px 5px 0px ${STYLE.ink}`,
            }}
          >
            {w.word}
          </span>
        );
      })}
    </div>
  );
};

export const SetDressTest15s: React.FC<z.infer<typeof SetDressTest15sSchema>> = ({
  useCachedSprites = true,
  enableMotionBlur = false,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const audioData = useAudioData(staticFile(STORYBOARD.voAudio));
  const sec = frame / Math.max(1, fps);

  const beatIdx = Math.max(
    0,
    STORYBOARD.beats.findIndex((b) => sec >= b.startSec && sec < b.endSec),
  );
  const beat = STORYBOARD.beats[beatIdx >= 0 ? beatIdx : STORYBOARD.beats.length - 1];
  const beatStartFrame = Math.round(beat.startSec * fps);
  const beatEndFrame = Math.round(beat.endSec * fps);
  const localFrame = Math.max(0, frame - beatStartFrame);
  const beatFrames = Math.max(1, beatEndFrame - beatStartFrame);

  // Build dynamic LookEvents + prop-triggered Host Reactions across ALL beats!
  const {lookEvents, activeGesture, activeGestureStart, emphasisBoost, keyWordIndices, propPopFrames} =
    React.useMemo(() => {
      const events: LookEvent[] = [{frame: 0, targetX: 0, targetY: 0, label: 'camera'}];
      const keySet = new Set<number>();
      const popFrames: number[] = [];

      for (const b of STORYBOARD.beats) {
        events.push({frame: Math.round(b.startSec * fps), targetX: 0, targetY: 0, label: b.id});
        for (const p of b.props) {
          if (typeof p.at === 'number') keySet.add(p.at);
          const pf = Math.round(resolvePropTimeSec(p) * fps);
          popFrames.push(pf);
          // Host eyes snap toward prop +2 frames @ 30fps (+67ms!)
          const tx = p.pos.x < 540 ? -0.82 : 0.82;
          const ty = p.pos.y < 750 ? -0.26 : 0.14;
          events.push({frame: pf + Math.max(1, Math.round(fps * 0.04)), targetX: tx, targetY: ty, label: p.id});
        }
      }

      // Resolve most recent prop reaction in current beat
      let gesture: GestureName = beat.host.gesture || 'talk';
      let gStart = beatStartFrame;
      let boost = 0;

      for (const p of beat.props) {
        const pf = Math.round(resolvePropTimeSec(p) * fps);
        const dt = frame - pf;
        if (dt >= 0 && dt <= Math.round(fps * 0.85)) {
          const rx = p.reaction;
          if (rx && rx !== 'look') {
            gesture = rx as GestureName;
            gStart = pf;
          }
          boost = Math.max(boost, 1 - dt / Math.max(1, fps * 0.45));
        }
      }

      return {
        lookEvents: events,
        activeGesture: gesture,
        activeGestureStart: gStart,
        emphasisBoost: boost,
        keyWordIndices: keySet,
        propPopFrames: popFrames,
      };
    }, [beat, beatStartFrame, frame, fps]);

  const cam = computeBeatCamera(beat, localFrame, beatFrames, fps);
  const cutSpring = spring({frame: localFrame, fps, config: {damping: 16, stiffness: 260, mass: 0.6}});
  const hostCutScale = interpolate(cutSpring, [0, 1], [0.92, 1]);
  const titleSpring = spring({frame: localFrame, fps, config: {damping: 15, stiffness: 250, mass: 0.65}});

  const HOST_SIZE = 1220;
  const HOST_TOP = Math.round(BACKDROP_GROUND_Y - (430 / 470) * HOST_SIZE);
  const SIDEKICK_SIZE = 340;
  const SIDEKICK_TOP = Math.round(BACKDROP_GROUND_Y - (205 / 230) * SIDEKICK_SIZE);

  const renderPropsByLayer = (layer: 'back' | 'mid' | 'front') =>
    beat.props
      .filter((p) => p.pos.layer === layer)
      .map((p) => {
        const enterFrame = Math.round(resolvePropTimeSec(p) * fps);
        if (frame < enterFrame) return null;
        const sizePx = propSizeToPx(p.id, p.scale ?? 1);
        return (
          <div
            key={`${beat.id}-${p.id}-${enterFrame}`}
            style={{
              position: 'absolute',
              left: p.pos.x - sizePx / 2,
              top: p.pos.y - sizePx / 2,
            }}
          >
            <Prop
              id={p.id}
              sizePx={sizePx}
              enter={p.enter}
              idle={p.idle}
              enterFrame={enterFrame}
              slideFrom={p.pos.x < 540 ? 'left' : 'right'}
            />
          </div>
        );
      });

  const spriteSrc = staticFile(`sprites/backdrops/${beat.backdrop.id}_${beat.backdrop.variant}.png`);

  return (
    <AbsoluteFill style={{backgroundColor: STYLE.ink, overflow: 'hidden'}}>
      {/* Voiceover Audio */}
      <Audio src={staticFile(STORYBOARD.voAudio)} volume={1.0} />

      {/* Subtle pop SFX on every keyword prop entrance */}
      {propPopFrames.map((pf, idx) => (
        <Sequence key={`pop-${idx}-${pf}`} from={pf} durationInFrames={Math.round(fps * 0.28)}>
          <Audio src={staticFile('sfx/pop.wav')} volume={0.42} />
        </Sequence>
      ))}

      {/* CAMERA RIG LAYER */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          transform: `translate(${cam.tx.toFixed(1)}px, ${cam.ty.toFixed(1)}px) scale(${cam.scale.toFixed(4)})`,
          transformOrigin: '50% 56%',
        }}
      >
        {/* BACKDROP PLATE: Pre-rendered 2x PNG sprite with 1.12x overscan so wide/pan moves NEVER show edges! */}
        {useCachedSprites && beat.backdrop.useSprite !== false ? (
          <Img
            src={spriteSrc}
            style={{
              position: 'absolute',
              left: -65,
              top: -115,
              width: 1210,
              height: 2150,
              objectFit: 'cover',
            }}
          />
        ) : (
          <div style={{position: 'absolute', inset: 0, transform: 'scale(1.12)'}}>
            <Backdrop id={beat.backdrop.id} variant={beat.backdrop.variant} panX={cam.tx * 1.4} />
          </div>
        )}

        {/* BACK LAYER: Crowd Extras + Back Props */}
        {beat.extras && <CrowdExtras spec={beat.extras} groundY={BACKDROP_GROUND_Y} />}
        {renderPropsByLayer('back')}

        {/* AMBIENT FX LAYER (60fps lightweight vector particles!) */}
        <AmbientFxLayer effects={beat.ambient} />

        {/* RIGGED ANIMALS */}
        {(beat.animals ?? []).map((an, idx) => {
          const sz = Math.round(195 * (an.scale ?? 1));
          return (
            <div
              key={`${beat.id}-an-${idx}`}
              style={{
                position: 'absolute',
                left: an.x - sz / 2,
                top: an.y - sz / 2,
              }}
            >
              <RiggedAnimal id={an.id} sizePx={sz} action={an.action} flipX={an.flipX} seed={idx + 1} />
            </div>
          );
        })}

        {/* DEADPAN SIDEKICK CRUMB */}
        {beat.sidekick.visible && (
          <div
            style={{
              position: 'absolute',
              left: beat.sidekick.x ?? 795,
              top: SIDEKICK_TOP,
            }}
          >
            <Sidekick mood={beat.sidekick.mood} size={SIDEKICK_SIZE} animate />
          </div>
        )}

        {/* HERO HOST CYRUS (1.00u grounded at y = 1480, live viseme lip-sync + prop reactions!) */}
        <div
          style={{
            position: 'absolute',
            left: '50%',
            top: HOST_TOP,
            transform: 'translateX(-54%)',
          }}
        >
          <HostRobes
            gesture={activeGesture}
            gestureStartFrame={activeGestureStart}
            staticPose={false}
            audioData={audioData}
            audioFrame={frame}
            words={VO_WORDS}
            emphasisWords={Array.from(keyWordIndices).map((i) => VO_WORDS[i]?.word ?? '')}
            speechStartFrame={0}
            emphasisBoost={emphasisBoost}
            lookEvents={lookEvents}
            size={HOST_SIZE}
            popScaleX={localFrame < Math.round(fps * 0.25) ? hostCutScale : 1}
            popScaleY={localFrame < Math.round(fps * 0.25) ? hostCutScale : 1}
            enableMotionBlur={enableMotionBlur}
          />
        </div>

        {/* MID & FRONT STAGE PROPS (strictly in left/right safe columns!) */}
        {renderPropsByLayer('mid')}
        {renderPropsByLayer('front')}
      </div>

      {/* HUD BIG TITLE (~4% from top — clear of all props & host!) */}
      {beat.title && (
        <div
          style={{
            position: 'absolute',
            top: '4.2%',
            left: 40,
            right: 40,
            textAlign: 'center',
            transform: `scale(${titleSpring.toFixed(4)})`,
          }}
        >
          <span
            style={{
              fontFamily: displayFont,
              fontSize: 96,
              color: STYLE.saffron,
              WebkitTextStroke: `7px ${STYLE.ink}`,
              paintOrder: 'stroke fill',
              textShadow: `7px 7px 0px ${STYLE.ink}`,
              letterSpacing: 1.5,
            }}
          >
            {beat.title}
          </span>
        </div>
      )}

      {/* CAPTIONS SAFE ZONE (~79% down — strictly clear of props & ground!) */}
      <CaptionsBar frame={frame} fps={fps} keyWordIndices={keyWordIndices} />

      {/* Crisp subtle 1-frame cut highlight (zero grey washout!) */}
      {localFrame === 0 && beatIdx > 0 && (
        <AbsoluteFill style={{backgroundColor: STYLE.cream, opacity: 0.16, pointerEvents: 'none'}} />
      )}
    </AbsoluteFill>
  );
};
