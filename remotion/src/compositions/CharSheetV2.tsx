import React from 'react';
import {AbsoluteFill} from 'remotion';
import {loadFont as loadLilita} from '@remotion/google-fonts/LilitaOne';
import {loadFont as loadPoppins} from '@remotion/google-fonts/Poppins';
import {z} from 'zod';
import {GestureName} from '../kit/gestures';
import {MouthShape} from '../kit/face';
import {V2FaceState} from '../kit/v2/FaceV2';
import {HostA, HostV2Props} from '../kit/v2/HostA';
import {HostB} from '../kit/v2/HostB';
import {HostC} from '../kit/v2/HostC';
import {HostRobes} from '../kit/v2/HostRobes';
import {STYLE} from '../kit/v2/palette';

const {fontFamily: displayFont} = loadLilita();
const {fontFamily: uiFont} = loadPoppins('normal', {weights: ['600', '700', '800']});

export const CharSheetV2Schema = z.object({
  variant: z.enum(['A', 'B', 'C', 'ROBES']),
});

const META: Record<
  'A' | 'B' | 'C' | 'ROBES',
  {
    title: string;
    subtitle: string;
    quirk: string;
    swatches: Array<{name: string; hex: string}>;
    Component: React.FC<HostV2Props>;
    poseSize: number;
    faceTransform: string;
    mouthTransform: string;
  }
> = {
  A: {
    title: 'CONCEPT A — "MILO" (BIG-HEAD / SMALL-BODY)',
    subtitle: 'Newsroom Sleuth · Tilted Terracotta Newsie Cap · Protruding Cowlick · Tucked Yellow Pencil · Swinging Press Badge',
    quirk: 'Idle quirk: Wiggles tucked ear-pencil & bounces press-badge lanyard',
    swatches: [
      {name: 'Ink', hex: STYLE.ink},
      {name: 'Cream', hex: STYLE.cream},
      {name: 'Terracotta', hex: STYLE.terracotta},
      {name: 'Cobalt', hex: STYLE.cobalt},
      {name: 'Saffron', hex: STYLE.saffron},
      {name: 'Blush', hex: STYLE.blush},
    ],
    Component: HostA,
    poseSize: 280,
    faceTransform: 'translateY(62px) scale(1.62)',
    mouthTransform: 'translateY(34px) scale(2.0)',
  },
  B: {
    title: 'CONCEPT B — "BRAM" (TALL-LEAN)',
    subtitle: 'Eccentric Archivist · Bent-Tip Tall Hat · Asymmetric Capelet + 5-Seg Ribbon · Brass Monocle-Loupe · Crooked Bowtie',
    quirk: 'Idle quirk: Bowtie micro-twitches while monocle-loupe & bent hat-tip sway',
    swatches: [
      {name: 'Ink', hex: STYLE.ink},
      {name: 'Cream', hex: STYLE.cream},
      {name: 'Cobalt', hex: STYLE.cobalt},
      {name: 'Teal-Slate', hex: STYLE.tealSlate},
      {name: 'Warm Sand', hex: STYLE.sand},
      {name: 'Terracotta', hex: STYLE.terracotta},
    ],
    Component: HostB,
    poseSize: 285,
    faceTransform: 'translateY(96px) scale(1.9)',
    mouthTransform: 'translateY(62px) scale(2.25)',
  },
  C: {
    title: 'CONCEPT C — "OLLIE" (BLOCKY-ROUND)',
    subtitle: 'Workshop Tinkerer · Giant Back Wind-Up Key · Flipped-Up Visor Cap · Belly Ruler Pocket · Measuring-Tape Tail',
    quirk: 'Idle quirk: Back wind-up key ticks rhythmically & measuring-tape tail bobs',
    swatches: [
      {name: 'Ink', hex: STYLE.ink},
      {name: 'Cream', hex: STYLE.cream},
      {name: 'Teal-Slate', hex: STYLE.tealSlate},
      {name: 'Warm Sand', hex: STYLE.sand},
      {name: 'Saffron', hex: STYLE.saffron},
      {name: 'Terracotta', hex: STYLE.terracotta},
    ],
    Component: HostC,
    poseSize: 292,
    faceTransform: 'translateY(68px) scale(1.72)',
    mouthTransform: 'translateY(42px) scale(2.05)',
  },
  ROBES: {
    title: 'CONCEPT D — "CYRUS" (COOL SCHOLAR IN ROBES)',
    subtitle: 'Swept-Back Hair + Asymmetric Lock · Short Beard · Layered Cobalt & Sand Robes · Terracotta Sash + Medallion · Tucked Scroll',
    quirk: 'Idle quirk: Confident relaxed smirk, swaying forehead lock & 5-segment trailing waist sash',
    swatches: [
      {name: 'Ink', hex: STYLE.ink},
      {name: 'Cream', hex: STYLE.cream},
      {name: 'Cobalt', hex: STYLE.cobalt},
      {name: 'Terracotta', hex: STYLE.terracotta},
      {name: 'Warm Sand', hex: STYLE.sand},
      {name: 'Saffron', hex: STYLE.saffron},
    ],
    Component: HostRobes,
    poseSize: 290,
    faceTransform: 'translateY(82px) scale(1.85)',
    mouthTransform: 'translateY(68px) scale(1.92)',
  },
};

