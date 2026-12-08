# Animation Quality Rules — Hand-Crafted 2D Explainer Pipeline

- Read `.agent/rules/00-global.md` and `.agent/rules/skills-notes.md` before using any skill.
- **100% Local & Zero API Keys:** Every tool, binary, audio synthesizer, lip-sync engine, and asset runs locally on this VM for `$0`.
- **Renders:** `nice -n 10`, `--concurrency=3`, never above 8 GB RAM. Drafts: `--scale=0.6666666666666666` (`720×1280`). Finals: `1080×1920`, `60fps`.

---

## 1. SHOT GRAMMAR & STAGING (ENFORCED BY QA GATE)
- **Shot-Scale Alternation (HARD FAIL):** Never place two consecutive shots with the same `framing` mode (`full`, `waistUp`, `closeupBust`, `offscreen`). Vary scale and camera perspective across cuts so the short feels directed, never bolted to one tripod.
- **Visual Cutaway Quota (HARD FAIL):** At least **25–30% of shots** must use `framing: "offscreen"`, where the host disappears completely and the environment, architectural cutaway, scientific diagram, or prop animation fills the frame.
- **Sidekick Restraint (HARD FAIL):** The bird sidekick (`Sidekick.tsx`) may appear in **at most 35% of shots** and ONLY when actively reacting to a prop, twist, or gag (`goggleReact`, `dodge`, `umbrella`, `point`)—never idling statically in a corner.
- **Single Focal Text Track (HARD FAIL):** Ban permanent top title banners on every shot. Captions are the primary text track; use **at most 1** floating callout stamp only when narratively essential, never repeating the caption and never colliding with captions or character silhouettes.
- **One Read at a Time (`claude-animation-guide`):** Every shot needs one clear visual event and a clear silhouette. Lead the viewer's eye, give key beats time to land, and link consecutive scenes with motivated transitions (`whipPan`, `zoomPush`, `matchCut`) on major act shifts rather than flat hard cuts.

---

## 2. ART DIRECTION, LIGHTING & 3-PLANE DEPTH
- **Hand-Crafted Boiled Linework:** Wrap scenes in `ArtDirectionStage` with a subtle SVG `<filter id="handDrawnBoil">` (`feTurbulence` + `feDisplacementMap scale="2.0"`, stepped at ~7.5 fps) so vector outlines feel hand-drawn, while keeping captions/UI text opted out so text stays razor-sharp.
- **Tactile Finish:** Apply subtle procedural SVG fractal-noise paper grain (`opacity: 0.07`, `mixBlendMode: "multiply"`) and a soft warm radial vignette (`rgba(15, 10, 5, 0.22)` at edges).
- **Palette & Cel-Shading:** Follow `docs/style-bible.md` — Espresso Ink `#221B24` (never `#000000`), rounded `4–6px` outlines, 8-color master palette, directional cel-shadow (`rgba(15, 25, 55, 0.16)` along right/bottom contours), and grounded elliptical floor contact shadows that scale down and fade whenever vertical motion/hops lift a character off the ground.
- **3-Plane Parallax Depth (`camera.ts`):** Separate scenes into `bgLayer` (`0.3x` camera pan + `blur(1.5px)`), `midLayer` (`1.0x` main stage), and `fgLayer` (`1.35x` foreground framing + `blur(2.5px)`).

---

## 3. ACTING, LIP SYNC & MOTION (60 FPS ON ONES)
- **Acting Over Timers (HARD FAIL):** Facial expressions must be driven strictly by storyboard `emotion` tags (`neutral`, `explaining`, `skeptical`, `shock`, `excited`, `smug`, `worried`) controlling eyebrow angle, eye openness, pupil scale, and head tilt. **Never** use random/timer-based half-closed "sleepy" eyelids during high-energy lines.
- **Offline Phoneme Lip Sync:** Drive mouth shapes from `remotion/public/lipsync.json` (generated locally via Rhubarb Lip Sync, or offline numpy amplitude-envelope fallback) mapped across all 9 Preston Blair visemes (`A`, `B`, `C`, `D`, `E`, `F`, `G`, `H`, `X`) synced to `useCurrentFrame() / fps`. Closed during pauses; never driven by a dumb timer.
- **Weight, Anticipation & Squash-and-Stretch:** Use Remotion `spring({ fps, frame, config: { damping: 11, stiffness: 190 } })` with volume-preserving inverse `scaleX`/`scaleY` squash-and-stretch on pose swaps, entrances, and emphasis beats. Keep the host's base delivery grounded and voice-synced—never frantic random flailing.
- **Rig & Secondary Motion:** `root(feet) > hips > torso/chest > neck > head`; curved 2-segment arms with articulated finger poses (`point`, `one`, `two`, `three`, `open`, `relaxed`); sculpted 2-segment IK trouser legs with grounded cuffed boots (zero foot sliding); 5-segment trailing waist sash lagging behind motion without crossing the torso.

---

## 4. CAPTIONS, SAFE ZONES & AUDIO MIX
- **Clean Captions (HARD FAIL on concatenation or overlap):**
  - Strictly join adjacent words with proper whitespace (zero missing-space concatenations like `"largestunreinforced"`).
  - Lock captions to a dedicated safe zone at **`y = 70%–75%`** of frame height (well above bottom YouTube Shorts UI chrome, clear of right 12% rail, and never overlapping character feet or bounding boxes).
  - **2–3 words per chunk**, bold condensed white fill, thick dark outline (`paintOrder: "stroke"`), subtle drop shadow, high-contrast active-word highlight (`#FFE600` yellow or `#5CFFB0` mint—never low-contrast tan/orange against beige floors).
- **100% Local Expressive Audio & 3-Act Mix:**
  - Local TTS (`vo.wav`) paced per `beat_type` (`hook`, `setup`, `twist`, `payoff`, `loop`), tightened dead air (`120–180ms` between normal sentences, `250ms` pre-pause before `twist`), normalized to **`-14 LUFS`**.
  - 3-act music bed (`music_bed.wav`) with an automatic **0.8s–1.2s music drop/mute** on `beat_type == "twist"` followed by a bass hit into Act 2/3, plus `-6 dB` sidechain ducking whenever voiceover is active.
  - Local foley SFX (`assets/sfx/*.wav`) synced directly to storyboard `sfx_cues`.
