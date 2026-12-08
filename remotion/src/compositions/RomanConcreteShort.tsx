import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Easing,
  interpolate,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {useAudioData} from '@remotion/media-utils';
import {displayFont} from '../kit/fonts';
import {z} from 'zod';
import {HostRobes} from '../kit/v2/HostRobes';
import {Sidekick, SidekickMood} from '../kit/v2/Sidekick';
import {STYLE} from '../kit/v2/palette';
import {GestureName} from '../kit/gestures';
import {EmotionPreset, LookEvent, MouthCue, WordTimestamp} from '../kit/face';
import {ArtDirectionStage} from '../kit/ArtDirectionStage';
import lipsyncRaw from '../../public/lipsync.json';
import {
  bgLayer,
  CameraState,
  computeTransitionPreset,
  fgLayer,
  midLayer,
  TransitionPreset,
} from '../kit/camera';
import {
  Scene1ACrumble,
  Scene1BRomanArch,
  Scene2Pantheon,
  Scene3WallAndMyth,
  Scene4MitLab,
} from '../kit/story/RomanConcreteScenesA';
import {
  Scene5HotMixing,
  Scene5TrappedCrystals,
  Scene6SelfHealing,
  Scene7LabTimelapse,
  Scene8WaterShield,
} from '../kit/story/RomanConcreteScenesB';
import voWordsRaw from '../../public/vo.json';
import storyboardRaw from '../../../out/storyboard.json';
import timewarpRaw from '../../public/timewarp.json';

export const RomanConcreteShortSchema = z.object({
  useCachedSprites: z.boolean().default(true),
  enableMotionBlur: z.boolean().default(false),
  motionBlurSamples: z.number().int().min(2).max(12).default(6),
  musicVolume: z.number().min(0).max(1).default(0.34),
  enableBoil: z.boolean().default(true),
});

const VO_WORDS = voWordsRaw as WordTimestamp[];
const LIPSYNC_CUES = (lipsyncRaw as {mouthCues: MouthCue[]}).mouthCues;
export const ROMAN_SHORT_FPS = 60;
/**
 * Time warp: storyboard + scene animation timings live on the REFERENCE timeline (54.31s);
 * the final paced VO (Phase 5) is shorter. pairs = [realSec, refSec] anchors from word alignment.
 */
const WARP = timewarpRaw as {pairs: number[][]; durationSec: number};
function warpInterp(t: number, xi: 0 | 1): number {
  const yi = xi === 0 ? 1 : 0;
  const P = WARP.pairs;
  if (t <= P[0][xi]) return P[0][yi];
  for (let i = 1; i < P.length; i++) {
    if (t <= P[i][xi]) {
      const u = (t - P[i - 1][xi]) / Math.max(1e-9, P[i][xi] - P[i - 1][xi]);
      return P[i - 1][yi] + u * (P[i][yi] - P[i - 1][yi]);
    }
  }
  return P[P.length - 1][yi] + (t - P[P.length - 1][xi]);
}
const realToRef = (t: number) => warpInterp(t, 0);
const refToReal = (t: number) => warpInterp(t, 1);
export const ROMAN_SHORT_DURATION_SEC = WARP.durationSec;
export const ROMAN_SHORT_DURATION_FRAMES = Math.ceil(ROMAN_SHORT_DURATION_SEC * ROMAN_SHORT_FPS);

const HIGHLIGHT_WORDS = new Set([
  'bridge',
  'dying',
  'roman',
  'romes',
  'concrete',
  'heals',
  '2000',
  'years',
  'pantheon',
  'dome',
  'zero',
  'steel',
  '125',
  'ad',
  'white',
  'lime',
  'chunks',
  'sloppy',
  'mixing',
  'wrong',
  '2023',
  'mit',
  'superpower',
  'hotmixed',
  'quicklime',
  'volcanic',
  'ash',
  'fire',
  'reactive',
  'crystal',
  'pockets',
  'crack',
  'rain',
  'dissolves',
  'calcium',
  'calcite',
  'crystals',
  'seal',
  'shut',
  'halfmillimeter',
  'healed',
  'two',
  'weeks',
  'water',
  'destroys',
  'shield',
]);

