import {random} from 'remotion';
import {AudioData, visualizeAudio} from '@remotion/media-utils';

export type EyeState = 'open' | 'happy' | 'smirk' | 'shock' | 'skeptical' | 'angry' | 'worried';
export type EmotionPreset =
  | 'neutral'
  | 'explaining'
  | 'skeptical'
  | 'shock'
  | 'excited'
  | 'smug'
  | 'worried';

export type RhubarbViseme = 'A' | 'B' | 'C' | 'D' | 'E' | 'F' | 'G' | 'H' | 'X';

export interface MouthCue {
  start: number;
  end: number;
  value: RhubarbViseme;
}

export interface EmotionConfig {
  eyeState: EyeState;
  /** 1.0 = wide alert eyes, >1.0 = shock/excited wide, <1.0 = controlled squint */
  eyeOpenness: number;
  /** Pupil radius multiplier (0.62 = shock pinpoint, 1.12 = excited) */
  pupilScale: number;
  leftBrowAngle: number;
  rightBrowAngle: number;
  browLiftY: number;
  headTiltDeg: number;
  cheekBlush: number;
}

export const EMOTION_PRESETS: Record<EmotionPreset, EmotionConfig> = {
  neutral: {
    eyeState: 'open',
    eyeOpenness: 1.0,
    pupilScale: 1.0,
    leftBrowAngle: -4,
    rightBrowAngle: 4,
    browLiftY: -1,
    headTiltDeg: 0,
    cheekBlush: 0.35,
  },
  explaining: {
    eyeState: 'open',
    eyeOpenness: 1.04,
    pupilScale: 1.04,
    leftBrowAngle: -9,
    rightBrowAngle: 9,
    browLiftY: -4.5,
    headTiltDeg: 2.5,
    cheekBlush: 0.45,
  },
  skeptical: {
    eyeState: 'skeptical',
    eyeOpenness: 0.88,
    pupilScale: 0.94,
    leftBrowAngle: 12,
    rightBrowAngle: -20,
    browLiftY: -3.5,
    headTiltDeg: -6.5,
    cheekBlush: 0.24,
  },
  shock: {
    eyeState: 'shock',
    eyeOpenness: 1.2,
    pupilScale: 0.62,
    leftBrowAngle: -22,
    rightBrowAngle: 22,
    browLiftY: -11,
    headTiltDeg: -4.0,
    cheekBlush: 0.14,
  },
  excited: {
    eyeState: 'open',
    eyeOpenness: 1.12,
    pupilScale: 1.12,
    leftBrowAngle: -16,
    rightBrowAngle: 16,
    browLiftY: -7.5,
    headTiltDeg: 5.0,
    cheekBlush: 0.72,
  },
  smug: {
    eyeState: 'smirk',
    eyeOpenness: 0.82,
    pupilScale: 0.96,
    leftBrowAngle: 10,
    rightBrowAngle: -15,
    browLiftY: -2.5,
    headTiltDeg: 5.5,
    cheekBlush: 0.42,
  },
  worried: {
    eyeState: 'worried',
    eyeOpenness: 0.96,
    pupilScale: 0.88,
    leftBrowAngle: -22,
    rightBrowAngle: 22,
    browLiftY: -6.5,
    headTiltDeg: -5.5,
    cheekBlush: 0.3,
  },
};

export type MouthShape = 'closed' | 'small' | 'wide' | 'bigD' | 'smile' | 'shockO';
export type VisemeName =
  | 'REST'
  | 'MBP'
  | 'FV'
  | 'OO'
  | 'EE'
  | 'LTH'
  | 'AH'
  | 'AA'
  | 'SMILE'
  | 'SHOCK';

export interface MouthMorph {
  /** Horizontal half-width in SVG units (10..26) */
  width: number;
  /** Vertical opening height (0 = closed lips, 25 = wide open) */
  openY: number;
  /** Mouth corner vertical offset (-5 = cheerful upturn, 0 = neutral, +3 = pursed/O) */
  cornerY: number;
  /** Upper lip arch curvature (-3..+3) */
  upperCurve: number;
  /** Shape roundness: 0 = broad curved D/EE, 1 = circular OO/shock */
  roundness: number;
  /** Upper teeth reveal (0..1) */
  upperTeeth: number;
  /** Lower lip tuck under upper teeth for F/V (0..1) */
  lowerLipTuck: number;
  /** Tongue elevation inside mouth (0..1) */
  tongueLift: number;
  /** Closed-teeth cheerful grin factor (0..1, reserved for smile gesture override) */
  smileGrin: number;
}

