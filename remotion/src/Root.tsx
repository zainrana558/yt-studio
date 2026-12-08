import {PuppetExportStill, PuppetExportSchema} from './compositions/PuppetExportStill';
import {PuppetGridTest} from './compositions/PuppetGridTest';
import {Reel3D, Reel3DSchema, calculateReel3DMetadata} from './compositions/Reel3D';
import React from 'react';
import {Composition, Still} from 'remotion';
import {CharacterSheet} from './compositions/CharacterSheet';
import {CharSheetV2, CharSheetV2Schema} from './compositions/CharSheetV2';
import {SidekickSheet} from './compositions/SidekickSheet';
import {
  BackdropBatchSheet,
  BackdropBatchSheetSchema,
} from './compositions/BackdropBatchSheet';
import {
  PropBatchSheet,
  PropBatchSheetSchema,
} from './compositions/PropBatchSheet';
import {
  BackdropSpriteStill,
  BackdropSpriteStillSchema,
} from './compositions/BackdropSpriteStill';
import {
  SETDRESS_DURATION_FRAMES,
  SETDRESS_FPS,
  SetDressTest15s,
  SetDressTest15sSchema,
} from './compositions/SetDressTest15s';
import {
  ROMAN_SHORT_DURATION_FRAMES,
  ROMAN_SHORT_FPS,
  RomanConcreteShort,
  RomanConcreteShortSchema,
} from './compositions/RomanConcreteShort';
import {
  NAPOLEON_DURATION_FRAMES,
  NAPOLEON_FPS,
  NapoleonRabbitsSchema,
  NapoleonRabbitsShort,
} from './compositions/NapoleonRabbitsShort';
import {
  PHASE2_TEST_FPS,
  PHASE2_TEST_FRAMES,
  Phase2VisualKitTest,
} from './compositions/Phase2VisualKitTest';
import {
  PHASE3_CAST_FPS,
  PHASE3_CAST_FRAMES,
  Phase3CastTest,
} from './compositions/Phase3CastTest';
import {
  calculateUniversalShortMetadata,
  UniversalShort,
  UniversalShortSchema,
} from './compositions/UniversalShort';
import {
  calculateThumbnailABMetadata,
  ThumbnailAB,
  ThumbnailABSchema,
} from './compositions/ThumbnailAB';
import {
  MOTION_TEST_DURATION,
  MotionTest,
  MotionTestSchema,
} from './compositions/MotionTest';
import {
  MotionTestV2,
  MotionTestV2Schema,
  V2_FPS,
  V2_TOTAL_FRAMES,
} from './compositions/MotionTestV2';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Still
        id="CharacterSheet"
        component={CharacterSheet}
        width={1920}
        height={1080}
      />
      <Still
        id="CharSheetA"
        component={CharSheetV2}
        width={2400}
        height={1600}
        schema={CharSheetV2Schema}
        defaultProps={{variant: 'A'}}
      />
      <Still
        id="CharSheetB"
        component={CharSheetV2}
        width={2400}
        height={1600}
        schema={CharSheetV2Schema}
        defaultProps={{variant: 'B'}}
      />
      <Still
        id="CharSheetC"
        component={CharSheetV2}
        width={2400}
        height={1600}
        schema={CharSheetV2Schema}
        defaultProps={{variant: 'C'}}
      />
      <Still
        id="CharSheetRobes"
        component={CharSheetV2}
        width={2400}
        height={1600}
        schema={CharSheetV2Schema}
        defaultProps={{variant: 'ROBES'}}
      />
      <Still
        id="SidekickSheet"
        component={SidekickSheet}
        width={1920}
        height={1120}
      />
      <Still
        id="BackdropsBatch1"
        component={BackdropBatchSheet}
        width={2400}
        height={1800}
        schema={BackdropBatchSheetSchema}
        defaultProps={{batch: 1}}
      />
      <Still
        id="BackdropsBatch2"
        component={BackdropBatchSheet}
        width={2400}
        height={1800}
        schema={BackdropBatchSheetSchema}
        defaultProps={{batch: 2}}
      />
      <Still
        id="PropsBatch1"
        component={PropBatchSheet}
        width={2400}
        height={1600}
        schema={PropBatchSheetSchema}
        defaultProps={{batch: 1}}
      />
      <Still
        id="PropsBatch2"
        component={PropBatchSheet}
        width={2400}
        height={1600}
        schema={PropBatchSheetSchema}
        defaultProps={{batch: 2}}
      />
      <Still
        id="PropsBatch3"
        component={PropBatchSheet}
        width={2400}
        height={1600}
        schema={PropBatchSheetSchema}
        defaultProps={{batch: 3}}
      />
      <Still
        id="PropsBatchGenerated"
        component={PropBatchSheet}
        width={2400}
        height={1600}
        schema={PropBatchSheetSchema}
        defaultProps={{batch: 99}}
      />
      <Still
        id="BackdropSpriteStill"
        component={BackdropSpriteStill}
        width={1080}
        height={1920}
        schema={BackdropSpriteStillSchema}
        defaultProps={{id: 'roman_street', variant: 'day'}}
      />
      <Composition
        id="MotionTest"
        component={MotionTest}
        durationInFrames={MOTION_TEST_DURATION}
        fps={30}
        width={1080}
        height={1920}
        schema={MotionTestSchema}
        defaultProps={{
          enableMotionBlur: true,
          motionBlurSamples: 8,
        }}
      />
      <Composition
        id="MotionTestV2"
        component={MotionTestV2}
        durationInFrames={V2_TOTAL_FRAMES}
        fps={V2_FPS}
        width={1080}
        height={1920}
        schema={MotionTestV2Schema}
        defaultProps={{
          enableMotionBlur: true,
          motionBlurSamples: 8,
          phase3TestMode: false,
        }}
      />
      <Composition
        id="SetDressTest15s"
        component={SetDressTest15s}
        durationInFrames={SETDRESS_DURATION_FRAMES}
        fps={SETDRESS_FPS}
        width={1080}
        height={1920}
        schema={SetDressTest15sSchema}
        defaultProps={{
          useCachedSprites: true,
          enableMotionBlur: false,
        }}
      />
      <Composition
        id="UniversalShort"
        component={UniversalShort}
        calculateMetadata={calculateUniversalShortMetadata}
        durationInFrames={945}
        fps={30}
        width={1080}
        height={1920}
        schema={UniversalShortSchema}
        defaultProps={{
          episodeSlug: 'phase4-fixture',
          debugCaptionPass: false,
        }}
      />
      <Composition
        id="ThumbnailAB"
        component={ThumbnailAB}
        calculateMetadata={calculateThumbnailABMetadata}
        durationInFrames={1}
        fps={30}
        width={1080}
        height={1920}
        schema={ThumbnailABSchema}
        defaultProps={{
          episodeSlug: 'phase4-fixture',
          variant: 'variant_a',
          aspect: 'vertical_9_16',
        }}
      />
      <Composition
        id="Phase3CastTest"
        component={Phase3CastTest}
        durationInFrames={PHASE3_CAST_FRAMES}
        fps={PHASE3_CAST_FPS}
        width={1080}
        height={1920}
      />
      <Composition
        id="Phase2VisualKitTest"
        component={Phase2VisualKitTest}
        durationInFrames={PHASE2_TEST_FRAMES}
        fps={PHASE2_TEST_FPS}
        width={1080}
        height={1920}
      />
      <Composition
        id="NapoleonRabbitsShort"
        component={NapoleonRabbitsShort}
        durationInFrames={NAPOLEON_DURATION_FRAMES}
        fps={NAPOLEON_FPS}
        width={1080}
        height={1920}
        schema={NapoleonRabbitsSchema}
        defaultProps={{
          musicVolume: 0.34,
          enableBoil: true,
        }}
      />
      <Composition
        id="RomanConcreteShort"
        component={RomanConcreteShort}
        durationInFrames={ROMAN_SHORT_DURATION_FRAMES}
        fps={ROMAN_SHORT_FPS}
        width={1080}
        height={1920}
        schema={RomanConcreteShortSchema}
        defaultProps={{
          useCachedSprites: true,
          enableMotionBlur: false,
          motionBlurSamples: 6,
          musicVolume: 0.34,
          enableBoil: true,
        }}
      />
      <Still
        id="PuppetGridTest"
        component={PuppetGridTest}
        width={1920}
        height={1400}
      />
      <Composition
        id="Reel3D"
        component={Reel3D}
        calculateMetadata={calculateReel3DMetadata}
        durationInFrames={1740}
        fps={30}
        width={720}
        height={1280}
        schema={Reel3DSchema}
        defaultProps={{
          episodeSlug: 'napoleon-rabbits',
        }}
      />
      <Still
        id="PuppetExportStill"
        component={PuppetExportStill}
        width={512}
        height={640}
        schema={PuppetExportSchema}
        defaultProps={{char: 'farmer_jack', emotion: 'angry', action: 'idle', facing: 'right'}}
      />
    </>
  );
};