function cleanToken(w: string): string {
  return w.toLowerCase().replace(/[^a-z0-9]/g, '');
}

type EnterDir = 'bottom' | 'left' | 'right' | 'none';
type Framing = 'full' | 'waistUp' | 'closeupBust' | 'offscreen';
type CameraMove = 'pushIn' | 'pullOut' | 'panLeft' | 'panRight' | 'hold';

interface HostStage {
  visible: boolean;
  x: number;
  footY: number;
  scale: number;
  flipX?: boolean;
  accentGesture?: 'point' | 'count' | 'present';
  accentAtSec?: number;
  accentDurSec?: number;
  glanceAtSec?: number;
  glanceDurSec?: number;
  glanceX?: number;
  glanceY?: number;
}

interface CrumbReaction {
  atSec: number;
  mood: SidekickMood;
  hopPx?: number;
  tiltDeg?: number;
}

interface CrumbStage {
  visible: boolean;
  x: number;
  y: number;
  scale?: number;
  enterFrom?: EnterDir;
  enterAtSec?: number;
  baseMood: SidekickMood;
  reactions?: CrumbReaction[];
}

interface Shot {
  id: string;
  sceneKey: string;
  startSec: number;
  endSec: number;
  title?: string;
  isHook?: boolean;
  framing: Framing;
  emotion: EmotionPreset;
  cameraMove: CameraMove;
  camStartScale: number;
  camEndScale: number;
  camStartX: number;
  camEndX: number;
  camStartY: number;
  camEndY: number;
  whipIn: 'left' | 'right' | 'up' | 'none';
  transitionIn: TransitionPreset;
  impacts: number[];
  sidekickAction: string;
  sfxCues: {cue: string; offsetSec: number; volume: number}[];
  host: HostStage;
  crumb: CrumbStage;
}

function cameraBounds(move: CameraMove): {s0: number; s1: number; x0: number; x1: number; y0: number; y1: number} {
  switch (move) {
    case 'pushIn':
      return {s0: 1.0, s1: 1.06, x0: 0, x1: 0, y0: 4, y1: -10};
    case 'pullOut':
      return {s0: 1.06, s1: 1.0, x0: 0, x1: 0, y0: -10, y1: 4};
    case 'panLeft':
      return {s0: 1.03, s1: 1.03, x0: 18, x1: -18, y0: 0, y1: 0};
    case 'panRight':
      return {s0: 1.03, s1: 1.03, x0: -18, x1: 18, y0: 0, y1: 0};
    case 'hold':
    default:
      return {s0: 1.01, s1: 1.025, x0: 0, x1: 0, y0: 0, y1: 0};
  }
}

/** 100% driven by out/storyboard.json — zero hardcoded scene arrays. */
const SHOTS: Shot[] = (storyboardRaw as any).beats.map((b: any, idx: number): Shot => {
  const move: CameraMove = b.camera_move ?? 'pushIn';
  const cb = cameraBounds(move);
  const sidekickOn = b.sidekick_action && b.sidekick_action !== 'none';
  const sk = b.sidekick ?? {};
  const skMood: SidekickMood = sk.mood ?? 'shocked';
  const skReactions: CrumbReaction[] = sidekickOn
    ? [
        {
          atSec: b.startSec + Math.min(0.35, Math.max(0.08, (b.endSec - b.startSec) * 0.25)),
          mood: skMood,
          hopPx: b.sidekick_action === 'dodge' ? 52 : b.sidekick_action === 'goggleReact' ? 46 : 34,
          tiltDeg: b.sidekick_action === 'dodge' ? -14 : 10,
        },
      ]
    : [];

  return {
    id: b.id,
    sceneKey: b.sceneKey,
    startSec: b.startSec,
    endSec: b.endSec,
    title: b.title ?? undefined,
    isHook: !!b.isHook,
    framing: b.framing,
    emotion: b.emotion,
    cameraMove: move,
    camStartScale: cb.s0,
    camEndScale: cb.s1,
    camStartX: cb.x0,
    camEndX: cb.x1,
    camStartY: cb.y0,
    camEndY: cb.y1,
    transitionIn: b.transition_in ?? 'cut',
    whipIn: b.transition_in === 'whipPan' ? (idx % 2 === 0 ? 'right' : 'left') : 'none',
    impacts: Array.isArray(b.impacts) ? b.impacts : [],
    sidekickAction: b.sidekick_action ?? 'none',
    sfxCues: b.sfx_cues ?? [],
    host: {
      visible: b.framing !== 'offscreen',
      x: b.host?.x ?? 205,
      footY: b.host?.footY ?? 1320,
      scale: b.host?.scale ?? 0.6,
      flipX: !!b.host?.flipX,
      accentGesture: b.host?.accentGesture,
      accentAtSec: b.host?.accentAtSec,
      accentDurSec: b.host?.accentDurSec,
      glanceAtSec: b.host?.glanceAtSec,
      glanceDurSec: b.host?.glanceDurSec,
      glanceX: b.host?.glanceX,
      glanceY: b.host?.glanceY,
    },
    crumb: {
      visible: sidekickOn,
      x: sk.x ?? 775,
      y: Math.min(sk.y ?? 1010, 1010),
      scale: sk.scale ?? 0.85,
      enterFrom: (sk.x ?? 775) > 540 ? 'right' : 'left',
      enterAtSec: b.startSec,
      baseMood: skMood,
      reactions: skReactions,
    },
  };
});

