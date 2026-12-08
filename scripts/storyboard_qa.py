#!/home/azureuser/yt-studio/.venv/bin/python
"""Phase 4 shot-grammar + caption QA gate (HARD FAIL). Shared by motion_qa.py and scene_density_qa.py."""
from __future__ import annotations

import json
import re
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
STORYBOARD = PROJECT / "out" / "storyboard.json"
VO_JSON = PROJECT / "assets" / "vo.json"
COMP = PROJECT / "remotion" / "src" / "compositions" / "RomanConcreteShort.tsx"

CAPTION_Y0, CAPTION_Y1 = 0.70 * 1920, 0.75 * 1920  # safe zone 1344..1440
MAX_WORDS_PER_CHUNK = 3
HOST_BOX_SIZE_FACTOR = 1220


def host_bottom(b: dict) -> float | None:
    f = b["framing"]
    if f == "offscreen":
        return None
    return b["host"]["footY"] - (20 if f == "waistUp" else 0)


def sidekick_bottom(b: dict) -> float | None:
    if b["sidekick_action"] == "none":
        return None
    s = b["sidekick"]
    return min(s["y"], 1010) + 310 * s.get("scale", 0.86)


def build_chunks(words: list[dict]) -> list[list[str]]:
    chunks, cur = [], []
    for w in words:
        t = w["word"].strip()
        cur.append(t)
        if len(cur) >= MAX_WORDS_PER_CHUNK or re.search(r"[.,?!;:]$", t):
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    return chunks


def run_checks() -> list[dict]:
    sb = json.loads(STORYBOARD.read_text())
    beats = sb["beats"]
    words = json.loads(VO_JSON.read_text())
    n = len(beats)
    out = []

    dups = [f"{beats[i-1]['id']}->{beats[i]['id']}={beats[i]['framing']}" for i in range(1, n) if beats[i]["framing"] == beats[i - 1]["framing"]]
    out.append({"name": "no_consecutive_same_framing", "passed": not dups,
                "reason": "0 consecutive duplicate framings" if not dups else "; ".join(dups)})

    off = sum(b["framing"] == "offscreen" for b in beats) / n * 100
    out.append({"name": "offscreen_quota_25pct", "passed": off >= 25.0, "reason": f"{off:.1f}% offscreen cutaways (>= 25%)"})

    sk = sum(b["sidekick_action"] != "none" for b in beats) / n * 100
    out.append({"name": "sidekick_max_35pct", "passed": sk <= 35.0, "reason": f"sidekick in {sk:.1f}% of shots (<= 35%)"})

    banners = [b["id"] for b in beats if b.get("title")]
    out.append({"name": "no_permanent_title_banners", "passed": not banners,
                "reason": "0 shots with title banner" if not banners else f"titles on {banners}"})

    # Caption integrity
    chunks = build_chunks(words)
    bad = []
    for c in chunks:
        if len(c) > MAX_WORDS_PER_CHUNK:
            bad.append(f"too many words: {c}")
        for t in c:
            if re.search(r"[a-z][A-Z]", t) or len(re.sub(r"[^A-Za-z0-9]", "", t)) > 16 or " " in t or t == "":
                bad.append(f"concatenated/invalid token '{t}'")
    src = COMP.read_text()
    if "CAPTION_CHUNKS" not in src or "'71.5%'" not in src:
        bad.append("composition does not use space-separated CAPTION_CHUNKS at top 71.5%")
    out.append({"name": "caption_chunks_clean", "passed": not bad,
                "reason": f"{len(chunks)} chunks, all 1-{MAX_WORDS_PER_CHUNK} words, space-separated, safe zone y=70-75%" if not bad else "; ".join(bad[:5])})

    # Caption box vs character boxes (vertical: caption top must be below character bottoms)
    over = []
    for b in beats:
        for label, bot in (("host", host_bottom(b)), ("sidekick", sidekick_bottom(b))):
            if bot is not None and bot > CAPTION_Y0:
                over.append(f"{b['id']} {label} bottom {bot:.0f} > caption top {CAPTION_Y0:.0f}")
    out.append({"name": "caption_no_character_overlap", "passed": not over,
                "reason": f"max character bottom clears caption zone top (y={CAPTION_Y0:.0f})" if not over else "; ".join(over)})
    return out


def report(checks: list[dict]) -> bool:
    print("\n=== PHASE 4 SHOT GRAMMAR & CAPTION QA ===")
    for c in checks:
        print(f"  [{'PASS' if c['passed'] else 'FAIL'}] {c['name']}: {c['reason']}")
    ok = all(c["passed"] for c in checks)
    print(f"Phase 4 gate: {'ALL PASSED' if ok else 'HARD FAIL'}")
    return ok


if __name__ == "__main__":
    raise SystemExit(0 if report(run_checks()) else 1)
