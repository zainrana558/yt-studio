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
import {z} from 'zod';
import {Character} from '../kit/Character';
import {computeEmphasisDirector, computePopIn, GestureName} from '../kit/gestures';
import {WordTimestamp} from '../kit/face';
import voWordsJson from '../../public/motion_test_vo.json';

const {fontFamily: displayFont} = loadLilita();
const {fontFamily: captionFont} = loadPoppins('normal', {weights: ['800']});

export const MotionTestSchema = z.object({
  enableMotionBlur: z.boolean().default(true),
  motionBlurSamples: z.number().int().min(1).max(16).default(8),
});

type MotionTestProps = z.infer<typeof MotionTestSchema>;

// 8 gestures x 1.5s (45 frames each) = 360 frames (12s), then 6s (180 frames) talking = 540 frames (18s)
export const GESTURE_SEQUENCE: Array<{gesture: GestureName; label: string; bg: string}> = [
  {gesture: 'wave', label: 'WAVE', bg: '#CBE8FF'},
  {gesture: 'point', label: 'POINT', bg: '#D6F5E3'},
  {gesture: 'shrug', label: 'SHRUG', bg: '#FFF0C9'},
  {gesture: 'celebrate', label: 'CELEBRATE', bg: '#FFE0E6'},
  {gesture: 'shock', label: 'SHOCK', bg: '#E6DCFF'},
  {gesture: 'think', label: 'THINK', bg: '#D8F3FF'},
  {gesture: 'walk', label: 'WALK', bg: '#DFF5D8'},
  {gesture: 'facepalm', label: 'FACEPALM', bg: '#FFE8D1'},
];

export const FRAMES_PER_GESTURE = 45; // 1.5s at 30fps
export const TALK_START_FRAME = GESTURE_SEQUENCE.length * FRAMES_PER_GESTURE; // 360
export const TALK_DURATION_FRAMES = 180; // 6.0s at 30fps
export const MOTION_TEST_DURATION = TALK_START_FRAME + TALK_DURATION_FRAMES; // 540

const VO_WORDS: WordTimestamp[] = voWordsJson as WordTimestamp[];
const EMPHASIS_WORDS = ['single', 'alive', 'scarf', 'gesture', 'snaps'];

const ParallaxBackdrop: React.FC<{bgColor: string; isWalking: boolean}> = ({bgColor, isWalking}) => {
  const frame = useCurrentFrame();
  const cloudShift = (frame * 0.9) % 1400;
  const hillShift = (frame * (isWalking ? 4.2 : 0.45)) % 1080;

  return (
    <AbsoluteFill style={{backgroundColor: bgColor, overflow: 'hidden'}}>
      {/* Flat cartoon clouds drifting */}
      <svg
        width="1080"
        height="1920"
        viewBox="0 0 1080 1920"
        style={{position: 'absolute', inset: 0}}
      >
        <g transform={`translate(${(-cloudShift * 0.5 + 120).toFixed(1)}, 340)`} opacity={0.85}>
          <path
            d="M 0 40 Q 20 0 65 10 Q 95 -20 140 10 Q 185 5 190 40 Z"
            fill="#FFFFFF"
            stroke="#14141A"
            strokeWidth={4}
            strokeLinejoin="round"
          />
        </g>
        <g transform={`translate(${(720 - cloudShift * 0.35).toFixed(1)}, 470)`} opacity={0.8}>
          <path
            d="M 0 36 Q 18 0 58 10 Q 88 -16 128 8 Q 168 4 172 36 Z"
            fill="#FFFFFF"
            stroke="#14141A"
            strokeWidth={4}
            strokeLinejoin="round"
          />
        </g>

        {/* Flat layered hills with parallax drift */}
        <path
          d={`M ${-hillShift} 1420 Q ${270 - hillShift} 1310 ${540 - hillShift} 1420 T ${1080 - hillShift} 1420 T ${1620 - hillShift} 1420 T ${2160 - hillShift} 1420 L 2160 1920 L ${-hillShift} 1920 Z`}
          fill="#9CE0B4"
          stroke="#14141A"
          strokeWidth={5}
        />

        {/* Ground strip */}
        <rect x={0} y={1450} width={1080} height={470} fill="#6FCF97" stroke="#14141A" strokeWidth={6} />

        {/* Subtle moving ground dashes when walking */}
        {isWalking &&
          [0, 1, 2, 3, 4, 5].map((i) => {
            const gx = ((i * 220 - frame * 11) % 1320 + 1320) % 1320 - 120;
            return (
              <rect
                key={i}
                x={gx}
                y={1525}
                width={76}
                height={10}
                rx={5}
                fill="#4AA873"
              />
            );
          })}
      </svg>
    </AbsoluteFill>
  );
};

const CaptionsLayer: React.FC<{relFrame: number; fps: number}> = ({relFrame, fps}) => {
  const relSec = relFrame / fps;
  // Show 2-word chunks cleanly at ~72% down frame, out of bottom 20% & right 12%
  const activeIdx = VO_WORDS.findIndex((w) => relSec >= w.start && relSec <= w.end + 0.08);
  if (activeIdx < 0) return null;

  const chunkStart = Math.floor(activeIdx / 2) * 2;
  const chunk = VO_WORDS.slice(chunkStart, chunkStart + 2);
  const firstWordFrame = Math.round(chunk[0].start * fps);
  const pop = spring({
    frame: Math.max(0, relFrame - firstWordFrame),
    fps,
    config: {damping: 11, stiffness: 260, mass: 0.5},
  });
  const scale = interpolate(pop, [0, 1], [0.8, 1]);

  return (
    <div
      style={{
        position: 'absolute',
        top: '72%',
        left: 60,
        right: 150, // keep out of right 12%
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
              color: isKey ? '#FFD21F' : '#FFFFFF',
              WebkitTextStroke: '6px #14141A',
              paintOrder: 'stroke fill',
              textShadow: '5px 5px 0px #14141A',
              lineHeight: 1.05,
            }}
          >
            {w.word}
          </span>
        );
      })}
    </div>
  );
};

