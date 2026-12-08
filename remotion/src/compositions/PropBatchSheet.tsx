import React from 'react';
import {AbsoluteFill} from 'remotion';
import {loadFont as loadLilita} from '@remotion/google-fonts/LilitaOne';
import {loadFont as loadPoppins} from '@remotion/google-fonts/Poppins';
import {z} from 'zod';
import {Prop, PROP_MANIFEST} from '../kit/props';
import {STYLE} from '../kit/v2/palette';

const {fontFamily: displayFont} = loadLilita();
const {fontFamily: labelFont} = loadPoppins('normal', {weights: ['600', '800']});

export const PropBatchSheetSchema = z.object({
  batch: z.number().int().min(1).max(99).default(1),
});

const BATCH_TITLES: Record<number, {title: string; subtitle: string}> = {
  1: {
    title: 'WORLD KIT 2 — PROPS BATCH 1: HISTORY (20 / 150)',
    subtitle: 'Style Bible Ink #221B24 · 4px Outer / 3px Detail · Flat Cel-Shadow + Highlight · 2 Idle + 3 Enter Motion Presets Each',
  },
  2: {
    title: 'WORLD KIT 2 — PROPS BATCH 2: SCIENCE (40 / 150)',
    subtitle: 'Style Bible Ink #221B24 · 4px Outer / 3px Detail · Flat Cel-Shadow + Highlight · 2 Idle + 3 Enter Motion Presets Each',
  },
  3: {
    title: 'WORLD KIT 2 — PROPS BATCH 3: NATURE (60 / 150)',
    subtitle: 'Style Bible Ink #221B24 · 4px Outer / 3px Detail · Flat Cel-Shadow + Highlight · 2 Idle + 3 Enter Motion Presets Each',
  },
  99: {
    title: 'PROP MAPPER — AUTO-GENERATED HOUSE-STYLE PROPS CHECK SHEET',
    subtitle: 'Generated automatically by scripts/prop_mapper.py & added to assets/library/props.json',
  },
};

export const PropBatchSheet: React.FC<z.infer<typeof PropBatchSheetSchema>> = ({batch = 1}) => {
  const items = PROP_MANIFEST.filter((p) => p.batch === batch);
  const meta = BATCH_TITLES[batch] ?? {title: `PROPS BATCH ${batch}`, subtitle: ''};

  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#F6EFE6',
        padding: '32px 54px',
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
            {meta.title}
          </div>
          <div style={{fontFamily: labelFont, fontSize: 17, fontWeight: 600, color: STYLE.ink, opacity: 0.85, marginTop: 4}}>
            {meta.subtitle}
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
          {items.length} PROPS · assets/library/props.json
        </div>
      </div>

      {/* 5x4 Grid of 20 Props */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(5, 1fr)',
          gridTemplateRows: 'repeat(4, 1fr)',
          gap: 20,
          flex: 1,
          marginTop: 22,
        }}
      >
        {items.map((item) => (
          <div
            key={item.id}
            style={{
              backgroundColor: STYLE.white,
              border: `4px solid ${STYLE.ink}`,
              borderRadius: 20,
              boxShadow: `6px 6px 0px ${STYLE.ink}`,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'space-between',
              padding: '14px 12px 12px',
            }}
          >
            <div style={{width: '100%', display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
              <span
                style={{
                  fontFamily: labelFont,
                  fontSize: 13,
                  fontWeight: 800,
                  color: STYLE.ink,
                  backgroundColor: '#F3E7D4',
                  border: `2px solid ${STYLE.ink}`,
                  borderRadius: 8,
                  padding: '2px 8px',
                }}
              >
                {item.size.toFixed(2)}u · {item.anchor}
              </span>
              <span style={{fontFamily: labelFont, fontSize: 12, fontWeight: 600, color: STYLE.ink, opacity: 0.65}}>
                {item.idle.join(' / ')}
              </span>
            </div>

            <div style={{flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
              <Prop id={item.id} sizePx={188} staticPose />
            </div>

            <div style={{textAlign: 'center'}}>
              <div style={{fontFamily: labelFont, fontSize: 18, fontWeight: 800, color: STYLE.ink}}>
                {item.label}
              </div>
              <div style={{fontFamily: labelFont, fontSize: 12, fontWeight: 600, color: STYLE.cobalt, marginTop: 1}}>
                {item.id}
              </div>
            </div>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};
