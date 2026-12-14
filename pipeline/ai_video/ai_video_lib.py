"""
yt-studio AI-video test helpers (shot list -> voice -> keyframes -> image-to-video -> captions -> final mp4).

Used by ai_video_test_colab.ipynb. Kept in one file so it can also be tested on a CPU machine
(everything that needs a GPU model is imported lazily inside the stage functions).
"""
import gc
import json
import math
import os
import re
import subprocess

# ---------------------------------------------------------------- shot list


def load_shotlist(path):
    with open(path, "r", encoding="utf-8") as f:
        sl = json.load(f)
    cast_ids = {c["id"] for c in sl.get("cast", [])}
    for s in sl["shots"]:
        for cid in s.get("chars", []):
            if cid not in cast_ids:
                raise ValueError(f"shot {s['id']} uses unknown character {cid}")
        if len(s.get("chars", [])) > 3:
            raise ValueError(f"shot {s['id']}: at most 3 named characters per shot (extras go in the prompt)")
    return sl


def shotlist_to_director_plan(sl):
    """The repo's build_director_audio.py reads plan['beats'][i]['vo']; one beat per shot."""
    return {
        "episode_id": sl.get("episode_id", "ai_test"),
        "fps": int(sl.get("fps", 24)),
        "cast": [],
        "beats": [{"id": s["id"], "vo": s["vo"]} for s in sl["shots"]],
    }


# ---------------------------------------------------------------- timing


def wan_num_frames(duration_s, fps=24, max_frames=121):
    """Wan needs num_frames = 4k+1. Return the smallest such count covering duration_s (capped)."""
    need = max(1, int(math.ceil(duration_s * fps)))
    k = int(math.ceil((need - 1) / 4.0))
    return int(min(max_frames, 4 * k + 1))


def shot_timings(sl, timeline):
    """Map each shot to its narration span in audio_timeline.json (written by build_director_audio.py)."""
    beats = {b["id"]: b for b in timeline["beats"]}
    out = []
    for s in sl["shots"]:
        b = beats[s["id"]]
        out.append({"id": s["id"], "start_s": float(b["start_s"]), "end_s": float(b["end_s"]),
                    "dur_s": float(b["end_s"]) - float(b["start_s"]), "words": b.get("words", [])})
    return out


# ---------------------------------------------------------------- prompts


def character_design_prompt(sl, member):
    return (
        "Turn this simple cartoon sketch into a full-body character design of the same person for a "
        f"{sl['style']}. The character is {member['look']}. Keep the same clothing colors, hat, hair and "
        "facial hair as the sketch, but give him a believable body, hands and a detailed costume. "
        "Front view, standing, whole body visible from hat to boots, plain light grey studio background, "
        "no other people, no text."
    )


def keyframe_prompt(sl, shot):
    cast = {c["id"]: c for c in sl.get("cast", [])}
    lines = []
    if shot.get("chars"):
        for i, cid in enumerate(shot["chars"], start=1):
            lines.append(f"Picture {i} shows {cast[cid]['name']}: {cast[cid]['look']}.")
        lines.append("Keep each character's face, mustache or glasses, uniform colors and proportions exactly as in their picture.")
    else:
        lines.append("Use only the art style and rendering quality of picture 1. Do not include the person from picture 1.")
    lines.append(f"Create a new vertical movie frame: {shot['keyframe_prompt']}")
    lines.append(f"Camera: {shot.get('camera', 'cinematic framing')}.")
    lines.append(f"Style: {sl['style']}.")
    return " ".join(lines)


def motion_prompt(sl, shot):
    return f"{shot['motion_prompt']} Camera: {shot.get('camera', '')}. {sl['style']}, smooth natural motion, consistent characters."


WAN_NEGATIVE = (
    "static frame, frozen, slideshow, blurry, low quality, jpeg artifacts, flicker, morphing face, changing clothes, "
    "deformed hands, extra fingers, extra limbs, duplicate person, text, subtitles, watermark, logo"
)


# ---------------------------------------------------------------- GPU helpers


def free_gpu():
    gc.collect()
    try:
        import torch
        torch.cuda.empty_cache()
    except Exception:
        pass


def gpu_vram_gb():
    import torch
    if not torch.cuda.is_available():
        return 0.0
    return torch.cuda.get_device_properties(0).total_memory / 1024 ** 3


# ---------------------------------------------------------------- stage: character sketches (repo's flipbook look)


