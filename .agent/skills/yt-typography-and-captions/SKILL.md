---
name: yt-typography-and-captions
description: Stage 7 of 10. Enforce ground-truth 1-3 word captions locked at y=70-75%, unified Lilita One + Poppins typography, read-gate holds, and zero text clutter.
---

# Stage 7: Typography & Captions (`yt-typography-and-captions`)

## Rules
- **Single Focal Text Track:** Ban permanent top title banners on every shot. Use max 1 floating callout stamp only when narratively essential, with `>= 32px` internal pill padding and zero overlap with sun/props/captions.
- **Caption Safe Zone:** Lock captions strictly to **`y = 70%–75%`** (`1344–1440px` on 1080×1920), well above the bottom-20% platform UI and below every character bounding box.
- **Chunking & Auto-Scale:** `1–3` space-separated ground-truth words per chunk (from `lines.json` `display_text`, never raw ASR), auto-scaling font size down (`64–72px`) on long chunks so letters never clip frame edges.
- **Consistent Active Highlight:** Use ONE locked high-contrast active-word color (`#FFE600`) with bold white fill (`#FFFFFF`), thick `#221B24` outline (`paintOrder: "stroke fill"`), and subtle drop shadow—never random alternating colors.
- **Unified Font Stack:** Always use loaded `Lilita One` (display) + `Poppins` (UI/pills) outside the boiled-line SVG filter so text stays razor-sharp.