const POSES: Array<{gesture: GestureName; label: string}> = [
  {gesture: 'idle', label: 'IDLE'},
  {gesture: 'wave', label: 'WAVE'},
  {gesture: 'point', label: 'POINT'},
  {gesture: 'shrug', label: 'SHRUG'},
  {gesture: 'celebrate', label: 'CELEBRATE'},
  {gesture: 'shock', label: 'SHOCK'},
  {gesture: 'think', label: 'THINK'},
  {gesture: 'facepalm', label: 'FACEPALM'},
];

const FACE_STATES: Array<{face: V2FaceState; mouth: MouthShape; label: string}> = [
  {face: 'open', mouth: 'closed', label: 'OPEN'},
  {face: 'happy', mouth: 'smile', label: 'HAPPY'},
  {face: 'smirk', mouth: 'closed', label: 'SMIRK'},
  {face: 'shock', mouth: 'shockO', label: 'SHOCK'},
  {face: 'skeptical', mouth: 'closed', label: 'SKEPTICAL'},
  {face: 'angry', mouth: 'wide', label: 'ANGRY'},
  {face: 'blink', mouth: 'closed', label: 'BLINK'},
  {face: 'worried', mouth: 'small', label: 'WORRIED'},
];

const MOUTH_SHAPES: Array<{mouth: MouthShape; label: string}> = [
  {mouth: 'closed', label: '1. CLOSED'},
  {mouth: 'small', label: '2. SMALL (TEETH + TONGUE)'},
  {mouth: 'wide', label: '3. WIDE (TEETH + TONGUE)'},
  {mouth: 'bigD', label: '4. BIG-D (TEETH + TONGUE)'},
  {mouth: 'smile', label: '5. SMILE (TOOTHY GRIN)'},
];