export interface WordTimestamp {
  word: string;
  start: number;
  end: number;
}

export interface LookEvent {
  frame: number;
  targetX: number;
  targetY: number;
  label?: string;
}

export interface FacePose {
  eyeState: EyeState;
  mouthShape: MouthShape;
  mouthMorph: MouthMorph;
  activeViseme: VisemeName;
  speechEnergy: number;
  blinkAmount: number;
  lookX: number;
  lookY: number;
  headLookYaw: number;
  headLookPitch: number;
  bodyLookLean: number;
  leftBrowAngle: number;
  rightBrowAngle: number;
  browLiftY: number;
  eyeOpenness: number;
  pupilScale: number;
  emotionHeadTiltDeg: number;
  cheekBlush: number;
  jawSquash: number;
  jawDropPx: number;
}

export const VISEME_PRESETS: Record<VisemeName, MouthMorph> = {
  REST: {
    width: 15.5,
    openY: 0,
    cornerY: -2.2,
    upperCurve: 1.4,
    roundness: 0.05,
    upperTeeth: 0,
    lowerLipTuck: 0,
    tongueLift: 0,
    smileGrin: 0,
  },
  MBP: {
    width: 16.0,
    openY: 0.4,
    cornerY: 0.6,
    upperCurve: 0,
    roundness: 0.1,
    upperTeeth: 0,
    lowerLipTuck: 0,
    tongueLift: 0,
    smileGrin: 0,
  },
  FV: {
    width: 18.5,
    openY: 8.2,
    cornerY: -0.8,
    upperCurve: -1.0,
    roundness: 0.12,
    upperTeeth: 1.0,
    lowerLipTuck: 0.94,
    tongueLift: 0,
    smileGrin: 0,
  },
  OO: {
    width: 9.6,
    openY: 14.8,
    cornerY: 2.2,
    upperCurve: -2.4,
    roundness: 0.96,
    upperTeeth: 0.25,
    lowerLipTuck: 0,
    tongueLift: 0.3,
    smileGrin: 0,
  },
  EE: {
    width: 23.0,
    openY: 11.2,
    cornerY: -3.5,
    upperCurve: -1.5,
    roundness: 0.1,
    upperTeeth: 0.95,
    lowerLipTuck: 0,
    tongueLift: 0.32,
    smileGrin: 0,
  },
  LTH: {
    width: 18.6,
    openY: 14.5,
    cornerY: -1.6,
    upperCurve: -1.8,
    roundness: 0.25,
    upperTeeth: 0.85,
    lowerLipTuck: 0,
    tongueLift: 0.94,
    smileGrin: 0,
  },
  AH: {
    width: 20.6,
    openY: 19.2,
    cornerY: -1.5,
    upperCurve: -2.2,
    roundness: 0.36,
    upperTeeth: 0.88,
    lowerLipTuck: 0,
    tongueLift: 0.62,
    smileGrin: 0,
  },
  AA: {
    width: 24.0,
    openY: 24.0,
    cornerY: -2.4,
    upperCurve: -2.8,
    roundness: 0.28,
    upperTeeth: 0.95,
    lowerLipTuck: 0,
    tongueLift: 0.72,
    smileGrin: 0,
  },
  SMILE: {
    width: 21.8,
    openY: 12.0,
    cornerY: -4.2,
    upperCurve: -0.4,
    roundness: 0.1,
    upperTeeth: 1.0,
    lowerLipTuck: 0,
    tongueLift: 0,
    smileGrin: 1.0,
  },
  SHOCK: {
    width: 13.5,
    openY: 25.0,
    cornerY: 2.6,
    upperCurve: -3.0,
    roundness: 0.96,
    upperTeeth: 0.38,
    lowerLipTuck: 0,
    tongueLift: 0.42,
    smileGrin: 0,
  },
};

export function mouthShapeToMorph(shape: MouthShape): MouthMorph {
  switch (shape) {
    case 'closed':
      return {...VISEME_PRESETS.REST};
    case 'small':
      return {...VISEME_PRESETS.OO};
    case 'wide':
      return {...VISEME_PRESETS.EE, openY: 13.5, tongueLift: 0.48};
    case 'bigD':
      return {...VISEME_PRESETS.AA};
    case 'smile':
      return {...VISEME_PRESETS.SMILE};
    case 'shockO':
      return {...VISEME_PRESETS.SHOCK};
  }
}

