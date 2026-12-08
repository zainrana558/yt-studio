# YT-Studio Visual Style Lock (`STYLE_LOCK.md`)

> **Aesthetic Identity:** *"Tactile Illustrated Atlas"* — warm hand-crafted 2D editorial illustration (Vox History × vintage storybook × cut-paper diorama). Every Colab-generated raster prop MUST match our Remotion vector character (`MainCharacter.tsx`) and `ArtDirectionStage.tsx` so raster props and vector characters belong to the exact same world.

---

## 1. Fixed Master Image-Prompt Suffix (LOCKED — Append Verbatim to Every Prop Prompt)

```text
, editorial 2D hand-drawn ink and warm gouache illustration, bold dark espresso ink outlines (#221B24) with tapered variable line weight, warm parchment and ochre palette (cream #FFF4E4, terracotta #D95D39, royal cobalt #2E5B9A, saffron gold #F4B942, muted teal slate #3D6B7D), subtle matte watercolor paper grain, crisp two-tone directional cel-shading from upper-left, centered full object with generous margins, isolated on a clean flat solid light neutral cream background (#F4EFE6), zero cast floor shadow, zero text, zero watermark, no 3D render, no photorealism, no glassmorphism, no neon glow
```

### Fixed Negative Prompt (For Models Supporting Negative Prompts)
```text
photorealistic, 3D render, octane render, blender, glossy plastic, glassmorphism, cyberpunk neon, glowing edges, cluttered background, scenery behind object, cropped edges, cut off, floor shadow, text, watermark, signature, blurry, muddy colors, anime gradient shading
```

---

## 2. Locked Palette Tokens (Raster & Vector Shared Contract)

| Token | Hex | Role |
| :--- | :--- | :--- |
| `ink` | `#221B24` | Primary outlines, typography stroke, deep accents (never pure `#000000`) |
| `cream` | `#FFF4E4` | Warm paper highlight, skin/parchment base |
| `paper_bg` | `#F4EFE6` | Neutral isolation backdrop for Colab generation prior to `birefnet-general` matting |
| `sand` | `#E3C79E` | Warm architectural stone, parchment, terrain |
| `terracotta` | `#D95D39` | Hero warm accent, danger/twist stamps, seals |
| `cobalt` | `#2E5B9A` | Hero cool accent, robes, sky depth, headers |
| `saffron` | `#F4B942` | Energy, active focus, gold hardware, highlights |
| `teal_slate` | `#3D6B7D` | Foliage, secondary structures, cool balance |

---

## 3. Raster-vs-Vector Cohesion Rules
1. **Line Weight Parity:** At 1080×1920 render scale, prop outer contours must read at `~5–7px` equivalent in `#221B24` espresso ink, matching `MainCharacter.tsx` hero strokes.
2. **Lighting Direction:** Consistent key light from **upper-left**; directional cel-shadow along **right/bottom** contours (`rgba(15, 25, 55, 0.16)`). Never bake floor contact shadows into raster props—Remotion renders dynamic contact shadows on the stage floor.
3. **Alpha Matting:** Always strip the `#F4EFE6` neutral background using `rembg` pinned strictly to MIT **`birefnet-general`**, then trim transparent margins and pad symmetrically (`16px`) so bounding boxes stay predictable.
4. **Hard Aesthetic Bans:** Never generate glassmorphism, frosted blur cards, cyberpunk neon cyan/magenta glow, stock-photo cutouts, or glossy 3D renders.
5. **Cohesion Gate (`style_test_20.ipynb`):** Before spending Colab credits on the full 120–250 prop vault, composite the 20 test props directly beside `MainCharacter.tsx` in a Remotion still sheet to confirm ink weight, saturation, and warmth match seamlessly.
