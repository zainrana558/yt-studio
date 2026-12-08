import React from 'react';
import {AbsoluteFill, CalculateMetadataFunction, staticFile} from 'remotion';
import {z} from 'zod';
import {ArtDirectionStage} from '../kit/ArtDirectionStage';
import {ThemeProvider, useStudioTheme} from '../kit/ThemeContext';
import {LayeredBackdrop} from '../kit/LayeredBackdrop';
import {MainCharacter} from '../kit/v2/MainCharacter';
import {VaultAssetLoader} from '../kit/VaultAssetLoader';
import {displayFont} from '../kit/fonts';
import {EpisodeDirection} from '../kit/archetypes';

export const ThumbnailABSchema = z.object({
  episodeSlug: z.string().default('phase4-fixture'),
  variant: z.enum(['variant_a', 'variant_b', 'variant_c']).default('variant_a'),
  aspect: z.enum(['vertical_9_16', 'landscape_16_9']).default('vertical_9_16'),
  loadedDirection: z.any().optional(),
});

export type ThumbnailABProps = z.infer<typeof ThumbnailABSchema>;

export const calculateThumbnailABMetadata: CalculateMetadataFunction<ThumbnailABProps> = async ({props}) => {
  let direction: EpisodeDirection = {
    episodeSlug: props.episodeSlug,
    title: props.episodeSlug,
    genre: 'history',
    theme: 'archival_history',
    motionProfile: 'snappy_comic',
    hostMode: 'costumed',
    costumeSkin: 'archival_vest',
    thumbnail: {
      variantA: {hookText: 'LOST TO BUNNIES', accentWord: 'BUNNIES', emotion: 'shock'},
      variantB: {hookText: '1,000 RABBITS WON', accentWord: '1,000', emotion: 'excited'},
      variantC: {hookText: 'EMPEROR RETREATED!', accentWord: 'RETREATED!', emotion: 'smug'},
    },
  };
  try {
    const res = await fetch(staticFile(`episodes/${props.episodeSlug}/direction.json`));
    if (res.ok) direction = (await res.json()) as EpisodeDirection;
  } catch {
    // use default
  }

  const isLandscape = props.aspect === 'landscape_16_9';
  return {
    fps: 30,
    durationInFrames: 1,
    width: isLandscape ? 1920 : 1080,
    height: isLandscape ? 1080 : 1920,
    props: {
      ...props,
      loadedDirection: direction,
    },
  };
};

const ThumbnailABInner: React.FC<{
  direction: EpisodeDirection;
  variant: 'variant_a' | 'variant_b' | 'variant_c';
  aspect: 'vertical_9_16' | 'landscape_16_9';
}> = ({direction, variant, aspect}) => {
  const theme = useStudioTheme();
  const spec =
    variant === 'variant_b'
      ? direction.thumbnail.variantB
      : variant === 'variant_c'
        ? direction.thumbnail.variantC
        : direction.thumbnail.variantA;

  // Enforce max 4 words for instant 120px mobile squint readability
  const words = spec.hookText.trim().split(/\s+/).slice(0, 4);
  const isLandscape = aspect === 'landscape_16_9';

  // Single-variable A/B differences (keeps max 3 dominant colors: ink, accentSecondary/Primary, highlight)
  const emotion = spec.emotion ?? (variant === 'variant_a' ? 'shock' : variant === 'variant_b' ? 'excited' : 'smug');
  const verb = variant === 'variant_a' ? 'double_take_shock' : variant === 'variant_b' ? 'point_reveal' : 'arms_crossed_smug';

  return (
    <ArtDirectionStage
      enableBoil={false}
      grainOpacity={0.07}
      vignetteOpacity={0.28}
      crispOverlay={
        <div
          style={{
            position: 'absolute',
            top: isLandscape ? 90 : 150,
            left: isLandscape ? 90 : 60,
            right: isLandscape ? 680 : 60,
            display: 'flex',
            flexWrap: 'wrap',
            justifyContent: isLandscape ? 'flex-start' : 'center',
            gap: 20,
          }}
        >
          {words.map((w, i) => {
            const isAccent = spec.accentWord && w.toUpperCase().includes(spec.accentWord.toUpperCase());
            return (
              <span
                key={i}
                style={{
                  fontFamily: displayFont,
                  fontSize: isLandscape ? 132 : 138,
                  lineHeight: 0.98,
                  color: isAccent ? theme.highlight : '#FFFFFF',
                  WebkitTextStroke: `14px ${theme.ink}`,
                  paintOrder: 'stroke fill',
                  textShadow: `8px 8px 0px ${theme.ink}`,
                }}
              >
                {w}
              </span>
            );
          })}
        </div>
      }
    >
      <LayeredBackdrop horizonY={isLandscape ? 780 : 1280}>
        {/* Hero Prop (single clean silhouette) */}
        <VaultAssetLoader
          slug={spec.propSlug ?? 'prop_01_bicorne_hat'}
          fallbackPrompt="iconic historical silhouette prop"
          label={spec.accentWord ?? 'HERO PROP'}
          x={isLandscape ? 520 : 280}
          y={isLandscape ? 720 : 880}
          size={isLandscape ? 380 : 380}
          rotationDeg={-8}
          episodeSlug={direction.episodeSlug}
        />

        {/* Expressive Masked MainCharacter Bust (never overlaps top text!) */}
        <div
          style={{
            position: 'absolute',
            right: isLandscape ? 70 : 40,
            bottom: 0,
          }}
        >
          <MainCharacter
            hostMode="costumed"
            costumeSkin={direction.costumeSkin}
            framing="closeupBust"
            emotion={emotion}
            viseme={emotion === 'shock' ? 'D' : 'C'}
            verb={verb}
            size={isLandscape ? 780 : 760}
          />
        </div>
      </LayeredBackdrop>
    </ArtDirectionStage>
  );
};

export const ThumbnailAB: React.FC<ThumbnailABProps> = ({variant, aspect, loadedDirection}) => {
  const dir = loadedDirection as EpisodeDirection | undefined;
  if (!dir) return <AbsoluteFill style={{backgroundColor: '#221B24'}} />;
  return (
    <ThemeProvider theme={dir.theme}>
      <ThumbnailABInner direction={dir} variant={variant} aspect={aspect} />
    </ThemeProvider>
  );
};
