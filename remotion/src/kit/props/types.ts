export type PropIdleMotion = 'bob' | 'spin' | 'pulse' | 'wobble' | 'flicker';
export type PropEnterMotion = 'pop' | 'drop-bounce' | 'slide-in' | 'spin-in';
export type PropAnchor = 'center' | 'bottom';
export type PropCategory = 'history' | 'science' | 'nature' | 'tech_ui' | 'vehicles_buildings';

export interface PropManifestEntry {
  id: string;
  label: string;
  category: PropCategory;
  batch: number;
  tags: string[];
  nouns: string[];
  /** Relative size in Host units (Host = 1.00u; handheld 0.18..0.32u, medium 0.35..0.55u, large 0.60..1.05u) */
  size: number;
  anchor: PropAnchor;
  /** 2 recommended idle motion presets */
  idle: [PropIdleMotion, PropIdleMotion];
  /** 3 recommended entrance motion presets */
  enter: [PropEnterMotion, PropEnterMotion, PropEnterMotion];
}

export interface PropComponentProps {
  id: string;
  /** Rendered pixel box size (square SVG container) */
  sizePx?: number;
  /** Active idle preset (defaults to manifest idle[0]; pass 'none' for static sheets) */
  idle?: PropIdleMotion | 'none';
  /** Active entrance preset (defaults to manifest enter[0]; pass 'none' for static sheets) */
  enter?: PropEnterMotion | 'none';
  /** Frame when entrance starts */
  enterFrame?: number;
  /** Static mode disables animation (for reference sheets) */
  staticPose?: boolean;
  /** Optional slide direction when enter === 'slide-in' */
  slideFrom?: 'left' | 'right' | 'bottom';
}
