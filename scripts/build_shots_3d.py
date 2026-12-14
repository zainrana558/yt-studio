#!/usr/bin/env python3
"""
Upgraded Script + Acted-Out 3D Shot Writer for `napoleon-rabbits` (`scripts/build_shots_3d.py`).
Maps every single beat of the dialogue to:
  - Its matching cartoon-stylized 3D diorama plate (`scene_01_aerial_meadow` .. `scene_06_carriage_escape`)
  - Exact acted-out `scene_action` (`treaty_celebration`, `cages_pop`, `wild_hare_rejected`, `rabbit_stare`,
    `rabbit_charge`, `rabbit_climb`, `rabbit_flank`, `carriage_flee`, `end_card_chaos`)
  - Dynamic character emotions, gestures (`run_away`, `throw_prop`, `cower`, `point`, `wave`, `shrug`) & locomotion (`move_x`)
"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

EMPHASIS_WORDS = {"never", "zero", "thousand", "1,000", "2,000", "ran", "fled", "charged", "heals", "mistake", "emperor", "bunnies", "rabbits", "dinner"}


def chunk_words(words: list[dict], max_words: int = 3) -> list[dict]:
    chunks: list[dict] = []
    buf: list[dict] = []
    for w in words:
        txt = str(w.get("word", "")).strip()
        if not txt:
            continue
        buf.append({"word": txt, "start": float(w["start"]), "end": float(w["end"])})
        if len(buf) >= max_words or bool(re.search(r"[.,!?;:]$", txt)):
            text = " ".join(x["word"] for x in buf)
            emph = any(re.sub(r"[^a-z0-9,]", "", x["word"].lower()) in EMPHASIS_WORDS for x in buf)
            chunks.append({"text": text, "start": round(buf[0]["start"], 3), "end": round(max(buf[-1]["end"], buf[0]["start"] + 0.18), 3), "emphasis": emph})
            buf = []
    if buf:
        text = " ".join(x["word"] for x in buf)
        emph = any(re.sub(r"[^a-z0-9,]", "", x["word"].lower()) in EMPHASIS_WORDS for x in buf)
        chunks.append({"text": text, "start": round(buf[0]["start"], 3), "end": round(max(buf[-1]["end"], buf[0]["start"] + 0.18), 3), "emphasis": emph})
    return chunks


def synth_word_timings(lines: list[str], total_dur: float) -> list[dict]:
    all_words = [w.strip() for line in lines for w in line.split() if w.strip()]
    usable = max(10.0, total_dur - 3.2)
    step = usable / max(1, len(all_words))
    out, t = [], 0.05
    for w in all_words:
        out.append({"word": w, "start": round(t, 3), "end": round(t + step * 0.92, 3)})
        t += step
    return out


def build_napoleon_story_shots(repo_root: Path) -> dict:
    slug = "napoleon-rabbits"
    ep_dir = repo_root / "episodes" / slug
    title = "The Day 1,000 Rabbits Defeated Napoleon"
    hook = {"line1": "Why did 1,000 rabbits", "line2": "DEFEAT Napoleon?!", "emoji": "", "duration_sec": 2.5}
    end_card = {"verb": "COMMENT", "keyword": "BUNNY", "subtext": "for more absurd history", "duration_sec": 3.0}

    script_lines = [
        "Why did one thousand rabbits defeat Napoleon Bonaparte?",
        "July 1807. Napoleon just conquered half of Europe.",
        "To celebrate, his chief of staff Berthier planned a royal hunt.",
        "He ordered one thousand rabbits for the grand meadow.",
        "Napoleon stepped out in his golden carriage, smiling smugly.",
        "His generals lined up with polished brass rifles.",
        "Berthier gave the signal and popped open the wooden cages.",
        "Everyone expected wild hares to bolt for the woods.",
        "Instead, a wall of fluffy white fur froze and stared.",
        "Berthier had made one hilarious mistake.",
        "He did not trap wild hares from the forest.",
        "He bought tame farm rabbits from local French villagers.",
        "To a tame rabbit, a tall man in a hat means one thing.",
        "Dinner time.",
        "All one thousand rabbits charged straight at the Emperor.",
        "Napoleon laughed at first, waving his riding crop.",
        "Then they swarmed his boots like a furry tidal wave.",
        "They climbed his coat, nibbled his cuffs, and blocked the road.",
        "His generals tried shooing them with sticks and hats.",
        "The rabbits split into two flanking columns like tiny cavalry.",
        "The conqueror of Europe actually broke and ran for his carriage.",
        "Even as the horses galloped, rabbits jumped right inside the windows.",
        "Napoleon hurled bunnies out the door all the way back to Paris.",
        "History's greatest general lost a battle to dinner-hungry pets.",
        "Comment BUNNY if you want part two.",
    ]

    # (plate_name, kit, cam, light, prop_gag, scene_action, [(anchor, char, emo, act, spk, move_x)])
    story_plan = [
        ("scene_01_aerial_meadow", "castle_courtyard", "aerial_tilt", "golden_hour", None, "rabbit_charge", [("anchor_1", "napoleon", "panic_sweat", "run_away", False, 65), ("anchor_2", "berthier", "shocked", "cower", False, 0)]),
        ("scene_02_hunting_line", "castle_courtyard", "dolly_in", "golden_hour", "1807 · TILSIT", "treaty_celebration", [("anchor_1", "napoleon", "smug", "point", True, 0), ("anchor_2", "berthier", "smirk", "hold_prop", False, 0)]),
        ("scene_03_cage_corridor", "castle_courtyard", "corridor_dolly", "golden_hour", "ROYAL HUNT", "none", [("anchor_1", "berthier", "laugh", "wave", True, 0), ("anchor_2", "napoleon", "smug", "idle", False, 0)]),
        ("scene_02_hunting_line", "castle_courtyard", "dolly_in", "golden_hour", "1,000 RABBITS", "none", [("anchor_1", "berthier", "smug", "point", True, 0), ("anchor_2", "rookie", "neutral_lidded", "hold_prop", False, 0), ("anchor_3", "sergeant", "neutral_lidded", "idle", False, 0)]),
        ("scene_06_carriage_escape", "castle_courtyard", "orbit", "golden_hour", None, "treaty_celebration", [("anchor_1", "napoleon", "smug", "wave", True, 0)]),
        ("scene_02_hunting_line", "castle_courtyard", "dolly_in", "golden_hour", None, "none", [("anchor_1", "sergeant", "smirk", "point", True, 0), ("anchor_2", "rookie", "neutral_lidded", "idle", False, 0), ("anchor_3", "napoleon", "smug", "idle", False, 0)]),
        ("scene_03_cage_corridor", "castle_courtyard", "corridor_dolly", "golden_hour", "OPEN CAGES!", "cages_pop", [("anchor_1", "berthier", "laugh", "wave", True, 0), ("anchor_2", "napoleon", "smug", "idle", False, 0)]),
        ("scene_02_hunting_line", "castle_courtyard", "dolly_in", "overcast", None, "wild_hare_rejected", [("anchor_1", "rookie", "neutral_lidded", "shrug", True, 0), ("anchor_2", "sergeant", "neutral_lidded", "idle", False, 0)]),
        ("scene_04_closeup_reaction", "castle_courtyard", "face_push", "overcast", None, "rabbit_stare", [("anchor_1", "napoleon", "shocked", "idle", True, 0)]),
        ("scene_02_hunting_line", "castle_courtyard", "orbit", "overcast", "BIG MISTAKE", "rabbit_stare", [("anchor_1", "berthier", "panic_sweat", "shrug", True, 0), ("anchor_2", "napoleon", "angry", "point", False, 0)]),
        ("scene_03_cage_corridor", "castle_courtyard", "corridor_dolly", "overcast", "NOT WILD!", "wild_hare_rejected", [("anchor_1", "rookie", "sad", "shrug", True, 0), ("anchor_2", "berthier", "panic_sweat", "cower", False, 0)]),
        ("scene_02_hunting_line", "castle_courtyard", "dolly_in", "golden_hour", "FARM PETS", "rabbit_stare", [("anchor_1", "berthier", "panic_sweat", "hold_prop", True, 0), ("anchor_2", "sergeant", "angry", "point", False, 0)]),
        ("scene_04_closeup_reaction", "castle_courtyard", "face_push", "golden_hour", None, "rabbit_stare", [("anchor_1", "napoleon", "neutral_lidded", "idle", True, 0)]),
        ("scene_05_overhead_swarm", "castle_courtyard", "top_down", "golden_hour", "DINNER TIME!", "rabbit_stare", [("anchor_1", "napoleon", "shocked", "cower", True, 0), ("anchor_2", "berthier", "panic_sweat", "cower", False, 0)]),
        ("scene_03_cage_corridor", "castle_courtyard", "corridor_dolly", "golden_hour", "1,000 CHARGE!", "rabbit_charge", [("anchor_1", "napoleon", "panic_sweat", "cower", True, 0), ("anchor_2", "sergeant", "shocked", "point", False, 0)]),
        ("scene_04_closeup_reaction", "castle_courtyard", "face_push", "golden_hour", None, "rabbit_charge", [("anchor_1", "napoleon", "laugh", "wave", True, 0)]),
        ("scene_02_hunting_line", "castle_courtyard", "dolly_in", "golden_hour", None, "rabbit_charge", [("anchor_1", "napoleon", "shocked", "cower", True, 0), ("anchor_2", "sergeant", "panic_sweat", "wave", False, 0)]),
        ("scene_04_closeup_reaction", "castle_courtyard", "face_push", "overcast", None, "rabbit_climb", [("anchor_1", "napoleon", "panic_sweat", "wave", True, 0)]),
        ("scene_02_hunting_line", "castle_courtyard", "orbit", "golden_hour", None, "rabbit_climb", [("anchor_1", "sergeant", "angry", "wave", True, 0), ("anchor_2", "rookie", "panic_sweat", "wave", False, 0), ("anchor_3", "berthier", "panic_sweat", "cower", False, 0)]),
        ("scene_05_overhead_swarm", "castle_courtyard", "top_down", "golden_hour", "FLANKED!", "rabbit_flank", [("anchor_1", "napoleon", "panic_sweat", "run_away", True, 45), ("anchor_2", "sergeant", "shocked", "shrug", False, 0)]),
        ("scene_03_cage_corridor", "castle_courtyard", "corridor_dolly", "golden_hour", None, "rabbit_charge", [("anchor_1", "napoleon", "panic_sweat", "run_away", True, 95), ("anchor_2", "berthier", "sad", "run_away", False, 80)]),
        ("scene_06_carriage_escape", "castle_courtyard", "orbit", "lantern_night", None, "carriage_flee", [("anchor_1", "napoleon", "shocked", "cower", True, 0), ("anchor_2", "rookie", "laugh", "point", False, 0)]),
        ("scene_06_carriage_escape", "castle_courtyard", "dolly_in", "lantern_night", "TO PARIS!", "carriage_flee", [("anchor_1", "napoleon", "angry", "throw_prop", True, 0), ("anchor_2", "berthier", "panic_sweat", "cower", False, 0)]),
        ("scene_04_closeup_reaction", "castle_courtyard", "face_push", "overcast", None, "rabbit_stare", [("anchor_1", "napoleon", "sad", "shrug", True, 0)]),
        ("scene_01_aerial_meadow", "castle_courtyard", "aerial_tilt", "golden_hour", None, "end_card_chaos", [("anchor_1", "napoleon", "angry", "idle", False, 0), ("anchor_2", "berthier", "panic_sweat", "idle", False, 0), ("anchor_3", "sergeant", "laugh", "idle", False, 0)]),
        ("scene_02_hunting_line", "castle_courtyard", "dolly_in", "golden_hour", None, "end_card_chaos", [("anchor_1", "napoleon", "angry", "point", False, 0), ("anchor_2", "berthier", "shocked", "cower", False, 0), ("anchor_3", "rookie", "laugh", "wave", False, 0)]),
    ]

    total_dur = 58.0
    words = synth_word_timings(script_lines, total_dur)
    all_chunks = chunk_words(words, max_words=3)

    n = len(story_plan)
    durs = [1.2] + [round((total_dur - 4.2) / (n - 2), 3)] * (n - 2) + [3.0]
    durs[-2] = round(durs[-2] + round(total_dur - sum(durs), 3), 3)

    shots = []
    t = 0.0
    for idx, ((pname, kit, cam, light, gag, sact, aspecs), dur) in enumerate(zip(story_plan, durs)):
        s_start = round(t, 3)
        s_end = round(t + dur, 3)
        t = s_end
        sid = f"shot_{idx + 1:02d}"
        s_chunks = [c for c in all_chunks if c["start"] >= s_start and c["start"] < s_end]
        shots.append({
            "id": sid,
            "start": s_start,
            "end": s_end,
            "kit": kit,
            "plate": f"plates_cartoon/{pname}/plate.mp4",
            "anchors_file": f"plates_cartoon/{pname}/anchors.json",
            "fg_matte": None,
            "camera_preset": cam,
            "lighting_preset": light,
            "flash_cut_in": idx == 14,
            "prop_gag": gag,
            "scene_action": sact,
            "anchors": [
                {
                    "name": aname,
                    "char": char,
                    "emotion": emo,
                    "action": act,
                    "facing": "right" if i % 2 == 0 else "left",
                    "speaking": spk,
                    "move_x": mx,
                }
                for i, (aname, char, emo, act, spk, mx) in enumerate(aspecs)
            ],
            "caption_chunks": s_chunks,
        })

    vo_path = "episodes/napoleon-rabbits/build/vo.wav" if (ep_dir / "build" / "vo.wav").is_file() else None
    music_path = "music_bed_ducked.wav" if (repo_root / "remotion" / "public" / "music_bed_ducked.wav").is_file() else None

    doc = {
        "schema_version": "2.0",
        "episode_slug": slug,
        "title": title,
        "fps": 30,
        "width": 720,
        "height": 1280,
        "duration_sec": total_dur,
        "audio": {"vo": vo_path, "music": music_path},
        "hook_card": hook,
        "end_card": end_card,
        "shots": shots,
    }
    out_p = ep_dir / "shots.json"
    out_p.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(f"[build_shots_3d] Wrote story-acted {out_p} ({len(shots)} shots, {total_dur}s)")
    return doc


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("slug", nargs="?", default="napoleon-rabbits")
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parent.parent))
    args = ap.parse_args()
    build_napoleon_story_shots(Path(args.repo))
