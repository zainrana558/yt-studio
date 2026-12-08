#!/home/azureuser/yt-studio/.venv/bin/python
"""Build the 24-shot Napoleon's Rabbit Attack (1807) storyboard JSON + 3-act ducked music bed
and validate all v2 QA rules (shot-scale alternation, >=25% offscreen, <=35% sidekick, clean captions).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

from make_music_bed import DROP_SEC, SR, apply_acts_and_drop, load_cc0, procedural, write_wav

PROJECT = Path(__file__).resolve().parent.parent
ASSET_DIR = PROJECT / "assets" / "napoleon"
PUB_DIR = PROJECT / "remotion" / "public" / "napoleon"
VO_WAV = PUB_DIR / "vo.wav"
VO_JSON = PUB_DIR / "vo.json"
OUT_SB = PROJECT / "out" / "napoleon_rabbits_storyboard.json"
OUT_MUSIC_RAW = PUB_DIR / "music_bed.wav"
OUT_MUSIC_DUCKED = PUB_DIR / "music_bed_ducked.wav"


def get_dur(p: Path) -> float:
    return round(float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(p),
    ]).decode().strip()), 3)


def shot(
    sid: str,
    scene: str,
    t0: float,
    t1: float,
    framing: str,
    emotion: str,
    beat_type: str,
    cam_move: str,
    trans: str,
    sk_action: str = "none",
    sfx: list[dict] | None = None,
    host_x: int = 205,
    host_flip: bool = False,
    accent: tuple[str, float, float] | None = None,
    glance: tuple[float, float, float, float] | None = None,
    sk_mood: str = "shocked",
    sk_x: int = 775,
    impacts: list[float] | None = None,
) -> dict:
    scale = {"waistUp": 0.60, "full": 0.56, "closeupBust": 0.88, "offscreen": 0.56}[framing]
    foot_y = {"waistUp": 1320, "full": 1330, "closeupBust": 1120, "offscreen": 1320}[framing]
    host = {
        "gesture": "talk",
        "x": 540 if framing == "closeupBust" else host_x,
        "footY": foot_y,
        "scale": scale,
        "flipX": False if framing == "closeupBust" else host_flip,
    }
    if accent:
        host["accentGesture"], host["accentAtSec"], host["accentDurSec"] = accent
    if glance:
        host["glanceAtSec"], host["glanceDurSec"], host["glanceX"], host["glanceY"] = glance
    sk = (
        {"visible": True, "mood": sk_mood, "x": sk_x, "y": 1010, "scale": 0.85}
        if sk_action != "none"
        else {"visible": False, "mood": "idle"}
    )
    return {
        "id": sid,
        "sceneKey": scene,
        "startSec": round(t0, 3),
        "endSec": round(t1, 3),
        "durationSec": round(t1 - t0, 3),
        "framing": framing,
        "emotion": emotion,
        "beat_type": beat_type,
        "camera_move": cam_move,
        "transition_in": trans,
        "sidekick_action": sk_action,
        "sfx_cues": sfx or [],
        "impacts": impacts or [],
        "title": None,
        "host": host,
        "sidekick": sk,
    }


def main() -> int:
    dur = get_dur(VO_WAV)
    words = json.loads(VO_JSON.read_text(encoding="utf-8"))

    # 24 snappy shots across 49.70s (~2.07s avg cut):
    # - 0 consecutive duplicate framings
    # - 8/24 (33.3%) offscreen cutaways (>= 25%)
    # - 7/24 (29.2%) active sidekick reactions (<= 35%)
    # - 3 closeupBust punchlines
    shots = [
        # --- ACT 1: HOOK (0.00 - 5.95s) ---
        shot("n01_europe_map", "s1_hook", 0.00, 1.95, "waistUp", "explaining", "hook", "pushIn", "cut",
             sfx=[{"cue": "bass_drop", "offsetSec": 0.02, "volume": 0.50}],
             host_x=205, accent=("point", 0.25, 1.1), glance=(0.25, 1.0, 0.72, -0.28), impacts=[0.02]),
        shot("n02_battle_lost", "s1_hook", 1.95, 3.85, "offscreen", "shock", "hook", "pullOut", "whipPan",
             sfx=[{"cue": "whip_whoosh", "offsetSec": 0.0, "volume": 0.34}]),
        shot("n03_fluffy_rabbits", "s1_hook", 3.85, 5.95, "closeupBust", "shock", "hook", "pushIn", "zoomPush",
             sfx=[{"cue": "stone_crack", "offsetSec": 0.90, "volume": 0.52}], impacts=[4.75]),

        # --- ACT 1: TREATIES OF TILSIT (5.95 - 12.60s) ---
        shot("n04_tilsit_scroll", "s2_treaty", 5.95, 8.20, "full", "explaining", "setup", "panRight", "whipPan",
             sfx=[{"cue": "whip_whoosh", "offsetSec": 0.0, "volume": 0.34}, {"cue": "crystal_chime", "offsetSec": 0.75, "volume": 0.36}],
             host_x=845, host_flip=True, accent=("present", 6.6, 1.1)),
        shot("n05_grand_hunt", "s2_treaty", 8.20, 10.45, "waistUp", "excited", "setup", "pushIn", "cut",
             sk_action="goggleReact", sk_mood="smug", sk_x=780,
             host_x=200, glance=(8.5, 1.0, 0.75, -0.25)),
        shot("n06_generals_toast", "s2_treaty", 10.45, 12.60, "offscreen", "explaining", "setup", "pullOut", "cut",
             sfx=[{"cue": "crystal_chime", "offsetSec": 0.45, "volume": 0.34}]),

        # --- ACT 1: BERTHIER & WOODEN CAGES (12.60 - 19.50s) ---
        shot("n07_berthier", "s3_cages", 12.60, 15.05, "full", "explaining", "setup", "panLeft", "whipPan",
             sfx=[{"cue": "whip_whoosh", "offsetSec": 0.0, "volume": 0.34}],
             host_x=200, accent=("point", 13.5, 1.0)),
        shot("n08_hundreds_cages", "s3_cages", 15.05, 17.35, "offscreen", "explaining", "setup", "pushIn", "zoomPush",
             sfx=[{"cue": "riser", "offsetSec": 0.30, "volume": 0.38}]),
        shot("n09_grassy_field", "s3_cages", 17.35, 19.50, "waistUp", "skeptical", "setup", "hold", "cut",
             sk_action="point", sk_mood="eyebrow", sk_x=140,
             host_x=845, host_flip=True),

        # --- ACT 2: TWIST — TAME FARM RABBITS! (19.50 - 26.35s) ---
        shot("n10_hilarious_mistake", "s4_twist", 19.50, 21.65, "closeupBust", "smug", "twist", "pushIn", "zoomPush",
             sfx=[{"cue": "bass_drop", "offsetSec": 0.85, "volume": 0.65}], impacts=[20.35]),
        shot("n11_wild_vs_tame", "s4_twist", 21.65, 24.05, "offscreen", "skeptical", "twist", "panRight", "cut",
             sfx=[{"cue": "whip_whoosh", "offsetSec": 0.0, "volume": 0.32}]),
        shot("n12_local_farmers", "s4_twist", 24.05, 26.35, "waistUp", "excited", "twist", "pullOut", "cut",
             sk_action="goggleReact", sk_mood="laugh", sk_x=780,
             sfx=[{"cue": "crystal_chime", "offsetSec": 0.55, "volume": 0.42}],
             host_x=200, accent=("present", 24.4, 1.1)),

        # --- ACT 3: PAYOFF — CAGES OPEN & DINNER CHARGE! (26.35 - 33.30s) ---
        shot("n13_cages_open", "s5_charge", 26.35, 28.60, "offscreen", "shock", "payoff", "pushIn", "whipPan",
             sfx=[{"cue": "whip_whoosh", "offsetSec": 0.0, "volume": 0.36}, {"cue": "stone_crack", "offsetSec": 0.65, "volume": 0.58}],
             impacts=[27.00]),
        shot("n14_didnt_run", "s5_charge", 28.60, 30.85, "full", "skeptical", "payoff", "hold", "cut",
             sk_action="dodge", sk_mood="shocked", sk_x=140,
             host_x=845, host_flip=True, glance=(29.0, 1.0, 0.75, -0.25)),
        shot("n15_charged_dinner", "s5_charge", 30.85, 33.30, "offscreen", "shock", "payoff", "pushIn", "zoomPush",
             sfx=[{"cue": "bass_drop", "offsetSec": 1.25, "volume": 0.56}], impacts=[32.10]),

        # --- ACT 3: PAYOFF — THE BUNNY SWARM! (33.30 - 41.70s) ---
        shot("n16_napoleon_laughed", "s6_swarm", 33.30, 35.60, "waistUp", "smug", "payoff", "panLeft", "whipPan",
             sfx=[{"cue": "whip_whoosh", "offsetSec": 0.0, "volume": 0.34}],
             host_x=200, accent=("count", 33.8, 1.1)),
        shot("n17_swarmed_boots", "s6_swarm", 35.60, 38.00, "offscreen", "shock", "payoff", "pushIn", "cut",
             sk_action="dodge", sk_mood="shocked", sk_x=785,
             sfx=[{"cue": "stone_crack", "offsetSec": 1.40, "volume": 0.54}], impacts=[37.00]),
        shot("n18_climbed_coat", "s6_swarm", 38.00, 39.85, "full", "worried", "payoff", "pullOut", "cut",
             host_x=845, host_flip=True, accent=("point", 38.4, 1.0)),
        shot("n19_riding_crop", "s6_swarm", 39.85, 41.70, "closeupBust", "shock", "payoff", "pushIn", "zoomPush",
             sfx=[{"cue": "whip_whoosh", "offsetSec": 0.35, "volume": 0.45}], impacts=[40.20]),

        # --- ACT 3: FINALE — RETREAT TO CARRIAGE & LOOP (41.70 - 49.70s) ---
        shot("n20_generals_fail", "s7_retreat", 41.70, 44.00, "waistUp", "worried", "loop", "panRight", "whipPan",
             sk_action="dodge", sk_mood="laugh", sk_x=785,
             sfx=[{"cue": "whip_whoosh", "offsetSec": 0.0, "volume": 0.34}],
             host_x=200),
        shot("n21_furry_stampede", "s7_retreat", 44.00, 46.15, "offscreen", "shock", "loop", "pushIn", "cut",
             sfx=[{"cue": "bass_drop", "offsetSec": 0.30, "volume": 0.55}], impacts=[44.30]),
        shot("n22_carriage_retreat", "s7_retreat", 46.15, 48.20, "full", "excited", "loop", "pullOut", "cut",
             sk_action="point", sk_mood="laugh", sk_x=140,
             sfx=[{"cue": "crystal_chime", "offsetSec": 0.45, "volume": 0.40}],
             host_x=845, host_flip=True, accent=("present", 46.5, 1.2)),
        shot("n23_flinging_windows", "s7_retreat", 48.20, 49.05, "waistUp", "smug", "loop", "pushIn", "cut",
             host_x=205),
        shot("n24_loop_outro", "s1_hook", 49.05, dur, "offscreen", "neutral", "loop", "pushIn", "whipPan",
             sfx=[{"cue": "whip_whoosh", "offsetSec": 0.0, "volume": 0.34}]),
    ]

    for i, s in enumerate(shots):
        s["beatIndex"] = i + 1

    doc = {
        "id": "napoleon_rabbits_short",
        "title": "Napoleon's Rabbit Attack (1807)",
        "fps": 60,
        "width": 1080,
        "height": 1920,
        "durationSec": dur,
        "voAudio": "napoleon/vo.wav",
        "voWords": "napoleon/vo.json",
        "lipsyncFile": "napoleon/lipsync.json",
        "loopSeamless": True,
        "beats": shots,
    }
    OUT_SB.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")

    # Build 3-act ducked music bed with 1.0s silence drop on twist (19.50s)
    twist_t = next(s["startSec"] for s in shots if s["beat_type"] == "twist")
    payoff_t = next(s["startSec"] for s in shots if s["beat_type"] == "payoff")
    st = {"dur": dur + 1.5, "twist": twist_t, "payoff": payoff_t}
    n = int(st["dur"] * SR)
    buf = load_cc0(n)
    if buf is None:
        buf = procedural(st, n)
    buf = apply_acts_and_drop(buf, st)
    buf /= np.max(np.abs(buf)) + 1e-9
    buf *= 0.8
    xf = int(0.02 * SR)
    buf[:xf] *= np.linspace(0, 1, xf)[:, None]
    buf[-xf:] *= np.linspace(1, 0, xf)[:, None]

    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / "raw.wav"
        write_wav(raw, buf)
        subprocess.run([
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(raw),
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le",
            str(OUT_MUSIC_RAW),
        ], check=True)
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(OUT_MUSIC_RAW), "-i", str(VO_WAV),
        "-filter_complex",
        "[1:a]aresample=44100,aformat=channel_layouts=stereo[sc];"
        "[0:a][sc]sidechaincompress=threshold=0.06:ratio=3:attack=15:release=350:makeup=1[d];"
        "[d]alimiter=limit=0.95:level=0[o]",
        "-map", "[o]", "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(OUT_MUSIC_DUCKED),
    ], check=True)

    # Validate all v2 QA rules
    framings = [s["framing"] for s in shots]
    dups = [i for i in range(1, len(framings)) if framings[i] == framings[i - 1]]
    off_pct = sum(f == "offscreen" for f in framings) / len(shots) * 100
    sk_pct = sum(s["sidekick_action"] != "none" for s in shots) / len(shots) * 100
    avg_cut = dur / len(shots)
    bad_toks = [w["word"] for w in words if re.search(r"[a-z][A-Z]", w["word"]) or len(re.sub(r"[^A-Za-z0-9]", "", w["word"])) > 16]
    overlaps = []
    for s in shots:
        if s["framing"] != "offscreen" and s["host"]["footY"] > 1344:
            overlaps.append(s["id"])
        if s["sidekick_action"] != "none" and s["sidekick"]["y"] + 310 * s["sidekick"]["scale"] > 1344:
            overlaps.append(s["id"])

    print(f"[napoleon_sb] Wrote {len(shots)} shots (avg {avg_cut:.2f}s/shot, dur={dur}s) -> {OUT_SB}")
    print(f"  Framing: {framings}")
    print(f"  Offscreen: {off_pct:.1f}% (>=25%) | Sidekick: {sk_pct:.1f}% (<=35%) | Dups: {len(dups)} | Overlaps: {len(overlaps)} | Bad tokens: {len(bad_toks)}")
    print(f"  Music drop: {twist_t - 0.15:.2f}s -> {twist_t - 0.15 + DROP_SEC:.2f}s (twist @ {twist_t:.2f}s, payoff @ {payoff_t:.2f}s)")
    ok = (len(dups) == 0 and off_pct >= 25.0 and sk_pct <= 35.0 and len(overlaps) == 0 and len(bad_toks) == 0)
    print(f"  QA Gate: {'ALL PASSED' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