export const CharSheetV2: React.FC<z.infer<typeof CharSheetV2Schema>> = ({variant}) => {
  const cfg = META[variant];
  const HostComp = cfg.Component;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#F6EFE6',
        padding: '30px 42px',
        fontFamily: uiFont,
        color: STYLE.ink,
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between',
      }}
    >
      {/* HEADER BAR */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          borderBottom: `5px solid ${STYLE.ink}`,
          paddingBottom: 12,
        }}
      >
        <div>
          <div
            style={{
              fontFamily: displayFont,
              fontSize: 52,
              color: STYLE.saffron,
              WebkitTextStroke: `3px ${STYLE.ink}`,
              paintOrder: 'stroke fill',
              textShadow: `4px 4px 0px ${STYLE.ink}`,
              lineHeight: 1.05,
            }}
          >
            {cfg.title}
          </div>
          <div style={{fontSize: 19, fontWeight: 700, marginTop: 4, color: '#4B3E4F'}}>
            {cfg.subtitle}
          </div>
          <div style={{fontSize: 16, fontWeight: 800, marginTop: 2, color: STYLE.terracotta}}>
            {cfg.quirk}
          </div>
        </div>

        {/* Master palette subset swatches */}
        <div style={{display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 8}}>
          <div style={{display: 'flex', gap: 10}}>
            {cfg.swatches.map((s) => (
              <div key={s.name} style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 3}}>
                <div
                  style={{
                    width: 40,
                    height: 40,
                    borderRadius: 10,
                    backgroundColor: s.hex,
                    border: `3.5px solid ${STYLE.ink}`,
                    boxShadow: `3px 3px 0px ${STYLE.ink}`,
                  }}
                />
                <span style={{fontSize: 12, fontWeight: 800}}>{s.name}</span>
              </div>
            ))}
          </div>
          <div
            style={{
              fontSize: 14,
              fontWeight: 800,
              backgroundColor: STYLE.ink,
              color: STYLE.saffron,
              padding: '4px 12px',
              borderRadius: 8,
            }}
          >
            INK #221B24 · 6px HERO / 4px PROP / 3px DETAIL
          </div>
        </div>
      </div>

      {/* MAIN ROW: 8 POSES (4x2) + SOLID BLACK SILHOUETTE TEST */}
      <div style={{display: 'grid', gridTemplateColumns: '4fr 1.15fr', gap: 20, marginTop: 16}}>
        <div style={{display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 16}}>
          {POSES.map((p) => (
            <div
              key={p.gesture}
              style={{
                backgroundColor: '#FFFFFF',
                border: `4px solid ${STYLE.ink}`,
                borderRadius: 20,
                boxShadow: `6px 6px 0px ${STYLE.ink}`,
                height: 365,
                position: 'relative',
                display: 'flex',
                alignItems: 'flex-end',
                justifyContent: 'center',
                overflow: 'hidden',
                paddingBottom: 38,
              }}
            >
              <div style={{transform: `translateY(${p.gesture === 'celebrate' ? 42 : 16}px)`}}>
                <HostComp gesture={p.gesture} staticPose size={cfg.poseSize} />
              </div>
              <div
                style={{
                  position: 'absolute',
                  bottom: 8,
                  left: 10,
                  right: 10,
                  textAlign: 'center',
                  fontSize: 18,
                  fontWeight: 800,
                  letterSpacing: 1,
                }}
              >
                {p.label}
              </div>
            </div>
          ))}
        </div>

        {/* BLACK-SILHOUETTE TEST PANEL */}
        <div
          style={{
            backgroundColor: '#FFFDF7',
            border: `5px solid ${STYLE.ink}`,
            borderRadius: 22,
            boxShadow: `7px 7px 0px ${STYLE.ink}`,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'space-between',
            padding: '16px 12px',
          }}
        >
          <div
            style={{
              backgroundColor: STYLE.ink,
              color: STYLE.cream,
              fontSize: 16,
              fontWeight: 800,
              padding: '6px 14px',
              borderRadius: 10,
              letterSpacing: 1,
            }}
          >
            SILHOUETTE TEST
          </div>
          <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18}}>
            <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
              <HostComp gesture="idle" staticPose size={285} silhouette />
              <span style={{fontSize: 14, fontWeight: 800, marginTop: -8}}>IDLE SILHOUETTE</span>
            </div>
            <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
              <HostComp gesture="wave" staticPose size={285} silhouette />
              <span style={{fontSize: 14, fontWeight: 800, marginTop: -8}}>WAVE SILHOUETTE</span>
            </div>
          </div>
          <div style={{fontSize: 13, fontWeight: 700, textAlign: 'center', color: '#4B3E4F'}}>
            Solid ink fill — instant shape read
          </div>
        </div>
      </div>

      {/* 8 FACE STATES ROW */}
      <div style={{marginTop: 14}}>
        <div style={{fontSize: 17, fontWeight: 800, marginBottom: 8, letterSpacing: 1}}>
          8 FACE STATES (2× EYE SCALE · SCLERA · PUPILS · EYELIDS · BROWS · CHEEKS)
        </div>
        <div style={{display: 'grid', gridTemplateColumns: 'repeat(8, 1fr)', gap: 14}}>
          {FACE_STATES.map((f) => (
            <div
              key={f.label}
              style={{
                backgroundColor: '#FFFDF7',
                border: `4px solid ${STYLE.ink}`,
                borderRadius: 16,
                boxShadow: `5px 5px 0px ${STYLE.ink}`,
                height: 232,
                position: 'relative',
                overflow: 'hidden',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <div style={{transform: cfg.faceTransform}}>
                <HostComp
                  gesture="idle"
                  staticPose
                  faceStateOverride={f.face}
                  mouthOverride={f.mouth}
                  size={230}
                />
              </div>
              <div
                style={{
                  position: 'absolute',
                  bottom: 6,
                  left: 6,
                  right: 6,
                  textAlign: 'center',
                  fontSize: 14,
                  fontWeight: 800,
                  backgroundColor: 'rgba(255, 253, 247, 0.94)',
                  borderRadius: 6,
                  padding: '2px 4px',
                }}
              >
                {f.label}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* 5 MOUTH SHAPES ROW */}
      <div style={{marginTop: 14}}>
        <div style={{fontSize: 17, fontWeight: 800, marginBottom: 8, letterSpacing: 1}}>
          5 SPEECH MOUTH SHAPES (WITH WHITE TEETH &amp; CORAL TONGUE)
        </div>
        <div style={{display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: 16}}>
          {MOUTH_SHAPES.map((m) => (
            <div
              key={m.label}
              style={{
                backgroundColor: '#FFFFFF',
                border: `4px solid ${STYLE.ink}`,
                borderRadius: 16,
                boxShadow: `5px 5px 0px ${STYLE.ink}`,
                height: 205,
                position: 'relative',
                overflow: 'hidden',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <div style={{transform: cfg.mouthTransform}}>
                <HostComp
                  gesture="idle"
                  staticPose
                  faceStateOverride="open"
                  mouthOverride={m.mouth}
                  size={230}
                />
              </div>
              <div
                style={{
                  position: 'absolute',
                  bottom: 6,
                  left: 8,
                  right: 8,
                  textAlign: 'center',
                  fontSize: 15,
                  fontWeight: 800,
                  backgroundColor: 'rgba(255, 255, 255, 0.95)',
                  borderRadius: 6,
                  padding: '3px 6px',
                }}
              >
                {m.label}
              </div>
            </div>
          ))}
        </div>
      </div>
    </AbsoluteFill>
  );
};
