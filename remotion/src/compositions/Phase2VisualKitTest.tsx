import React from 'react';
import {Easing, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {ArtDirectionStage} from '../kit/ArtDirectionStage';
import {ThemeProvider, useStudioTheme} from '../kit/ThemeContext';
import {LayeredBackdrop} from '../kit/LayeredBackdrop';
import {RealMapEngine} from '../kit/RealMapEngine';
import {FlubberMorph, RoughRect, TaperedStroke} from '../kit/InkPrimitives';
import {VaultAssetLoader} from '../kit/VaultAssetLoader';
import {displayFont, uiFont} from '../kit/fonts';

export const PHASE2_TEST_FPS = 60;
export const PHASE2_TEST_FRAMES = 180; // 3.0s @ 60fps

// Bicorne hat silhouette -> Rabbit head silhouette for flubber comic gag morph
const BICORNE_PATH = 'M -110 25 Q 0 -85 110 25 Q 55 40 0 32 Q -55 40 -110 25 Z';
const RABBIT_PATH =
  'M -52 55 C -74 35 -70 -10 -44 -28 L -52 -112 C -54 -132 -26 -132 -20 -110 L -8 -42 L 8 -42 L 20 -110 C 26 -132 54 -132 52 -112 L 44 -28 C 70 -10 74 35 52 55 C 24 72 -24 72 -52 55 Z';

// Sweeping hand-inked underline curve for perfect-freehand TaperedStroke
const FLOURISH_POINTS: [number, number][] = Array.from({length: 28}, (_, i) => {
  const u = i / 27;
  const x = 140 + u * 800;
  const y = 1045 + Math.sin(u * Math.PI * 1.4) * 18 - u * 12;
  return [x, y];
});

const Phase2VisualKitInner: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const theme = useStudioTheme();
  const sec = frame / Math.max(1, fps);

  const ease = Easing.bezier(0.22, 1, 0.36, 1);
  const routeP = ease(Math.max(0, Math.min(1, (sec - 0.15) / 2.1)));
  const strokeP = ease(Math.max(0, Math.min(1, (sec - 0.3) / 1.4)));
  const morphP = ease(Math.max(0, Math.min(1, (sec - 0.5) / 1.7)));

  const camScale = interpolate(sec, [0, 3], [1.0, 1.05]);
  const camTx = interpolate(sec, [0, 3], [-14, 14]);
  const camTy = interpolate(sec, [0, 3], [8, -10]);

  return (
    <ArtDirectionStage
      enableBoil
      boilScale={1.6}
      grainOpacity={theme.grainOpacity}
      animateGrain
      vignetteOpacity={theme.vignetteOpacity}
      crispOverlay={
        <>
          {/* Crisp caption bar strictly outside boiled-line filter at y = 71.5% */}
          <div
            style={{
              position: 'absolute',
              top: '71.5%',
              left: 48,
              right: 48,
              display: 'flex',
              justifyContent: 'center',
              gap: 24,
              whiteSpace: 'nowrap',
            }}
          >
            <span
              style={{
                fontFamily: displayFont,
                fontSize: 74,
                color: '#FFFFFF',
                WebkitTextStroke: `10px ${theme.ink}`,
                paintOrder: 'stroke fill',
                textShadow: '0px 6px 10px rgba(0,0,0,0.45)',
              }}
            >
              Tactile
            </span>
            <span
              style={{
                fontFamily: displayFont,
                fontSize: 74,
                color: theme.captionActiveColor,
                WebkitTextStroke: `10px ${theme.ink}`,
                paintOrder: 'stroke fill',
                textShadow: '0px 6px 10px rgba(0,0,0,0.45)',
              }}
            >
              Illustrated
            </span>
            <span
              style={{
                fontFamily: displayFont,
                fontSize: 74,
                color: '#FFFFFF',
                WebkitTextStroke: `10px ${theme.ink}`,
                paintOrder: 'stroke fill',
                textShadow: '0px 6px 10px rgba(0,0,0,0.45)',
              }}
            >
              Atlas
            </span>
          </div>
        </>
      }
    >
      <LayeredBackdrop camera={{scale: camScale, translateX: camTx, translateY: camTy}} horizonY={1320}>
        {/* Real Offline Europe Map (d3-geo + world-atlas) with Paris -> Berlin -> Tilsit route */}
        <div style={{position: 'absolute', left: 60, top: 155}}>
          <RealMapEngine
            region="europe"
            width={960}
            height={780}
            highlightIds={['250', '276', '616']}
            routeWaypoints={[
              [2.35, 48.85], // Paris
              [13.4, 52.52], // Berlin
              [21.88, 55.08], // Tilsit
            ]}
            routeProgress={routeP}
            pins={[
              {name: 'PARIS', coords: [2.35, 48.85], revealAt: 0.05},
              {name: 'BERLIN', coords: [13.4, 52.52], revealAt: 0.45},
              {name: 'TILSIT 1807', coords: [21.88, 55.08], revealAt: 0.85},
            ]}
          />
        </div>

        {/* Tapered Ink Flourish (perfect-freehand) + Rough.js Card + Flubber Hat->Rabbit Morph */}
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
          {/* perfect-freehand variable-width ink stroke */}
          <TaperedStroke points={FLOURISH_POINTS} progress={strokeP} size={15} thinning={0.68} fill={theme.ink} />

          {/* Rough.js sketchy archival card */}
          <RoughRect
            x={90}
            y={1085}
            width={480}
            height={220}
            fill={theme.paper}
            stroke={theme.ink}
            fillStyle="solid"
            strokeWidth={5}
            seed={1807}
          />
          <text x={330} y={1140} textAnchor="middle" fill={theme.ink} fontSize={24} fontWeight={800} fontFamily={uiFont}>
            FLUBBER MORPH ({Math.round(morphP * 100)}%)
          </text>

          {/* Flubber smooth SVG shape-to-shape morph (Bicorne Hat -> Rabbit) */}
          <FlubberMorph
            fromPath={BICORNE_PATH}
            toPath={RABBIT_PATH}
            progress={morphP}
            fill={theme.accentPrimary}
            stroke={theme.ink}
            strokeWidth={6}
            transform="translate(330, 1235) scale(0.88)"
          />
        </svg>

        {/* VaultAssetLoader demonstrating STYLE_LOCK code-drawn fallback + missing_assets queueing */}
        <VaultAssetLoader
          slug="prop_01_bicorne_hat"
          fallbackPrompt="Napoleon black wool bicorne hat with tricolor cockade"
          label="VAULT PROP"
          x={805}
          y={1195}
          size={225}
          episodeSlug="phase2-visual-kit-test"
        />
      </LayeredBackdrop>
    </ArtDirectionStage>
  );
};

export const Phase2VisualKitTest: React.FC = () => (
  <ThemeProvider theme="archival_history">
    <Phase2VisualKitInner />
  </ThemeProvider>
);