function lerpMorph(a: MouthMorph, b: MouthMorph, t: number): MouthMorph {
  const k = Math.max(0, Math.min(1, t));
  return {
    width: a.width + (b.width - a.width) * k,
    openY: a.openY + (b.openY - a.openY) * k,
    cornerY: a.cornerY + (b.cornerY - a.cornerY) * k,
    upperCurve: a.upperCurve + (b.upperCurve - a.upperCurve) * k,
    roundness: a.roundness + (b.roundness - a.roundness) * k,
    upperTeeth: a.upperTeeth + (b.upperTeeth - a.upperTeeth) * k,
    lowerLipTuck: a.lowerLipTuck + (b.lowerLipTuck - a.lowerLipTuck) * k,
    tongueLift: a.tongueLift + (b.tongueLift - a.tongueLift) * k,
    smileGrin: a.smileGrin + (b.smileGrin - a.smileGrin) * k,
  };
}

function smoothstep(edge0: number, edge1: number, x: number): number {
  const t = Math.max(0, Math.min(1, (x - edge0) / Math.max(1e-6, edge1 - edge0)));
  return t * t * (3 - 2 * t);
}

/**
 * Lightweight English grapheme -> phonetic viseme tokenizer for natural 60fps lip-sync.
 * Caps viseme count based on word duration so lips always read crisply without chatter.
 */
export function wordToVisemes(rawWord: string, durationSec = 0.35): VisemeName[] {
  const w = rawWord.toLowerCase().replace(/[^a-z]/g, '');
  if (!w) return ['REST'];

  const seq: VisemeName[] = [];
  let i = 0;
  while (i < w.length) {
    const pair = w.slice(i, i + 2);
    if (pair === 'th') {
      seq.push('LTH');
      i += 2;
      continue;
    }
    if (pair === 'sh' || pair === 'ch') {
      seq.push('OO');
      i += 2;
      continue;
    }
    if (pair === 'ph') {
      seq.push('FV');
      i += 2;
      continue;
    }
    if (pair === 'wh' || pair === 'qu' || pair === 'oo' || pair === 'ou' || pair === 'ow') {
      seq.push('OO');
      i += 2;
      continue;
    }
    if (pair === 'ee' || pair === 'ea' || pair === 'ey' || pair === 'ie') {
      seq.push('EE');
      i += 2;
      continue;
    }
    if (pair === 'ai' || pair === 'ay' || pair === 'ar' || pair === 'au') {
      seq.push('AA');
      i += 2;
      continue;
    }
    if (pair === 'ng') {
      seq.push('LTH');
      i += 2;
      continue;
    }

    const ch = w[i];
    // Skip silent trailing 'e' on longer words (e.g., "frame", "alive", "while", "single")
    if (ch === 'e' && i === w.length - 1 && w.length >= 4 && w[i - 1] !== 'e') {
      i += 1;
      continue;
    }
    if (ch === 'm' || ch === 'b' || ch === 'p') {
      seq.push('MBP');
    } else if (ch === 'f' || ch === 'v') {
      seq.push('FV');
    } else if (ch === 'w' || ch === 'o' || ch === 'u') {
      seq.push('OO');
    } else if (ch === 'a') {
      seq.push('AA');
    } else if (ch === 'e' || ch === 'i' || ch === 'y') {
      seq.push('EE');
    } else if (ch === 'l' || ch === 't' || ch === 'd' || ch === 'n' || ch === 'r') {
      seq.push('LTH');
    } else if (ch === 's' || ch === 'z' || ch === 'c' || ch === 'x') {
      seq.push('EE');
    } else {
      seq.push('AH');
    }
    i += 1;
  }

  // Collapse consecutive duplicates
  const collapsed: VisemeName[] = [];
  for (const v of seq) {
    if (collapsed[collapsed.length - 1] !== v) collapsed.push(v);
  }
  if (!collapsed.length) return ['AH'];

  // Keep viseme density comfortable (~1 viseme per 85-100ms minimum so lips never chatter!)
  const maxVisemes = Math.max(2, Math.min(5, Math.round(durationSec / 0.095)));
  if (collapsed.length <= maxVisemes) return collapsed;

  // Subsample preserving first, last, and key open/closed peaks
  const sampled: VisemeName[] = [];
  for (let k = 0; k < maxVisemes; k++) {
    const idx = Math.round((k / (maxVisemes - 1)) * (collapsed.length - 1));
    sampled.push(collapsed[idx]);
  }
  return sampled;
}

/**
 * FPS-normalized blink variety + double blinks with silky 60fps eyelid sweep.
 */
