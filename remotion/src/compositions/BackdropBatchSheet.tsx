import React from 'react';
import {AbsoluteFill} from 'remotion';
import {loadFont as loadLilita} from '@remotion/google-fonts/LilitaOne';
import {loadFont as loadPoppins} from '@remotion/google-fonts/Poppins';
import {z} from 'zod';
import {Backdrop, BACKDROP_GROUND_Y, BACKDROP_META, BackdropId, BackdropVariant} from '../kit/backdrops';
import {HostRobes} from '../kit/v2/HostRobes';
import {STYLE} from '../kit/v2/palette';
import {GestureName} from '../kit/gestures';

const {fontFamily: displayFont} = loadLilita();
const {fontFamily: labelFont} = loadPoppins('normal', {weights: ['600', '800']});

export const BackdropBatchSheetSchema = z.object({
  batch: z.number().int().min(1).max(5).default(1),
});

const BATCH_SPECS: Record<
  number,
  {
    heading: string;
    subtitle: string;
    items: Array<{id: BackdropId; dayGesture: GestureName; nightGesture: GestureName}>;
  }
> = {
  1: {
    heading: 'WORLD KIT 1 — BACKDROPS BATCH 1 (SCENES 1–4 OF 20)',
    subtitle:
      '6 Parallax Layers · 35+ Drawn Elements · Day & Night Variants · Cyrus Scale Check (1.00 u grounded at y = 1480)',
    items: [
      {id: 'roman_street', dayGesture: 'present', nightGesture: 'point'},
      {id: 'greek_cliff', dayGesture: 'wave', nightGesture: 'idle'},
      {id: 'egyptian_desert', dayGesture: 'point', nightGesture: 'think'},
      {id: 'medieval_castle', dayGesture: 'idea', nightGesture: 'leanIn'},
    ],
  },
  2: {
    heading: 'WORLD KIT 1 — BACKDROPS BATCH 2 (SCENES 5–8 OF 20)',
    subtitle:
      '6 Parallax Layers · 35+ Drawn Elements · Day & Night Variants · Cyrus Scale Check (1.00 u grounded at y = 1480)',
    items: [
      {id: 'jungle', dayGesture: 'wave', nightGesture: 'think'},
      {id: 'snowy_mountain', dayGesture: 'present', nightGesture: 'idle'},
      {id: 'volcano_lake', dayGesture: 'shock', nightGesture: 'point'},
      {id: 'ocean_floor', dayGesture: 'idea', nightGesture: 'celebrate'},
    ],
  },
};

const Panel9x16: React.FC<{
  id: BackdropId;
  variant: BackdropVariant;
  gesture: GestureName;
  title: string;
}> = ({id, variant, gesture, title}) => {
  // Native 1080x1920 scaled down cleanly to 424x754 so 4x2 fits comfortably in 2400x1800 with crisp borders & labels
  const scale = 424 / 1080;
  const HOST_SIZE = 1220;
  const HOST_TOP = Math.round(BACKDROP_GROUND_Y - (430 / 470) * HOST_SIZE);

  return (
    <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 8}}>
      <div
        style={{
          width: 424,
          height: 754,
          borderRadius: 18,
          overflow: 'hidden',
          border: `5px solid ${STYLE.ink}`,
          boxShadow: `7px 7px 0px ${STYLE.ink}`,
          position: 'relative',
          backgroundColor: STYLE.ink,
        }}
      >
        <div
          style={{
            width: 1080,
            height: 1920,
            transform: `scale(${scale})`,
            transformOrigin: 'top left',
            position: 'relative',
          }}
        >
          <Backdrop id={id} variant={variant} panX={0} animate={false} timeSec={variant === 'day' ? 1.2 : 2.6} />

          {/* Hero Cyrus standing on EXACT shared ground plane y = 1480 at 1.00 u scale (~51% height) */}
          <div
            style={{
              position: 'absolute',
              left: '50%',
              top: HOST_TOP,
              transform: 'translateX(-50%)',
            }}
          >
            <HostRobes gesture={gesture} staticPose size={HOST_SIZE} />
          </div>

          {/* Subtle badge top-left inside scene for instant sheet readability */}
          <div
            style={{
              position: 'absolute',
              top: 38,
              left: 38,
              backgroundColor: variant === 'day' ? STYLE.saffron : STYLE.cobalt,
              color: variant === 'day' ? STYLE.ink : STYLE.cream,
              border: `5px solid ${STYLE.ink}`,
              borderRadius: 14,
              padding: '8px 20px',
              fontFamily: labelFont,
              fontSize: 34,
              fontWeight: 800,
              letterSpacing: 1,
            }}
          >
            {variant.toUpperCase()} · 1.00u
          </div>
        </div>
      </div>

      <span
        style={{
          fontFamily: labelFont,
          fontSize: 18,
          fontWeight: 800,
          color: STYLE.ink,
          letterSpacing: 0.4,
        }}
      >
        {title} ({variant.toUpperCase()})
      </span>
    </div>
  );
};

export const BackdropBatchSheet: React.FC<z.infer<typeof BackdropBatchSheetSchema>> = ({batch = 1}) => {
  const spec = BATCH_SPECS[batch] ?? BATCH_SPECS[1];

  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#F6EFE6',
        padding: '32px 56px',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between',
      }}
    >
      {/* Header */}
      <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: `4px solid ${STYLE.ink}`, paddingBottom: 14}}>
        <div>
          <div
            style={{
              fontFamily: displayFont,
              fontSize: 44,
              color: STYLE.saffron,
              WebkitTextStroke: `2.5px ${STYLE.ink}`,
              paintOrder: 'stroke fill',
              textShadow: `3px 3px 0px ${STYLE.ink}`,
              letterSpacing: 1,
            }}
          >
            {spec.heading}
          </div>
          <div style={{fontFamily: labelFont, fontSize: 18, fontWeight: 600, color: STYLE.ink, opacity: 0.85, marginTop: 4}}>
            {spec.subtitle}
          </div>
        </div>
        <div
          style={{
            backgroundColor: STYLE.ink,
            color: STYLE.cream,
            borderRadius: 12,
            padding: '10px 18px',
            fontFamily: labelFont,
            fontSize: 16,
            fontWeight: 800,
          }}
        >
          STYLE BIBLE · INK #221B24 · 1080×1920 9:16
        </div>
      </div>

      {/* Row 1: DAY VARIANTS */}
      <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 14}}>
        {spec.items.map((item) => {
          const meta = BACKDROP_META.find((m) => m.id === item.id);
          return (
            <Panel9x16
              key={`${item.id}-day`}
              id={item.id}
              variant="day"
              gesture={item.dayGesture}
              title={meta?.title ?? item.id}
            />
          );
        })}
      </div>

      {/* Row 2: NIGHT VARIANTS */}
      <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 14}}>
        {spec.items.map((item) => {
          const meta = BACKDROP_META.find((m) => m.id === item.id);
          return (
            <Panel9x16
              key={`${item.id}-night`}
              id={item.id}
              variant="night"
              gesture={item.nightGesture}
              title={meta?.title ?? item.id}
            />
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
