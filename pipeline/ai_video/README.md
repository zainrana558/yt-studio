# AI video test (shot list -> Colab)

A first test of making scenes with open AI models instead of Blender cutouts.

- `shotlist_karansebes_15s.json`: the new shot-list format. Any number of shots; each has up to 3 named characters (from `cast`), a camera note, a keyframe prompt, a motion prompt and its narration line (`vo`). Crowds and extras go in the prompts.
- `ai_video_lib.py`: the stages (voice via `pipeline/studio/build_director_audio.py`, Qwen-Image-Edit-2509 keyframes, Wan 2.2 TI2V-5B image-to-video, word captions, ffmpeg assembly).
- `ai_video_test_colab.ipynb`: self-contained Colab notebook (it carries copies of the two files above and clones this repo for the voice LoRA and flipbook sketches).

## Run
1. Open https://colab.research.google.com, File -> Upload notebook, pick `ai_video_test_colab.ipynb`.
2. Runtime -> Change runtime type -> **L4** (High-RAM on) or **A100**. The free T4 is not enough.
3. Runtime -> Run all. Look at the character designs (step 5) and keyframes (step 6) before the long video step.
4. The final mp4 shows in step 8; step 9 downloads it.

Rough cost: about 1.5-2 h on an L4 (about 3 compute units) or 45-60 min on an A100 (about 5 units). `QUALITY = "fast"` roughly halves it.
