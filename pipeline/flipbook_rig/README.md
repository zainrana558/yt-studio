# Flipbook rig prototype (code-drawn, no GPU, no AI)

- `rig2d.py`: 2.5D cartoon character rig in pycairo. Bones posed in 3D and projected by a yaw angle, so one rig gives front, 3/4 and side views. Drawn parts (coat, boots, hat, face), blinks, mouth shapes (rest/M/small/E/A/O/F), eyebrows, pupils, hand IK for grabbing and holding edges, squash on landing, whole-body rotation for falls.
- `action_demo_10s.py`: a 10 s, 1080x1920, 24 fps scene: run, jump a barrel, duck under a beam, stop and grab an apple, throw it at a can, climb a crate, jump down, trip on a rock, fall, get up, turn and wave.

Run: `pip install pycairo` (ffmpeg needed), then `python action_demo_10s.py --out out.mp4`.
`--char-fps 12` animates the character on twos (flipbook look) while the camera stays at 24 fps.
Render time here: about 30-37 ms a frame on CPU (about 8 s for the whole clip).

## Version 2 (Dec 14)
- `rig_toon.py`: the character restyled as a blend of the reference reel (big round white head, thin ink limbs, round white hands, chunky boots, half-lidded eyes, freckles, hair tufts, wide-brim hat) and yt-studio CARTOON V2 (espresso ink #221B24, flat cel shading, cobalt/cream/sand/saffron palette, coral blush, big round eyes, mustache, hussar cross strap).
- `action_demo_v2.py`: same 10 s action chain, with a fixed run leg, a free arm that counterbalances on the grab, a real hang on the climb (hang height solved from the skeleton), left/right asymmetry with per-stride variation, and a contact shadow that shrinks with jump height. Needs `action_demo_10s.py` beside it for the background layers.
- Run: `python action_demo_v2.py --out out.mp4` (about 32-41 ms a frame on CPU).

## Versions 3-6 (Dec 14): WW1 soldier, stick soldier, face A
- `rig_ww1.py`: the character restyled after the user's WW1 doughboy reference sheet: smaller head, muted khaki palette, slender build, tunic with placket, buttons and pockets, Brodie helmet; torso `spine` curl, tunic `hem` trail, helmet `hat_jig`/`hat_lift`.
- `rig_stick.py`: the approved stick soldier: uniform body with stickman limbs (tapered noodle tubes bent through the elbow and knee, mitten hands with a thumb, slim sleeves, puttees, full boots).
- `face_styles.py`: four face styles; style "A" (round eyes, heavy lids, thick brows, small nose) is the approved one. Set `character.face_style = "A"`.
- `action_demo_v3.py`: the 10 s action chain with the director's-critique fixes (run arms and knee drive, launch and landing poses, overhand throw, eyes leading, staged get-up). Run `python action_demo_v3.py --stick --out out.mp4` (stick soldier) or without `--stick` (v5 soldier). Needs `action_demo_10s.py` beside it.
- Sheets: `views_v5.py out.png`, `views_stick.py out.png`, `face_sheet.py out.png`.

## studio/ (Dec 14): multi-character scenes
A reusable pipeline: skeletons, looks as JSON, wardrobe parts, props, per-skeleton motions and shot-list scenes, rendered as transparent color + shadow layers and a camera track for a Blender background. First scene: `studio/scenes/horsemen_duel.json` (two riders on two horses, a 15 s spear fight in 12 shots). See `studio/README.md`, and the agent skill `.agent/skills/flipbook-animator/SKILL.md` for the full method.

## mocap/ (Dec 14): recorded-motion test
`mocap/mocap_test.py BVH_DIR OUT.mp4` retargets BVH clips onto the stick soldier in the side view and renders them beside the hand-made run. Verdict: useful as a base for runs, walks and idles (needs exaggeration), not for weapon moves. BVH files are not included; mind each dataset's licence.
