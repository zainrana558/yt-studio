#!/usr/bin/env bash
set -euo pipefail

# Synthesize basic motion-graphics SFX into assets/sfx/ using ffmpeg lavfi only.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
SFX_DIR="$PROJECT_DIR/assets/sfx"
mkdir -p "$SFX_DIR"

# 1. whoosh.wav (~0.45s): filtered pink-noise air sweep with smooth bell envelope
ffmpeg -hide_banner -loglevel error -y \
  -f lavfi -i "anoisesrc=color=pink:amplitude=0.75:duration=0.45:sample_rate=48000" \
  -af "highpass=f=200,lowpass=f=2200,tremolo=f=1.1:d=0.4,afade=t=in:st=0:d=0.16:curve=qsin,afade=t=out:st=0.20:d=0.25:curve=exp,loudnorm=I=-16:TP=-1.5:LRA=11" \
  -ac 1 -ar 48000 -c:a pcm_s16le "$SFX_DIR/whoosh.wav"

# 2. pop.wav (~0.10s): crisp pitch-drop sine transient
ffmpeg -hide_banner -loglevel error -y \
  -f lavfi -i "aevalsrc=0.9*sin(2*PI*(540*t-1600*t*t))*exp(-45*t):s=48000:d=0.10" \
  -af "highpass=f=80,afade=t=in:st=0:d=0.004,afade=t=out:st=0.07:d=0.03,alimiter=limit=0.9" \
  -ac 1 -ar 48000 -c:a pcm_s16le "$SFX_DIR/pop.wav"

# 3. impact.wav (~0.65s): deep sub-bass hit + damped low-pass punch transient
ffmpeg -hide_banner -loglevel error -y \
  -f lavfi -i "aevalsrc=0.95*sin(2*PI*(105*t-42*t*t))*exp(-5.5*t):s=48000:d=0.65" \
  -f lavfi -i "anoisesrc=color=brown:amplitude=0.8:duration=0.22:sample_rate=48000" \
  -filter_complex "[1:a]lowpass=f=420,afade=t=out:st=0.02:d=0.20:curve=exp[n];[0:a][n]amix=inputs=2:duration=first:normalize=0,afade=t=in:st=0:d=0.004,afade=t=out:st=0.52:d=0.13,alimiter=limit=0.95" \
  -ac 1 -ar 48000 -c:a pcm_s16le "$SFX_DIR/impact.wav"

# 4. tick.wav (~0.04s): crisp high-Q mechanical tick
ffmpeg -hide_banner -loglevel error -y \
  -f lavfi -i "aevalsrc=(0.65*sin(2*PI*2200*t)+0.35*sin(2*PI*4300*t))*exp(-140*t):s=48000:d=0.04" \
  -af "highpass=f=600,afade=t=in:st=0:d=0.001,alimiter=limit=0.9" \
  -ac 1 -ar 48000 -c:a pcm_s16le "$SFX_DIR/tick.wav"

F="ffmpeg -hide_banner -loglevel error -y"
OUT="-ac 1 -ar 48000 -c:a pcm_s16le"

# 5. stone_crack.wav (~0.9s): sharp noise snap + low rock thud + two delayed crackle ticks
$F -f lavfi -i "anoisesrc=color=white:amplitude=0.9:duration=0.9:sample_rate=48000:seed=7" \
  -f lavfi -i "aevalsrc=0.9*sin(2*PI*(130*t-90*t*t))*exp(-9*t):s=48000:d=0.9" \
  -filter_complex "[0:a]highpass=f=900,lowpass=f=7000,afade=t=out:st=0.0:d=0.12:curve=exp,volume=0.8[sn];\
[0:a]highpass=f=1500,atrim=0:0.05,afade=t=out:st=0:d=0.05,adelay=180|180,apad=whole_dur=0.9,volume=0.5[c1];\
[0:a]highpass=f=2000,atrim=0:0.04,afade=t=out:st=0:d=0.04,adelay=330|330,apad=whole_dur=0.9,volume=0.4[c2];\
[sn][1:a][c1][c2]amix=inputs=4:duration=longest:normalize=0,alimiter=limit=0.92:level=0" $OUT "$SFX_DIR/stone_crack.wav"