export function computeBlinkAmount(frame: number, fps: number, seed = 'cyrus-blink'): number {
  const cycleFrames = Math.round(fps * 2.85);
  const cycleIndex = Math.floor(frame / cycleFrames);
  const inCycle = frame - cycleIndex * cycleFrames;
  const minOffset = Math.round(fps * 0.4);
  const maxOffset = Math.round(fps * 2.15);
  const blinkStart =
    minOffset + Math.floor(random(`${seed}-s-${cycleIndex}`) * (maxOffset - minOffset));
  const kind = random(`${seed}-k-${cycleIndex}`);
  const dtSec = (inCycle - blinkStart) / fps;
  if (dtSec < 0) return 0;

  const pulse = (t: number, dur: number): number => {
    if (t < 0 || t > dur) return 0;
    const u = t / dur;
    // Fast lid shut (first 38%), brief full hold (38..55%), smooth slightly slower lid open (55..100%)
    if (u < 0.38) return smoothstep(0, 0.38, u);
    if (u < 0.55) return 1.0;
    return 1.0 - smoothstep(0.55, 1.0, u);
  };

  if (kind < 0.3) {
    // Double blink: two crisp natural eyelid sweeps
    return Math.max(pulse(dtSec, 0.11), pulse(dtSec - 0.15, 0.12));
  }
  if (kind < 0.6) {
    // Slow relaxed blink (~0.18s)
    return pulse(dtSec, 0.18);
  }
  // Crisp single blink (~0.125s)
  return pulse(dtSec, 0.125);
}

/**
 * Evaluate smooth gaze curve with explicit lag in frames.
 */
export function evaluateLookTargetAt(
  frame: number,
  fps: number,
  events: LookEvent[],
  lagFrames: number,
  transitionFrames: number,
  seed = 'cyrus-dart',
): {x: number; y: number} {
  const f = frame - lagFrames;
  if (!events.length) {
    const stepFrames = Math.round(fps * 1.1);
    const idx = Math.floor(Math.max(0, f) / stepFrames);
    const local = Math.max(0, f) - idx * stepFrames;
    const sample = (i: number) => {
      const r1 = random(`${seed}-x-${i}`);
      const r2 = random(`${seed}-y-${i}`);
      return {
        x: r1 < 0.4 ? 0 : (r1 - 0.5) * 0.9,
        y: r2 < 0.5 ? 0 : (r2 - 0.5) * 0.5,
      };
    };
    const prev = sample(Math.max(0, idx - 1));
    const curr = sample(idx);
    const u = Math.min(1, local / Math.max(1, transitionFrames));
    const e = 1 - Math.pow(1 - u, 3);
    return {
      x: prev.x + (curr.x - prev.x) * e,
      y: prev.y + (curr.y - prev.y) * e,
    };
  }

  const sorted = [...events].sort((a, b) => a.frame - b.frame);
  let activeIdx = -1;
  for (let i = 0; i < sorted.length; i++) {
    if (f >= sorted[i].frame) activeIdx = i;
  }
  if (activeIdx < 0) return {x: 0, y: 0};

  const cur = sorted[activeIdx];
  const prev = activeIdx > 0 ? sorted[activeIdx - 1] : {frame: -999, targetX: 0, targetY: 0};
  const elapsed = f - cur.frame;
  const u = Math.max(0, Math.min(1, elapsed / Math.max(1, transitionFrames)));
  const e = 1 - Math.pow(1 - u, 3);
  return {
    x: prev.targetX + (cur.targetX - prev.targetX) * e,
    y: prev.targetY + (cur.targetY - prev.targetY) * e,
  };
}

export function sampleAudioEnergy(
  audioData: AudioData | null,
  audioFrame: number,
  fps: number,
): {rms: number; brightRatio: number} {
  if (!audioData || audioFrame < 0) return {rms: 0, brightRatio: 0};
  const durationFrames = Math.floor(audioData.durationInSeconds * fps);
  if (audioFrame >= durationFrames) return {rms: 0, brightRatio: 0};
  const bins = visualizeAudio({
    fps,
    frame: audioFrame,
    audioData,
    numberOfSamples: 32,
    smoothing: false,
  });
  let lowMidSum = 0;
  for (let i = 1; i <= 8; i++) lowMidSum += bins[i] ?? 0;
  let highSum = 0;
  for (let i = 9; i <= 18; i++) highSum += bins[i] ?? 0;

  const rms = (lowMidSum + highSum * 0.7) / 10;
  const brightRatio = lowMidSum > 1e-5 ? highSum / lowMidSum : 0;
  return {rms, brightRatio};
}

/**
 * Gaussian-smoothed 60fps audio envelope so jaw/lips never jitter or pop abruptly.
 */