/** Phase 5 synthesized local Foley SFX files (remotion/public/sfx/). */
const SFX_META: Record<string, {file: string; durSec: number}> = {
  bass_drop: {file: 'sfx/bass_drop.wav', durSec: 1.3},
  stone_crack: {file: 'sfx/stone_crack.wav', durSec: 0.9},
  fire_roar: {file: 'sfx/fire_roar.wav', durSec: 2.3},
  rain_pour: {file: 'sfx/rain_pour.wav', durSec: 2.6},
  riser: {file: 'sfx/riser.wav', durSec: 2.0},
  whip_whoosh: {file: 'sfx/whip_whoosh.wav', durSec: 0.45},
  crystal_chime: {file: 'sfx/crystal_chime.wav', durSec: 1.5},
};

interface CapWord {
  text: string;
  idx: number;
}
interface CapChunk {
  start: number;
  end: number;
  words: CapWord[];
}

/** Captions: <=3 words per chunk, always space-separated, break on punctuation. */
const CAPTION_CHUNKS: CapChunk[] = (() => {
  const chunks: CapChunk[] = [];
  let cur: CapWord[] = [];
  const flush = () => {
    if (!cur.length) return;
    chunks.push({start: VO_WORDS[cur[0].idx].start, end: VO_WORDS[cur[cur.length - 1].idx].end, words: cur});
    cur = [];
  };
  VO_WORDS.forEach((w, idx) => {
    cur.push({text: w.word.trim(), idx});
    if (cur.length >= 3 || /[.,?!;:]$/.test(w.word.trim())) flush();
  });
  flush();
  return chunks;
})();

const SidekickProp: React.FC<{action: string; size: number; sec: number; startSec: number}> = ({
  action,
  size,
  sec,
  startSec,
}) => {
  const t = sec - startSec;
  if (action === 'umbrella') {
    return (
      <svg width={size} height={size} viewBox="0 0 200 200" style={{position: 'absolute', left: 0, top: -size * 0.42, pointerEvents: 'none'}}>
        <path d="M 20 90 Q 100 -10 180 90 Q 160 76 140 90 Q 120 76 100 90 Q 80 76 60 90 Q 40 76 20 90 Z" fill={STYLE.terracotta} stroke={STYLE.ink} strokeWidth={6} strokeLinejoin="round" />
        <line x1={100} y1={88} x2={100} y2={170} stroke={STYLE.ink} strokeWidth={6} strokeLinecap="round" />
      </svg>
    );
  }
  if (action === 'goggleReact') {
    const p = Math.min(1, Math.max(0, t / 0.2));
    return (
      <svg width={size} height={size} viewBox="0 0 200 200" style={{position: 'absolute', left: 0, top: -size * 0.02, opacity: p, pointerEvents: 'none'}}>
        <circle cx={72} cy={72} r={22} fill="#B9EEFF" stroke={STYLE.ink} strokeWidth={6} />
        <circle cx={128} cy={72} r={22} fill="#B9EEFF" stroke={STYLE.ink} strokeWidth={6} />
        <line x1={94} y1={72} x2={106} y2={72} stroke={STYLE.ink} strokeWidth={6} />
      </svg>
    );
  }
  if (action === 'point') {
    return (
      <svg width={size} height={size} viewBox="0 0 200 200" style={{position: 'absolute', left: -size * 0.45, top: size * 0.25, pointerEvents: 'none'}}>
        <path d="M 150 100 L 40 100 M 40 100 L 66 78 M 40 100 L 66 122" stroke={STYLE.ink} strokeWidth={10} strokeLinecap="round" fill="none" />
      </svg>
    );
  }
  return null;
};