# 6. fire_roar.wav (2.4s): low rumbling brown noise + crackle band with slow flutter
$F -f lavfi -i "anoisesrc=color=brown:amplitude=0.9:duration=2.4:sample_rate=48000:seed=3" \
  -f lavfi -i "anoisesrc=color=white:amplitude=0.5:duration=2.4:sample_rate=48000:seed=5" \
  -filter_complex "[0:a]lowpass=f=700,tremolo=f=7:d=0.35[lo];[1:a]highpass=f=2500,tremolo=f=19:d=0.9,volume=0.18[cr];\
[lo][cr]amix=inputs=2:duration=first:normalize=0,afade=t=in:st=0:d=0.35,afade=t=out:st=1.7:d=0.7,loudnorm=I=-18:TP=-1.5:LRA=11" $OUT "$SFX_DIR/fire_roar.wav"

# 7. rain_pour.wav (3.0s): dense filtered white noise with soft in/out
$F -f lavfi -i "anoisesrc=color=white:amplitude=0.8:duration=3.0:sample_rate=48000:seed=11" \
  -af "highpass=f=1800,lowpass=f=9500,tremolo=f=3:d=0.15,afade=t=in:st=0:d=0.5,afade=t=out:st=2.2:d=0.8,loudnorm=I=-20:TP=-1.5:LRA=11" $OUT "$SFX_DIR/rain_pour.wav"

# 8. crystal_chime.wav (1.5s): inharmonic glassy partials with long exponential decay
$F -f lavfi -i "aevalsrc=0.30*sin(2*PI*1568*t)*exp(-3.2*t)+0.22*sin(2*PI*2093*t)*exp(-3.8*t)+0.16*sin(2*PI*2637*t)*exp(-4.5*t)+0.08*sin(2*PI*4186*t)*exp(-7*t):s=48000:d=1.5" \
  -af "afade=t=in:st=0:d=0.003,alimiter=limit=0.9:level=0" $OUT "$SFX_DIR/crystal_chime.wav"

# 9. riser.wav (2.2s): rising sine sweep + swelling filtered noise
$F -f lavfi -i "aevalsrc=0.5*sin(2*PI*(180*t+260*t*t)):s=48000:d=2.2" \
  -f lavfi -i "anoisesrc=color=pink:amplitude=0.6:duration=2.2:sample_rate=48000:seed=13" \
  -filter_complex "[1:a]highpass=f=500,lowpass=f=6000,volume='0.1+0.9*t/2.2':eval=frame[n];[0:a][n]amix=inputs=2:duration=first:normalize=0,afade=t=in:st=0:d=0.6,afade=t=out:st=2.05:d=0.15,alimiter=limit=0.92:level=0" $OUT "$SFX_DIR/riser.wav"

# 10. bass_drop.wav (1.3s): pitch-falling sub boom with short click
$F -f lavfi -i "aevalsrc=0.95*sin(2*PI*(95*t-52*t*t))*exp(-2.6*t)+0.25*sin(2*PI*2400*t)*exp(-120*t):s=48000:d=1.3" \
  -af "afade=t=in:st=0:d=0.002,afade=t=out:st=1.0:d=0.3,alimiter=limit=0.95:level=0" $OUT "$SFX_DIR/bass_drop.wav"

# 11. whip_whoosh.wav (0.4s): fast, bright transition whip
$F -f lavfi -i "anoisesrc=color=pink:amplitude=0.8:duration=0.4:sample_rate=48000:seed=17" \
  -af "highpass=f=500,lowpass=f=6500,afade=t=in:st=0:d=0.12:curve=qsin,afade=t=out:st=0.14:d=0.26:curve=exp,loudnorm=I=-18:TP=-1.5:LRA=11" $OUT "$SFX_DIR/whip_whoosh.wav"

mkdir -p "$PROJECT_DIR/remotion/public/sfx"
cp "$SFX_DIR"/*.wav "$PROJECT_DIR/remotion/public/sfx/"

echo "[make_sfx] synthesized SFX in $SFX_DIR:"
ls -lh "$SFX_DIR"/*.wav
