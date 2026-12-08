#!/home/azureuser/yt-studio/.venv/bin/python
"""Record episode outcomes & QA flaws into .agent/memory/episode_history.jsonl,
update .agent/memory/lessons_learned.md, and automatically promote any flaw tag
seen 3+ times into a HARD QA GATE (.agent/memory/hard_qa_gates.json).

100% local, zero API keys.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
MEM_DIR = PROJECT / ".agent" / "memory"
HISTORY_PATH = MEM_DIR / "episode_history.jsonl"
LESSONS_PATH = MEM_DIR / "lessons_learned.md"
GATES_PATH = MEM_DIR / "hard_qa_gates.json"

PROMOTE_THRESHOLD = 3


def load_history() -> list[dict]:
    if not HISTORY_PATH.exists():
        return []
    rows = []
    for line in HISTORY_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def sync_promoted_gates(rows: list[dict], dry_run: bool = False) -> dict:
    flaw_counts: Counter[str] = Counter()
    flaw_episodes: dict[str, list[str]] = {}

    for r in rows:
        ep = r.get("episode_id", "unknown")
        for f in set(r.get("flaws", [])):
            flaw_counts[f] += 1
            flaw_episodes.setdefault(f, []).append(ep)

    promoted = [
        {
            "flaw_tag": tag,
            "occurrences": cnt,
            "threshold": PROMOTE_THRESHOLD,
            "episodes": flaw_episodes[tag],
            "enforcement": "HARD_FAIL",
        }
        for tag, cnt in sorted(flaw_counts.items(), key=lambda kv: (-kv[1], kv[0]))
        if cnt >= PROMOTE_THRESHOLD
    ]

    gates_doc = {
        "updated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "promote_threshold": PROMOTE_THRESHOLD,
        "episodes_analyzed": len(rows),
        "all_flaw_counts": dict(sorted(flaw_counts.items(), key=lambda kv: (-kv[1], kv[0]))),
        "promoted_hard_gates": promoted,
    }

    if not dry_run:
        MEM_DIR.mkdir(parents=True, exist_ok=True)
        GATES_PATH.write_text(json.dumps(gates_doc, indent=2) + "\n", encoding="utf-8")

        if LESSONS_PATH.exists():
            txt = LESSONS_PATH.read_text(encoding="utf-8")
            marker = "## Promoted Hard QA Gates (`seen >= 3`)"
            if marker in txt:
                prefix = txt.split(marker)[0]
                if promoted:
                    lines = [marker, ""]
                    for g in promoted:
                        eps = ", ".join(g["episodes"])
                        lines.append(
                            f"- **[HARD GATE]** `{g['flaw_tag']}` — seen **{g['occurrences']}x** ({eps}). Auto-promoted to `hard_qa_gates.json`."
                        )
                    lines.append("")
                else:
                    lines = [
                        marker,
                        "*(No flaw has reached 3 occurrences yet — auto-promoted here as soon as `seen >= 3`.)*",
                        "",
                    ]
                LESSONS_PATH.write_text(prefix + "\n".join(lines), encoding="utf-8")

    return gates_doc


def main() -> int:
    ap = argparse.ArgumentParser(description="Log episode feedback and auto-promote recurring flaws (3+ -> HARD QA GATE).")
    ap.add_argument("--episode", help="Episode slug/id (e.g. napoleon-rabbits-v3)")
    ap.add_argument("--genre", default="history", help="Episode genre (history, science, mystery, etc.)")
    ap.add_argument("--duration", type=float, default=0.0, help="Duration in seconds")
    ap.add_argument("--lufs", type=float, default=-14.0, help="Integrated LUFS")
    ap.add_argument("--peak", type=float, default=-2.0, help="True peak dBFS")
    ap.add_argument("--passed", action="store_true", help="Mark episode as QA passed")
    ap.add_argument("--failed", action="store_true", help="Mark episode as QA failed")
    ap.add_argument("--flaw", action="append", default=[], help="Flaw tag (repeatable)")
    ap.add_argument("--notes", default="", help="Short human/critic review summary")
    ap.add_argument("--audit-only", action="store_true", help="Recompute counts & gates without appending a new episode")
    ap.add_argument("--dry-run", action="store_true", help="Compute promotion result without writing files")
    args = ap.parse_args()

    rows = load_history()

    if not args.audit_only and args.episode:
        clean_flaws = [re.sub(r"[^a-z0-9_]+", "_", f.strip().lower()).strip("_") for f in args.flaw if f.strip()]
        entry = {
            "episode_id": args.episode,
            "date": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
            "genre": args.genre,
            "duration_sec": round(args.duration, 2),
            "lufs": round(args.lufs, 2),
            "true_peak_db": round(args.peak, 2),
            "passed": False if args.failed else bool(args.passed),
            "flaws": clean_flaws,
            "notes": args.notes,
        }
        rows.append(entry)
        if not args.dry_run:
            MEM_DIR.mkdir(parents=True, exist_ok=True)
            with HISTORY_PATH.open("a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
            print(f"[record_feedback] Appended {entry['episode_id']} -> {HISTORY_PATH}")

    gates_doc = sync_promoted_gates(rows, dry_run=args.dry_run)
    print(f"[record_feedback] Analyzed {gates_doc['episodes_analyzed']} episodes (dry_run={args.dry_run})")
    print(f"  Flaw counts: {gates_doc['all_flaw_counts']}")
    print(f"  Promoted HARD QA GATES (seen >= {PROMOTE_THRESHOLD}): {[g['flaw_tag'] for g in gates_doc['promoted_hard_gates']]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