export const MotionTest: React.FC<MotionTestProps> = ({
  enableMotionBlur = true,
  motionBlurSamples = 8,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const audioData = useAudioData(staticFile('motion_test_vo.wav'));

  const isTalking = frame >= TALK_START_FRAME;
  const gestureIdx = Math.min(
    GESTURE_SEQUENCE.length - 1,
    Math.floor(frame / FRAMES_PER_GESTURE),
  );
  const activeSlot = GESTURE_SEQUENCE[gestureIdx];
  const slotStartFrame = isTalking ? TALK_START_FRAME : gestureIdx * FRAMES_PER_GESTURE;
  const localFrame = frame - slotStartFrame;

  // Pop-in on each cut (scale 0->1.15->1 spring + 1f white flash + 4f camera punch)
  // For gesture slots, start the gesture anticipation 5 frames after the pop-in so the
  // character clearly rests -> anticipates (3f) -> whips arm (2-4f) -> overshoots -> settles!
  const pop = computePopIn(localFrame, fps);
  const GESTURE_DELAY = 5;

  // During 6s talking segment: emphasis director triggers nod / arm punch on *key* words
  const emphasis = isTalking
    ? computeEmphasisDirector({
        frame,
        fps,
        speechStartFrame: TALK_START_FRAME,
        words: VO_WORDS,
        emphasisWords: EMPHASIS_WORDS,
      })
    : {gesture: activeSlot.gesture, localFrame: localFrame - GESTURE_DELAY, boost: 0};

  const activeGesture: GestureName = isTalking
    ? emphasis.gesture
    : localFrame < GESTURE_DELAY
      ? 'idle'
      : activeSlot.gesture;
  const activeGestureStart = isTalking ? frame - emphasis.localFrame : slotStartFrame + GESTURE_DELAY;

  const titleText = isTalking ? 'TALKING + LIP SYNC' : activeSlot.label;
  const bgColor = isTalking ? '#D6ECFF' : activeSlot.bg;

  // BigTitle slam in on each segment (scale 0->1.15->1 + 3-frame shake)
  const titleSpring = spring({
    frame: localFrame,
    fps,
    config: {damping: 9, stiffness: 250, mass: 0.6},
  });
  const titleShakeX = localFrame < 3 ? (localFrame % 2 === 0 ? 8 : -8) : 0;

  return (
    <AbsoluteFill>
      {/* Audio track for the 6s talking segment */}
      <Sequence from={TALK_START_FRAME} durationInFrames={TALK_DURATION_FRAMES}>
        <Audio src={staticFile('motion_test_vo.wav')} />
      </Sequence>

      <div
        style={{
          width: '100%',
          height: '100%',
          transform: `scale(${pop.cameraPunchScale.toFixed(4)})`,
          transformOrigin: '50% 62%',
        }}
      >
        <ParallaxBackdrop bgColor={bgColor} isWalking={activeGesture === 'walk'} />

        {/* BigTitle (~12% from top) */}
        <div
          style={{
            position: 'absolute',
            top: '9%',
            left: 40,
            right: 40,
            textAlign: 'center',
            transform: `translateX(${titleShakeX}px) scale(${titleSpring.toFixed(4)})`,
          }}
        >
          <span
            style={{
              fontFamily: displayFont,
              fontSize: isTalking ? 112 : 164,
              color: '#FFD21F',
              WebkitTextStroke: '8px #14141A',
              paintOrder: 'stroke fill',
              textShadow: '8px 8px 0px #14141A',
              letterSpacing: 2,
            }}
          >
            {titleText}
          </span>
        </div>

        {/* Character positioned cleanly center-frame with feet on ground */}
        <div
          style={{
            position: 'absolute',
            left: '50%',
            top: '57%',
            transform: 'translate(-50%, -50%)',
          }}
        >
          <Character
            gesture={activeGesture}
            gestureStartFrame={activeGestureStart}
            audioData={isTalking ? audioData : null}
            audioFrame={isTalking ? frame - TALK_START_FRAME : -1}
            words={VO_WORDS}
            emphasisWords={EMPHASIS_WORDS}
            speechStartFrame={TALK_START_FRAME}
            emphasisBoost={emphasis.boost}
            size={840}
            popScale={localFrame < 14 ? pop.scaleY : 1}
            enableMotionBlur={enableMotionBlur}
            motionBlurSamples={motionBlurSamples}
          />
        </div>

        {/* Live captions during talking segment */}
        {isTalking && <CaptionsLayer relFrame={frame - TALK_START_FRAME} fps={fps} />}
      </div>

      {/* White impact flash frame on hard cut-in pop */}
      {pop.whiteFlashOpacity > 0 && (
        <AbsoluteFill
          style={{
            backgroundColor: '#FFFFFF',
            opacity: pop.whiteFlashOpacity,
            pointerEvents: 'none',
          }}
        />
      )}
    </AbsoluteFill>
  );
};
