import React from 'react';
import {AbsoluteFill} from 'remotion';
import {z} from 'zod';
import {EmuPuppet} from '../kit/v3/EmuPuppet';
import {Puppet, PuppetAction, PuppetEmotion} from '../kit/v3/Puppet';

export const PuppetExportSchema = z.object({
  char: z.string(),
  emotion: z.string(),
  action: z.string(),
  facing: z.enum(['left', 'right']).default('right'),
});

export const PuppetExportStill: React.FC<z.infer<typeof PuppetExportSchema>> = ({
  char,
  emotion,
  action,
  facing,
}) => {
  return (
    <AbsoluteFill style={{backgroundColor: 'transparent'}}>
      <div style={{position: 'absolute', left: '50%', top: '89%'}}>
        {char === 'emu' || char === 'emu_bib' || char === 'emu_hat' ? (
          <EmuPuppet
            variant={char}
            emotion={emotion as PuppetEmotion}
            action={action as PuppetAction}
            facing={facing}
            scale={2.1}
            seed={3}
          />
        ) : (
          <Puppet
            character={char}
            emotion={emotion as PuppetEmotion}
            action={action as PuppetAction}
            facing={facing}
            scale={2.1}
            seed={3}
          />
        )}
      </div>
    </AbsoluteFill>
  );
};
