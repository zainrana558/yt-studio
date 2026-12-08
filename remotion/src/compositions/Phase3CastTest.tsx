import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {ArtDirectionStage} from '../kit/ArtDirectionStage';
import {ThemeProvider, useStudioTheme} from '../kit/ThemeContext';
import {LayeredBackdrop} from '../kit/LayeredBackdrop';
import {MainCharacter, MainCharacterFraming, RhubarbViseme} from '../kit/v2/MainCharacter';
import {CastCharacterSpec, CastRig} from '../kit/v2/CastRig';
import {OpenBoneBridge} from '../kit/v2/OpenBoneBridge';
import {MotionVerb} from '../kit/v2/motionVerbs';
import {EmotionPreset} from '../kit/face';
import {displayFont, uiFont} from '../kit/fonts';
import castDataRaw from '../../../episodes/napoleon-rabbits/cast.json';
import humanOboneRaw from './humanBaseRig.json';

export const PHASE3_CAST_FPS = 30;
export const PHASE3_CAST_FRAMES = 300; // 10.0s @ 30fps

const CAST_SPECS = (castDataRaw as {supporting_cast: CastCharacterSpec[]}).supporting_cast;
const VISEMES: RhubarbViseme[] = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H'];

interface ProofBeat {
  label: string;
  verb: MotionVerb;
  emotion: EmotionPreset;
  framing: MainCharacterFraming;
  castIdx: number;
  castVerb: MotionVerb;
}

const PROOF_BEATS: ProofBeat[] = [
  {label: '1. EXPLAIN + STOUT NAPOLEON', verb: 'explain_one_hand', emotion: 'explaining', framing: 'full', castIdx: 0, castVerb: 'march_proud'},
  {label: '2. SMUG + LANKY BERTHIER', verb: 'arms_crossed_smug', emotion: 'smug', framing: 'waistUp', castIdx: 1, castVerb: 'chin_think'},
  {label: '3. THINK + HOPPING RABBIT', verb: 'chin_think', emotion: 'skeptical', framing: 'full', castIdx: 2, castVerb: 'hop_squash_stretch'},
  {label: '4. MASKED CLOSEUP BUST', verb: 'double_take_shock', emotion: 'shock', framing: 'closeupBust', castIdx: 0, castVerb: 'hands_up_panic'},
  {label: '5. POINT REVEAL + SMEAR', verb: 'point_reveal', emotion: 'excited', framing: 'full', castIdx: 1, castVerb: 'walk_brisk'},
  {label: '6. PANIC + OPENBONE RIG', verb: 'hands_up_panic', emotion: 'worried', framing: 'waistUp', castIdx: 2, castVerb: 'hop_squash_stretch'},
];

