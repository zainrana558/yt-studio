#!/home/azureuser/yt-studio/.venv/bin/python
"""Stage A Topic Engine (`scripts/topic_engine.py`) — 100% Local, Zero API Keys.

Maintains `data/topic_bank.json` (24 multi-genre topics across history, science,
facts, mystery + 5 series tags). Scores topics on:
  - visual_fit (1-10)
  - surprise (1-sentence twist punch, 1-10)
  - simplicity (<45s explainability, 1-10)
  - evergreen (replay value, 1-10)
  - sources (>= 2 independent sources required)

Rejects low-scoring topics (< 30/40 or < 2 sources) and any topic overlapping
with the last 10 entries in `.agent/memory/episode_history.jsonl`.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parent.parent
BANK_PATH = PROJECT / "data" / "topic_bank.json"
HISTORY_PATH = PROJECT / ".agent" / "memory" / "episode_history.jsonl"

MIN_SCORE = 30
ANTI_REPEAT_WINDOW = 10


def load_recent_slugs(limit: int = ANTI_REPEAT_WINDOW) -> set[str]:
    if not HISTORY_PATH.is_file():
        return set()
    rows = [json.loads(l) for l in HISTORY_PATH.read_text(encoding="utf-8").splitlines() if l.strip()]
    recent = rows[-limit:]
    slugs: set[str] = set()
    for r in recent:
        ep = str(r.get("episode_id", "")).lower()
        slugs.add(ep)
        # Also match base slug without -v1/-v2 suffix
        for suffix in ("-v1", "-v2", "-v3"):
            if ep.endswith(suffix):
                slugs.add(ep[: -len(suffix)])
    return slugs


def score_topic(t: dict[str, Any], recent_slugs: set[str]) -> dict[str, Any]:
    s = t.get("scores", {})
    total = int(s.get("visual_fit", 0)) + int(s.get("surprise", 0)) + int(s.get("simplicity", 0)) + int(s.get("evergreen", 0))
    sources = t.get("sources", [])
    reasons = []
    if len(sources) < 2:
        reasons.append(f"fewer_than_2_sources ({len(sources)})")
    if total < MIN_SCORE:
        reasons.append(f"low_score ({total}/{MIN_SCORE})")
    if t.get("slug", "").lower() in recent_slugs:
        reasons.append("overlaps_last_10_episodes")
    return {
        "slug": t["slug"],
        "title": t["title"],
        "genre": t["genre"],
        "series": t["series"],
        "total_score": total,
        "sources_count": len(sources),
        "eligible": len(reasons) == 0,
        "reject_reasons": reasons,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Score and select next eligible topics from data/topic_bank.json.")
    ap.add_argument("--top", type=int, default=5, help="Show top N eligible topics")
    ap.add_argument("--genre", default=None, help="Filter by genre (history|science|facts|mystery)")
    args = ap.parse_args()

    if not BANK_PATH.is_file():
        print(f"ERROR: Missing topic bank: {BANK_PATH}", file=sys.stderr)
        return 2

    bank = json.loads(BANK_PATH.read_text(encoding="utf-8"))
    recent = load_recent_slugs()
    evaluated = [score_topic(t, recent) for t in bank.get("topics", [])]
    if args.genre:
        evaluated = [e for e in evaluated if e["genre"] == args.genre]

    eligible = sorted([e for e in evaluated if e["eligible"]], key=lambda x: -x["total_score"])
    rejected = [e for e in evaluated if not e["eligible"]]

    print(f"[topic_engine] Bank: {len(evaluated)} topics | Eligible: {len(eligible)} | Rejected: {len(rejected)} (recent window={len(recent)})")
    for idx, e in enumerate(eligible[: args.top], 1):
        print(f"  {idx}. [{e['genre']:7s}] {e['slug']:28s} | score={e['total_score']}/40 | series='{e['series']}'")
    if rejected:
        print(f"  Filtered out ({len(rejected)}): " + ", ".join(f"{r['slug']}({','.join(r['reject_reasons'])})" for r in rejected[:5]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
