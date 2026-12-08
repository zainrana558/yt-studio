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
import {z} from 'zod';
import {HostRobes} from '../kit/v2/HostRobes';
import {Sidekick, SidekickMood} from '../kit/v2/Sidekick';
import {STYLE} from '../kit/v2/palette';
import {GestureName} from '../kit/gestures';
import {EmotionPreset, LookEvent, MouthCue, WordTimestamp} from '../kit/face';
import {ArtDirectionStage} from '../kit/ArtDirectionStage';
import {displayFont} from '../kit/fonts';
import {
  bgLayer,
  CameraState,
  computeTransitionPreset,
  fgLayer,
  midLayer,
  TransitionPreset,
} from '../kit/camera';
import {
  NapoleonScene1Hook,
  NapoleonScene2Treaty,
  NapoleonScene3Cages,
  NapoleonScene4Twist,
  NapoleonScene5Charge,
  NapoleonScene6Swarm,
  NapoleonScene7Retreat,
} from '../kit/story/NapoleonScenes';
import voWordsRaw from '../../public/napoleon/vo.json';
import lipsyncRaw from '../../public/napoleon/lipsync.json';
import storyboardRaw from '../../../out/napoleon_rabbits_storyboard.json';

export const NapoleonRabbitsSchema = z.object({
  musicVolume: z.number().min(0).max(1).default(0.34),
  enableBoil: z.boolean().default(true),
});

const VO_WORDS = voWordsRaw as WordTimestamp[];
const LIPSYNC_CUES = (lipsyncRaw as {mouthCues: MouthCue[]}).mouthCues;
export const NAPOLEON_FPS = 60;
export const NAPOLEON_DURATION_SEC = (storyboardRaw as {durationSec: number}).durationSec;
export const NAPOLEON_DURATION_FRAMES = Math.ceil(NAPOLEON_DURATION_SEC * NAPOLEON_FPS);

const HIGHLIGHT_WORDS = new Set([
  '1807', 'napoleon', 'europe', 'battle', 'fluffy', 'rabbits', 'treaties', 'tilsit',
  'rabbit', 'hunt', 'generals', 'berthier', 'hundreds', 'cages', 'hilarious', 'mistake',
  'wild', 'hares', 'tame', 'farm', 'farmers', 'opened', 'dinner', 'charged', 'laughed',
  'hungry', 'bunnies', 'swarmed', 'boots', 'coat', 'emperor', 'swat', 'riding', 'crop',
  'furry', 'stampede', 'retreated', 'carriage', 'flinging', 'windows',
]);

const cleanToken = (w: string) => w.toLowerCase().replace(/[^a-z0-9]/g, '');

type Framing = 'full' | 'waistUp' | 'closeupBust' | 'offscreen';
type CameraMove = 'pushIn' | 'pullOut' | 'panLeft' | 'panRight' | 'hold';

interface Shot {
  id: string;
  sceneKey: string;
  startSec: number;
  endSec: number;
  framing: Framing;
  emotion: EmotionPreset;
  camStartScale: number;
  camEndScale: number;
  camStartX: number;
  camEndX: number;
  camStartY: number;
  camEndY: number;
  whipIn: 'left' | 'right' | 'none';
  transitionIn: TransitionPreset;
  impacts: number[];
  sidekickAction: string;
  sfxCues: {cue: string; offsetSec: number; volume: number}[];
  host: {
    visible: boolean;
    x: number;
    footY: number;
    scale: number;
    flipX: boolean;
    accentGesture?: 'point' | 'count' | 'present';
    accentAtSec?: number;
    accentDurSec?: number;
    glanceAtSec?: number;
    glanceDurSec?: number;
    glanceX?: number;
    glanceY?: number;
  };
  crumb: {
    visible: boolean;
    x: number;
    y: number;
    scale: number;
    baseMood: SidekickMood;
  };
}

function cameraBounds(move: CameraMove) {
  switch (move) {
    case 'pushIn':
      return {s0: 1.0, s1: 1.06, x0: 0, x1: 0, y0: 4, y1: -10};
    case 'pullOut':
      return {s0: 1.06, s1: 1.0, x0: 0, x1: 0, y0: -10, y1: 4};
    case 'panLeft':
      return {s0: 1.03, s1: 1.03, x0: 18, x1: -18, y0: 0, y1: 0};
    case 'panRight':
      return {s0: 1.03, s1: 1.03, x0: -18, x1: 18, y0: 0, y1: 0};
    default:
      return {s0: 1.01, s1: 1.025, x0: 0, x1: 0, y0: 0, y1: 0};
  }
}

