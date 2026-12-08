import React from 'react';
import {AbsoluteFill, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

export interface ArtDirectionStageProps {
  /** Main animated 2D scene content (receives optional hand-drawn boiled-line SVG filter). */
  children: React.ReactNode;
  /** Crisp UI/caption/title layer rendered OUTSIDE the boiled-line filter so text stays razor-sharp. */
  crispOverlay?: React.ReactNode;
  /** Enable ~7.5 fps hand-drawn outline boil (default: true). */
  enableBoil?: boolean;
  /** Displacement intensity for hand-drawn boil in px (default: 2.0). */
  boilScale?: number;
  /** Opacity of pre-baked lightweight paper grain PNG overlay (default: 0.08). */
  grainOpacity?: number;
  /** Cycle pre-baked grain PNG tiles at ~7.5 fps for subtle organic film texture (default: false = grounded paper). */
  animateGrain?: boolean;
  /** Edge opacity of warm radial vignette (default: 0.22). */
  vignetteOpacity?: number;
  /** Background fill behind the stage (default: Espresso Ink #221B24). */
  backgroundColor?: string;
}

const GRAIN_TILES = [
  'textures/grain_0.png',
  'textures/grain_1.png',
  'textures/grain_2.png',
  'textures/grain_3.png',
];

/**
 * Global Post-Processing & Hand-Crafted 2D Art Direction Wrapper (4 vCPU Optimized):
 * 1. Pre-baked lightweight 256x256 warm paper grain PNG tiles (replaces heavy per-frame
 *    1080x1920 SVG fractalNoise turbulence for dramatically faster CPU renders).
 * 2. Optional SVG `<filter id="handDrawnBoil">` (~7.5 fps) applied ONLY to scene art.
 * 3. Opt-out `crispOverlay` slot strictly OUTSIDE boil filters so captions & text stay razor-sharp.
 * 4. Soft warm radial vignette (`rgba(15, 10, 5, 0.22)` at edges).
 */
export const ArtDirectionStage: React.FC<ArtDirectionStageProps> = ({
  children,
  crispOverlay,
  enableBoil = true,
  boilScale = 2.0,
  grainOpacity = 0.08,
  animateGrain = false,
  vignetteOpacity = 0.22,
  backgroundColor = '#221B24',
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  const boilHoldFrames = Math.max(1, Math.round(fps / 7.5));
  const boilStep = Math.floor(frame / boilHoldFrames);
  const boilSeed = boilStep + 1;
  const grainFile = GRAIN_TILES[animateGrain ? boilStep % GRAIN_TILES.length : 0];

  return (
    <AbsoluteFill style={{backgroundColor, overflow: 'hidden'}}>
      {/* Optional lightweight hand-drawn boil filter (only mounted when enableBoil=true) */}
      {enableBoil && (
        <svg
          width={0}
          height={0}
          style={{position: 'absolute', width: 0, height: 0, pointerEvents: 'none'}}
          aria-hidden="true"
        >
          <defs>
            <filter id="handDrawnBoil" x="-4%" y="-4%" width="108%" height="108%" colorInterpolationFilters="sRGB">
              <feTurbulence
                type="fractalNoise"
                baseFrequency="0.018"
                numOctaves={2}
                seed={boilSeed}
                result="boilNoise"
              />
              <feDisplacementMap
                in="SourceGraphic"
                in2="boilNoise"
                scale={boilScale}
                xChannelSelector="R"
                yChannelSelector="G"
              />
            </filter>
          </defs>
        </svg>
      )}

      {/* SCENE ART LAYER */}
      <AbsoluteFill
        style={{
          filter: enableBoil ? 'url(#handDrawnBoil)' : undefined,
          overflow: 'hidden',
        }}
      >
        {children}
      </AbsoluteFill>

      {/* PRE-BAKED LIGHTWEIGHT PAPER GRAIN PNG OVERLAY (fast 4 vCPU tile!) */}
      {grainOpacity > 0 && (
        <AbsoluteFill
          style={{
            opacity: grainOpacity,
            mixBlendMode: 'multiply',
            backgroundImage: `url(${staticFile(grainFile)})`,
            backgroundRepeat: 'repeat',
            backgroundSize: '256px 256px',
            pointerEvents: 'none',
          }}
        />
      )}

      {/* SOFT WARM RADIAL VIGNETTE */}
      {vignetteOpacity > 0 && (
        <AbsoluteFill
          style={{
            background: `radial-gradient(ellipse at 50% 48%, rgba(15, 10, 5, 0) 54%, rgba(15, 10, 5, ${vignetteOpacity}) 100%)`,
            pointerEvents: 'none',
          }}
        />
      )}

      {/* CRISP OPT-OUT OVERLAY (Captions & typography stay strictly outside boil filters!) */}
      {crispOverlay && (
        <AbsoluteFill style={{pointerEvents: 'none'}}>
          {crispOverlay}
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