export function sampleSmoothedAudioEnergy(
  audioData: AudioData | null,
  audioFrame: number,
  fps: number,
): {rms: number; brightRatio: number} {
  if (!audioData || audioFrame < 0) return {rms: 0, brightRatio: 0};
  const offsets = [-2, -1, 0, 1, 2];
  const weights = [0.12, 0.22, 0.32, 0.22, 0.12];
  let rmsSum = 0;
  let brightSum = 0;
  for (let i = 0; i < offsets.length; i++) {
    const s = sampleAudioEnergy(audioData, Math.max(0, audioFrame + offsets[i]), fps);
    rmsSum += s.rms * weights[i];
    brightSum += s.brightRatio * weights[i];
  }
  return {rms: rmsSum, brightRatio: brightSum};
}

function classifyMorphToShape(m: MouthMorph): MouthShape {
  if (m.smileGrin >= 0.55) return 'smile';
  if (m.openY < 3.2) return 'closed';
  if (m.roundness >= 0.65 && m.width <= 15.5) return m.openY >= 20 ? 'shockO' : 'small';
  if (m.openY >= 17.5) return 'bigD';
  if (m.openY >= 8.5 || m.width >= 18) return 'wide';
  return 'small';
}

/**
 * Smooth 60fps Phoneme/Viseme + Smoothed Audio Envelope Lip-Sync Engine!
 * - Aligns phonetic visemes (MBP, FV, OO, EE, LTH, AH, AA) to word timestamps in vo.json
 * - Smoothly cross-morphs between consecutive visemes (zero sudden snapping!)
 * - Modulates jaw openness continuously with smoothed vocal RMS so silence rests cleanly closed
 *   and stressed vowels open expressively.
 */
export function computeSpeechMouth(
  audioData: AudioData | null,
  audioFrame: number,
  fps: number,
  words: WordTimestamp[],
): {morph: MouthMorph; shape: MouthShape; viseme: VisemeName; energy: number} {
  if (!audioData || audioFrame < 0) {
    return {
      morph: {...VISEME_PRESETS.REST},
      shape: 'closed',
      viseme: 'REST',
      energy: 0,
    };
  }

  const env = sampleSmoothedAudioEnergy(audioData, audioFrame, fps);
  const relSec = audioFrame / fps;

  // Soft audio speech gate: closes smoothly to REST during pauses, opens crisply on syllables
  const speechGate = smoothstep(0.014, 0.032, env.rms);
  if (speechGate <= 0.01) {
    return {
      morph: {...VISEME_PRESETS.REST},
      shape: 'closed',
      viseme: 'REST',
      energy: 0,
    };
  }

  // Calibrated loudness gain for -16 LUFS narration (0.84 quiet -> 1.28 stressed vowel!)
  const energyGain = Math.max(0.84, Math.min(1.28, 0.84 + env.rms * 5.0));

  // Find active spoken word (with tiny 25ms co-articulation anticipation lead)
  const activeWordIdx = words.findIndex((w) => relSec >= w.start - 0.025 && relSec <= w.end + 0.025);
  const activeWord = activeWordIdx >= 0 ? words[activeWordIdx] : undefined;

  let targetMorph: MouthMorph;
  let activeViseme: VisemeName = 'AH';

  if (activeWord) {
    const dur = Math.max(0.08, activeWord.end - activeWord.start);
    const visemes = wordToVisemes(activeWord.word, dur);
    const u = Math.max(0, Math.min(0.9999, (relSec - activeWord.start) / dur));
    const scaled = u * visemes.length;
    const idx = Math.min(visemes.length - 1, Math.floor(scaled));
    const frac = scaled - idx;
    activeViseme = visemes[idx];

    // Connected-speech co-articulation: look ahead to next word's opening viseme when gap < 90ms!
    let nextPreset = VISEME_PRESETS.REST;
    if (idx + 1 < visemes.length) {
      nextPreset = VISEME_PRESETS[visemes[idx + 1]];
    } else if (activeWordIdx + 1 < words.length) {
      const nextWord = words[activeWordIdx + 1];
      if (nextWord.start - activeWord.end < 0.09) {
        const nextVisemes = wordToVisemes(nextWord.word, Math.max(0.08, nextWord.end - nextWord.start));
        nextPreset = VISEME_PRESETS[nextVisemes[0]];
      }
    }

    const curPreset = VISEME_PRESETS[visemes[idx]];

    // Crisp hold for first 64% of each viseme, then silky 36% morph into the next viseme!
    const blendZone = smoothstep(0.64, 1.0, frac);
    const rawMorph = lerpMorph(curPreset, nextPreset, blendZone);

    targetMorph = {
      ...rawMorph,
      openY: Math.min(25, rawMorph.openY * energyGain),
    };
  } else {
    // Smooth energy-only fallback if no word timestamp covers this instant
    const openness = Math.max(0, Math.min(1, (env.rms - 0.015) / 0.13));
    const vowel = env.brightRatio > 0.42 ? VISEME_PRESETS.EE : VISEME_PRESETS.AH;
    const big = env.brightRatio > 0.45 ? VISEME_PRESETS.AA : VISEME_PRESETS.OO;
    targetMorph =
      openness < 0.55
        ? lerpMorph(VISEME_PRESETS.REST, vowel, openness / 0.55)
        : lerpMorph(vowel, big, (openness - 0.55) / 0.45);
    activeViseme = openness > 0.65 ? 'AA' : openness > 0.3 ? 'AH' : 'OO';
  }

  const finalMorph = lerpMorph(VISEME_PRESETS.REST, targetMorph, speechGate);
  return {
    morph: finalMorph,
    shape: classifyMorphToShape(finalMorph),
    viseme: activeViseme,
    energy: Math.min(1, env.rms * 6.5),
  };
}

