import React from 'react';
import {Img, staticFile} from 'remotion';
import {useStudioTheme} from './ThemeContext';
import {RoughCircle, RoughRect} from './InkPrimitives';
import {uiFont} from './fonts';
import assetCatalogRaw from '../../../.agent/memory/asset_catalog.json';

interface CatalogAsset {
  id: string;
  path: string;
  category: string;
}

const CATALOG_ASSETS: CatalogAsset[] = ((assetCatalogRaw as {assets?: CatalogAsset[]})?.assets ?? []);

export interface MissingAssetEntry {
  slug: string;
  prompt: string;
  category: 'prop' | 'backdrop';
  requestedBy?: string;
}

/**
 * In-memory queue of missing vault assets encountered during render/dry-run.
 * Paired with colab/missing_assets.json so unattended batches never halt.
 */
const MISSING_QUEUE = new Map<string, MissingAssetEntry>();

export function getQueuedMissingAssets(): MissingAssetEntry[] {
  return Array.from(MISSING_QUEUE.values());
}

/** Resolve whether a vault cutout PNG already exists in remotion/public/vault/ or asset_catalog.json. */
export function resolveVaultAsset(slug: string): string | null {
  const clean = slug.replace(/^prop:/, '').replace(/\.png$/i, '');
  const found = CATALOG_ASSETS.find(
    (a) =>
      a.path.endsWith(`/${clean}.png`) &&
      (a.path.startsWith('remotion/public/') || a.category === 'prop'),
  );
  if (found && found.path.startsWith('remotion/public/')) {
    return found.path.replace(/^remotion\/public\//, '');
  }
  return null;
}

export interface VaultAssetLoaderProps {
  /** Prop slug in the vault (e.g. "prop_01_bicorne_hat") */
  slug: string;
  /** Prompt description queued to colab/missing_assets.json if asset is absent */
  fallbackPrompt: string;
  /** Display label for clean code-drawn stand-in badge when raster prop is not forged yet */
  label?: string;
  size?: number;
  x?: number;
  y?: number;
  rotationDeg?: number;
  episodeSlug?: string;
  /** Optional custom code-drawn fallback SVG node */
  customFallback?: React.ReactNode;
}

/**
 * Loads a Colab-forged transparent raster prop from the local vault.
 * If missing, records it for `colab/missing_assets.json` and renders a clean,
 * STYLE_LOCK-matched code-drawn stand-in so unattended batches never crash.
 */
export const VaultAssetLoader: React.FC<VaultAssetLoaderProps> = ({
  slug,
  fallbackPrompt,
  label,
  size = 220,
  x = 0,
  y = 0,
  rotationDeg = 0,
  episodeSlug,
  customFallback,
}) => {
  const theme = useStudioTheme();
  const resolvedPublicPath = resolveVaultAsset(slug);

  if (!resolvedPublicPath && !MISSING_QUEUE.has(slug)) {
    MISSING_QUEUE.set(slug, {
      slug,
      prompt: fallbackPrompt,
      category: 'prop',
      requestedBy: episodeSlug,
    });
  }

  return (
    <div
      style={{
        position: 'absolute',
        left: x - size / 2,
        top: y - size / 2,
        width: size,
        height: size,
        transform: rotationDeg ? `rotate(${rotationDeg.toFixed(1)}deg)` : undefined,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        pointerEvents: 'none',
      }}
    >
      {resolvedPublicPath ? (
        <Img
          src={staticFile(resolvedPublicPath)}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'contain',
            filter: 'drop-shadow(0px 8px 10px rgba(34, 27, 36, 0.22))',
          }}
        />
      ) : customFallback ? (
        customFallback
      ) : (
        <svg width={size} height={size} viewBox="0 0 220 220">
          <RoughRect
            x={14}
            y={14}
            width={192}
            height={192}
            fill={theme.paper}
            stroke={theme.ink}
            fillStyle="solid"
            strokeWidth={5}
            seed={slug.length * 13}
          />
          <RoughCircle
            cx={110}
            cy={94}
            diameter={92}
            fill={theme.highlight}
            stroke={theme.ink}
            fillStyle="hachure"
            seed={slug.length * 7}
          />
          <text
            x={110}
            y={176}
            textAnchor="middle"
            fill={theme.ink}
            fontSize={18}
            fontWeight={800}
            fontFamily={uiFont}
          >
            {(label ?? slug.replace(/^prop_\d+_/, '').replace(/_/g, ' ')).toUpperCase().slice(0, 16)}
          </text>
        </svg>
      )}
    </div>
  );
};
