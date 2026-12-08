import React from 'react';
import {BackdropId, BackdropMeta, BackdropProps} from './types';
import {
  EgyptianDesertBackdrop,
  GreekCliffBackdrop,
  MedievalCastleBackdrop,
  RomanStreetBackdrop,
} from './batch1';
import {
  JungleBackdrop,
  OceanFloorBackdrop,
  SnowyMountainBackdrop,
  VolcanoLakeBackdrop,
} from './batch2';

export * from './types';
export * from './batch1';
export * from './batch2';

export const BACKDROP_REGISTRY: Partial<Record<BackdropId, React.FC<BackdropProps>>> = {
  roman_street: RomanStreetBackdrop,
  greek_cliff: GreekCliffBackdrop,
  egyptian_desert: EgyptianDesertBackdrop,
  medieval_castle: MedievalCastleBackdrop,
  jungle: JungleBackdrop,
  snowy_mountain: SnowyMountainBackdrop,
  volcano_lake: VolcanoLakeBackdrop,
  ocean_floor: OceanFloorBackdrop,
};

export const BACKDROP_META: BackdropMeta[] = [
  {
    id: 'roman_street',
    title: 'Ancient Roman Street',
    batch: 1,
    layers: 6,
    elementsEstimate: 38,
    ambient: 'Drifting clouds, birds, swaying banner & olive sprigs, flickering street braziers, twinkling stars (night)',
  },
  {
    id: 'greek_cliff',
    title: 'Greek Sea Cliff',
    batch: 1,
    layers: 6,
    elementsEstimate: 36,
    ambient: 'Rotating windmill sails, rolling Aegean waves, bobbing sailboat, seagulls, drifting clouds, glowing lantern (night)',
  },
  {
    id: 'egyptian_desert',
    title: 'Egyptian Desert & Pyramids',
    batch: 1,
    layers: 6,
    elementsEstimate: 36,
    ambient: 'Swaying oasis palm fronds, drifting sand wisps, clouds, birds, flickering obelisk brazier, starfield & full moon (night)',
  },
  {
    id: 'medieval_castle',
    title: 'Medieval Castle',
    batch: 1,
    layers: 6,
    elementsEstimate: 40,
    ambient: 'Flapping keep pennants, flickering wall torches, drifting clouds & birds, glowing arrow-slits (night)',
  },
  {
    id: 'jungle',
    title: 'Jungle',
    batch: 2,
    layers: 6,
    elementsEstimate: 38,
    ambient: 'Cascading waterfall foam & mist, swaying vines & fronds, perched toucan, drifting leaves (day), glowing fireflies (night)',
  },
  {
    id: 'snowy_mountain',
    title: 'Snowy Mountain',
    batch: 2,
    layers: 6,
    elementsEstimate: 38,
    ambient: 'Gently falling snowflakes, rising chalet chimney smoke, drifting alpine clouds, shimmering northern aurora & lantern (night)',
  },
  {
    id: 'volcano_lake',
    title: 'Volcano Lake',
    batch: 2,
    layers: 6,
    elementsEstimate: 36,
    ambient: 'Billowing crater smoke plume, pulsing lava veins & lake reflections, rippling caldera water, rising glowing embers',
  },
  {
    id: 'ocean_floor',
    title: 'Deep Ocean Floor',
    batch: 2,
    layers: 6,
    elementsEstimate: 40,
    ambient: 'Underwater sunbeams (day) or glowing jellyfish (night), gliding manta ray, swimming fish school, swaying kelp, rising bubbles',
  },
];

export const Backdrop: React.FC<BackdropProps & {id: BackdropId}> = ({id, ...props}) => {
  const Comp = BACKDROP_REGISTRY[id];
  if (!Comp) return null;
  return <Comp {...props} />;
};
