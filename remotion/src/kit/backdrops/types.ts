export type BackdropVariant = 'day' | 'night';

export type BackdropId =
  | 'roman_street'
  | 'greek_cliff'
  | 'egyptian_desert'
  | 'medieval_castle'
  | 'jungle'
  | 'snowy_mountain'
  | 'volcano_lake'
  | 'ocean_floor';

export interface BackdropProps {
  variant?: BackdropVariant;
  /** Optional horizontal camera pan in px (-120..+120) to drive 6-layer parallax */
  panX?: number;
  /** Enable ambient animation via Remotion useCurrentFrame (default true) */
  animate?: boolean;
  /** Optional explicit time in seconds (handy for still sheets or preview frames) */
  timeSec?: number;
}

export interface BackdropMeta {
  id: BackdropId;
  title: string;
  batch: number;
  layers: number;
  elementsEstimate: number;
  ambient: string;
}

/** Shared ground plane contact Y in 1080x1920 backdrop coordinates (matches HostRobes GROUND_Y!) */
export const BACKDROP_GROUND_Y = 1480;