def render_flipbook_sketches(repo_dir, director_plan_path, out_dir, ids):
    """Render one idle frame per character with the repo's flipbook_engine, on a light background."""
    import sys
    from PIL import Image
    sys.path.insert(0, os.path.join(repo_dir, "pipeline", "studio"))
    import flipbook_engine as fe
    with open(director_plan_path, "r", encoding="utf-8") as f:
        plan = json.load(f)
    specs = {c["id"]: c for c in plan.get("cast", [])}
    os.makedirs(out_dir, exist_ok=True)
    paths = {}
    for cid in ids:
        p = os.path.join(out_dir, f"{cid}_sketch.png")
        if os.path.exists(p):  # a sketch or photo you put there yourself wins
            paths[cid] = p
            continue
        if cid not in specs:
            raise ValueError(f"{cid} is not in the flipbook cast; put a sketch or photo at {p}")
        img, _ = fe.draw_humanoid_frame(specs[cid], 0, 1, {"pose": "idle", "emotion": "calm"}, "closed_M", 0.0, u=0.5)
        im = Image.fromarray(img, "RGBA")
        bg = Image.new("RGBA", im.size, (235, 235, 235, 255))
        bg.alpha_composite(im)
        bg.convert("RGB").save(p)
        paths[cid] = p
    return paths


# ---------------------------------------------------------------- stage: Qwen-Image-Edit-2509


QWEN_EDIT_ID = "Qwen/Qwen-Image-Edit-2509"


def load_qwen_edit(force_4bit=None):
    import torch
    from diffusers import QwenImageEditPlusPipeline
    kwargs = {"torch_dtype": torch.bfloat16}
    use_4bit = (gpu_vram_gb() < 70) if force_4bit is None else force_4bit
    if use_4bit:
        from diffusers.quantizers import PipelineQuantizationConfig
        kwargs["quantization_config"] = PipelineQuantizationConfig(
            quant_backend="bitsandbytes_4bit",
            quant_kwargs={"load_in_4bit": True, "bnb_4bit_quant_type": "nf4", "bnb_4bit_compute_dtype": torch.bfloat16},
            components_to_quantize=["transformer", "text_encoder"],
        )
    pipe = QwenImageEditPlusPipeline.from_pretrained(QWEN_EDIT_ID, **kwargs)
    pipe.enable_model_cpu_offload()
    pipe.set_progress_bar_config(disable=False)
    print(f"Qwen-Image-Edit-2509 loaded ({'4-bit' if use_4bit else 'bf16'})")
    return pipe


def qwen_edit(pipe, images, prompt, negative, width, height, steps, seed, cfg=4.0):
    import torch
    g = torch.Generator(device="cpu").manual_seed(int(seed))
    out = pipe(image=images, prompt=prompt, negative_prompt=negative or " ", true_cfg_scale=cfg,
               width=int(width), height=int(height), num_inference_steps=int(steps), generator=g)
    return out.images[0]


# ---------------------------------------------------------------- stage: Wan 2.2 TI2V-5B image-to-video


WAN_ID = "Wan-AI/Wan2.2-TI2V-5B-Diffusers"


def load_wan_i2v():
    import torch
    from diffusers import AutoencoderKLWan, WanImageToVideoPipeline
    vae = AutoencoderKLWan.from_pretrained(WAN_ID, subfolder="vae", torch_dtype=torch.float32)
    pipe = WanImageToVideoPipeline.from_pretrained(
        WAN_ID, vae=vae, torch_dtype=torch.bfloat16, expand_timesteps=True
    )
    pipe.enable_model_cpu_offload()
    try:
        pipe.vae.enable_tiling()
    except Exception as e:  # tiling is only a memory saver
        print("VAE tiling not enabled:", e)
    print("Wan2.2 TI2V-5B loaded")
    return pipe


def wan_i2v(pipe, image, prompt, width, height, num_frames, steps, seed, guidance=5.0):
    import torch
    g = torch.Generator(device="cpu").manual_seed(int(seed))
    out = pipe(image=image, prompt=prompt, negative_prompt=WAN_NEGATIVE, width=int(width), height=int(height),
               num_frames=int(num_frames), num_inference_steps=int(steps), guidance_scale=guidance, generator=g)
    return out.frames[0]


# ---------------------------------------------------------------- captions (word by word, ASS)


def _ass_time(t):
    t = max(0.0, t)
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def _clean_word(w):
    w = re.sub(r"\[[^\]]*\]", "", w)  # drop [chuckle] style tags
    return w.strip()


