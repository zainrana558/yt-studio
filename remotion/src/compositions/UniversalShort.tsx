import React from 'react';
import {
  AbsoluteFill,
  Audio,
  CalculateMetadataFunction,
  Easing,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {z} from 'zod';
import {ArtDirectionStage} from '../kit/ArtDirectionStage';
import {ThemeProvider, useStudioTheme} from '../kit/ThemeContext';
import {LayeredBackdrop} from '../kit/LayeredBackdrop';
import {CameraState, computeTransitionPreset} from '../kit/camera';
import {MainCharacter, RhubarbViseme} from '../kit/v2/MainCharacter';
import {CastCharacterSpec} from '../kit/v2/CastRig';
import {MouthCue, WordTimestamp} from '../kit/face';
import {displayFont} from '../kit/fonts';
import {
  ARCHETYPE_REGISTRY,
  EpisodeDirection,
  MotionProfileId,
  UniversalShot,
  UniversalStoryboard,
} from '../kit/archetypes';

export const UniversalShortSchema = z.object({
  episodeSlug: z.string().default('phase4-fixture'),
  debugCaptionPass: z.boolean().default(false),
  /** Populated automatically by calculateMetadata from public/episodes/<slug>/ */
  loadedData: z.any().optional(),
});

export type UniversalShortProps = z.infer<typeof UniversalShortSchema>;

export interface LoadedEpisodeBundle {
  direction: EpisodeDirection;
  cast: {supporting_cast: CastCharacterSpec[]};
  storyboard: UniversalStoryboard;
  voWords: WordTimestamp[];
  lipsyncCues: MouthCue[];
  hasMasterAudio: boolean;
}

export interface LayoutBox {
  x: number;
  y: number;
  w: number;
  h: number;
}

export interface ShotLayoutTelemetry {
  shotId: string;
  archetype: string;
  framing: string;
  host: LayoutBox | null;
  supporting_cast: LayoutBox[];
  headline: LayoutBox | null;
  captions: LayoutBox;
}

/** Deterministic bounding-box telemetry matching UniversalShort safe-lane layout. */
export function computeLayoutTelemetry(
  storyboard: UniversalStoryboard,
  direction: EpisodeDirection,
): ShotLayoutTelemetry[] {
  return storyboard.beats.map((shot) => {
    const hasHeadline =
      shot.archetype !== 'ReactionPunchlineScene' &&
      Boolean(shot.params?.headline || shot.params?.stampText || shot.params?.heading);

    const headline: LayoutBox | null = hasHeadline ? {x: 120, y: 86, w: 840, h: 110} : null;
    const captions: LayoutBox = {x: 48, y: 1344, w: 984, h: 96}; // y = 70%..75%

    let host: LayoutBox | null = null;
    if (shot.archetype === 'ReactionPunchlineScene') {
      host = {x: 165, y: 560, w: 750, h: 543}; // clears y=1344 cleanly!
    } else if (shot.archetype === 'CharacterConfrontationScene') {
      if (shot.framing !== 'offscreen' && direction.hostMode !== 'off') {
        host = {x: 35, y: 920, w: 360, h: 400}; // bottom 1320 < 1344
      }
    } else if (shot.framing !== 'offscreen' && direction.hostMode !== 'off') {
      if (shot.framing === 'closeupBust') {
        host = {x: 190, y: 740, w: 700, h: 506}; // bottom 1246 < 1344
      } else if (shot.framing === 'waistUp') {
        host = {x: 40, y: 980, w: 380, h: 288}; // bottom 1268 < 1344
      } else {
        host = {x: 40, y: 930, w: 350, h: 386}; // bottom 1316 < 1344
      }
    }

    const supporting_cast: LayoutBox[] = [];
    if (shot.archetype === 'CharacterConfrontationScene' && (shot.castIds?.length ?? 0) > 0) {
      supporting_cast.push({x: 695, y: 930, w: 350, h: 390});
    }

    return {
      shotId: shot.id,
      archetype: shot.archetype,
      framing: shot.framing,
      host,
      supporting_cast,
      headline,
      captions,
    };
  });
}

async function fetchJsonOrFallback<T>(url: string, fallback: T): Promise<T> {
  try {
    const res = await fetch(url);
    if (!res.ok) return fallback;
    return (await res.json()) as T;
  } catch {
    return fallback;
  }
}

async function checkExists(url: string): Promise<boolean> {
  try {
    const res = await fetch(url, {method: 'HEAD'});
    return res.ok;
  } catch {
    return false;
  }
}

export const calculateUniversalShortMetadata: CalculateMetadataFunction<UniversalShortProps> = async ({
  props,
}) => {
  const base = `episodes/${props.episodeSlug}`;
  const direction = await fetchJsonOrFallback<EpisodeDirection>(staticFile(`${base}/direction.json`), {
    episodeSlug: props.episodeSlug,
    title: props.episodeSlug,
    genre: 'history',
    theme: 'archival_history',
    motionProfile: 'snappy_comic',
    hostMode: 'cameo',
    costumeSkin: 'archival_vest',
    enableBoil: false,
    thumbnail: {
      variantA: {hookText: 'UNTOLD FACT'},
      variantB: {hookText: 'REAL STORY'},
      variantC: {hookText: 'WHAT HAPPENED?'},
    },
  });
  const cast = await fetchJsonOrFallback<{supporting_cast: CastCharacterSpec[]}>(
    staticFile(`${base}/cast.json`),
    {supporting_cast: []},
  );
  const storyboard = await fetchJsonOrFallback<UniversalStoryboard>(staticFile(`${base}/storyboard.json`), {
    id: props.episodeSlug,
    title: direction.title,
    fps: 30,
    width: 1080,
    height: 1920,
    durationSec: 31.5,
    beats: [],
  });
  const voWords = await fetchJsonOrFallback<WordTimestamp[]>(staticFile(`${base}/build/vo.json`), []);
  const lipsyncRaw = await fetchJsonOrFallback<{mouthCues?: MouthCue[]}>(
    staticFile(`${base}/build/lipsync.json`),
    {mouthCues: []},
  );
  const hasMasterAudio = await checkExists(staticFile(`${base}/build/master_audio.wav`));

  const fps = storyboard.fps || 30;
  // Universal Output Spec: strictly 30-60s (never under 30s)
  const clampedDurSec = Math.max(30, Math.min(60, storyboard.durationSec || 30));

  return {
    fps,
    width: 1080,
    height: 1920,
    durationInFrames: Math.ceil(clampedDurSec * fps),
    props: {
      ...props,
      loadedData: {
        direction,
        cast,
        storyboard,
        voWords,
        lipsyncCues: lipsyncRaw.mouthCues ?? [],
        hasMasterAudio,
      } satisfies LoadedEpisodeBundle,
    },
  };
};

function motionProfileFrame(frame: number, fps: number, profile: MotionProfileId): number {
  if (profile === 'stopmotion_12fps') {
    const step = Math.max(1, Math.round(fps / 12));
    return Math.floor(frame / step) * step;
  }
  return frame;
}

function cameraBounds(move: UniversalShot['camera_move'], profile: MotionProfileId) {
  const amp = profile === 'weighted_documentary' ? 0.65 : profile === 'precision_mechanical' ? 0.8 : 1.0;
  switch (move) {
    case 'pushIn':
      return {s0: 1.0, s1: 1.0 + 0.06 * amp, x0: 0, x1: 0, y0: 4 * amp, y1: -8 * amp};
    case 'pullOut':
      return {s0: 1.0 + 0.06 * amp, s1: 1.0, x0: 0, x1: 0, y0: -8 * amp, y1: 4 * amp};
    case 'panLeft':
      return {s0: 1.03, s1: 1.03, x0: 16 * amp, x1: -16 * amp, y0: 0, y1: 0};
    case 'panRight':
      return {s0: 1.03, s1: 1.03, x0: -16 * amp, x1: 16 * amp, y0: 0, y1: 0};
    default:
      return {s0: 1.01, s1: 1.02, x0: 0, x1: 0, y0: 0, y1: 0};
  }
}

interface CapChunk {
  start: number;
  end: number;
  words: {text: string; idx: number}[];
}

function buildChunks(words: WordTimestamp[]): CapChunk[] {
  const chunks: CapChunk[] = [];
  let cur: {text: string; idx: number}[] = [];
  const flush = () => {
    if (!cur.length) return;
    chunks.push({start: words[cur[0].idx].start, end: words[cur[cur.length - 1].idx].end, words: cur});
    cur = [];
  };
  words.forEach((w, idx) => {
    const t = w.word.trim();
    cur.push({text: t, idx});
    const len = cur.map((x) => x.text).join(' ').length;
    if (cur.length >= 3 || len >= 20 || /[.,?!;:]$/.test(t)) flush();
  });
  flush();
  return chunks;
}

const SafeZoneCaptions: React.FC<{
  words: WordTimestamp[];
  frame: number;
  fps: number;
  isTwist: boolean;
  debugCaptionPass: boolean;
}> = ({words, frame, fps, isTwist, debugCaptionPass}) => {
  const theme = useStudioTheme();
  const chunks = React.useMemo(() => buildChunks(words), [words]);
  const sec = frame / Math.max(1, fps);
  const chunkObj = chunks.find((c) => sec >= c.start && sec <= c.end + 0.12);
  if (!chunkObj) return null;

  const activeIdx = (
    chunkObj.words.find((w) => sec >= words[w.idx].start && sec <= words[w.idx].end + 0.04) ??
    chunkObj.words[chunkObj.words.length - 1]
  ).idx;
  const pop = spring({
    frame: Math.max(0, frame - Math.round(chunkObj.start * fps)),
    fps,
    config: {damping: 15, stiffness: 280, mass: 0.55},
  });
  const totalChars = chunkObj.words.map((w) => w.text).join(' ').length;
  const fontSize = totalChars > 22 ? 64 : totalChars > 18 ? 72 : 78;
  // Single locked active highlight (#FFE600) + reserved twist accent (#FF5252)
  const activeColor = isTwist ? '#FF5252' : '#FFE600';

  return (
    <div
      style={{
        position: 'absolute',
        top: '71.5%', // Strictly inside y = 70%..75% safe zone (1344..1440)
        left: 44,
        right: 44,
        display: 'flex',
        justifyContent: 'center',
        gap: 24,
        whiteSpace: 'nowrap',
        transform: debugCaptionPass ? undefined : `scale(${interpolate(pop, [0, 1], [0.88, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}).toFixed(3)})`,
      }}
    >
      {chunkObj.words.map((w, i) => {
        const isNow = w.idx === activeIdx;
        return (
          <span
            key={`${w.idx}-${i}`}
            style={
              debugCaptionPass
                ? {
                    fontFamily: displayFont,
                    fontSize,
                    color: '#FFFFFF',
                  }
                : {
                    fontFamily: displayFont,
                    fontSize,
                    letterSpacing: 1,
                    color: isNow ? activeColor : '#FFFFFF',
                    WebkitTextStroke: `10px ${theme.ink}`,
                    paintOrder: 'stroke fill',
                    textShadow: '0px 6px 10px rgba(0,0,0,0.45)',
                    transform: isNow ? 'translateY(-3px) scale(1.04)' : 'none',
                    display: 'inline-block',
                  }
            }
          >
            {w.text}
          </span>
        );
      })}
    </div>
  );
};

const UniversalShortInner: React.FC<{bundle: LoadedEpisodeBundle; debugCaptionPass: boolean}> = ({
  bundle,
  debugCaptionPass,
}) => {
  const rawFrame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const theme = useStudioTheme();
  const {direction, cast, storyboard, voWords, lipsyncCues, hasMasterAudio} = bundle;

  const frame = motionProfileFrame(rawFrame, fps, direction.motionProfile);
  const sec = frame / Math.max(1, fps);

  const beats = storyboard.beats;
  const foundIdx = beats.findIndex((b) => sec >= b.startSec && sec < b.endSec);
  const shot = beats[foundIdx >= 0 ? foundIdx : Math.max(0, beats.length - 1)];

  if (!shot) return <AbsoluteFill style={{backgroundColor: theme.ink}} />;

  // Debug OCR Caption Pass: pure white text on solid black background, zero stroke/shadow
  if (debugCaptionPass) {
    return (
      <AbsoluteFill style={{backgroundColor: '#000000'}}>
        <SafeZoneCaptions
          words={voWords}
          frame={rawFrame}
          fps={fps}
          isTwist={shot.beat_type === 'twist'}
          debugCaptionPass
        />
      </AbsoluteFill>
    );
  }

  const shotStartF = Math.round(shot.startSec * fps);
  const shotEndF = Math.round(shot.endSec * fps);
  const localFrame = Math.max(0, frame - shotStartF);
  const durationFrames = Math.max(1, shotEndF - shotStartF);
  const u = Easing.bezier(0.22, 1, 0.36, 1)(
    interpolate(localFrame, [0, durationFrames], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}),
  );

  const cb = cameraBounds(shot.camera_move, direction.motionProfile);
  const trans = computeTransitionPreset({
    preset: shot.transition_in,
    localFrame,
    fps,
    direction: foundIdx % 2 === 0 ? 'right' : 'left',
  });
  const camState: CameraState = {
    scale: interpolate(u, [0, 1], [cb.s0, cb.s1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) * trans.scale,
    translateX: interpolate(u, [0, 1], [cb.x0, cb.x1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) + trans.tx,
    translateY: interpolate(u, [0, 1], [cb.y0, cb.y1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) + trans.ty,
  };

  const castMap = React.useMemo(
    () => Object.fromEntries(cast.supporting_cast.map((c) => [c.id, c])),
    [cast.supporting_cast],
  );
  const activeViseme: RhubarbViseme =
    (lipsyncCues.find((c) => sec >= c.start && sec < c.end)?.value as RhubarbViseme | undefined) ?? 'X';

  const ArchetypeComp = ARCHETYPE_REGISTRY[shot.archetype];
  const archetypeOwnsHost =
    shot.archetype === 'ReactionPunchlineScene' || shot.archetype === 'CharacterConfrontationScene';

  // Only render overlay host when archetype doesn't already stage the host & framing != offscreen
  const showOverlayHost = !archetypeOwnsHost && shot.framing !== 'offscreen' && direction.hostMode !== 'off';

  return (
    <ArtDirectionStage
      enableBoil={direction.enableBoil ?? false}
      grainOpacity={theme.grainOpacity}
      vignetteOpacity={theme.vignetteOpacity}
      crispOverlay={
        <SafeZoneCaptions
          words={voWords}
          frame={rawFrame}
          fps={fps}
          isTwist={shot.beat_type === 'twist'}
          debugCaptionPass={false}
        />
      }
    >
      {hasMasterAudio && <Audio src={staticFile(`episodes/${direction.episodeSlug}/build/master_audio.wav`)} />}

      <LayeredBackdrop camera={camState} horizonY={1255}>
        <div style={{position: 'absolute', inset: 0, opacity: trans.opacity}}>
          <ArchetypeComp
            shot={shot}
            localFrame={localFrame}
            durationFrames={durationFrames}
            fps={fps}
            direction={direction}
            castMap={castMap}
            activeViseme={activeViseme}
          />

          {showOverlayHost && (
            <div
              style={{
                position: 'absolute',
                left: shot.framing === 'closeupBust' ? 190 : 40,
                bottom: shot.framing === 'closeupBust' ? 670 : 600,
              }}
            >
              <MainCharacter
                hostMode={direction.hostMode}
                costumeSkin={direction.costumeSkin}
                framing={shot.framing}
                emotion={shot.emotion}
                viseme={activeViseme}
                verb={shot.verb}
                verbStartFrame={shotStartF}
                size={shot.framing === 'closeupBust' ? 700 : shot.framing === 'waistUp' ? 380 : 350}
              />
            </div>
          )}
        </div>
      </LayeredBackdrop>
    </ArtDirectionStage>
  );
};

export const UniversalShort: React.FC<UniversalShortProps> = ({debugCaptionPass = false, loadedData}) => {
  const bundle = loadedData as LoadedEpisodeBundle | undefined;
  if (!bundle) {
    return <AbsoluteFill style={{backgroundColor: '#221B24'}} />;
  }
  return (
    <ThemeProvider theme={bundle.direction.theme}>
      <UniversalShortInner bundle={bundle} debugCaptionPass={debugCaptionPass} />
    </ThemeProvider>
  );
};
