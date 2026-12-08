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
    </>
  );
};