const SHOTS: Shot[] = (storyboardRaw as any).beats.map((b: any, idx: number): Shot => {
  const cb = cameraBounds(b.camera_move ?? 'pushIn');
  const sidekickOn = b.sidekick_action && b.sidekick_action !== 'none';
  const sk = b.sidekick ?? {};
  return {
    id: b.id,
    sceneKey: b.sceneKey,
    startSec: b.startSec,
    endSec: b.endSec,
    framing: b.framing,
    emotion: b.emotion,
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
      baseMood: sk.mood ?? 'shocked',
    },
  };
});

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

const CAPTION_CHUNKS: CapChunk[] = (() => {
  const chunks: CapChunk[] = [];
  let cur: CapWord[] = [];
  const flush = () => {
    if (!cur.length) return;
    chunks.push({start: VO_WORDS[cur[0].idx].start, end: VO_WORDS[cur[cur.length - 1].idx].end, words: cur});
    cur = [];
  };
  VO_WORDS.forEach((w, idx) => {
    const t = w.word.trim();
    cur.push({text: t, idx});
    const charLen = cur.map((x) => x.text).join(' ').length;
    if (cur.length >= 3 || charLen >= 20 || /[.,?!;:]$/.test(t)) flush();
  });
  flush();
  return chunks;
})();