/**
 * Legacy helper kept for compatibility — delegates to smooth computeSpeechMouth.
 */
export function pickMouthShapeFromAudio(
  audioData: AudioData | null,
  audioFrame: number,
  fps: number,
  words: WordTimestamp[] = [],
): MouthShape {
  return computeSpeechMouth(audioData, audioFrame, fps, words).shape;
}

export function pickSpeakingEyeState(
  frame: number,
  fps: number,
  words: WordTimestamp[],
  emphasisWords: string[],
  speechStartFrame: number,
): EyeState {
  const relFrame = frame - speechStartFrame;
  if (relFrame < 0) return 'smirk';
  const relSec = relFrame / fps;

  const activeWord = words.find((w) => relSec >= w.start && relSec <= w.end);
  if (activeWord) {
    const clean = activeWord.word.toLowerCase().replace(/[^a-z0-9]/g, '');
    const emIdx = emphasisWords.findIndex((e) => e.toLowerCase() === clean);
    if (emIdx >= 0) {
      return emIdx % 3 === 0 ? 'happy' : emIdx % 3 === 1 ? 'skeptical' : 'smirk';
    }
  }

  // Longer natural phrasing holds (~0.85s) so eyes feel intentional, never flickering
  const bucket = Math.floor(relFrame / Math.round(fps * 0.85));
  const r = random(`cyrus-eye-state-${bucket}`);
  if (r < 0.48) return 'open';
  if (r < 0.78) return 'smirk';
  if (r < 0.91) return 'happy';
  return 'skeptical';
}

/**
 * Complete 9 Preston Blair Rhubarb Lip Sync visemes (A, B, C, D, E, F, G, H, X)
 * mapped to distinct, expressive SVG parametric mouth shapes!
 */
export const RHUBARB_VISEME_MAP: Record<RhubarbViseme, MouthMorph> = {
  // A: Closed bilabial lips (P, B, M)
  A: {width: 16.2, openY: 0.4, cornerY: 0.8, upperCurve: 0.2, roundness: 0.08, upperTeeth: 0, lowerLipTuck: 0, tongueLift: 0, smileGrin: 0},
  // B: Slightly open clenched teeth (K, S, T, EE)
  B: {width: 22.8, openY: 9.8, cornerY: -3.2, upperCurve: -1.4, roundness: 0.1, upperTeeth: 0.96, lowerLipTuck: 0, tongueLift: 0.25, smileGrin: 0},
  // C: Open medium vowel (EH, AE)
  C: {width: 21.0, openY: 16.4, cornerY: -1.6, upperCurve: -2.0, roundness: 0.3, upperTeeth: 0.88, lowerLipTuck: 0, tongueLift: 0.56, smileGrin: 0},
  // D: Wide open jaw drop (AA, AH)
  D: {width: 24.4, openY: 24.2, cornerY: -2.4, upperCurve: -2.8, roundness: 0.28, upperTeeth: 0.95, lowerLipTuck: 0, tongueLift: 0.72, smileGrin: 0},
  // E: Rounded mid-open (AO, ER, OH)
  E: {width: 14.8, openY: 17.5, cornerY: 0.8, upperCurve: -2.0, roundness: 0.76, upperTeeth: 0.45, lowerLipTuck: 0, tongueLift: 0.48, smileGrin: 0},
  // F: Tight puckered circular (OO, W, U)
  F: {width: 9.6, openY: 14.4, cornerY: 2.2, upperCurve: -2.4, roundness: 0.98, upperTeeth: 0.22, lowerLipTuck: 0, tongueLift: 0.28, smileGrin: 0},
  // G: Upper teeth biting lower lip (F, V)
  G: {width: 18.8, openY: 8.4, cornerY: -0.8, upperCurve: -1.0, roundness: 0.12, upperTeeth: 1.0, lowerLipTuck: 0.95, tongueLift: 0, smileGrin: 0},
  // H: Lifted tongue behind upper teeth (L, TH)
  H: {width: 19.0, openY: 14.8, cornerY: -1.6, upperCurve: -1.8, roundness: 0.24, upperTeeth: 0.86, lowerLipTuck: 0, tongueLift: 0.96, smileGrin: 0},
  // X: Idle / rest closed gentle smile
  X: {width: 15.6, openY: 0, cornerY: -2.2, upperCurve: 1.4, roundness: 0.05, upperTeeth: 0, lowerLipTuck: 0, tongueLift: 0, smileGrin: 0},
};

