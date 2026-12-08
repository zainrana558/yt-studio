import React from 'react';
import {
  AbsoluteFill,
  Audio,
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
import {AlertTriangle, ScrollText, Search} from 'lucide-react';
import {z} from 'zod';
import {HostRobes} from '../kit/v2/HostRobes';
import {Sidekick, SidekickMood} from '../kit/v2/Sidekick';
import {STYLE} from '../kit/v2/palette';
import {CameraKeyframe, computeCamera} from '../kit/camera';
import {computeEmphasisDirector, computePopIn, GestureName, WALK_STEP_SEC} from '../kit/gestures';
import {EmotionPreset, LookEvent, MouthCue, WordTimestamp} from '../kit/face';
import voWordsJson from '../../public/motion_test_vo.json';
import lipsyncJson from '../../public/lipsync.json';

const {fontFamily: displayFont} = loadLilita();
const {fontFamily: captionFont} = loadPoppins('normal', {weights: ['700', '800']});

export const MotionTestV2Schema = z.object({
  enableMotionBlur: z.boolean().default(true),
  motionBlurSamples: z.number().int().min(1).max(16).default(8),
  phase3TestMode: z.boolean().default(false),
});

const PHASE3_EMOTIONS: EmotionPreset[] = [
  'neutral',
  'explaining',
  'skeptical',
  'shock',
  'excited',
  'smug',
  'worried',
];
const PHASE3_CUES = (lipsyncJson as {mouthCues: MouthCue[]}).mouthCues;

export const V2_GESTURES: Array<{gesture: GestureName; label: string}> = [
  {gesture: 'wave', label: 'WAVE'},
  {gesture: 'point', label: 'POINT + PROP 1'},
  {gesture: 'present', label: 'PRESENT'},
  {gesture: 'count', label: 'COUNT (1-2-3)'},
  {gesture: 'shrug', label: 'SHRUG'},
  {gesture: 'celebrate', label: 'CELEBRATE'},
  {gesture: 'shock', label: 'SHOCK + PROP 2'},
  {gesture: 'think', label: 'THINK'},
  {gesture: 'idea', label: 'IDEA (AHA!)'},
  {gesture: 'leanIn', label: 'LEAN IN'},
  {gesture: 'laugh', label: 'LAUGH'},
  {gesture: 'walk', label: 'WALK (60FPS IK)'},
  {gesture: 'facepalm', label: 'FACEPALM'},
];

export const V2_FPS = 60;
export const V2_FRAMES_PER_GESTURE = 90; // 1.5s @ 60fps
export const V2_TALK_START = V2_GESTURES.length * V2_FRAMES_PER_GESTURE; // 1170 (19.5s)
export const V2_TALK_DURATION = 360; // 6.0s @ 60fps
export const V2_TOTAL_FRAMES = V2_TALK_START + V2_TALK_DURATION; // 1530 (25.5s)

const VO_WORDS: WordTimestamp[] = voWordsJson as WordTimestamp[];
const EMPHASIS_WORDS = ['single', 'alive', 'scarf', 'gesture', 'snaps'];

// 3 placeholder props for reaction testing (host eyes + head + gesture react within <= 12f @ 60fps = 200ms!)
export const PLACEHOLDER_PROPS = [
  {
    id: 'prop1',
    appearFrame: 96, // during POINT (slot 1: 90..179)
    endFrame: 176,
    x: 805,
    y: 780,
    tiltDeg: 7,
    label: 'CLUE #1',
    accent: STYLE.cobalt,
    targetX: 0.9,
    targetY: -0.15,
    Icon: Search,
  },
  {
    id: 'prop2',
    appearFrame: 546, // during SHOCK (slot 6: 540..629)
    endFrame: 626,
    x: 810,
    y: 740,
    tiltDeg: -8,
    label: 'ALERT!',
    accent: STYLE.terracotta,
    targetX: 0.92,
    targetY: -0.25,
    Icon: AlertTriangle,
  },
  {
    id: 'prop3',
    appearFrame: 1270, // during TALKING (slot 1170..1529)
    endFrame: 1400,
    x: 245,
    y: 730,
    tiltDeg: -6,
    label: 'SCROLL',
    accent: STYLE.tealSlate,
    targetX: -0.88,
    targetY: -0.28,
    Icon: ScrollText,
  },
] as const;

// Explicit LookEvents so Eyes lead Head by +5f (~83ms) and Body by +11f (~183ms) at 60fps!
export const LOOK_EVENTS: LookEvent[] = [
  {frame: 0, targetX: 0, targetY: 0, label: 'camera'},
  // Prop 1 appears at f96 -> eyes snap at f100 (+4f = 67ms!), head follows at f105 (+9f = 150ms)!
  {frame: 100, targetX: 0.9, targetY: -0.15, label: 'prop1'},
  {frame: 168, targetX: 0, targetY: 0, label: 'camera'},
  // Glance warmly to sidekick during shrug
  {frame: 384, targetX: 0.65, targetY: 0.72, label: 'sidekick'},
  {frame: 440, targetX: 0, targetY: 0, label: 'camera'},
  // Prop 2 appears at f546 -> eyes snap at f550 (+4f = 67ms!)
  {frame: 550, targetX: 0.92, targetY: -0.25, label: 'prop2'},
  {frame: 636, targetX: -0.55, targetY: -0.35, label: 'think-up'},
  {frame: 724, targetX: 0.25, targetY: -0.35, label: 'idea-spark'},
  {frame: 816, targetX: 0, targetY: 0, label: 'camera'},
  {frame: 986, targetX: 0.45, targetY: 0.05, label: 'walk-ahead'},
  {frame: 1086, targetX: 0.65, targetY: 0.72, label: 'sidekick'},
  {frame: 1164, targetX: 0, targetY: 0, label: 'camera'},
  // Prop 3 appears at f1270 during speech -> eyes snap at f1274 (+4f = 67ms!)
  {frame: 1274, targetX: -0.88, targetY: -0.28, label: 'prop3'},
  {frame: 1370, targetX: 0.65, targetY: 0.7, label: 'sidekick'},
  {frame: 1434, targetX: 0, targetY: 0, label: 'camera'},
];

// Camera keyframes: medium (~50-55% host height) by default, smooth rack zooms into close-up for acting & lip-sync!
const CAMERA_KEYFRAMES: CameraKeyframe[] = [
  {frame: 0, shot: 'medium'},
  {frame: 630, shot: 'close', focusY: -20}, // think + idea close-up
  {frame: 810, shot: 'close', focusY: -12}, // lean-in conspiratorial close-up
  {frame: 900, shot: 'medium'}, // laugh medium
  {frame: 990, shot: 'medium'}, // walk medium shot across stage
  {frame: 1080, shot: 'medium'},
  {frame: 1170, shot: 'medium'}, // talking starts medium
  {frame: 1295, shot: 'close', focusY: -14}, // rack zoom into close-up mid-talk to showcase lip-sync!
  {frame: 1460, shot: 'medium'}, // pull back cleanly to medium for ending
];

// Emphasis frames from vo.json for camera push-ins
const EMPHASIS_FRAMES = VO_WORDS.filter((w) =>
  EMPHASIS_WORDS.includes(w.word.toLowerCase().replace(/[^a-z0-9]/g, '')),
).map((w) => V2_TALK_START + Math.round(w.start * V2_FPS));

// Impact punch frames on hard cuts & prop pops
const IMPACT_FRAMES = [0, 96, 450, 546, 720, 1170, 1270];

// Walk contact frames (every 8 frames @ 60fps = 0.133s during walk slot 990..1079 -> dust + footstep SFX!)
const WALK_SLOT_START = 11 * V2_FRAMES_PER_GESTURE; // 990
const WALK_STEP_FRAMES = Math.round(WALK_STEP_SEC * V2_FPS);
const WALK_CONTACT_FRAMES = Array.from({length: 11}, (_, i) => WALK_SLOT_START + 8 + i * WALK_STEP_FRAMES).filter(
  (f) => f < WALK_SLOT_START + V2_FRAMES_PER_GESTURE - 2,
);

const PlaceholderPropCard: React.FC<{
  prop: (typeof PLACEHOLDER_PROPS)[number];
  frame: number;
  fps: number;
}> = ({prop, frame, fps}) => {
  if (frame < prop.appearFrame || frame > prop.endFrame) return null;
  const local = frame - prop.appearFrame;
  const pop = computePopIn(local, fps);
  const floatY = Math.sin((local / fps) * 4.5) * 3.5;
  const IconComp = prop.Icon;

  return (
    <div
      style={{
        position: 'absolute',
        left: prop.x,
        top: prop.y + floatY,
        transform: `translate(-50%, -50%) rotate(${prop.tiltDeg}deg) scale(${pop.scaleX.toFixed(3)}, ${pop.scaleY.toFixed(3)})`,
        width: 192,
        height: 210,
        backgroundColor: STYLE.cream,
        border: `6px solid ${STYLE.saffron}`,
        outline: `4px solid ${STYLE.ink}`,
        borderRadius: 22,
        boxShadow: `10px 10px 0px ${STYLE.ink}`,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        gap: 12,
      }}
    >
      <div
        style={{
          width: 84,
          height: 84,
          borderRadius: 18,
          backgroundColor: prop.accent,
          border: `4px solid ${STYLE.ink}`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        <IconComp size={46} color={STYLE.cream} strokeWidth={2.8} />
      </div>
      <span
        style={{
          fontFamily: captionFont,
          fontSize: 28,
          fontWeight: 800,
          color: STYLE.ink,
          letterSpacing: 1,
        }}
      >
        {prop.label}
      </span>
    </div>
  );
};

const CaptionsV2: React.FC<{relFrame: number; fps: number}> = ({relFrame, fps}) => {
  const relSec = relFrame / fps;
  const activeIdx = VO_WORDS.findIndex((w) => relSec >= w.start && relSec <= w.end + 0.08);
  if (activeIdx < 0) return null;

  const chunkStart = Math.floor(activeIdx / 2) * 2;
  const chunk = VO_WORDS.slice(chunkStart, chunkStart + 2);
  const firstWordFrame = Math.round(chunk[0].start * fps);
  const pop = spring({
    frame: Math.max(0, relFrame - firstWordFrame),
    fps,
    config: {damping: 15, stiffness: 280, mass: 0.55},
  });
  const scale = interpolate(pop, [0, 1], [0.85, 1]);

  return (
    <div
      style={{
        position: 'absolute',
        top: '77.8%',
        left: 60,
        right: 145,
        display: 'flex',
        justifyContent: 'center',
        gap: 16,
        flexWrap: 'wrap',
        transform: `scale(${scale.toFixed(3)})`,
      }}
    >
      {chunk.map((w, i) => {
        const clean = w.word.toLowerCase().replace(/[^a-z0-9]/g, '');
        const isKey = EMPHASIS_WORDS.includes(clean);
        return (
          <span
            key={`${chunkStart}-${i}`}
            style={{
              fontFamily: captionFont,
              fontSize: 66,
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

function pickSidekickMood(frame: number, fps: number): SidekickMood {
  const t = frame / fps;
  if (frame >= 548 && frame < 630) return 'shocked'; // during SHOCK
  if (frame >= 364 && frame < 450) return 'eyebrow'; // during SHRUG
  if (frame >= 638 && frame < 720) return 'eyebrow'; // during THINK
  if (frame >= 728 && frame < 810) return 'smug'; // during IDEA
  if (frame >= 816 && frame < 900) return 'eyebrow'; // during LEAN IN
  if (frame >= 908 && frame < 990) return 'laugh'; // during LAUGH
  if (frame >= 1086 && frame < 1170) return 'smug'; // during FACEPALM
  if (frame >= 1274 && frame < 1370) return 'eyebrow'; // during TALK Prop 3
  if (frame >= 1370 && frame < 1470) return 'laugh'; // during TALK finale
  const blinkMod = t % 2.4;
  if (blinkMod >= 2.24 && blinkMod <= 2.36) return 'blink';
  return 'idle';
}

export const MotionTestV2: React.FC<z.infer<typeof MotionTestV2Schema>> = ({
  enableMotionBlur = true,
  motionBlurSamples = 8,
  phase3TestMode = false,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const audioData = useAudioData(staticFile(phase3TestMode ? 'vo.wav' : 'motion_test_vo.wav'));

  if (phase3TestMode) {
    const slotFrames = Math.round(fps * 0.72); // ~0.72s per emotion across 5s (all 7 emotions!)
    const emoIdx = Math.min(PHASE3_EMOTIONS.length - 1, Math.floor(frame / slotFrames));
    const emo = PHASE3_EMOTIONS[emoIdx];
    const framing = emoIdx % 3 === 0 ? 'closeupBust' : emoIdx % 3 === 1 ? 'waistUp' : 'full';
    const sec = frame / fps;
    const activeCue = PHASE3_CUES.find((c) => sec >= c.start && sec < c.end)?.value ?? 'X';
    return (
      <AbsoluteFill style={{backgroundColor: STYLE.cream, alignItems: 'center', justifyContent: 'center'}}>
        <Audio src={staticFile('vo.wav')} />
        <div
          style={{
            position: 'absolute',
            top: 90,
            fontFamily: displayFont,
            fontSize: 64,
            color: STYLE.cobalt,
            textAlign: 'center',
          }}
        >
          EMOTION: {emo.toUpperCase()} · {framing.toUpperCase()} · VISEME [{activeCue}]
        </div>
        <HostRobes
          gesture="talk"
          gestureStartFrame={emoIdx * slotFrames}
          enterFrame={emoIdx * slotFrames}
          staticPose={false}
          framing={framing}
          emotion={emo}
          lipsyncCues={PHASE3_CUES}
          audioData={audioData}
          audioFrame={frame}
          size={framing === 'full' ? 1120 : 920}
          enableMotionBlur={false}
        />
      </AbsoluteFill>
    );
  }

  const isTalking = frame >= V2_TALK_START;
  const gestureIdx = Math.min(V2_GESTURES.length - 1, Math.floor(frame / V2_FRAMES_PER_GESTURE));
  const activeSlot = V2_GESTURES[gestureIdx];
  const slotStartFrame = isTalking ? V2_TALK_START : gestureIdx * V2_FRAMES_PER_GESTURE;
  const localFrame = frame - slotStartFrame;

  const isWalkSlot = !isTalking && activeSlot.gesture === 'walk';
  const pop = isWalkSlot
    ? {scaleX: 1, scaleY: 1, whiteFlashOpacity: 0, cameraPunchScale: 1}
    : computePopIn(localFrame, fps);

  const GESTURE_DELAY = 8;

  let activeGesture: GestureName;
  let activeGestureStart: number;
  let emphasisBoost = 0;

  if (isTalking) {
    // Prop 3 reaction fires at f1272 (+2f @ 60fps = 33ms after Prop 3 appears at f1270!)
    if (frame >= 1272 && frame <= 1320) {
      activeGesture = 'emphasize';
      activeGestureStart = 1272;
      emphasisBoost = Math.max(0, 1 - Math.abs(frame - 1280) / 22);
    } else {
      const em = computeEmphasisDirector({
        frame,
        fps,
        speechStartFrame: V2_TALK_START,
        words: VO_WORDS,
        emphasisWords: EMPHASIS_WORDS,
      });
      activeGesture = em.gesture;
      activeGestureStart = frame - em.localFrame;
      emphasisBoost = em.boost;
    }
  } else {
    const startOffset = GESTURE_DELAY;
    activeGesture = localFrame < startOffset ? 'idle' : activeSlot.gesture;
    activeGestureStart = slotStartFrame + startOffset;
  }

  const cam = computeCamera({
    frame,
    fps,
    keyframes: CAMERA_KEYFRAMES,
    impactFrames: IMPACT_FRAMES,
    emphasisFrames: EMPHASIS_FRAMES,
    rackDurationSec: 0.28,
    handheldAmplitude: isWalkSlot ? 0 : 4.5,
  });

  const titleText = isTalking ? 'TALK + VISEME LIP-SYNC' : activeSlot.label;
  const titleSpring = spring({
    frame: localFrame,
    fps,
    config: {damping: 15, stiffness: 250, mass: 0.65},
  });
  const titleShakeX = localFrame < 6 ? (Math.floor(localFrame / 2) % 2 === 0 ? 5 : -5) : 0;

  const HOST_SIZE = 1220;
  const GROUND_Y = 1480;
  const HOST_TOP = Math.round(GROUND_Y - (430 / 470) * HOST_SIZE);

  const SIDEKICK_SIZE = 350;
  const SIDEKICK_TOP = Math.round(GROUND_Y - (205 / 230) * SIDEKICK_SIZE);
  const sidekickMood = pickSidekickMood(frame, fps);

  return (
    <AbsoluteFill style={{backgroundColor: '#F6EFE6', overflow: 'hidden'}}>
      {/* Voiceover audio (full level) */}
      <Sequence from={V2_TALK_START} durationInFrames={V2_TALK_DURATION}>
        <Audio src={staticFile('motion_test_vo.wav')} volume={1.0} />
      </Sequence>

      {/* Footstep SFX on every walk contact frame */}
      {WALK_CONTACT_FRAMES.map((cf) => (
        <Sequence key={`step-${cf}`} from={cf} durationInFrames={12}>
          <Audio src={staticFile('sfx/footstep.wav')} volume={0.65} />
        </Sequence>
      ))}

      {/* Prop pop & impact SFX */}
      <Sequence from={96} durationInFrames={20}>
        <Audio src={staticFile('sfx/pop.wav')} volume={0.75} />
      </Sequence>
      <Sequence from={546} durationInFrames={44}>
        <Audio src={staticFile('sfx/impact.wav')} volume={0.7} />
      </Sequence>
      <Sequence from={728} durationInFrames={20}>
        <Audio src={staticFile('sfx/pop.wav')} volume={0.65} />
      </Sequence>
      <Sequence from={1270} durationInFrames={20}>
        <Audio src={staticFile('sfx/pop.wav')} volume={0.7} />
      </Sequence>
      <Sequence from={14} durationInFrames={32}>
        <Audio src={staticFile('sfx/whoosh.wav')} volume={0.55} />
      </Sequence>

      {/* CAMERA RIG LAYER */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          transform: `translate(${cam.translateX.toFixed(1)}px, ${cam.translateY.toFixed(1)}px) scale(${cam.scale.toFixed(4)})`,
          transformOrigin: '50% 56%',
        }}
      >
        {/* Clean studio floor plane */}
        <div
          style={{
            position: 'absolute',
            left: -200,
            right: -200,
            top: GROUND_Y,
            bottom: -300,
            backgroundColor: '#EAE0D2',
            borderTop: `6px solid ${STYLE.ink}`,
          }}
        />

        {/* 3 Placeholder Props */}
        {PLACEHOLDER_PROPS.map((p) => (
          <PlaceholderPropCard key={p.id} prop={p} frame={frame} fps={fps} />
        ))}

        {/* Alive Deadpan Sidekick Crumb on shared ground plane */}
        {!isWalkSlot && (
          <div
            style={{
              position: 'absolute',
              left: 778,
              top: SIDEKICK_TOP,
            }}
          >
            <Sidekick mood={sidekickMood} size={SIDEKICK_SIZE} animate />
          </div>
        )}

        {/* HERO HOST: CYRUS */}
        <div
          style={{
            position: 'absolute',
            left: '50%',
            top: HOST_TOP,
            transform: 'translateX(-58%)',
          }}
        >
          <HostRobes
            gesture={activeGesture}
            gestureStartFrame={activeGestureStart}
            staticPose={false}
            audioData={isTalking ? audioData : null}
            audioFrame={isTalking ? frame - V2_TALK_START : -1}
            words={VO_WORDS}
            emphasisWords={EMPHASIS_WORDS}
            speechStartFrame={V2_TALK_START}
            emphasisBoost={emphasisBoost}
            lookEvents={LOOK_EVENTS}
            size={HOST_SIZE}
            popScaleX={localFrame < 24 ? pop.scaleX : 1}
            popScaleY={localFrame < 24 ? pop.scaleY : 1}
            enableMotionBlur={enableMotionBlur}
            motionBlurSamples={motionBlurSamples}
          />
        </div>
      </div>

      {/* HUD BigTitle */}
      <div
        style={{
          position: 'absolute',
          top: '4.5%',
          left: 40,
          right: 40,
          textAlign: 'center',
          transform: `translateX(${titleShakeX}px) scale(${titleSpring.toFixed(4)})`,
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
          {titleText}
        </span>
      </div>

      {/* Captions during talking segment */}
      {isTalking && <CaptionsV2 relFrame={frame - V2_TALK_START} fps={fps} />}

      {/* 1-frame white impact flash on cuts */}
      {pop.whiteFlashOpacity > 0 && (
        <AbsoluteFill
          style={{
            backgroundColor: STYLE.white,
            opacity: pop.whiteFlashOpacity,
            pointerEvents: 'none',
          }}
        />
      )}
    </AbsoluteFill>
  );
};
