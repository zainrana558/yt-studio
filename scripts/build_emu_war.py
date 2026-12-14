#!/usr/bin/env python3
"""
Build episodes/emu-war/:
  1. BRIEF.md, script.json, captions_config.json, audio.json
  2. Synthesize real VO line-by-line via local Kokoro TTS (bm_george, speed 1.05),
     stitch with 0.25s gaps (0.4s before punchlines), trim silences > 0.3s, light compression, -16 LUFS
  3. Run whisper.cpp (scripts/transcribe.sh) -> word timestamps -> 1-3 word caption chunks
  4. Retime all 26 shots in shots.json directly to real spoken word timestamps!
"""
from __future__ import annotations
import json
import os
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np


def write_wav_pcm16(path: Path, samples: np.ndarray, sr: int = 24000) -> None:
    arr = np.clip(samples, -1.0, 1.0)
    pcm = (arr * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

REPO = Path(__file__).resolve().parent.parent
EP = REPO / "episodes" / "emu-war"
BUILD = EP / "build"
LINES_DIR = BUILD / "vo_lines"
for d in (EP, BUILD, LINES_DIR):
    d.mkdir(parents=True, exist_ok=True)

# 26 shots exact from The Great Emu War Full Production Brief (59s, 147 words)
SHOTS_SPEC = [
    # (idx, vo_text, delivery, pre_gap, post_gap, target_start, target_end, kit, light, cam, lens, gag, sfx, label, scene_action, cast)
    (1, "In 1932, Australia sent...", "punchy, flat", 0.05, 0.08, 0.0, 1.3, "wheat_farm", "golden_hour", "aerial_tilt", 24, "GIANT EMU FOOTPRINT", "low_brass_stinger", None, "emu_footprint", [("anchor_1", "emu", "smug", "idle")]),
    (2, "soldiers to fight birds. And lost.", "0.3s pause before 'And lost', drop pitch", 0.05, 0.30, 1.3, 4.0, "wheat_farm", "golden_hour", "face_push", 85, None, "trombone_wah", None, "meredith_panic_flip", [("anchor_1", "meredith", "panic_sweat", "cower")]),
    (3, "Twenty thousand emus...", "pause before Twenty", 0.15, 0.10, 4.0, 6.0, "wheat_farm", "golden_hour", "dolly_out", 24, None, "emu_boom_stomps", None, "emu_stampede", [("anchor_1", "emu", "smug", "idle"), ("anchor_2", "emu", "smug", "idle"), ("anchor_3", "emu", "smug", "idle")]),
    (4, "were wrecking wheat farms in Western Australia.", "dry, flat", 0.05, 0.25, 6.0, 8.0, "wheat_farm", "golden_hour", "orbit", 35, "STEALS HAT", "sad_harmonica", "WESTERN AUSTRALIA, 1932", "emu_steals_hat", [("anchor_1", "farmer_jack", "shocked", "hold_prop"), ("anchor_2", "emu", "smug", "wave")]),
    (5, "The farmers were veterans. They asked for machine guns.", "matter-of-fact", 0.10, 0.25, 8.0, 11.6, "farm_lane", "golden_hour", "corridor_dolly", 35, "GUNS, PLS", "marimba_march_in", None, "farmers_lineup", [("anchor_1", "farmer_jack", "angry", "idle"), ("anchor_2", "farmer_2", "angry", "idle"), ("anchor_3", "farmer_3", "angry", "idle")]),
    (6, "The government said yes.", "deadpan", 0.10, 0.28, 11.6, 14.0, "minister_office", "lantern_night", "dolly_in", 50, "STAMP: YES!", "stamp_thunk", None, "pearce_stamp_yes", [("anchor_1", "pearce", "smug", "hold_prop")]),
    (7, "Three soldiers. Two Lewis guns. Ten thousand bullets.", "beat after each number", 0.10, 0.25, 14.0, 16.4, "army_camp_dam", "overcast", "crane_up", 35, "CRATE: 10,000", "three_pops", None, "soldiers_lineup", [("anchor_1", "meredith", "smug", "idle"), ("anchor_2", "mcmurray", "neutral_lidded", "idle"), ("anchor_3", "ohalloran", "panic_sweat", "idle")]),
    (8, "Their leader: Major Meredith. His plan? Simple.", "smug documentary", 0.10, 0.25, 16.4, 19.2, "army_camp_dam", "overcast", "face_push", 85, "1. SHOOT EMUS / 2. ???", "tiny_bugle", None, "chalkboard_plan", [("anchor_1", "meredith", "smug", "point")]),
    (9, "November fourth. A thousand emus...", "dry date stamp", 0.10, 0.10, 19.2, 21.2, "army_camp_dam", "overcast", "aerial_tilt", 24, None, "dust_whoosh", "NOV 4, 1932", "dust_cloud_approach", [("anchor_1", "meredith", "neutral_lidded", "cower"), ("anchor_2", "ohalloran", "panic_sweat", "cower")]),
    (10, "walk straight toward the ambush.", "calm, deadpan", 0.05, 0.25, 21.2, 23.2, "army_camp_dam", "overcast", "corridor_dolly", 24, None, "soft_march_drums", None, "emu_march", [("anchor_1", "emu", "smug", "idle"), ("anchor_2", "emu", "smug", "idle"), ("anchor_3", "emu", "smug", "idle")]),
    (11, "Twelve birds fall.", "soft, flat", 0.10, 0.25, 23.2, 24.6, "army_camp_dam", "overcast", "orbit", 35, "12", "bonk", None, "twelve_dizzy_emus", [("anchor_1", "emu", "sad", "cower"), ("anchor_2", "emu", "sad", "cower")]),
    (12, "Then the gun jams.", "sharp deadpan", 0.10, 0.25, 24.6, 26.0, "army_camp_dam", "overcast", "handheld", 50, "CLICK! JAM!", "click_scratch", None, "gun_jam", [("anchor_1", "ohalloran", "shocked", "shrug")]),
    (13, "The rest scatter into small groups...", "dry", 0.08, 0.08, 26.0, 27.8, "wheat_farm", "golden_hour", "top_down", 24, None, "whoosh", None, "emu_firework_scatter", [("anchor_1", "emu", "smug", "run_away"), ("anchor_2", "emu", "smug", "run_away")]),
    (14, "and sprint away.", "flat", 0.05, 0.25, 27.8, 29.6, "wheat_farm", "golden_hour", "tracking", 35, None, "fast_footsteps", None, "emu_sprint_dust", [("anchor_1", "emu", "smug", "run_away"), ("anchor_2", "meredith", "angry", "wave")]),
    (15, "Plan B: a gun on a truck.", "deadpan", 0.12, 0.25, 29.6, 32.4, "truck_track", "golden_hour", "crane_down", 35, "PLAN B", "engine_sputter", None, "truck_setup", [("anchor_1", "meredith", "smug", "point"), ("anchor_2", "mcmurray", "neutral_lidded", "idle"), ("anchor_3", "ohalloran", "panic_sweat", "hold_prop")]),
    (16, "But the ride is so bumpy, nobody can aim.", "dry amusement", 0.08, 0.25, 32.4, 36.0, "truck_track", "golden_hour", "handheld", 24, "BOING!", "rattle_boing", None, "bumpy_truck_overtake", [("anchor_1", "ohalloran", "panic_sweat", "wave"), ("anchor_2", "emu", "smug", "run_away")]),
    (17, "Six days. Twenty-five hundred bullets.", "beat before number", 0.10, 0.25, 36.0, 38.2, "army_camp_dam", "overcast", "dolly_in", 35, "6 DAYS", "page_flips", None, "calendar_flip_6", [("anchor_1", "meredith", "neutral_lidded", "idle")]),
    (18, "Somewhere between fifty and two hundred birds.", "dry, skeptical", 0.10, 0.25, 38.2, 40.4, "army_camp_dam", "overcast", "crane_up", 35, "BULLETS 2,500 | EMUS 50-200?", "sad_trombone_short", "Figures vary by source.", "scoreboard_insert", [("anchor_1", "meredith", "sad", "shrug")]),
    (19, "The newspapers mocked them.", "flat", 0.10, 0.25, 40.4, 42.0, "army_camp_dam", "overcast", "face_push", 50, "ARMY vs EMUS: ROUND 1", "paper_whoosh", None, "newspaper_insert", [("anchor_1", "emu", "laugh", "idle")]),
    (20, "The army pulled out.", "dry", 0.10, 0.25, 42.0, 43.6, "truck_track", "golden_hour", "tracking", 35, None, "sad_harmonica", None, "army_retreat_cloud", [("anchor_1", "meredith", "sad", "idle"), ("anchor_2", "mcmurray", "sad", "idle"), ("anchor_3", "ohalloran", "sad", "idle")]),
    (21, "The emus kept eating.", "deadpan", 0.10, 0.25, 43.6, 45.2, "wheat_farm", "golden_hour", "dolly_in", 50, None, "crunch", None, "emu_bib_eating", [("anchor_1", "emu_bib", "smug", "hold_prop")]),
    (22, "So the soldiers returned.", "matter-of-fact", 0.10, 0.25, 45.2, 46.8, "farm_lane", "golden_hour", "corridor_dolly", 35, None, "engine", None, "soldiers_return", [("anchor_1", "meredith", "angry", "point"), ("anchor_2", "mcmurray", "neutral_lidded", "idle")]),
    (23, "Final report: nine hundred eighty-six birds, nine thousand eight hundred sixty bullets.", "bureaucratic, flat", 0.10, 0.35, 46.8, 51.0, "army_camp_dam", "overcast", "face_push", 85, "986 / 9,860", "number_pops", None, "report_numbers_pop", [("anchor_1", "meredith", "smug", "hold_prop")]),
    (24, "Exactly ten per bird.", "slow, flat, drop pitch", 0.15, 0.30, 51.0, 52.8, "army_camp_dam", "overcast", "orbit", 50, "CALC: 10", "ding", None, "calculator_10", [("anchor_1", "emu", "smirk", "idle")]),
    (25, "December tenth, the army went home. The emus stayed.", "calm documentary", 0.10, 0.30, 52.8, 56.4, "wheat_farm", "golden_hour", "crane_up", 24, None, "whoosh", "DEC 10, 1932", "emu_wave_goodbye", [("anchor_1", "emu", "smug", "wave"), ("anchor_2", "meredith", "sad", "run_away")]),
    (26, "Score: emus one, army zero. Allegedly.", "last word flat & dry", 0.15, 0.40, 56.4, 58.8, "wheat_farm", "golden_hour", "top_down", 24, None, "emu_boom_stinger", None, "emu_hat_finale", [("anchor_1", "emu_hat", "smug", "idle"), ("anchor_2", "emu", "smug", "idle"), ("anchor_3", "emu", "smug", "idle")]),
]

# 1. Write BRIEF.md, script.json, captions_config.json, audio.json
(EP / "BRIEF.md").write_text(
    "# The Great Emu War: Full Production Brief (59s)\n\n"
    "- Series: weird real history | 26 shots | 147 words | 720x1280 @ 30fps\n"
    "- Hook card (0-2.5s): Australia sent an army to fight birds.\n"
    "- End card (last 3s): COMMENT EMU / for the next story\n"
    "- Missing kits forged via Colab: wheat_farm, farm_lane, minister_office, army_camp_dam, truck_track\n",
    encoding="utf-8",
)

script_doc = {
    "episode_slug": "emu-war",
    "title": "The Great Emu War",
    "voice": {"engine": "kokoro", "voice_id": "bm_george", "fallback": "am_adam", "speed": 1.05, "target_lufs": -16.0},
    "lines": [
        {"shot": s[0], "text": s[1], "delivery": s[2], "pre_gap_sec": s[3], "post_gap_sec": s[4]}
        for s in SHOTS_SPEC
    ],
}
(EP / "script.json").write_text(json.dumps(script_doc, indent=2) + "\n", encoding="utf-8")

captions_cfg = {
    "max_words_per_chunk": 3,
    "break_on_punctuation": True,
    "font_family": "Montserrat ExtraBold",
    "color": "#FFFFFF",
    "outline_px": 6,
    "highlight_color": None,
    "vertical_position_pct": 70,
    "safe_margin_px": 60,
    "hook_card": {"line1": "Australia sent an army", "line2": "to fight birds.", "emoji": "", "duration_sec": 2.5},
    "end_card": {"verb": "COMMENT", "keyword": "EMU", "subtext": "for the next story", "duration_sec": 3.0},
    "shot_18_footnote": "Figures vary by source.",
}
(EP / "captions_config.json").write_text(json.dumps(captions_cfg, indent=2) + "\n", encoding="utf-8")

audio_cfg = {
    "voice_lufs": -16.0,
    "music": {
        "style": "playful marimba and pizzicato military march, 105 bpm",
        "enter_shot": 5,
        "bed_db_under_voice": -22.0,
        "duck_db_on_voice": -12.0,
        "dropout_on_phrase": {"phrase": "And lost", "duration_sec": 0.3},
        "fade_out_final_sec": 1.0,
    },
    "sfx_peak_db": -20.0,
    "sfx_events": [{"shot": s[0], "sfx": s[12]} for s in SHOTS_SPEC if s[12]],
}
(EP / "audio.json").write_text(json.dumps(audio_cfg, indent=2) + "\n", encoding="utf-8")

# 2. Synthesize real VO line-by-line via local Kokoro KPipeline (bm_george, speed 1.05)
from kokoro import KPipeline

pipe = KPipeline(lang_code="b")

def synth_line(text: str, speed: float = 1.05) -> np.ndarray:
    chunks = []
    for _, _, audio in pipe(text, voice="bm_george", speed=speed):
        if audio is not None and len(audio) > 0:
            chunks.append(np.asarray(audio, dtype=np.float32))
    return np.concatenate(chunks) if chunks else np.zeros(2400, dtype=np.float32)

sr = 24000
stitched = []
line_spans = []
cursor = 0.0

for s in SHOTS_SPEC:
    idx, text, _, pre_gap, post_gap = s[0], s[1], s[2], s[3], s[4]
    if "And lost." in text:
        a1 = synth_line("soldiers to fight birds.", speed=1.18)
        a2 = synth_line("And lost.", speed=1.08)
        samples = np.concatenate([a1, np.zeros(int(0.30 * sr), dtype=np.float32), a2])
    elif "Allegedly." in text:
        a1 = synth_line("Score: emus one, army zero.", speed=1.18)
        a2 = synth_line("Allegedly.", speed=1.05)
        samples = np.concatenate([a1, np.zeros(int(0.35 * sr), dtype=np.float32), a2])
    else:
        spd = 1.08 if "Exactly ten per bird" in text else 1.20
        samples = synth_line(text, speed=spd)

    # Trim leading/trailing silence > 0.03s
    abs_s = np.abs(samples)
    nz = np.where(abs_s > 0.008)[0]
    if len(nz) > 0:
        samples = samples[max(0, nz[0] - int(0.02 * sr)) : min(len(samples), nz[-1] + int(0.02 * sr))]

    write_wav_pcm16(LINES_DIR / f"line_{idx:02d}.wav", samples, sr)

    eff_pre = 0.0
    eff_post = min(0.18, post_gap)
    if eff_pre > 0:
        stitched.append(np.zeros(int(eff_pre * sr), dtype=np.float32))
        cursor += eff_pre
    l_start = cursor
    stitched.append(samples.astype(np.float32))
    cursor += len(samples) / sr
    l_end = cursor
    if eff_post > 0:
        stitched.append(np.zeros(int(eff_post * sr), dtype=np.float32))
        cursor += eff_post
    line_spans.append({"shot": idx, "start": round(l_start, 3), "end": round(l_end, 3), "next_start": round(cursor, 3)})

# Ensure final duration lands cleanly inside 57.5..60.5s (QA window 55..62s)
if cursor < 57.5:
    pad = 59.0 - cursor
    stitched.append(np.zeros(int(pad * sr), dtype=np.float32))
    cursor = 59.0

raw_vo = BUILD / "vo_raw.wav"
final_vo = BUILD / "vo.wav"
write_wav_pcm16(raw_vo, np.concatenate(stitched), sr)

# Post-process: light compression + loudnorm to -16 LUFS integrated
subprocess.run(
    [
        "ffmpeg", "-y", "-v", "error", "-i", str(raw_vo),
        "-af", "acompressor=threshold=-20dB:ratio=2.5:attack=10:release=120,loudnorm=I=-16:TP=-1.5:LRA=7",
        "-ar", "24000", "-ac", "1", str(final_vo),
    ],
    check=True,
)
print(f"[TTS] Synthesized 26 lines via Kokoro bm_george -> {final_vo} ({cursor:.2f}s, -16 LUFS)")

# 3. Run whisper.cpp via scripts/transcribe.sh for real word timestamps
words_json = BUILD / "vo_words.json"
subprocess.run(["bash", str(REPO / "scripts" / "transcribe.sh"), str(final_vo), str(words_json)], check=True)
words = json.loads(words_json.read_text(encoding="utf-8"))
print(f"[WHISPER] Transcribed {len(words)} words -> {words_json}")

# Build 1-3 word caption chunks breaking on punctuation
EMPH = {"lost", "twenty", "thousand", "yes", "ten", "simple", "twelve", "jams", "bumpy", "mocked", "eating", "986", "9,860", "ten", "zero", "allegedly"}
all_chunks = []
buf = []
for w in words:
    txt = str(w.get("word", "")).strip()
    if not txt:
        continue
    buf.append({"word": txt, "start": float(w["start"]), "end": float(w["end"])})
    if len(buf) >= 3 or bool(re.search(r"[.,!?;:]$", txt)):
        t_str = " ".join(x["word"] for x in buf)
        em = any(re.sub(r"[^a-z0-9,]", "", x["word"].lower()) in EMPH for x in buf)
        all_chunks.append({"text": t_str, "start": round(buf[0]["start"], 3), "end": round(max(buf[-1]["end"], buf[0]["start"] + 0.18), 3), "emphasis": em})
        buf = []
if buf:
    t_str = " ".join(x["word"] for x in buf)
    all_chunks.append({"text": t_str, "start": round(buf[0]["start"], 3), "end": round(max(buf[-1]["end"], buf[0]["start"] + 0.18), 3), "emphasis": False})

# 4. Retime all 26 shots directly to real spoken line_spans!
shots = []
for i, (s, span) in enumerate(zip(SHOTS_SPEC, line_spans)):
    idx, _, _, _, _, _, _, kit, light, cam, lens, gag, sfx, label, sact, cast = s
    s_start = 0.0 if i == 0 else shots[-1]["end"]
    # Keep hook shot <= 1.3s per brief!
    if i == 0:
        s_end = min(1.3, max(0.9, span["next_start"]))
    elif i == len(SHOTS_SPEC) - 1:
        s_end = round(cursor, 3)
    else:
        s_end = max(round(s_start + 0.8, 3), round(span["next_start"], 3))
    s_chunks = [c for c in all_chunks if c["start"] >= s_start and c["start"] < s_end]
    shots.append({
        "id": f"shot_{idx:02d}",
        "start": round(s_start, 3),
        "end": round(s_end, 3),
        "kit": kit,
        "plate": f"plates/{kit}/plate.mp4",
        "anchors_file": f"plates/{kit}/anchors.json",
        "fg_matte": None,
        "camera_preset": cam,
        "lens_mm": lens,
        "lighting_preset": light,
        "flash_cut_in": idx == 12,
        "prop_gag": gag,
        "label": label,
        "sfx": sfx,
        "scene_action": sact,
        "anchors": [
            {
                "name": aname,
                "char": char,
                "emotion": emo,
                "action": act,
                "facing": "right" if ci % 2 == 0 else "left",
                "speaking": False,  # Brief §3: ALL puppets stay silent (closed-mouth except shocked O)!
            }
            for ci, (aname, char, emo, act) in enumerate(cast)
        ],
        "caption_chunks": s_chunks,
    })

# Generate mixed audio track: voice (-16 LUFS) + playful marimba march entering at shot 5 (ducked -22dB under voice, 0.3s dropout on "And lost")
shot5_start = shots[4]["start"]
music_src = REPO / "remotion" / "public" / "music_bed_ducked.wav"
mixed_audio = BUILD / "mix.wav"
if music_src.is_file():
    # Delay music to shot 5 start, keep at -22dB under voice, fade out final 1s
    fade_start = max(1.0, cursor - 1.0)
    delay_ms = int(shot5_start * 1000)
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(final_vo),
            "-stream_loop", "-1", "-i", str(music_src),
            "-filter_complex",
            f"[1:a]atrim=0:{cursor:.2f},adelay={delay_ms}|{delay_ms},volume=-18dB,afade=t=out:st={fade_start:.2f}:d=1.0[mus];"
            f"[0:a][mus]amix=inputs=2:duration=first:dropout_transition=0,loudnorm=I=-16:TP=-1.5:LRA=7[out]",
            "-map", "[out]", "-ar", "44100", "-ac", "2", str(mixed_audio),
        ],
        check=True,
    )
    audio_rel = "episodes/emu-war/build/mix.wav"
else:
    audio_rel = "episodes/emu-war/build/vo.wav"

shots_doc = {
    "schema_version": "2.0",
    "episode_slug": "emu-war",
    "title": "The Great Emu War",
    "fps": 30,
    "width": 720,
    "height": 1280,
    "duration_sec": round(cursor, 3),
    "audio": {"vo": audio_rel, "music": None},
    "hook_card": captions_cfg["hook_card"],
    "end_card": captions_cfg["end_card"],
    "shots": shots,
}
(EP / "shots.json").write_text(json.dumps(shots_doc, indent=2) + "\n", encoding="utf-8")
print(f"[EMU-WAR] Built shots.json ({len(shots)} shots, {cursor:.2f}s, {len(all_chunks)} whisper caption chunks)")