function lerpMouthMorph(a: MouthMorph, b: MouthMorph, t: number): MouthMorph {
  const k = Math.max(0, Math.min(1, t));
  return {
    width: a.width + (b.width - a.width) * k,
    openY: a.openY + (b.openY - a.openY) * k,
    cornerY: a.cornerY + (b.cornerY - a.cornerY) * k,
    upperCurve: a.upperCurve + (b.upperCurve - a.upperCurve) * k,
    roundness: a.roundness + (b.roundness - a.roundness) * k,
    upperTeeth: a.upperTeeth + (b.upperTeeth - a.upperTeeth) * k,
    lowerLipTuck: a.lowerLipTuck + (b.lowerLipTuck - a.lowerLipTuck) * k,
    tongueLift: a.tongueLift + (b.tongueLift - a.tongueLift) * k,
    smileGrin: a.smileGrin + (b.smileGrin - a.smileGrin) * k,
  };
}

export function resolveRhubarbMouth(
  cues: MouthCue[],
  timeSec: number,
): {morph: MouthMorph; shape: MouthShape; viseme: VisemeName; energy: number; rhubarbCode: RhubarbViseme} {
  if (!cues || cues.length === 0) {
    return {morph: {...RHUBARB_VISEME_MAP.X}, shape: 'closed', viseme: 'REST', energy: 0, rhubarbCode: 'X'};
  }
  let idx = cues.findIndex((c) => timeSec >= c.start && timeSec < c.end);
  if (idx < 0) {
    idx = timeSec < cues[0].start ? 0 : cues.length - 1;
  }
  const cur = cues[idx];
  const prev = idx > 0 ? cues[idx - 1] : cur;
  const blendWindow = 0.032; // ~2 frames @ 60fps silky phoneme transition!
  const age = Math.max(0, timeSec - cur.start);
  const blendT = Math.min(1, age / blendWindow);
  const smoothT = blendT * blendT * (3 - 2 * blendT);

  const morph = lerpMouthMorph(
    RHUBARB_VISEME_MAP[prev.value] ?? RHUBARB_VISEME_MAP.X,
    RHUBARB_VISEME_MAP[cur.value] ?? RHUBARB_VISEME_MAP.X,
    smoothT,
  );
  const energy = cur.value === 'X' ? 0 : Math.min(1, Math.max(0.18, morph.openY / 22));
  const shape: MouthShape =
    cur.value === 'X' || cur.value === 'A'
      ? 'closed'
      : cur.value === 'F' || cur.value === 'E'
        ? 'small'
        : cur.value === 'D'
          ? 'bigD'
          : 'wide';
  const visMap: Record<RhubarbViseme, VisemeName> = {
    A: 'MBP',
    B: 'EE',
    C: 'AH',
    D: 'AA',
    E: 'OO',
    F: 'OO',
    G: 'FV',
    H: 'LTH',
    X: 'REST',
  };
  return {morph, shape, viseme: visMap[cur.value] ?? 'REST', energy, rhubarbCode: cur.value};
}

