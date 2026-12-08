# Visual Style Bible — `yt-studio` CARTOON V2

All hosts, sidekicks, props, and scene elements follow this bible so every video reads as one cohesive studio brand.

---

## 1. Ink & Line Weights
- **Master Ink Color:** **Espresso Ink `#221B24`** — never use pure `#000000`. Warm deep plum-charcoal keeps outlines crisp on both bright skies and dark interiors without harsh digital black.
- **Line Weight Hierarchy:**
  - **`6px` — Hero Characters:** Outer silhouette of the host (head, body, limbs, mittens, boots, signature headwear, cape/lanyard/tail contour).
  - **`4px` — Props & Secondary Elements:** Sidekick outer silhouette, handheld props, collars, pockets, badges, card borders, background extras.
  - **`3px` — Interior Details:** Knit/fabric seams, hat bands, buckle ticks, eyelid creases, mouth teeth borders, shoe lace marks, shadow seam accents.
- **Caps & Joins:** Always `strokeLinecap="round"` and `strokeLinejoin="round"`. Zero sharp miter spikes.

---

## 2. Master Palette (8 Core Colors)
Deliberately avoids default violet/purple, bright emerald green, and red/white candy stripes. Each host uses a **focused 4–5 color subset** from this master palette plus Espresso Ink and clean White (`#FFFFFF`, reserved strictly for eye sclera, teeth, and specular highlights).

| # | Name | Base Hex | Flat Shadow (~20% darker) | Role |
| :-: | :--- | :---: | :---: | :--- |
| 1 | **Espresso Ink** | `#221B24` | — | All outlines, pupils, brows, drop shadows, ground contact shadow |
| 2 | **Warm Paper Cream** | `#FFF4E4` | `#DECBB1` | Hero skin/face base, shirt collars, mittens, warm card fills |
| 3 | **Saffron Gold** | `#F4B942` | `#C78D20` | Brass accents, wind-up key, pencil, pins, BigTitle & key captions |
| 4 | **Terracotta Rust** | `#D95D39` | `#AA3E20` | Primary warm hero color (caps, bowties, pocket patches, accents) |
| 5 | **Cobalt Denim** | `#2E5B9A` | `#1E4070` | Primary cool anchor (vests, tall hats, workwear trousers/boots) |
| 6 | **Dusty Teal-Slate** | `#3E7E8C` | `#2B5D69` | Mid-tone cool accent (workshop caps, cape tails, sidekick plumage) |
| 7 | **Warm Sand** | `#E3C08D` | `#BD9862` | Neutral khaki/leather (hat bands, straps, trousers, belly patches) |
| 8 | **Blush Coral** | `#F28482` | `#C75D5B` | Cheek blush, mouth tongues, subtle warm expression pops |

*(Reserved utility colors: pure `#FFFFFF` for eye sclera, teeth, and top-left rim highlights; `#4A1A22` for dark mouth interiors.)*

---

## 3. Cel-Shading & Highlight Rule
- **Global Key Light:** Upper-left at `~35°` across every character and prop.
- **No Soft Gradients** on characters or props (gradients are permitted only on skies).
- **Two-Shape Polish on Every Major Form (head, torso, hat, boots, sidekick body):**
  1. **One flat shadow shape (~20% darker)** tucked cleanly along the right/bottom interior contour (using the palette table's shadow hex, zero feather/blur).
  2. **One crisp highlight stripe** — a clean rounded arc or thin bar (`#FFFFFF` at `45–65%` opacity or `#FFF4E4`) hugging the upper-left lit edge.

---

## 4. Character Design Rules (Hosts & Faces)
- **Silhouette Test:** Every host must remain instantly recognizable when filled solid `#221B24` (distinct head-to-body ratio, asymmetric headwear/prop silhouette, clear negative space between limbs).
- **Large Expressive Face:** Eyes are **~2× v1 scale** (`rx ≈ 15–17`, `ry ≈ 17–20` in rig units) with white sclera, large Espresso Ink pupils + dual catchlights, articulated upper/lower eyelids, thick expressive brows, and warm cheek blush.
- **Mouths:** All 5 speech shapes (`closed`, `small`, `wide`, `bigD`, `smile`) plus `shockO` feature crisp teeth and coral tongue detail where open.
- **No Reference Overlap:** No brown aviator cap, no aviator goggles, no yellow scarf.

---

## 5. Size Scale (`Host = 1.00 u`)
All assets author against a single proportional unit where **Host total standing height = `1.00 u`** (`~330` rig units / `~680px` hero framing in `1080×1920`):

| Subject | Scale (`u`) | Outline Weight | Notes |
| :--- | :---: | :---: | :--- |
| **Host (Hero)** | `1.00 u` | `6px` | Anchor scale for every scene |
| **Background Extras** | `0.80–0.90 u` | `4px` | Slightly lower contrast, never compete with host |
| **Large Scene Props** (desk, board, easel) | `0.65–1.10 u` | `4px` | Grounded on shared contact plane |
| **Sidekick** (deadpan creature) | `0.28–0.34 u` | `4px` | Sits beside host's ankle or perched on shoulder/prop |
| **Handheld Props** (card, mug, magnifier) | `0.18–0.30 u` | `4px` | Fits cleanly inside chunky mittens |

---

## 6. Ground Plane Rule
- Every standing character, sidekick, and floor prop shares a **single ground contact line (`y = 0` in local rig coordinates)**.
- Beneath every grounded subject sits a **flat, unblurred contact shadow ellipse** filled with Espresso Ink `#221B24` at `22–30%` opacity.
- When a character jumps (`jumpY > 0`), the shadow stays anchored on `y = 0` and scales smoothly inversely with height (`shadowScale = clamp(1 - jumpY / 260, 0.42, 1.08)`).