function easeCamera(x: number): number {
  const c = Math.max(0, Math.min(1, x));
  return Easing.bezier(0.22, 1, 0.36, 1)(c);
}

const WhipOverlay: React.FC<{localFrame: number; fps: number; dir: 'left' | 'right' | 'up'}> = ({
  localFrame,
  fps,
  dir,
}) => {
  const dur = Math.round(fps * 0.13);
  if (localFrame < 0 || localFrame > dur) return null;
  const p = localFrame / Math.max(1, dur);
  const op = (1 - p) * 0.52;
  const shift = (dir === 'left' ? -1 : 1) * p * 280;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute', inset: 0, pointerEvents: 'none', opacity: op}}>
      {[280, 520, 780, 1060, 1340, 1580].map((y, i) => (
        <line
          key={y}
          x1={100 + (i % 2) * 140 + shift}
          y1={y}
          x2={980 + (i % 3) * 80 + shift}
          y2={y}
          stroke={i % 2 === 0 ? STYLE.cream : STYLE.saffron}
          strokeWidth={i % 2 === 0 ? 8 : 5}
          strokeLinecap="round"
        />
      ))}
    </svg>
  );
};

const CaptionsBar: React.FC<{frame: number; fps: number}> = ({frame, fps}) => {
  const sec = frame / Math.max(1, fps);
  const chunkObj = CAPTION_CHUNKS.find((c) => sec >= c.start && sec <= c.end + 0.1);
  if (!chunkObj) return null;
  const chunk = chunkObj.words;
  const activeIdx = (
    chunk.find((w) => sec >= VO_WORDS[w.idx].start && sec <= VO_WORDS[w.idx].end + 0.02) ?? chunk[chunk.length - 1]
  ).idx;
  const firstFrame = Math.round(chunkObj.start * fps);
  const pop = spring({
    frame: Math.max(0, frame - firstFrame),
    fps,
    config: {damping: 15, stiffness: 290, mass: 0.52},
  });
  const scale = interpolate(pop, [0, 1], [0.86, 1]);

  return (
    <div
      style={{
        position: 'absolute',
        top: '71.5%',
        left: 40,
        right: 40,
        display: 'flex',
        justifyContent: 'center',
        gap: 30,
        flexWrap: 'nowrap',
        whiteSpace: 'nowrap',
        transform: `scale(${scale.toFixed(3)})`,
      }}
    >
      {chunk.map((w, i) => {
        const isKey = HIGHLIGHT_WORDS.has(cleanToken(w.text));
        const isNow = w.idx === activeIdx;
        return (
          <span
            key={`${w.idx}-${i}`}
            style={{
              fontFamily: displayFont,
              fontSize: 80,
              letterSpacing: 1,
              color: isNow ? '#FFE600' : isKey ? '#5CFFB0' : '#FFFFFF',
              WebkitTextStroke: `11px ${STYLE.ink}`,
              paintOrder: 'stroke fill',
              textShadow: '0px 6px 10px rgba(0,0,0,0.45)',
              transform: isNow ? 'translateY(-3px) scale(1.04)' : 'none',
              display: 'inline-block',
            }}
          >
            {w.text}
          </span>
        );
      })}
    </div>
  );
};

