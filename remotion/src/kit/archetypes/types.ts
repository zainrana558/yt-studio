import type {GenreThemeId} from '../ThemeContext';
import type {EmotionPreset} from '../face';
import type {HostCostumeSkin, HostMode, MainCharacterFraming, RhubarbViseme} from '../v2/MainCharacter';
import type {CastCharacterSpec} from '../v2/CastRig';
import type {MotionVerb} from '../v2/motionVerbs';
import type {MapCityPin, MapRegionPreset} from '../RealMapEngine';
import type {TransitionPreset} from '../camera';

export type ArchetypeId =
  | 'MapCampaignScene'
  | 'DocumentRevealScene'
  | 'EscalatingCounterScene'
  | 'SplitContrastScene'
  | 'CharacterConfrontationScene'
  | 'DiagramCutawayScene'
  | 'ChaosSwarmScene'
  | 'FreezeFrameTwistScene'
  | 'ReactionPunchlineScene';

export type MotionProfileId =
  | 'snappy_comic'
  | 'weighted_documentary'
  | 'stopmotion_12fps'
  | 'precision_mechanical';

export interface EpisodeDirection {
  episodeSlug: string;
  title: string;
  genre: string;
  theme: GenreThemeId;
  motionProfile: MotionProfileId;
  hostMode: HostMode;
  costumeSkin: HostCostumeSkin;
  enableBoil?: boolean;
  thumbnail: {
    variantA: {hookText: string; accentWord?: string; propSlug?: string; emotion?: EmotionPreset};
    variantB: {hookText: string; accentWord?: string; propSlug?: string; emotion?: EmotionPreset};
    variantC: {hookText: string; accentWord?: string; propSlug?: string; emotion?: EmotionPreset};
  };
}

export interface UniversalShot {
  id: string;
  archetype: ArchetypeId;
  startSec: number;
  endSec: number;
  framing: MainCharacterFraming;
  emotion: EmotionPreset;
  verb: MotionVerb;
  beat_type: 'hook' | 'setup' | 'twist' | 'payoff' | 'loop';
  camera_move: 'pushIn' | 'pullOut' | 'panLeft' | 'panRight' | 'hold';
  transition_in: TransitionPreset;
  /** Optional supporting cast IDs from cast.json */
  castIds?: string[];
  castVerbs?: MotionVerb[];
  /** Archetype-specific payload (100% data-driven, zero hardcoded episode logic) */
  params: Record<string, unknown>;
}

export interface UniversalStoryboard {
  id: string;
  title: string;
  fps: number;
  width: number;
  height: number;
  durationSec: number;
  beats: UniversalShot[];
}

export interface ArchetypeSceneProps {
  shot: UniversalShot;
  localFrame: number;
  durationFrames: number;
  fps: number;
  direction: EpisodeDirection;
  castMap: Record<string, CastCharacterSpec>;
  activeViseme: RhubarbViseme;
}

export interface MapCampaignParams {
  region?: MapRegionPreset;
  highlightIds?: string[];
  routeWaypoints?: [number, number][];
  pins?: MapCityPin[];
  headline?: string;
}

export interface DocumentRevealParams {
  heading: string;
  subheading?: string;
  lines?: string[];
  stampText?: string;
  style?: 'parchment' | 'blueprint' | 'dossier';
  redactLineIndex?: number;
}

export interface EscalatingCounterParams {
  targetNumber: number;
  suffix?: string;
  subtitle?: string;
  propSlug?: string;
  propPrompt?: string;
  propCount?: number;
}

export interface SplitContrastParams {
  leftTitle: string;
  leftSubtitle?: string;
  leftPropSlug?: string;
  leftPropPrompt?: string;
  rightTitle: string;
  rightSubtitle?: string;
  rightPropSlug?: string;
  rightPropPrompt?: string;
  diagonal?: boolean;
  stampText?: string;
}

export interface DiagramCutawayParams {
  headline?: string;
  fromPath?: string;
  toPath?: string;
  calloutLeft?: string;
  calloutRight?: string;
  loupeLabel?: string;
}

export interface ChaosSwarmParams {
  headline?: string;
  propSlug?: string;
  propPrompt?: string;
  swarmCount?: number;
}

export interface FreezeFrameTwistParams {
  stampText: string;
  sublabel?: string;
  sepia?: boolean;
}

/** Clamped linear/eased interpolation helper enforcing traps.md zero-overshoot rule. */
export function clampedProgress(localFrame: number, startF: number, durF: number): number {
  if (durF <= 0) return 1;
  return Math.max(0, Math.min(1, (localFrame - startF) / durF));
}