def _chunk_words(words, max_words=3, max_chars=15):
    chunks, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_words or len(" ".join(x["word"] for x in cur + [w])) > max_chars):
            chunks.append(cur)
            cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    return chunks


def build_ass(timeline, out_path, play_w=720, play_h=1280, title=None, title_dur=2.6, max_words=3, max_chars=15):
    """Word-by-word captions: short groups (never across shots), current word in yellow."""
    groups = []
    for b in timeline["beats"]:
        words = []
        for w in b.get("words", []):
            cw = _clean_word(w["word"])
            if re.search(r"[A-Za-z0-9]", cw):
                words.append({"word": cw.upper(), "start": float(w["start"]), "end": float(w["end"])})
        groups.extend(_chunk_words(words, max_words, max_chars))
    header = (
        "[Script Info]\nScriptType: v4.00+\n"
        f"PlayResX: {play_w}\nPlayResY: {play_h}\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: Cap,DejaVu Sans,62,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,5,2,2,50,50,330,1\n"
        "Style: Title,DejaVu Sans,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,5,2,8,50,50,150,1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    ev = []
    if title:
        ev.append(f"Dialogue: 0,{_ass_time(0)},{_ass_time(title_dur)},Title,,0,0,0,,{{\\fad(150,200)}}{title}")
    n_words = 0
    for ci, ch in enumerate(groups):
        nxt = groups[ci + 1][0]["start"] if ci + 1 < len(groups) else ch[-1]["end"] + 0.4
        for wi, w in enumerate(ch):
            n_words += 1
            st = w["start"]
            en = ch[wi + 1]["start"] if wi + 1 < len(ch) else min(nxt, w["end"] + 0.5)
            if en <= st:
                en = st + 0.08
            parts = [("{\\c&H00D7FF&}" + w2["word"] + "{\\c&HFFFFFF&}") if wj == wi else w2["word"]
                     for wj, w2 in enumerate(ch)]
            ev.append(f"Dialogue: 1,{_ass_time(st)},{_ass_time(en)},Cap,,0,0,0,," + " ".join(parts))
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(ev) + "\n")
    return out_path, n_words


# ---------------------------------------------------------------- assembly


def run(cmd):
    print("$", " ".join(cmd[:6]), "..." if len(cmd) > 6 else "")
    subprocess.run(cmd, check=True)


def assemble(shot_clips, timings, vo_wav, ass_path, out_mp4, work_dir, out_w=720, out_h=1280, fps=24):
    """Fit each clip to its narration span (trim, or hold the last frame), join, add voice and captions."""
    os.makedirs(work_dir, exist_ok=True)
    segs = []
    for clip, t in zip(shot_clips, timings):
        seg = os.path.join(work_dir, f"seg_{t['id']}.mp4")
        vf = (f"scale={out_w}:{out_h}:force_original_aspect_ratio=increase,crop={out_w}:{out_h},"
              f"fps={fps},tpad=stop_mode=clone:stop_duration=10,setsar=1")
        run(["ffmpeg", "-y", "-v", "error", "-i", clip, "-vf", vf, "-t", f"{t['dur_s']:.3f}", "-an",
             "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", seg])
        segs.append(seg)
    lst = os.path.join(work_dir, "concat.txt")
    with open(lst, "w") as f:
        for s in segs:
            f.write(f"file '{os.path.abspath(s)}'\n")
    joined = os.path.join(work_dir, "joined.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])
    ass_esc = ass_path.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
    run(["ffmpeg", "-y", "-v", "error", "-i", joined, "-i", vo_wav, "-vf", f"ass='{ass_esc}'",
         "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2", "-shortest", "-movflags", "+faststart", out_mp4])
    return out_mp4


def contact_sheet(images, out_path, cols=5, thumb_w=216):
    from PIL import Image
    ims = [Image.open(p).convert("RGB") if isinstance(p, str) else p.convert("RGB") for p in images]
    if not ims:
        return None
    th = [im.resize((thumb_w, int(im.height * thumb_w / im.width))) for im in ims]
    h = max(t.height for t in th)
    rows = int(math.ceil(len(th) / cols))
    sheet = Image.new("RGB", (cols * thumb_w, rows * h), (20, 20, 20))
    for i, t in enumerate(th):
        sheet.paste(t, ((i % cols) * thumb_w, (i // cols) * h))
    sheet.save(out_path, quality=90)
    return out_path
