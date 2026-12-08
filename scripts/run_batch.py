#!/home/azureuser/yt-studio/.venv/bin/python
"""Headless Batch Worker (`scripts/run_batch.py`) — Stage B Azure VM Cron Target.

Processes up to N queued episodes in `episodes/` deterministically (no prompts,
no LLM calls, no API keys), exporting passed episodes to `outbox/` and quarantining
failures without halting the batch.
"""

from __future__ import annotations

import argparse
import datetime as dt
from pathlib import Path

from run_episode import OUTBOX, PROJECT, append_outbox_readme, run_episode

EPISODES_DIR = PROJECT / "episodes"


def already_exported(slug: str) -> bool:
    if not OUTBOX.exists():
        return False
    return any(p.is_dir() and p.name.endswith(f"_{slug}") for p in OUTBOX.iterdir())


def main() -> int:
    ap = argparse.ArgumentParser(description="Run up to N queued episodes headlessly.")
    ap.add_argument("count", type=int, nargs="?", default=3, help="Max episodes to process")
    ap.add_argument("--concurrency", type=int, default=2)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    candidates = []
    if EPISODES_DIR.is_dir():
        for p in sorted(EPISODES_DIR.iterdir()):
            if p.is_dir() and (p / "direction.json").is_file() and (p / "storyboard.json").is_file():
                if not already_exported(p.name):
                    candidates.append(p.name)

    selected = candidates[: args.count]
    made = passed = quarantined = 0
    for slug in selected:
        made += 1
        rc = run_episode(slug, concurrency=args.concurrency, dry_run=args.dry_run)
        if rc == 0:
            passed += 1
        else:
            quarantined += 1

    today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    summary = f"{today} | BATCH_SUMMARY | made={made} passed={passed} quarantined={quarantined} dry_run={args.dry_run}"
    append_outbox_readme(summary)
    print(f"[run_batch] {summary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