const Phase3CastInner: React.FC = () => {
  const frame = useCurrentFrame();
  const theme = useStudioTheme();

  const beatLen = 50; // 1.667s per beat x 6 beats = 300 frames (10.0s)
  const beatIdx = Math.min(PROOF_BEATS.length - 1, Math.floor(frame / beatLen));
  const beatStart = beatIdx * beatLen;
  const beat = PROOF_BEATS[beatIdx];
  const castSpec = CAST_SPECS[beat.castIdx];

  // Deterministic lip-sync viseme cycling on 2s
  const viseme = VISEMES[Math.floor(frame / 4) % VISEMES.length];

  // Smooth 30fps camera push (while characters step on 2s!)
  const camScale = interpolate(frame % beatLen, [0, beatLen], [1.0, 1.04]);

  return (
    <ArtDirectionStage
      enableBoil={false}
      grainOpacity={theme.grainOpacity}
      vignetteOpacity={theme.vignetteOpacity}
      crispOverlay={
        <>
          {/* Top beat label pill (razor-sharp outside filters) */}
          <div style={{position: 'absolute', top: 68, left: 48, right: 48, display: 'flex', justifyContent: 'center'}}>
            <div
              style={{
                background: theme.accentSecondary,
                border: `6px solid ${theme.ink}`,
                borderRadius: 22,
                padding: '14px 34px',
                color: theme.highlight,
                fontFamily: uiFont,
                fontWeight: 800,
                fontSize: 32,
                letterSpacing: 1.5,
              }}
            >
              {beat.label}
            </div>
          </div>

          {/* Crisp caption bar at y=71.5% */}
          <div
            style={{
              position: 'absolute',
              top: '71.5%',
              left: 48,
              right: 48,
              display: 'flex',
              justifyContent: 'center',
              gap: 20,
              whiteSpace: 'nowrap',
            }}
          >
            <span
              style={{
                fontFamily: displayFont,
                fontSize: 68,
                color: '#FFFFFF',
                WebkitTextStroke: `9px ${theme.ink}`,
                paintOrder: 'stroke fill',
              }}
            >
              On-2s
            </span>
            <span
              style={{
                fontFamily: displayFont,
                fontSize: 68,
                color: theme.captionActiveColor,
                WebkitTextStroke: `9px ${theme.ink}`,
                paintOrder: 'stroke fill',
              }}
            >
              {beat.verb.replace(/_/g, ' ')}
            </span>
          </div>
        </>
      }
    >
      <LayeredBackdrop camera={{scale: camScale, translateX: 0, translateY: 0}} horizonY={1255}>
        {/* Supporting Cast Rig on the right (hidden on solo closeupBust beat 4 so zero overlay collision!) */}
        {beat.framing !== 'closeupBust' && (
          <div
            style={{
              position: 'absolute',
              left: 560,
              bottom: 585,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
            }}
          >
            <CastRig
              spec={castSpec}
              verb={beat.castVerb}
              verbStartFrame={beatStart}
              emotion={beat.emotion}
              viseme={viseme}
              size={castSpec.build === 'animal_rabbit' ? 320 : 380}
            />
          </div>
        )}

        {/* OpenBoneBridge live canvas render badge on beat 6 to prove .obone runtime rendering */}
        {beatIdx === 5 && (
          <div style={{position: 'absolute', left: 375, top: 340, opacity: 0.92}}>
            <OpenBoneBridge
              document={humanOboneRaw as any}
              verb="march_proud"
              verbStartFrame={beatStart}
              width={260}
              height={310}
              preferCanvas
            />
          </div>
        )}

        {/* Main Character (Cyrus) — masked closeupBust/waistUp anchored cleanly with zero shoe leakage! */}
        {beat.framing === 'closeupBust' ? (
          <div
            style={{
              position: 'absolute',
              left: 150,
              bottom: 0, // Anchored cleanly to y=1920 with explicit SVG clipPath (zero shoe stubs!)
              display: 'flex',
              alignItems: 'flex-end',
            }}
          >
            <MainCharacter
              hostMode="costumed"
              costumeSkin="archival_vest"
              framing="closeupBust"
              emotion={beat.emotion}
              viseme={viseme}
              verb={beat.verb}
              verbStartFrame={beatStart}
              size={780}
            />
          </div>
        ) : (
          <div
            style={{
              position: 'absolute',
              left: 70,
              bottom: beat.framing === 'waistUp' ? 585 : 585,
              display: 'flex',
              alignItems: 'flex-end',
            }}
          >
            <MainCharacter
              hostMode="costumed"
              costumeSkin="archival_vest"
              framing={beat.framing}
              emotion={beat.emotion}
              viseme={viseme}
              verb={beat.verb}
              verbStartFrame={beatStart}
              size={beat.framing === 'waistUp' ? 460 : 410}
            />
          </div>
        )}
      </LayeredBackdrop>
    </ArtDirectionStage>
  );
};

export const Phase3CastTest: React.FC = () => (
  <ThemeProvider theme="archival_history">
    <Phase3CastInner />
  </ThemeProvider>
);
