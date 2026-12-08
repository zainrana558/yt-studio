import React from 'react';
import {AbsoluteFill, Audio, CalculateMetadataFunction, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {z} from 'zod';
import {
  CaptionChunk,
  Captions3D,
  ChannelConfig,
  EndCard3D,
  EndCardSpec,
  FontLoader3D,
  HookCard3D,
  HookCardSpec,
  Watermark3D,
} from '../kit/v3/Captions3D';
import {AnchorsData, Shot3D, ShotAnchorBinding} from '../kit/v3/Shot3D';

export const Reel3DSchema = z.object({
  episodeSlug: z.string(),
  shotsData: z.any().optional(),
  anchorsByShot: z.record(z.string(), z.any()).optional(),
  channelConfig: z.any().optional(),
});

export type Reel3DProps = z.infer<typeof Reel3DSchema>;

interface ShotRecord {
  id: string;
  start: number;
  end: number;
  kit: string;
  plate: string;
  anchors_file?: string;
  fg_matte?: string | null;
  fg_overlay?: string | null;
  camera_preset: string;
  lighting_preset: 'night_moon' | 'golden_hour' | 'lantern_night' | 'overcast';
  flash_cut_in?: boolean;
  prop_gag?: string | null;
  label?: string | null;
  scene_action?: string;
  anchors: ShotAnchorBinding[];
  caption_chunks: CaptionChunk[];
}

interface ShotsV2Doc {
  schema_version: string;
  episode_slug: string;
  title: string;
  fps: number;
  width: number;
  height: number;
  duration_sec: number;
  audio?: {vo?: string; music?: string};
  hook_card?: HookCardSpec;
  end_card?: EndCardSpec;
  shots: ShotRecord[];
}

export const calculateReel3DMetadata: CalculateMetadataFunction<Reel3DProps> = async ({props}) => {
  const slug = props.episodeSlug;
  let shotsData: ShotsV2Doc | null = (props.shotsData as ShotsV2Doc) ?? null;
  if (!shotsData) {
    const res = await fetch(staticFile(`episodes/${slug}/shots.json`));
    shotsData = (await res.json()) as ShotsV2Doc;
  }

  let channelConfig: ChannelConfig | undefined = props.channelConfig as ChannelConfig | undefined;
  if (!channelConfig) {
    try {
      const cres = await fetch(staticFile('channel.json'));
      if (cres.ok) channelConfig = (await cres.json()) as ChannelConfig;
    } catch {
      channelConfig = undefined;
    }
  }

  const anchorsByShot: Record<string, AnchorsData> = {...((props.anchorsByShot as Record<string, AnchorsData>) ?? {})};
  for (const s of shotsData.shots) {
    const rel = s.anchors_file ?? s.plate.replace(/plate\.mp4$/, 'anchors.json');
    if (!anchorsByShot[s.id]) {
      try {
        const ares = await fetch(staticFile(`episodes/${slug}/${rel}`));
        if (ares.ok) anchorsByShot[s.id] = (await ares.json()) as AnchorsData;
      } catch {
        // Fallback grid anchors in Shot3D
      }
    }
  }

  const fps = shotsData.fps || 30;
  const durationInFrames = Math.max(30, Math.round(shotsData.duration_sec * fps));

  return {
    durationInFrames,
    fps,
    width: shotsData.width || 720,
    height: shotsData.height || 1280,
    props: {
      ...props,
      shotsData,
      anchorsByShot,
      channelConfig,
    },
  };
};

export const Reel3D: React.FC<Reel3DProps> = ({episodeSlug, shotsData, anchorsByShot, channelConfig}) => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const doc = shotsData as ShotsV2Doc | undefined;
  if (!doc) return <AbsoluteFill style={{backgroundColor: '#000'}} />;

  const currentSec = frame / Math.max(1, fps);
  const totalSec = durationInFrames / Math.max(1, fps);
  const remainingSec = Math.max(0, totalSec - currentSec);

  const allCaptions: CaptionChunk[] = doc.shots.flatMap((s) => s.caption_chunks ?? []);
  const endCardSpec: EndCardSpec | undefined = doc.end_card ?? (channelConfig as ChannelConfig | undefined)?.end_card;

  return (
    <AbsoluteFill style={{backgroundColor: '#080B12'}}>
      <FontLoader3D />
      {/* Audio tracks */}
      {doc.audio?.vo && <Audio src={staticFile(doc.audio.vo)} volume={1.0} />}
      {doc.audio?.music && <Audio src={staticFile(doc.audio.music)} volume={0.22} loop />}

      {/* Hard-cut 3D Shots */}
      {doc.shots.map((shot, idx) => {
        const from = Math.round(shot.start * fps);
        const nextFrom = idx < doc.shots.length - 1 ? Math.round(doc.shots[idx + 1].start * fps) : durationInFrames;
        const dur = Math.max(1, nextFrom - from);
        const emphasisFrames = (shot.caption_chunks ?? [])
          .filter((c) => c.emphasis)
          .map((c) => Math.max(0, Math.round((c.start - shot.start) * fps)));
        return (
          <Sequence key={shot.id} from={from} durationInFrames={dur}>
            <Shot3D
              platePath={`episodes/${episodeSlug}/${shot.plate}`}
              fgMattePath={shot.fg_matte ? `episodes/${episodeSlug}/${shot.fg_matte}` : null}
              fgOverlayPath={shot.fg_overlay ? `episodes/${episodeSlug}/${shot.fg_overlay}` : null}
              anchorsData={(anchorsByShot as Record<string, AnchorsData> | undefined)?.[shot.id] ?? null}
              bindings={shot.anchors}
              lightingPreset={shot.lighting_preset}
              cameraPreset={shot.camera_preset}
              emphasisFrames={emphasisFrames}
              flashCutIn={Boolean(shot.flash_cut_in)}
              label={shot.label}
              sceneAction={shot.scene_action ?? 'none'}
              seed={idx + 1}
            />
          </Sequence>
        );
      })}

      {/* Persistent Overlays: Watermark, Hook Card, 1-3 Word Captions, End Card */}
      <Watermark3D channel={channelConfig as ChannelConfig | undefined} />
      {doc.hook_card && <HookCard3D hook={doc.hook_card} currentSec={currentSec} />}
      <Captions3D chunks={allCaptions} currentSec={currentSec} />
      {endCardSpec && <EndCard3D endCard={endCardSpec} remainingSec={remainingSec} />}
    </AbsoluteFill>
  );
};
