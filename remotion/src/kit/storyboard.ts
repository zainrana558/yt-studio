import {BackdropId, BackdropVariant} from './backdrops/types';
import {PropEnterMotion, PropIdleMotion} from './props/types';
import {AnimalAction, AnimalId} from './animals';
import {CrowdSpec} from './extras';
import {AmbientFxId} from './ambientFx';
import {GestureName} from './gestures';
import {SidekickMood} from './v2/Sidekick';
import {ShotSize, TransitionPreset} from './camera';
import {EmotionPreset} from './face';
import {HostFraming} from './v2/HostRobes';

export type CameraMove = 'static' | 'push' | 'pull' | 'pan_left' | 'pan_right' | 'rack_close';
export type StoryCameraMove = 'pushIn' | 'pullOut' | 'panLeft' | 'panRight' | 'hold';
export type BeatType = 'hook' | 'setup' | 'twist' | 'payoff' | 'loop';
export type SidekickAction = 'none' | 'goggleReact' | 'dodge' | 'umbrella' | 'point';
export type PropLayer = 'back' | 'mid' | 'front';
export type PropReaction = 'look' | 'point' | 'idea' | 'shock' | 'emphasize' | 'present' | 'nod' | 'celebrate';

export interface SfxCue {
  cue: string;
  offsetSec: number;
  volume?: number;
}

export interface StoryboardProp {
  id: string;
  noun?: string;
  /** Word index in vo.json OR explicit {time: seconds} */
  at: number | {time: number};
  pos: {
    layer: PropLayer;
    x: number;
    y: number;
  };
  enter: PropEnterMotion;
  idle: PropIdleMotion;
  reaction?: PropReaction;
  scale?: number;
}

export interface StoryboardAnimal {
  id: AnimalId;
  x: number;
  y: number;
  action: AnimalAction;
  scale?: number;
  flipX?: boolean;
}

export interface BeatSpec {
  id: string;
  beatIndex?: number;
  startSec: number;
  endSec: number;
  durationSec?: number;
  /** Phase 4 Shot Grammar fields */
  framing?: HostFraming;
  emotion?: EmotionPreset;
  beat_type?: BeatType;
  camera_move?: StoryCameraMove;
  transition_in?: TransitionPreset;
  sidekick_action?: SidekickAction;
  sfx_cues?: SfxCue[];
  sceneKey?: string;
  isHook?: boolean;
  impact?: boolean;
  impactSfx?: string | null;
  loopToBeat?: string | null;
  title?: string | null;
  backdrop: {
    id: BackdropId;
    variant: BackdropVariant;
    useSprite?: boolean;
  };
  camera: {
    shot: ShotSize;
    move: CameraMove;
    focusY?: number;
  };
  host: {
    gesture: GestureName;
    x?: number;
    footY?: number;
    scale?: number;
    flipX?: boolean;
    accentGesture?: 'point' | 'count' | 'present';
    accentAtSec?: number;
    accentDurSec?: number;
    glanceAtSec?: number;
    glanceDurSec?: number;
    glanceX?: number;
    glanceY?: number;
  };
  sidekick: {
    visible: boolean;
    mood: SidekickMood;
    x?: number;
    y?: number;
    scale?: number;
  };
  props: StoryboardProp[];
  extras?: CrowdSpec;
  animals?: StoryboardAnimal[];
  ambient: AmbientFxId[];
}

export interface StoryboardDoc {
  id: string;
  title: string;
  fps?: number;
  width?: number;
  height?: number;
  durationSec: number;
  voAudio: string;
  voWords: string;
  lipsyncFile?: string;
  loopSeamless?: boolean;
  beats: BeatSpec[];
}
