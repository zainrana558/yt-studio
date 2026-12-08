# Shot List — How Roman Concrete Heals Itself

- **Format:** 9:16 vertical (`1080x1920`), 42–48s total (YouTube Short / Facebook Reel)
- **Footage policy:** Flow clips only (`assets/flow/`) + Remotion-built scenes (animated diagrams, kinetic typography, subtle animated grain on dark backgrounds; no stock footage, no abstract blobs).
- **Flow generation settings (all 6 clips):** Aspect ratio `9:16`, duration `8s`, photorealistic documentary cinematography, no people's faces, no on-screen text or watermarks.

---

## 1. Flow Video Prompts (`assets/flow/`)

### Clip 1 — `assets/flow/clip01_pantheon_oculus.mp4`
- **Prompt:** Interior of the Roman Pantheon looking up toward the open oculus; a sharp shaft of sunlight sweeps across the ancient coffered concrete dome with fine dust motes drifting in the beam. Photorealistic, 9:16 vertical, 8s, no people's faces, no text in frame.
- **Camera move:** Slow, steady upward tilt from the upper cornice toward the oculus.
- **Lighting:** High-contrast natural daylight shaft from the oculus, deep warm shadows in the dome coffers.
- **Lens & style:** 24mm wide-angle architectural cinema lens, crisp micro-contrast, muted travertine and limestone palette, subtle 35mm film grain.
- **Script beats covered:** Beat 2 (4–14s, Pantheon dome, no steel) and Beat 5 reuse (38–45s, payoff / loop-back).

### Clip 2 — `assets/flow/clip02_modern_underpass.mp4`
- **Prompt:** Cracked, spalling modern reinforced concrete highway underpass pillar with exposed rusted rebar and brown rust stains streaking down the damp gray surface. Photorealistic, 9:16 vertical, 8s, no people's faces, no text in frame.
- **Camera move:** Slow forward dolly along the weathered concrete column.
- **Lighting:** Flat, cool overcast daylight accentuating moisture, fractures, and rust streaks.
- **Lens & style:** 35mm cinema prime, shallow-to-medium depth of field, desaturated steel-gray and oxidized-orange tones, documentary realism.
- **Script beats covered:** Beat 1 (0–4s, hook: modern concrete crumbling) and Beat 5 reuse (42–45s, seamless loop-back to hook).

### Clip 3 — `assets/flow/clip03_roman_lime_clasts.mp4`
- **Prompt:** Extreme macro close-up of an ancient weathered Roman concrete wall revealing embedded millimeter-scale bright white lime clasts within rough volcanic tuff and mortar aggregate. Photorealistic, 9:16 vertical, 8s, no people's faces, no text in frame.
- **Camera move:** Ultra-slow horizontal slider glide across the textured wall surface.
- **Lighting:** Low-angle raking side light carving deep relief into pores, aggregate, and white lime nodules.
- **Lens & style:** 100mm macro cinema lens, razor-sharp focus plane with natural falloff, warm sandstone and chalky-white mineral contrast, scientific documentary grade.
- **Script beats covered:** Beat 3 (14–26s, "sloppy mixing" myth overturned by MIT 2023) and Beat 4 entry (26–29s).

### Clip 4 — `assets/flow/clip04_aqueduct_arches.mp4`
- **Prompt:** Monumental ancient Roman stone-and-concrete aqueduct arches stretching across rolling Mediterranean terrain at golden hour, warm light catching weathered masonry. Photorealistic, 9:16 vertical, 8s, no people's faces, no text in frame.
- **Camera move:** Slow, smooth aerial drone push-in along the axis of the arches.
- **Lighting:** Warm low golden-hour side light casting long architectural shadows across the piers.
- **Lens & style:** 35mm equivalent aerial cinema optics, natural dynamic range, warm amber highlights and slate shadows, BBC/Nova documentary feel.
- **Script beats covered:** Beat 1 second half (2–4s, Roman concrete standing after ~2,000 years) and Beat 5 payoff (38–42s).

