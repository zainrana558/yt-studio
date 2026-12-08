import React, {createContext, useContext} from 'react';

export type GenreThemeId =
  | 'archival_history'
  | 'blueprint_science'
  | 'editorial_mystery'
  | 'warm_storybook';

export interface StudioTheme {
  id: GenreThemeId;
  label: string;
  /** Primary espresso/navy ink (never pure #000000) */
  ink: string;
  /** Warm paper / canvas highlight */
  paper: string;
  /** Secondary paper shadow / stone */
  sand: string;
  /** Primary hero accent */
  accentPrimary: string;
  /** Secondary cool/structural accent */
  accentSecondary: string;
  /** Energy / active highlight (captions, markers, gold hardware) */
  highlight: string;
  /** Foliage / muted teal balance */
  muted: string;
  /** Sky gradient top -> bottom */
  skyTop: string;
  skyMid: string;
  skyBottom: string;
  /** Far horizon silhouette fill */
  horizonFar: string;
  /** Midground terrain fill */
  midTerrain: string;
  /** Foreground ground plane fill */
  ground: string;
  /** Map ocean & landmass fills */
  mapOcean: string;
  mapLand: string;
  mapLandHighlight: string;
  mapRoute: string;
  /** Paper grain opacity (0.04 - 0.12) */
  grainOpacity: number;
  /** Warm edge vignette opacity */
  vignetteOpacity: number;
  /** Active caption word color (single locked color per episode) */
  captionActiveColor: string;
}

/**
 * Tactile Illustrated Atlas theme presets — strictly adhering to STYLE_LOCK.md
 * and .agent/memory/taste_and_dos_donts.md (zero glassmorphism, zero cyberpunk neon).
 */
export const STUDIO_THEMES: Record<GenreThemeId, StudioTheme> = {
  archival_history: {
    id: 'archival_history',
    label: 'Archival Cut-Paper History',
    ink: '#221B24',
    paper: '#FFF4E4',
    sand: '#E3C79E',
    accentPrimary: '#D95D39',
    accentSecondary: '#2E5B9A',
    highlight: '#F4B942',
    muted: '#3D6B7D',
    skyTop: '#3B6F9E',
    skyMid: '#8EC1DE',
    skyBottom: '#F5E7CE',
    horizonFar: '#6C8A99',
    midTerrain: '#8AA168',
    ground: '#CBB187',
    mapOcean: '#C7DCE6',
    mapLand: '#EAD7B5',
    mapLandHighlight: '#2E5B9A',
    mapRoute: '#D95D39',
    grainOpacity: 0.08,
    vignetteOpacity: 0.22,
    captionActiveColor: '#FFE600',
  },
  blueprint_science: {
    id: 'blueprint_science',
    label: 'Drafted Blueprint Science',
    ink: '#1A2433',
    paper: '#F4F1EA',
    sand: '#D4C3A3',
    accentPrimary: '#D95D39',
    accentSecondary: '#224778',
    highlight: '#F4B942',
    muted: '#3A727A',
    skyTop: '#1D3557',
    skyMid: '#375A82',
    skyBottom: '#D9E4EC',
    horizonFar: '#46627F',
    midTerrain: '#5D7B8E',
    ground: '#C7BDA8',
    mapOcean: '#1F3A5F',
    mapLand: '#D9C8A9',
    mapLandHighlight: '#D95D39',
    mapRoute: '#F4B942',
    grainOpacity: 0.07,
    vignetteOpacity: 0.24,
    captionActiveColor: '#FFE600',
  },
  editorial_mystery: {
    id: 'editorial_mystery',
    label: 'Editorial Twilight Mystery',
    ink: '#1E1824',
    paper: '#F6ECE0',
    sand: '#C9B193',
    accentPrimary: '#C84B31',
    accentSecondary: '#344966',
    highlight: '#F2B84B',
    muted: '#4A6B6E',
    skyTop: '#232942',
    skyMid: '#4C5270',
    skyBottom: '#D8B899',
    horizonFar: '#3A405A',
    midTerrain: '#545B6E',
    ground: '#8C7A6B',
    mapOcean: '#2D3A4F',
    mapLand: '#D5C3A6',
    mapLandHighlight: '#C84B31',
    mapRoute: '#F2B84B',
    grainOpacity: 0.09,
    vignetteOpacity: 0.28,
    captionActiveColor: '#FFE600',
  },
  warm_storybook: {
    id: 'warm_storybook',
    label: 'Warm Gouache Storybook',
    ink: '#221B24',
    paper: '#FFF6E8',
    sand: '#E6CCA3',
    accentPrimary: '#D95D39',
    accentSecondary: '#2E5B9A',
    highlight: '#F4B942',
    muted: '#4B7F6E',
    skyTop: '#4A8BC2',
    skyMid: '#A5D2EA',
    skyBottom: '#FFF4E4',
    horizonFar: '#7DA07A',
    midTerrain: '#8EAD72',
    ground: '#DFC79F',
    mapOcean: '#B7D9E8',
    mapLand: '#F2DFC0',
    mapLandHighlight: '#D95D39',
    mapRoute: '#2E5B9A',
    grainOpacity: 0.07,
    vignetteOpacity: 0.20,
    captionActiveColor: '#FFE600',
  },
};

const ThemeContext = createContext<StudioTheme>(STUDIO_THEMES.archival_history);

export const ThemeProvider: React.FC<{
  theme?: GenreThemeId | StudioTheme;
  children: React.ReactNode;
}> = ({theme = 'archival_history', children}) => {
  const resolved = typeof theme === 'string' ? STUDIO_THEMES[theme] : theme;
  return <ThemeContext.Provider value={resolved}>{children}</ThemeContext.Provider>;
};

export function useStudioTheme(): StudioTheme {
  return useContext(ThemeContext);
}
