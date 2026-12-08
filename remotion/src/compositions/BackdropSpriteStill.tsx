import React from 'react';
import {AbsoluteFill} from 'remotion';
import {z} from 'zod';
import {Backdrop, BackdropId, BackdropVariant} from '../kit/backdrops';

export const BackdropSpriteStillSchema = z.object({
  id: z.string().default('roman_street'),
  variant: z.enum(['day', 'night']).default('day'),
});

export const BackdropSpriteStill: React.FC<z.infer<typeof BackdropSpriteStillSchema>> = ({
  id,
  variant,
}) => (
  <AbsoluteFill>
    <Backdrop id={id as BackdropId} variant={variant as BackdropVariant} animate={false} timeSec={1.5} />
  </AbsoluteFill>
);