### Clip 5 — `assets/flow/clip05_water_crack_macro.mp4`
- **Prompt:** Slow-motion macro shot of a single clear water droplet landing on weathered porous stone and seeping directly into a dark hairline crack via capillary action. Photorealistic, 9:16 vertical, 8s, no people's faces, no text in frame.
- **Camera move:** Locked-off tripod macro with subtle micro push-in as water enters the fissure.
- **Lighting:** Crisp directional rim light catching the translucent meniscus of the droplet against dark textured stone.
- **Lens & style:** 100mm macro lens shot at high frame rate (120fps look), high surface texture detail, neutral cool-stone palette, clean scientific documentary look.
- **Script beats covered:** Beat 4 (26–38s, self-healing mechanism: water reaching lime clast and recrystallizing).

### Clip 6 — `assets/flow/clip06_pantheon_exterior.mp4`
- **Prompt:** Exterior view of the Roman Pantheon dome and portico roof at golden hour, angled above street level so no pedestrians or faces appear in frame, warm Mediterranean sky. Photorealistic, 9:16 vertical, 8s, no people's faces, no text in frame.
- **Camera move:** Slow, wide aerial drone orbit sweeping around the dome's drum and pediment.
- **Lighting:** Warm golden-hour directional sunlight grazing the brick-faced concrete rotunda.
- **Lens & style:** 50mm equivalent telephoto aerial lens compressing architectural scale, rich terracotta and warm stone tones, subtle natural grain.
- **Script beats covered:** Beat 2 opener (4–8s, establishing the Pantheon) and Beat 5 payoff bridge (38–42s).

---

## 2. Beat-by-Beat Timeline, Clip Reuse & Remotion-Only Scenes

*(Aligned to actual `assets/vo.wav` / `assets/vo.json` timestamps — total duration `47.77s`, including the 600 ms pause before the payoff at `41.2s–41.8s`.)*

| Beat & Time | Narrative Beat | Visual Source | Reuse Settings (Crop, Speed, Camera Move) |
| :--- | :--- | :--- | :--- |
| **Beat 1a** (`0.0–2.9s`) | Hook: Modern concrete can crumble in decades | Flow `clip02_modern_underpass.mp4` | Center crop `1.0x` scale, speed `1.15x`, steady punch-in zoom (`1.00 -> 1.08`) on rusted rebar crack |
| **Beat 1b** (`2.9–6.7s`) | Hook contrast: Roman concrete still stands nearly 2,000 years later | Flow `clip04_aqueduct_arches.mp4` | Full 9:16 frame (`1.0x`), speed `1.1x`, aerial push-in on hard cut from Beat 1a |
| **Beat 2a** (`6.7–10.5s`) | Establish Rome's Pantheon (~1,900 years old) | Flow `clip06_pantheon_exterior.mp4` | Top-biased crop (`1.08x`, `y: -4%`), speed `0.9x`, slow counter-drift pan right |
| **Beat 2b** (`10.5–14.0s`) | World's largest unreinforced concrete dome | Flow `clip01_pantheon_oculus.mp4` | Full 9:16 frame (`1.0x`), speed `0.85x`, gentle upward Ken Burns tilt (`+3%` scale) |
| **Beat 2c** (`14.0–16.0s`) | **Remotion-only scene:** Structural callout ("~43 m dome · 0 steel · ~1,900 yrs") | **Remotion-only** | Dark charcoal `#0E0F12` canvas with subtle animated film grain, crisp architectural dome wireframe SVG + kinetic typography |
| **Beat 3a** (`16.0–21.5s`) | White lime chunks dismissed as sloppy mixing | Flow `clip03_roman_lime_clasts.mp4` | Full 9:16 frame (`1.0x`), speed `0.85x`, slow horizontal drift matching slider move |
| **Beat 3b** (`21.5–25.5s`) | 2023 MIT & Harvard team: Romans likely hot-mixed quicklime | Flow `clip03_roman_lime_clasts.mp4` *(reuse)* | Tight macro punch-in crop (`1.35x`, centered on a white lime clast), speed `0.8x`, slow clockwise micro-drift (`0° -> 1°`) with Remotion callout ring |
| **Beat 3c** (`25.5–29.2s`) | **Remotion-only scene:** "Hot Mixing" material schematic | **Remotion-only** | Dark slate background with animated grain; clean 2D vector cross-section showing `Quicklime (CaO) + Water -> Heat -> Reactive Lime Clasts` |
| **Beat 4a** (`29.2–33.5s`) | Cracks form & water reaches a clast | Flow `clip05_water_crack_macro.mp4` | Full 9:16 frame (`1.0x`), speed `0.8x`, slow push-in (`1.0 -> 1.06`) tracking droplet into crack |
| **Beat 4b** (`33.5–38.5s`) | **Remotion-only scene:** Self-healing diagram (dissolves calcium -> recrystallizes as `CaCO3`) | **Remotion-only** | Dark architectural diagram scene (animated grain background, crisp white/amber vector cross-section showing crack filling + `0.5 mm` gauge callout) |
| **Beat 4c** (`38.5–41.8s`) | Lab tests healed cracks half a millimeter wide (holds into 600 ms pre-payoff pause) | Flow `clip05_water_crack_macro.mp4` *(reuse)* | Tight crop (`1.3x` on crack edge), `0.85x` slow-mo paired with subtle Remotion calcium-seal highlight |
| **Beat 5a** (`41.8–45.1s`) | Payoff: Roman concrete used water to repair itself | Flow `clip01_pantheon_oculus.mp4` *(reuse)* | Tighter crop (`1.25x` on glowing oculus beam), speed `0.95x`, slow pull-back (`1.25 -> 1.12`) |
| **Beat 5b** (`45.1–47.8s`) | Loop-back: "That is why it still stands while ours cracks." | Flow `clip02_modern_underpass.mp4` *(reuse)* | Tight crop (`1.25x` on hairline concrete fracture), speed `1.0x`, subtle zoom-in matching Beat 1a's opening frame for seamless loop |

