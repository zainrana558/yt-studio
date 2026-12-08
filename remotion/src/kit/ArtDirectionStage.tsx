import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';

export interface ArtDirectionStageProps {
  /** Main animated 2D scene content (receives hand-drawn boiled-line SVG filter when enableBoil=true). */
  children: React.ReactNode;
  /** Crisp UI/caption/title layer rendered OUTSIDE the boiled-line filter so text stays razor-sharp. */
  crispOverlay?: React.ReactNode;
  /** Enable ~7.5 fps hand-drawn outline boil (default: true). */
  enableBoil?: boolean;
  /** Displacement intensity for hand-drawn boil in px (default: 2.0). */
  boilScale?: number;
  /** Opacity of procedural fractal-noise paper grain overlay (default: 0.07). */
  grainOpacity?: number;
  /** Edge opacity of warm radial vignette (default: 0.22). */
  vignetteOpacity?: number;
  /** Background fill behind the stage (default: Espresso Ink #221B24). */
  backgroundColor?: string;
}

/**
 * Global Post-Processing & Hand-Crafted 2D Art Direction Wrapper:
 * 1. Global SVG `<filter id="handDrawnBoil">` (fractalNoise baseFrequency=0.018, numOctaves=2,
 *    seed stepped at ~7.5 fps, feDisplacementMap scale=2.0) applied ONLY to scene art.
 * 2. Opt-out `crispOverlay` slot so captions & typography stay razor-sharp without displacement.
 * 3. Procedural tileable SVG fractal-noise paper grain (`opacity: 0.07`, `mixBlendMode: "multiply"`).
 * 4. Soft warm radial vignette (`rgba(15, 10, 5, 0.22)` at edges).
 */
export const ArtDirectionStage: React.FC<ArtDirectionStageProps> = ({
  children,
  crispOverlay,
  enableBoil = true,
  boilScale = 2.0,
  grainOpacity = 0.07,
  vignetteOpacity = 0.22,
  backgroundColor = '#221B24',
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  // Step boil seed at ~7.5 fps (every 4 frames @ 30fps, every 8 frames @ 60fps)
  const boilHoldFrames = Math.max(1, Math.round(fps / 7.5));
  const boilSeed = Math.floor(frame / boilHoldFrames) + 1;

  return (
    <AbsoluteFill style={{backgroundColor, overflow: 'hidden'}}>
      {/* Global SVG Filter Definitions (zero layout footprint) */}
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

          <filter id="proceduralPaperGrain" x="0%" y="0%" width="100%" height="100%">
            <feTurbulence
              type="fractalNoise"
              baseFrequency="0.72"
              numOctaves={3}
              stitchTiles="stitch"
              seed={17}
              result="grain"
            />
            <feColorMatrix type="saturate" values="0" in="grain" result="monoGrain" />
            <feComponentTransfer in="monoGrain">
              <feFuncR type="linear" slope={1.35} intercept={-0.12} />
              <feFuncG type="linear" slope={1.32} intercept={-0.12} />
              <feFuncB type="linear" slope={1.24} intercept={-0.12} />
            </feComponentTransfer>
          </filter>
        </defs>
      </svg>

      {/* SCENE ART LAYER (Hand-drawn boiled-line displacement applied here!) */}
      <AbsoluteFill
        style={{
          filter: enableBoil ? 'url(#handDrawnBoil)' : undefined,
          overflow: 'hidden',
        }}
      >
        {children}
      </AbsoluteFill>

      {/* PROCEDURAL PAPER GRAIN OVERLAY (multiply blend, static seed so paper texture stays grounded) */}
      {grainOpacity > 0 && (
        <AbsoluteFill
          style={{
            opacity: grainOpacity,
            mixBlendMode: 'multiply',
            pointerEvents: 'none',
          }}
        >
          <svg width="100%" height="100%" viewBox="0 0 1080 1920" preserveAspectRatio="none">
            <rect width={1080} height={1920} filter="url(#proceduralPaperGrain)" />
          </svg>
        </AbsoluteFill>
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

      {/* CRISP OPT-OUT OVERLAY (Captions, callout stamps & UI stay razor-sharp!) */}
      {crispOverlay && (
        <AbsoluteFill style={{pointerEvents: 'none'}}>
          {crispOverlay}
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