export const RomanConcreteShort: React.FC<z.infer<typeof RomanConcreteShortSchema>> = ({
  enableMotionBlur = false,
  motionBlurSamples = 6,
  musicVolume = 0.34,
  enableBoil = true,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const audioData = useAudioData(staticFile('vo.wav'));
  const realSec = frame / Math.max(1, fps);
  const sec = realToRef(realSec); // reference timeline for storyboard/scene animation
  const refFrame = Math.round(sec * fps);

  const foundIdx = SHOTS.findIndex((s) => sec >= s.startSec && sec < s.endSec);
  const sceneIdx = foundIdx >= 0 ? foundIdx : SHOTS.length - 1;
  const scene = SHOTS[sceneIdx];

  const sceneStartFrame = Math.round(scene.startSec * fps);
  const sceneEndFrame = Math.round(scene.endSec * fps);
  const sceneStartReal = Math.round(refToReal(scene.startSec) * fps);
  const localFrame = Math.max(0, refFrame - sceneStartFrame);
  const sceneFrames = Math.max(1, sceneEndFrame - sceneStartFrame);
  const u = easeCamera(localFrame / sceneFrames);

  // Build global SFX + Natural Speaker Eye-Contact LookEvents (eyes at viewer 0,0 -> brief glance -> back to viewer!)
  const globalAudio = React.useMemo(() => {
    const impacts: number[] = [];
    const whooshes: number[] = [];
    const pops: number[] = [];
    const cues: {frame: number; file: string; volume: number; durFrames: number}[] = [];
    const looks: LookEvent[] = [{frame: 0, targetX: 0, targetY: 0, label: 'viewer'}];
    const emphasisWordList: string[] = [];

    for (const w of VO_WORDS) {
      if (HIGHLIGHT_WORDS.has(cleanToken(w.word))) {
        emphasisWordList.push(w.word);
      }
    }

    for (const s of SHOTS) {
      const sf = Math.round(refToReal(s.startSec) * fps);
      for (const c of s.sfxCues) {
        const meta = SFX_META[c.cue] ?? {file: 'sfx/pop.wav', durSec: 0.6};
        cues.push({
          frame: Math.round(refToReal(s.startSec + c.offsetSec) * fps),
          file: meta.file,
          volume: Math.min(0.48, c.volume * 0.72),
          durFrames: Math.max(12, Math.round(meta.durSec * fps)),
        });
      }
      // Speaker makes direct eye contact with viewer at scene start
      looks.push({frame: sf, targetX: 0, targetY: 0, label: `${s.id}-viewer`});
      // Brief natural glance toward the subject being explained, then smoothly returns eye contact to viewer!
      if (s.host.glanceAtSec !== undefined) {
        looks.push({
          frame: Math.round(refToReal(s.host.glanceAtSec) * fps),
          targetX: s.host.glanceX ?? 0.7,
          targetY: s.host.glanceY ?? -0.25,
          label: `${s.id}-glance`,
        });
        looks.push({
          frame: Math.round(refToReal(s.host.glanceAtSec + (s.host.glanceDurSec ?? 0.9)) * fps),
          targetX: 0,
          targetY: 0,
          label: `${s.id}-return`,
        });
      }
    }

    return {impacts, whooshes, pops, cues, looks, emphasisWordList};
  }, [fps]);

  // Smooth Eased Camera + Motivated Transition Preset (whipPan / zoomPush / matchCut) + Crisp Impact Punch
  let camScale = interpolate(u, [0, 1], [scene.camStartScale, scene.camEndScale]);
  let camTx = interpolate(u, [0, 1], [scene.camStartX ?? 0, scene.camEndX ?? 0]);
  let camTy = interpolate(u, [0, 1], [scene.camStartY ?? 0, scene.camEndY ?? 0]);

  const activeTransitionPreset: TransitionPreset =
    scene.transitionIn ??
    (scene.whipIn && scene.whipIn !== 'none'
      ? 'whipPan'
      : scene.id === 's5b_crystals'
        ? 'zoomPush'
        : scene.id === 's8b_loop_outro'
          ? 'matchCut'
          : 'cut');

  const trans = computeTransitionPreset({
    preset: activeTransitionPreset,
    localFrame,
    fps,
    direction: scene.whipIn && scene.whipIn !== 'none' ? scene.whipIn : 'right',
  });
  camTx += trans.tx;
  camTy += trans.ty;
  camScale *= trans.scale;

  let whiteFlashOp = 0;
  for (const imSec of scene.impacts ?? []) {
    const dt = sec - imSec;
    if (dt >= 0 && dt < 0.2) {
      const decay = 1 - dt / 0.2;
      camScale *= 1 + 0.042 * decay;
      if (dt < 0.12) {
        const sd = 1 - dt / 0.12;
        camTx += Math.sin(dt * 155) * 10 * sd;
        camTy += Math.cos(dt * 180) * 6 * sd;
      }
      if (dt < 0.036) {
        whiteFlashOp = Math.max(whiteFlashOp, dt < 0.018 ? 0.32 : 0.14);
      }
    }
  }

  // Gentle organic camera breathing
  camTx += Math.sin(sec * 1.55) * 2.4;
  camTy += Math.cos(sec * 1.2) * 1.8;

  const camState: CameraState = {scale: camScale, translateX: camTx, translateY: camTy};
  const bgParallax = bgLayer(camState, {blurPx: 1.5, overscan: 1.08});
  const midParallax = midLayer(camState, {overscan: 1.04});
  const fgParallax = fgLayer(camState, {blurPx: 2.5});

  // EXPRESSIVE STORYBOARD-DRIVEN HOST CYRUS (framing, emotion & accents driven by storyboard.json)
  const host = scene.host;
  let activeGesture: GestureName = 'talk';
  let activeGestureStart = sceneStartReal;
  if (
    host.accentGesture &&
    host.accentAtSec !== undefined &&
    sec >= host.accentAtSec &&
    sec <= host.accentAtSec + (host.accentDurSec ?? 1.1)
  ) {
    activeGesture = host.accentGesture;
    activeGestureStart = Math.round(refToReal(host.accentAtSec) * fps);
  }

  const HOST_BASE = 1220;
  const framing = scene.framing;
  // Zoomed framings use a tighter viewBox, so anchor the visible bottom edge instead of the feet.
  const hostSizePx = Math.round(HOST_BASE * host.scale * (framing === 'waistUp' ? 0.8 : 1));
  const hostLeft = host.x - hostSizePx * 0.5;
  const hostTop =
    framing === 'waistUp'
      ? host.footY - 20 - 0.9038 * hostSizePx
      : framing === 'closeupBust'
        ? host.footY - 0.8929 * hostSizePx
        : host.footY - (430 / 470) * hostSizePx;

  // EXPRESSIVE REACTIVE SIDEKICK CRUMB (Handles all comic hops, double-takes, shocks, smirks & laughs!)
  const crumb = scene.crumb;
  const crumbEnterSec = crumb.enterAtSec ?? scene.startSec;
  const showCrumb = crumb.visible && sec >= crumbEnterSec;
  const crumbEnterSpring = spring({
    frame: Math.max(0, Math.round((sec - crumbEnterSec) * fps)),
    fps,
    config: {damping: 12, stiffness: 250, mass: 0.58},
  });
  let crumbOffX = 0;
  let crumbOffY = 0;
  if (crumb.enterFrom === 'bottom') crumbOffY = (1 - crumbEnterSpring) * 220;
  else if (crumb.enterFrom === 'right') crumbOffX = (1 - crumbEnterSpring) * 200;
  else if (crumb.enterFrom === 'left') crumbOffX = -(1 - crumbEnterSpring) * 200;

  let crumbMood: SidekickMood = crumb.baseMood;
  let crumbHopY = 0;
  let crumbTiltDeg = 0;
  for (const rx of crumb.reactions ?? []) {
    if (sec >= rx.atSec) {
      crumbMood = rx.mood;
      const dt = sec - rx.atSec;
      if (dt < 0.42) {
        // Snappy parabolic comic reaction hop!
        const uHop = dt / 0.42;
        crumbHopY = -Math.sin(uHop * Math.PI) * (rx.hopPx ?? 42);
      }
      if (dt < 0.65) {
        const tiltEnv = Math.sin(Math.min(1, dt / 0.65) * Math.PI);
        crumbTiltDeg = (rx.tiltDeg ?? 0) * tiltEnv;
      }
    }
  }

  const titleSpring = spring({
    frame: localFrame,
    fps,
    config: scene.isHook
      ? {damping: 11, stiffness: 280, mass: 0.56}
      : {damping: 14, stiffness: 260, mass: 0.6},
  });

  const renderStoryVisual = () => {
    switch (scene.sceneKey) {
      case 's1a_crumble':
        return <Scene1ACrumble sec={sec} fps={fps} frame={refFrame} />;
      case 's1b_roman_arch':
        return <Scene1BRomanArch sec={sec} fps={fps} />;
      case 's2_pantheon':
        return <Scene2Pantheon sec={sec} fps={fps} />;
      case 's3_wall_myth':
        return <Scene3WallAndMyth sec={sec} fps={fps} />;
      case 's4_mit_lab':
        return <Scene4MitLab sec={sec} fps={fps} />;
      case 's5a_hot_mixing':
        return <Scene5HotMixing sec={sec} fps={fps} />;
      case 's5b_crystals':
        return <Scene5TrappedCrystals sec={sec} fps={fps} />;
      case 's6_self_healing':
        return <Scene6SelfHealing sec={sec} fps={fps} />;
      case 's7_lab_timelapse':
        return <Scene7LabTimelapse sec={sec} fps={fps} />;
      case 's8_water_shield':
        return <Scene8WaterShield sec={sec} fps={fps} />;
      case 's8b_loop_outro':
        return <Scene1ACrumble sec={sec} fps={fps} frame={refFrame} introMode />;
      default:
        return <Scene1ACrumble sec={sec} fps={fps} frame={refFrame} />;
    }
  };

  const crispOverlayNode = (
    <>
      {/* DIRECTIONAL WHIP SPEED STREAKS */}
      {scene.whipIn && scene.whipIn !== 'none' && (
        <WhipOverlay localFrame={localFrame} fps={fps} dir={scene.whipIn} />
      )}

      {/* ON-SCREEN HOOK / CHAPTER TITLE (Razor-sharp outside boiled-line filter!) */}
      {scene.title && (
        <div
          style={{
            position: 'absolute',
            top: scene.isHook ? '4.8%' : '4.4%',
            left: 36,
            right: 36,
            textAlign: 'center',
            transform: `scale(${titleSpring.toFixed(4)})`,
          }}
        >
          <span
            style={{
              fontFamily: displayFont,
              fontSize: scene.isHook ? 96 : 94,
              color: STYLE.saffron,
              WebkitTextStroke: `${scene.isHook ? 8 : 7}px ${STYLE.ink}`,
              paintOrder: 'stroke fill',
              textShadow: `${scene.isHook ? 8 : 7}px ${scene.isHook ? 8 : 7}px 0px ${STYLE.ink}`,
              letterSpacing: 1.5,
            }}
          >
            {scene.title}
          </span>
        </div>
      )}

      {/* BOLD WORD-SYNCED CAPTIONS (Opted out of boiled-line filter!) */}
      <CaptionsBar frame={frame} fps={fps} />

      {/* CRISP IMPACT WHITE FLASH */}
      {whiteFlashOp > 0 && (
        <AbsoluteFill style={{backgroundColor: STYLE.white, opacity: whiteFlashOp, pointerEvents: 'none'}} />
      )}
    </>
  );

  return (
    <ArtDirectionStage
      enableBoil={enableBoil}
      boilScale={2.0}
      grainOpacity={0.07}
      vignetteOpacity={0.22}
      crispOverlay={crispOverlayNode}
    >
      {/* NATURAL STORYTELLER VOICEOVER */}
      <Audio src={staticFile('vo.wav')} volume={1.0} />

      {/* SEAMLESS BACKGROUND MUSIC BED (~-21.5 dB under VO) */}
      <Audio src={staticFile('music_bed_ducked.wav')} volume={musicVolume} />

      {/* SYNCED IMPACT SFX */}
      {globalAudio.cues.map((c, idx) => (
        <Sequence key={`sfx-${idx}-${c.frame}`} from={c.frame} durationInFrames={c.durFrames}>
          <Audio src={staticFile(c.file)} volume={c.volume} />
        </Sequence>
      ))}

      {/* PLANE 1 (FAR BG): 0.3x parallax atmospheric depth wash + 1.5px DOF blur */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          ...bgParallax,
          pointerEvents: 'none',
        }}
      >
        <div
          style={{
            position: 'absolute',
            inset: -40,
            background:
              'radial-gradient(circle at 50% 24%, rgba(255, 244, 228, 0.22) 0%, rgba(34, 27, 36, 0) 65%)',
          }}
        />
      </div>

      {/* PLANE 2 (MIDGROUND ACTION): 1.0x main stage + grounded Cyrus & Crumb */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          ...midParallax,
          opacity: trans.opacity,
        }}
      >
        {/* LIVING STORY WORLD */}
        {renderStoryVisual()}

        {/* EXPRESSIVE REACTIVE SIDEKICK CRUMB (floor shadow stays grounded via hopY!) */}
        {showCrumb && (
          <div
            style={{
              position: 'absolute',
              left: crumb.x + crumbOffX,
              top: crumb.y + crumbOffY,
              transform: `rotate(${(crumbTiltDeg + (scene.sidekickAction === 'dodge' ? -10 : 0)).toFixed(1)}deg)`,
              transformOrigin: '50% 80%',
            }}
          >
            <Sidekick
              mood={crumbMood}
              size={Math.round(310 * (crumb.scale ?? 0.86))}
              hopY={Math.abs(crumbHopY)}
              animate
            />
            <SidekickProp
              action={scene.sidekickAction}
              size={Math.round(310 * (crumb.scale ?? 0.86))}
              sec={sec}
              startSec={scene.startSec}
            />
          </div>
        )}

        {/* EXPRESSIVE STORYBOARD-DRIVEN HOST CYRUS */}
        {host.visible && (
          <div
            style={{
              position: 'absolute',
              left: hostLeft,
              top: hostTop,
              transform: host.flipX ? 'scaleX(-1)' : undefined,
              transformOrigin: '50% 72%',
            }}
          >
            <HostRobes
              gesture={activeGesture}
              gestureStartFrame={activeGestureStart}
              enterFrame={sceneStartReal}
              staticPose={false}
              framing={framing}
              emotion={scene.emotion}
              lipsyncCues={LIPSYNC_CUES}
              audioData={audioData}
              audioFrame={frame}
              words={VO_WORDS}
              emphasisWords={globalAudio.emphasisWordList}
              speechStartFrame={0}
              emphasisBoost={0.22}
              lookEvents={globalAudio.looks}
              size={hostSizePx}
              enableMotionBlur={enableMotionBlur}
              motionBlurSamples={motionBlurSamples}
            />
          </div>
        )}
      </div>

      {/* PLANE 3 (NEAR FG FRAMING): 1.35x parallax shallow-DOF foreground framing silhouettes + bokeh motes */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          ...fgParallax,
          pointerEvents: 'none',
        }}
      >
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
          {/* Subtle out-of-focus foreground framing vignette shapes at bottom corners */}
          <path d="M -60 1940 Q 45 1775 170 1940 Z" fill={STYLE.ink} opacity={0.18} />
          <path d="M 1140 1940 Q 1030 1765 910 1940 Z" fill={STYLE.ink} opacity={0.18} />
          {/* Gentle out-of-focus foreground floating sunlit dust motes */}
          <circle
            cx={(180 + sec * 38) % 1080}
            cy={340 + Math.sin(sec * 1.4) * 35}
            r={9}
            fill={STYLE.cream}
            opacity={0.22}
          />
          <circle
            cx={(820 - sec * 28 + 1080) % 1080}
            cy={1120 + Math.cos(sec * 1.1) * 42}
            r={12}
            fill={STYLE.saffron}
            opacity={0.18}
          />
        </svg>
      </div>
    </ArtDirectionStage>
  );
};