---

## 3. Remotion-Only Scenes Summary

1. **Beat 2c (12–14s) — Pantheon Unreinforced Dome Callout:** Minimal architectural cross-section SVG of the Pantheon dome on a dark grain background, highlighting "Zero steel rebar · ~1,900 years" with kinetic typography.
2. **Beat 3c (23–26s) — MIT 2023 Hot-Mixing Schematic:** Clean technical diagram showing quicklime hot-mixing creating reactive white lime clasts inside the concrete matrix (dark background, subtle animated grain, crisp vector lines, no abstract blobs).
3. **Beat 4b (30–35s) — Self-Healing Mechanism Diagram:** Step-by-step animated cross-section: (1) Crack forms -> (2) Water reaches lime clast -> (3) Calcium dissolves -> (4) Recrystallizes as calcium carbonate (`CaCO3`), sealing cracks up to `0.5 mm` in lab tests.

---

## 4. Fallback Mapping ("If I Can Only Generate 4 Clips")

If you generate only **4 clips** in Flow, generate **Clips 1, 2, 3, and 5** (skip Clips 4 and 6):

| Skipped Clip | Beats Covered Instead | Replacement Clip + Reuse Spec |
| :--- | :--- | :--- |
| `clip04_aqueduct_arches.mp4` | Beat 1b (2–4s, Roman concrete standing) | Use **`clip01_pantheon_oculus.mp4`** — wide crop (`1.0x`), speed `1.2x`, punchy upward reveal of the coffered dome |
| `clip06_pantheon_exterior.mp4` | Beat 2a (4–8s, Pantheon establish) | Use **`clip01_pantheon_oculus.mp4`** — lower-coffer crop (`1.2x`, `y: +8%`), speed `0.85x`, slow tilt up seamlessly into Beat 2b (`1.0x` full view) |
| *(Payoff variety)* | Beat 5a (38–42s, payoff) | Use **`clip03_roman_lime_clasts.mp4`** (`1.0x`, speed `0.9x`, slow pull-out) transitioning into **`clip01_pantheon_oculus.mp4`** (`1.25x` oculus glow) |

**4-Clip Priority Order:**
1. `assets/flow/clip01_pantheon_oculus.mp4`
2. `assets/flow/clip02_modern_underpass.mp4`
3. `assets/flow/clip03_roman_lime_clasts.mp4`
4. `assets/flow/clip05_water_crack_macro.mp4`

---

## 5. Flow Music Prompt (`assets/music/`)

- **Target path:** `assets/music/ambient_bed.wav` (or `.mp3`)
- **Prompt:**
  > low ambient drone, slow pulse, subtle strings, ancient documentary, no melody, 60s loop
