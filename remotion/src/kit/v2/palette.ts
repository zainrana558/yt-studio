/**
 * Master 8-color Style Bible palette (no pure black, no default violet/green/red-white stripes).
 * Each color ships with its ~20% darker flat cel-shadow hex.
 */
export const STYLE = {
  ink: '#221B24', // Master dark ink (NOT pure black)
  cream: '#FFF4E4',
  creamShadow: '#DECBB1',
  saffron: '#F4B942',
  saffronShadow: '#C78D20',
  terracotta: '#D95D39',
  terracottaShadow: '#AA3E20',
  cobalt: '#2E5B9A',
  cobaltShadow: '#1E4070',
  tealSlate: '#3E7E8C',
  tealSlateShadow: '#2B5D69',
  sand: '#E3C08D',
  sandShadow: '#BD9862',
  blush: '#F28482',
  blushShadow: '#C75D5B',
  // Reserved utility colors
  white: '#FFFFFF',
  mouthDark: '#4A1A22',
} as const;

export const STROKE = {
  hero: 6,
  prop: 4,
  detail: 3,
} as const;
