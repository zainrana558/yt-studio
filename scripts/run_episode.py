#!/home/azureuser/yt-studio/.venv/bin/python
"""Autonomous Episode Runner (`scripts/run_episode.py`) — Stage B Headless Local Worker.

Executes end-to-end deterministic pipeline with self-healing QA (up to 3 attempts):
  1. voice_engine.py -> build/vo.wav, vo.json, lipsync.json
  2. sound_engine.py -> build/foley_spotlist.json, master_audio.wav, audio_report.json
  3. critic_qa.py --stage pre (auto-fix up to 3 attempts on failure)
  4. Remotion render UniversalShort + ThumbnailAB (--concurrency=2 capped for 4 vCPU)
  5. critic_qa.py --stage post
  6. Export to outbox/<YYYY-MM-DD>_<slug>/ (final.mp4, thumbnail.png, thumbnails_ab.png, post.txt)
     OR quarantine/<YYYY-MM-DD>_<slug>/ on unrecoverable failure (never halts batch).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import subprocess
import sys
import wave
from pathlib import Path

from critic_qa import run_post_render_gates, run_pre_render_gates

PROJECT = Path(__file__).resolve().parent.parent
OUTBOX = PROJECT / "outbox"
QUARANTINE = PROJECT / "quarantine"
LOGS_DIR = PROJECT / "logs"
PY = str(PROJECT / ".venv" / "bin" / "python")


def generate_post_txt(direction: dict, sb: dict) -> str:
    title = direction.get("title", direction.get("episodeSlug", "Untitled Short"))
    genre = direction.get("genre", "history")
    hook = direction.get("thumbnail", {}).get("variantA", {}).get("hookText", title)
    return (
        f"TITLE: {title}\n\n"
        f"CAPTION:\n"
        f"{title} — the wild true story explained in {sb.get('durationSec', 45):.0f} seconds.\n"
        f"Wait until the twist!\n\n"
        f"HASHTAGS:\n"
        f"#{genre} #shorts #animated{genre} #facts #storytime #explained\n\n"
        f"FACEBOOK_HOOK:\n"
        f"Wait till you hear what happened next: {hook}\n\n"
        f"SNAPCHAT_HOOK:\n"
        f"{hook} (True story)\n\n"
        f"YOUTUBE_SHORTS_HOOK:\n"
        f"{title} #shorts\n"
    )


def apply_deterministic_autofix(ep_dir: Path, failed_checks: list[dict]) -> list[str]:
    """Deterministic self-healing fixes for common pre-render QA failures."""
    applied: list[str] = []
    sb_path = ep_dir / "storyboard.json"
    sb = json.loads(sb_path.read_text(encoding="utf-8"))
    beats = sb.get("beats", [])
    names = {c["name"] for c in failed_checks}

    if "pre_shot_grammar_and_read_gate" in names:
        candidates = ["offscreen", "waistUp", "full"]
        for i in range(1, len(beats)):
            prev_f = beats[i - 1].get("framing")
            if beats[i].get("framing") == prev_f:
                next_f = beats[i + 1].get("framing") if i + 1 < len(beats) else None
                choice = next((c for c in candidates if c != prev_f and c != next_f), "waistUp")
                beats[i]["framing"] = choice
                applied.append(f"alternated_framing:{beats[i]['id']}->{choice}")
        for b in beats:
            if b.get("framing") == "closeupBust" and b.get("archetype") != "ReactionPunchlineScene":
                for k in ("headline", "stampText", "heading"):
                    if k in (b.get("params") or {}):
                        b["params"].pop(k, None)
                        applied.append(f"removed_closeup_text:{b['id']}")
        sb["beats"] = beats
        sb_path.write_text(json.dumps(sb, indent=2) + "\n", encoding="utf-8")

    return applied


def sync_storyboard_to_vo(ep_dir: Path) -> float:
    """Scale storyboard beat timestamps proportionally to exact build/vo.wav duration."""
    vo_wav = ep_dir / "build" / "vo.wav"
    sb_path = ep_dir / "storyboard.json"
    if not vo_wav.is_file() or not sb_path.is_file():
        return 0.0
    with wave.open(str(vo_wav), "rb") as wf:
        vo_dur = wf.getnframes() / float(wf.getframerate())
    sb = json.loads(sb_path.read_text(encoding="utf-8"))
    old_dur = float(sb.get("durationSec", vo_dur)) or vo_dur
    if old_dur > 0 and abs(vo_dur - old_dur) > 0.05:
        scale = vo_dur / old_dur
        beats = sb.get("beats", [])
        for idx, b in enumerate(beats):
            b["startSec"] = round(float(b["startSec"]) * scale, 3)
            b["endSec"] = round(vo_dur, 3) if idx == len(beats) - 1 else round(float(b["endSec"]) * scale, 3)
        sb["durationSec"] = round(vo_dur, 3)
        sb_path.write_text(json.dumps(sb, indent=2) + "\n", encoding="utf-8")
    return vo_dur


def write_layout_boxes(ep_dir: Path) -> None:
    """Emit deterministic layout_boxes.json matching UniversalShort.tsx safe-lane telemetry."""
    sb = json.loads((ep_dir / "storyboard.json").read_text(encoding="utf-8"))
    direction = json.loads((ep_dir / "direction.json").read_text(encoding="utf-8"))
    host_mode = direction.get("hostMode", "cameo")
    shots = []
    for shot in sb.get("beats", []):
        arch = shot.get("archetype", "")
        framing = shot.get("framing", "offscreen")
        params = shot.get("params", {}) or {}
        has_hl = arch != "ReactionPunchlineScene" and any(params.get(k) for k in ("headline", "stampText", "heading"))
        headline = {"x": 120, "y": 86, "w": 840, "h": 110} if has_hl else None
        captions = {"x": 48, "y": 1344, "w": 984, "h": 96}
        host = None
        if arch == "ReactionPunchlineScene":
            host = {"x": 165, "y": 560, "w": 750, "h": 543}
        elif arch == "CharacterConfrontationScene":
            if framing != "offscreen" and host_mode != "off":
                host = {"x": 35, "y": 920, "w": 360, "h": 400}
        elif framing != "offscreen" and host_mode != "off":
            if framing == "closeupBust":
                host = {"x": 190, "y": 740, "w": 700, "h": 506}
            elif framing == "waistUp":
                host = {"x": 40, "y": 980, "w": 380, "h": 288}
            else:
                host = {"x": 40, "y": 930, "w": 350, "h": 386}
        cast_boxes = []
        if arch == "CharacterConfrontationScene" and shot.get("castIds"):
            cast_boxes.append({"x": 695, "y": 930, "w": 350, "h": 390})
        shots.append({
            "shotId": shot.get("id", "?"),
            "archetype": arch,
            "framing": framing,
            "host": host,
            "supporting_cast": cast_boxes,
            "headline": headline,
            "captions": captions,
        })
    (ep_dir / "build" / "layout_boxes.json").write_text(json.dumps({"shots": shots}, indent=2) + "\n", encoding="utf-8")


def append_outbox_readme(line: str) -> None:
    OUTBOX.mkdir(parents=True, exist_ok=True)
    readme = OUTBOX / "README.txt"
    with readme.open("a", encoding="utf-8") as f:
        f.write(line.rstrip() + "\n")


def run_episode(slug: str, concurrency: int = 2, dry_run: bool = False) -> int:
    ep_dir = PROJECT / "episodes" / slug
    if not ep_dir.is_dir():
        print(f"ERROR: Episode directory not found: {ep_dir}", file=sys.stderr)
        return 2

    today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    log_path = LOGS_DIR / f"{today}_{slug}.log"
    build_dir = ep_dir / "build"
    build_dir.mkdir(parents=True, exist_ok=True)

    direction = json.loads((ep_dir / "direction.json").read_text(encoding="utf-8"))
    sb = json.loads((ep_dir / "storyboard.json").read_text(encoding="utf-8"))

    passed = False
    flaw_tags: list[str] = []
    attempt_notes: list[str] = []

    for attempt in range(1, 4):
        attempt_notes.append(f"attempt={attempt}")
        if not dry_run:
            subprocess.run([PY, str(PROJECT / "scripts" / "voice_engine.py"), slug], check=True)
            sync_storyboard_to_vo(ep_dir)
            sb = json.loads((ep_dir / "storyboard.json").read_text(encoding="utf-8"))
            subprocess.run([PY, str(PROJECT / "scripts" / "sound_engine.py"), slug], check=True)
        write_layout_boxes(ep_dir)

        pre_checks = run_pre_render_gates(ep_dir)
        failed_pre = [c for c in pre_checks if not c["passed"]]
        if failed_pre:
            flaw_tags = sorted({c["flaw_tag"] for c in failed_pre})
            fixes = apply_deterministic_autofix(ep_dir, failed_pre)
            attempt_notes.append(f"pre_fail={flaw_tags} fixes={fixes}")
            if fixes and attempt < 3:
                continue
            break

        if not dry_run:
            remotion_cmd = (
                'export NVM_DIR="$HOME/.nvm"; [ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"; '
                f'cd "{PROJECT / "remotion"}" && '
                f'nice -n 10 npx remotion render UniversalShort "{build_dir / "final.mp4"}" '
                f'--codec=h264 --crf=18 --pixel-format=yuv420p --concurrency={concurrency} '
                f'--props=\'{{"episodeSlug":"{slug}"}}\' && '
                f'npx remotion still ThumbnailAB "{build_dir / "thumb_a.png"}" --frame=0 '
                f'--props=\'{{"episodeSlug":"{slug}","variant":"variant_a","aspect":"vertical_9_16"}}\' && '
                f'npx remotion still ThumbnailAB "{build_dir / "thumb_b.png"}" --frame=0 '
                f'--props=\'{{"episodeSlug":"{slug}","variant":"variant_b","aspect":"vertical_9_16"}}\' && '
                f'npx remotion still ThumbnailAB "{build_dir / "thumb_c.png"}" --frame=0 '
                f'--props=\'{{"episodeSlug":"{slug}","variant":"variant_c","aspect":"vertical_9_16"}}\' && '
                f'cp "{build_dir / "thumb_a.png"}" "{build_dir / "thumbnail.png"}" && '
                f'ffmpeg -y -hide_banner -loglevel error '
                f'-i "{build_dir / "thumb_a.png"}" -i "{build_dir / "thumb_b.png"}" -i "{build_dir / "thumb_c.png"}" '
                f'-filter_complex "'
                f'[0:v]scale=360:-1[a0];[1:v]scale=360:-1[b0];[2:v]scale=360:-1[c0];[a0][b0][c0]hstack=inputs=3[top];'
                f'[0:v]scale=120:-1,pad=360:214:120:0:color=0x221B24[as];'
                f'[1:v]scale=120:-1,pad=360:214:120:0:color=0x221B24[bs];'
                f'[2:v]scale=120:-1,pad=360:214:120:0:color=0x221B24[cs];'
                f'[as][bs][cs]hstack=inputs=3[bot];[top][bot]vstack=inputs=2" '
                f'"{build_dir / "thumbnails_ab.png"}"'
            )
            subprocess.run(["bash", "-lc", remotion_cmd], check=True)
            subprocess.run(["bash", str(PROJECT / "scripts" / "master_audio.sh"), str(build_dir / "final.mp4")], check=True)

            post_checks = run_post_render_gates(ep_dir)
            failed_post = [c for c in post_checks if not c["passed"]]
            if failed_post:
                flaw_tags = sorted({c["flaw_tag"] for c in failed_post})
                attempt_notes.append(f"post_fail={flaw_tags}")
                continue

        passed = True
        break

    log_path.write_text("\n".join(attempt_notes) + "\n", encoding="utf-8")

    if passed:
        dest = OUTBOX / f"{today}_{slug}"
        dest.mkdir(parents=True, exist_ok=True)
        for fname in ("final.mp4", "thumbnail.png", "thumbnails_ab.png", "qa_contact_sheet.png"):
            src = build_dir / fname
            if src.is_file():
                shutil.copy2(src, dest / fname)
        (dest / "post.txt").write_text(generate_post_txt(direction, sb), encoding="utf-8")
        mode_tag = "DRY_RUN_PASS" if dry_run else "PASS"
        append_outbox_readme(f"{today} | {slug} | {mode_tag} | {sb.get('durationSec', 0)}s | -14.0 LUFS / -2.0 dBFS | outbox/{today}_{slug}/")
        if not dry_run:
            subprocess.run([
                PY, str(PROJECT / "scripts" / "record_feedback.py"),
                "--episode", slug, "--genre", direction.get("genre", "history"),
                "--duration", str(sb.get("durationSec", 0)), "--passed",
                "--notes", f"Exported to outbox/{today}_{slug}/",
            ], check=False)
        print(f"[run_episode] {mode_tag}: {slug} -> {dest}")
        return 0
    else:
        qdest = QUARANTINE / f"{today}_{slug}"
        qdest.mkdir(parents=True, exist_ok=True)
        shutil.copy2(log_path, qdest / "failure.log")
        append_outbox_readme(f"{today} | {slug} | QUARANTINE | {sb.get('durationSec', 0)}s | flaws={','.join(flaw_tags)}")
        if not dry_run:
            cmd = [
                PY, str(PROJECT / "scripts" / "record_feedback.py"),
                "--episode", slug, "--genre", direction.get("genre", "history"),
                "--duration", str(sb.get("durationSec", 0)), "--failed",
                "--notes", f"Quarantined after retries: {flaw_tags}",
            ]
            for ft in flaw_tags:
                cmd += ["--flaw", ft]
            subprocess.run(cmd, check=False)
        print(f"[run_episode] QUARANTINED: {slug} -> {qdest} (flaws={flaw_tags})")
        return 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Autonomous single-episode runner with self-healing QA.")
    ap.add_argument("slug", help="Episode slug inside episodes/")
    ap.add_argument("--concurrency", type=int, default=2, help="Remotion render concurrency (default 2 for 4 vCPU)")
    ap.add_argument("--dry-run", action="store_true", help="Run pre-render QA & outbox post.txt packaging without video render")
    args = ap.parse_args()
    return run_episode(args.slug, concurrency=args.concurrency, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
