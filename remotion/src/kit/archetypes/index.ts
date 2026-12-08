import React from 'react';
import {ArchetypeId, ArchetypeSceneProps} from './types';
import {MapCampaignScene} from './MapCampaignScene';
import {DocumentRevealScene} from './DocumentRevealScene';
import {EscalatingCounterScene} from './EscalatingCounterScene';
import {SplitContrastScene} from './SplitContrastScene';
import {CharacterConfrontationScene} from './CharacterConfrontationScene';
import {DiagramCutawayScene} from './DiagramCutawayScene';
import {ChaosSwarmScene} from './ChaosSwarmScene';
import {FreezeFrameTwistScene} from './FreezeFrameTwistScene';
import {ReactionPunchlineScene} from './ReactionPunchlineScene';

export const ARCHETYPE_REGISTRY: Record<ArchetypeId, React.FC<ArchetypeSceneProps>> = {
  MapCampaignScene,
  DocumentRevealScene,
  EscalatingCounterScene,
  SplitContrastScene,
  CharacterConfrontationScene,
  DiagramCutawayScene,
  ChaosSwarmScene,
  FreezeFrameTwistScene,
  ReactionPunchlineScene,
};

export * from './types';
export {
  MapCampaignScene,
  DocumentRevealScene,
  EscalatingCounterScene,
  SplitContrastScene,
  CharacterConfrontationScene,
  DiagramCutawayScene,
  ChaosSwarmScene,
  FreezeFrameTwistScene,
  ReactionPunchlineScene,
};