export function resolveFacePose(params: {
  frame: number;
  fps: number;
  emotion?: EmotionPreset;
  lipsyncCues?: MouthCue[] | null;
  eyeStateOverride?: EyeState | null;
  mouthOverride?: MouthShape | null;
  audioData?: AudioData | null;
  audioFrame?: number;
  words?: WordTimestamp[];
  emphasisWords?: string[];
  speechStartFrame?: number;
  emphasisBoost?: number;
  lookEvents?: LookEvent[];
  forceNoBlink?: boolean;
}): FacePose {
  const {
    frame,
    fps,
    emotion,
    lipsyncCues = null,
    eyeStateOverride,
    mouthOverride,
    audioData = null,
    audioFrame = -1,
    words = [],
    emphasisBoost = 0,
    lookEvents = [],
    forceNoBlink = false,
  } = params;

  // Acting Over Timers: Expressions driven strictly by storyboard `emotion` (never random sleepy lids!)
  const resolvedEmotion: EmotionPreset =
    emotion ?? (audioData && audioFrame >= 0 ? 'explaining' : 'neutral');
  const emo = EMOTION_PRESETS[resolvedEmotion] ?? EMOTION_PRESETS.neutral;
  const eyeState: EyeState = eyeStateOverride ?? emo.eyeState;

  let mouthMorph: MouthMorph;
  let mouthShape: MouthShape;
  let activeViseme: VisemeName;
  let speechEnergy = 0;

  if (mouthOverride) {
    mouthShape = mouthOverride;
    mouthMorph = mouthShapeToMorph(mouthOverride);
    activeViseme = mouthOverride === 'smile' ? 'SMILE' : mouthOverride === 'shockO' ? 'SHOCK' : 'AH';
  } else if (lipsyncCues && lipsyncCues.length > 0 && audioFrame >= 0) {
    // Primary: Offline Rhubarb Preston Blair 9-viseme phoneme sync!
    const rh = resolveRhubarbMouth(lipsyncCues, audioFrame / Math.max(1, fps));
    mouthMorph = rh.morph;
    mouthShape = rh.shape;
    activeViseme = rh.viseme;
    speechEnergy = rh.energy;
  } else if (audioData && audioFrame >= 0) {
    const speech = computeSpeechMouth(audioData, audioFrame, fps, words);
    mouthMorph = speech.morph;
    mouthShape = speech.shape;
    activeViseme = speech.viseme;
    speechEnergy = speech.energy;
  } else {
    mouthShape = 'closed';
    mouthMorph = {...VISEME_PRESETS.REST};
    activeViseme = 'REST';
  }

  const blinkAmount =
    forceNoBlink || eyeState === 'happy' || eyeState === 'shock'
      ? 0
      : computeBlinkAmount(frame, fps);

  // Strict Eye -> Head (~0.083s = 5f@60) -> Body (~0.17s = 11f@60) lead hierarchy!
  const scaleF = fps / 30;
  const eyeLook = evaluateLookTargetAt(frame, fps, lookEvents, 0, Math.round(2 * scaleF));
  const headLook = evaluateLookTargetAt(
    frame,
    fps,
    lookEvents,
    Math.round(2.5 * scaleF),
    Math.round(5 * scaleF),
  );
  const bodyLook = evaluateLookTargetAt(
    frame,
    fps,
    lookEvents,
    Math.round(5.5 * scaleF),
    Math.round(7 * scaleF),
  );

  // Subtle natural life micro-saccades on pupils (tiny +-0.045 drift so eyes feel alive!)
  const t = frame / fps;
  const microX = forceNoBlink ? 0 : Math.sin(t * 2.1) * 0.035 + Math.cos(t * 4.7) * 0.015;
  const microY = forceNoBlink ? 0 : Math.cos(t * 1.7) * 0.025;

  // Eyebrows driven strictly by emotion preset + subtle vocal stress lift
  const leftBrowAngle = emo.leftBrowAngle;
  const rightBrowAngle = emo.rightBrowAngle;
  const browLiftY = emo.browLiftY - emphasisBoost * 4.5 - speechEnergy * 3.2;
  const cheekBlush = emo.cheekBlush;

  // Smooth continuous jaw drop & subtle squash synced directly to mouth opening!
  const openRatio = Math.max(0, Math.min(1, mouthMorph.openY / 24));
  const jawSquash = 1 + openRatio * 0.026;
  const jawDropPx = openRatio * 3.4;

  return {
    eyeState,
    mouthShape,
    mouthMorph,
    activeViseme,
    speechEnergy,
    blinkAmount,
    lookX: eyeLook.x + microX,
    lookY: eyeLook.y + microY,
    headLookYaw: headLook.x,
    headLookPitch: headLook.y,
    bodyLookLean: bodyLook.x,
    leftBrowAngle,
    rightBrowAngle,
    browLiftY,
    eyeOpenness: emo.eyeOpenness,
    pupilScale: emo.pupilScale,
    emotionHeadTiltDeg: emo.headTiltDeg,
    cheekBlush,
    jawSquash,
    jawDropPx,
  };
}