const CaptionsBar: React.FC<{frame: number; fps: number}> = ({frame, fps}) => {
  const sec = frame / Math.max(1, fps);
  const chunkObj = CAPTION_CHUNKS.find((c) => sec >= c.start && sec <= c.end + 0.1);
  if (!chunkObj) return null;
  const chunk = chunkObj.words;
  const activeIdx = (
    chunk.find((w) => sec >= VO_WORDS[w.idx].start && sec <= VO_WORDS[w.idx].end + 0.02) ?? chunk[chunk.length - 1]
  ).idx;
  const firstFrame = Math.round(chunkObj.start * fps);
  const pop = spring({frame: Math.max(0, frame - firstFrame), fps, config: {damping: 15, stiffness: 290, mass: 0.52}});
  const scale = interpolate(pop, [0, 1], [0.86, 1]);
  const totalChars = chunk.map((w) => w.text).join(' ').length;
  const fontSize = totalChars > 22 ? 64 : totalChars > 18 ? 72 : 80;

  return (
    <div
      style={{
        position: 'absolute',
        top: '71.5%',
        left: 36,
        right: 36,
        display: 'flex',
        justifyContent: 'center',
        gap: 26,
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
              fontSize,
              letterSpacing: 1,
              color: isNow ? '#FFE600' : isKey ? '#5CFFB0' : '#FFFFFF',
              WebkitTextStroke: `10px ${STYLE.ink}`,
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

const SidekickProp: React.FC<{action: string; size: number; sec: number; startSec: number; onLeft: boolean}> = ({
  action,
  size,
  sec,
  startSec,
  onLeft,
}) => {
  const t = sec - startSec;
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
      <svg
        width={size}
        height={size}
        viewBox="0 0 200 200"
        style={{
          position: 'absolute',
          left: onLeft ? size * 0.55 : -size * 0.45,
          top: size * 0.25,
          transform: onLeft ? 'scaleX(-1)' : undefined,
          pointerEvents: 'none',
        }}
      >
        <path d="M 150 100 L 40 100 M 40 100 L 66 78 M 40 100 L 66 122" stroke={STYLE.ink} strokeWidth={10} strokeLinecap="round" fill="none" />
      </svg>
    );
  }
  return null;
};

const WhipOverlay: React.FC<{localFrame: number; fps: number; dir: 'left' | 'right'}> = ({localFrame, fps, dir}) => {
  const dur = Math.round(fps * 0.13);
  if (localFrame < 0 || localFrame > dur) return null;
  const p = localFrame / Math.max(1, dur);
  const shift = (dir === 'left' ? -1 : 1) * p * 280;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute', inset: 0, pointerEvents: 'none', opacity: (1 - p) * 0.5}}>
      {[320, 620, 920, 1220, 1520].map((y, i) => (
        <line key={y} x1={100 + (i % 2) * 140 + shift} y1={y} x2={980 + (i % 3) * 80 + shift} y2={y} stroke={i % 2 === 0 ? STYLE.cream : STYLE.saffron} strokeWidth={i % 2 === 0 ? 8 : 5} strokeLinecap="round" />
      ))}
    </svg>
  );
};

export const NapoleonRabbitsShort: React.FC<z.infer<typeof NapoleonRabbitsSchema>> = ({
  musicVolume = 0.34,
  enableBoil = true,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const audioData = useAudioData(staticFile('napoleon/vo.wav'));
  const sec = frame / Math.max(1, fps);

  const foundIdx = SHOTS.findIndex((s) => sec >= s.startSec && sec < s.endSec);
  const scene = SHOTS[foundIdx >= 0 ? foundIdx : SHOTS.length - 1];
  const sceneStartFrame = Math.round(scene.startSec * fps);
  const sceneEndFrame = Math.round(scene.endSec * fps);
  const localFrame = Math.max(0, frame - sceneStartFrame);
  const u = Easing.bezier(0.22, 1, 0.36, 1)(Math.max(0, Math.min(1, localFrame / Math.max(1, sceneEndFrame - sceneStartFrame))));

  const globalAudio = React.useMemo(() => {
    const cues: {frame: number; file: string; volume: number; durFrames: number}[] = [];
    const looks: LookEvent[] = [{frame: 0, targetX: 0, targetY: 0, label: 'viewer'}];
    const emphasisWordList = VO_WORDS.filter((w) => HIGHLIGHT_WORDS.has(cleanToken(w.word))).map((w) => w.word);

    for (const s of SHOTS) {
      const sf = Math.round(s.startSec * fps);
      looks.push({frame: sf, targetX: 0, targetY: 0, label: `${s.id}-viewer`});
      for (const c of s.sfxCues) {
        const meta = SFX_META[c.cue] ?? {file: 'sfx/pop.wav', durSec: 0.6};
        cues.push({
          frame: Math.round((s.startSec + c.offsetSec) * fps),
          file: meta.file,
          volume: Math.min(0.48, c.volume * 0.72),
          durFrames: Math.max(12, Math.round(meta.durSec * fps)),
        });
      }
      if (s.host.glanceAtSec !== undefined) {
        looks.push({frame: Math.round(s.host.glanceAtSec * fps), targetX: s.host.glanceX ?? 0.7, targetY: s.host.glanceY ?? -0.25, label: `${s.id}-glance`});
        looks.push({frame: Math.round((s.host.glanceAtSec + (s.host.glanceDurSec ?? 0.9)) * fps), targetX: 0, targetY: 0, label: `${s.id}-return`});
      }
    }
    return {cues, looks, emphasisWordList};
  }, [fps]);

  let camScale = interpolate(u, [0, 1], [scene.camStartScale, scene.camEndScale]);
  let camTx = interpolate(u, [0, 1], [scene.camStartX, scene.camEndX]) + Math.sin(sec * 1.55) * 2.2;
  let camTy = interpolate(u, [0, 1], [scene.camStartY, scene.camEndY]) + Math.cos(sec * 1.2) * 1.6;

  const trans = computeTransitionPreset({
    preset: scene.transitionIn,
    localFrame,
    fps,
    direction: scene.whipIn !== 'none' ? scene.whipIn : 'right',
  });
  camTx += trans.tx;
  camTy += trans.ty;
  camScale *= trans.scale;

  let whiteFlashOp = 0;
  for (const imSec of scene.impacts) {
    const dt = sec - imSec;
    if (dt >= 0 && dt < 0.18) {
      const decay = 1 - dt / 0.18;
      camScale *= 1 + 0.04 * decay;
      if (dt < 0.11) {
        camTx += Math.sin(dt * 155) * 9 * (1 - dt / 0.11);
      }
      if (dt < 0.032) whiteFlashOp = Math.max(whiteFlashOp, 0.26);
    }
  }

  const camState: CameraState = {scale: camScale, translateX: camTx, translateY: camTy};
  const bgParallax = bgLayer(camState, {blurPx: 1.5, overscan: 1.08});
  const midParallax = midLayer(camState, {overscan: 1.04});
  const fgParallax = fgLayer(camState, {blurPx: 2.5});

  const host = scene.host;
  let activeGesture: GestureName = 'talk';
  let activeGestureStart = sceneStartFrame;
  if (host.accentGesture && host.accentAtSec !== undefined && sec >= host.accentAtSec && sec <= host.accentAtSec + (host.accentDurSec ?? 1.1)) {
    activeGesture = host.accentGesture;
    activeGestureStart = Math.round(host.accentAtSec * fps);
  }

  const HOST_BASE = 1220;
  const framing = scene.framing;
  const hostSizePx = Math.round(HOST_BASE * host.scale * (framing === 'waistUp' ? 0.8 : 1));
  const hostLeft = host.x - hostSizePx * 0.5;
  const hostTop =
    framing === 'waistUp'
      ? host.footY - 20 - 0.9038 * hostSizePx
      : framing === 'closeupBust'
        ? host.footY - 0.8929 * hostSizePx
        : host.footY - (430 / 470) * hostSizePx;

  const crumb = scene.crumb;
  const crumbEnter = spring({frame: localFrame, fps, config: {damping: 12, stiffness: 250, mass: 0.58}});
  const crumbOffX = (1 - crumbEnter) * (crumb.x > 540 ? 200 : -200);
  const hopDt = sec - (scene.startSec + 0.25);
  const crumbHopY = hopDt >= 0 && hopDt < 0.42 ? Math.sin((hopDt / 0.42) * Math.PI) * 48 : 0;

  const renderScene = () => {
    switch (scene.sceneKey) {
      case 's1_hook':
        return <NapoleonScene1Hook sec={sec} fps={fps} loopMode={scene.id === 'n24_loop_outro'} />;
      case 's2_treaty':
        return <NapoleonScene2Treaty sec={sec} fps={fps} />;
      case 's3_cages':
        return <NapoleonScene3Cages sec={sec} fps={fps} />;
      case 's4_twist':
        return <NapoleonScene4Twist sec={sec} fps={fps} />;
      case 's5_charge':
        return <NapoleonScene5Charge sec={sec} fps={fps} />;
      case 's6_swarm':
        return <NapoleonScene6Swarm sec={sec} fps={fps} />;
      case 's7_retreat':
        return <NapoleonScene7Retreat sec={sec} fps={fps} />;
      default:
        return <NapoleonScene1Hook sec={sec} fps={fps} />;
    }
  };

  return (
    <ArtDirectionStage
      enableBoil={enableBoil}
      boilScale={2.0}
      grainOpacity={0.07}
      vignetteOpacity={0.22}
      crispOverlay={
        <>
          {scene.whipIn !== 'none' && <WhipOverlay localFrame={localFrame} fps={fps} dir={scene.whipIn} />}
          <CaptionsBar frame={frame} fps={fps} />
          {whiteFlashOp > 0 && <AbsoluteFill style={{backgroundColor: STYLE.white, opacity: whiteFlashOp, pointerEvents: 'none'}} />}
        </>
      }
    >
      <Audio src={staticFile('napoleon/vo.wav')} volume={1.0} />
      <Audio src={staticFile('napoleon/music_bed_ducked.wav')} volume={musicVolume} />
      {globalAudio.cues.map((c, idx) => (
        <Sequence key={`sfx-${idx}-${c.frame}`} from={c.frame} durationInFrames={c.durFrames}>
          <Audio src={staticFile(c.file)} volume={c.volume} />
        </Sequence>
      ))}

      <div style={{position: 'absolute', inset: 0, ...bgParallax, pointerEvents: 'none'}} />
      <div style={{position: 'absolute', inset: 0, ...midParallax, opacity: trans.opacity}}>
        {renderScene()}
        {crumb.visible && (
          <div
            style={{
              position: 'absolute',
              left: crumb.x + crumbOffX,
              top: crumb.y,
              transform: `rotate(${scene.sidekickAction === 'dodge' ? -10 : 0}deg)`,
              transformOrigin: '50% 80%',
            }}
          >
            <Sidekick mood={crumb.baseMood} size={Math.round(310 * crumb.scale)} hopY={crumbHopY} animate />
            <SidekickProp
              action={scene.sidekickAction}
              size={Math.round(310 * crumb.scale)}
              sec={sec}
              startSec={scene.startSec}
              onLeft={crumb.x < 540}
            />
          </div>
        )}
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
              enterFrame={sceneStartFrame}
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
            />
          </div>
        )}
      </div>
      <div style={{position: 'absolute', inset: 0, ...fgParallax, pointerEvents: 'none'}}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
          <path d="M -60 1940 Q 45 1775 170 1940 Z" fill={STYLE.ink} opacity={0.16} />
          <path d="M 1140 1940 Q 1030 1765 910 1940 Z" fill={STYLE.ink} opacity={0.16} />
        </svg>
      </div>
    </ArtDirectionStage>
  );
};
