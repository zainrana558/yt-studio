---
name: yt-thumbnail-ab
description: Stage 9 of 10. Produce 3 single-variable A/B thumbnail variants passing the 120px mobile squint test plus post.txt metadata for manual outbox posting.
---

# Stage 9: Thumbnail A/B & Post Metadata (`yt-thumbnail-ab`)

## Thumbnail Rules
- **Max 3–4 Words:** Non-repeating curiosity-gap words that complement—never duplicate—the video title.
- **Max 3 Dominant Colors:** Drawn from `STYLE_LOCK.md` palette (no glassmorphism, no neon).
- **Single-Variable A/B Variants:** Render 3 variants changing ONE variable at a time (e.g., expression, prop scale, or text hook) and run a **120px mobile squint test** to pick the clearest silhouette as `thumbnail.png`.

## Manual Outbox `post.txt` (`OUTPUT_SPEC.md`)
Generate `post.txt` with `TITLE`, `CAPTION`, `HASHTAGS`, `FACEBOOK_HOOK`, and `SNAPCHAT_HOOK` for zero-API manual posting from `outbox/<date>_<slug>/`.
