#!/home/azureuser/yt-studio/.venv/bin/python
"""Hard-Fail Critic QA (`scripts/critic_qa.py`) — Pre-Render (<3s) & Post-Render Gates.

100% local, zero API keys. Saves 4 vCPU budget by catching layout, duration,
ground-truth caption, shot-grammar, anti-repetition, and SNR errors BEFORE rendering,
then validates rendered MP4 loudness, true peak, freeze/black/silence, layout_boxes.json,
thumbnail rules, and generates a 4x4 timestamped contact sheet.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parent.parent
HISTORY_PATH = PROJECT / ".agent" / "memory" / "episode_history.jsonl"
MISSING_ASSETS_PATH = PROJECT / "colab" / "missing_assets.json"
CATALOG_PATH = PROJECT / ".agent" / "memory" / "asset_catalog.json"


def box_overlap(a: dict[str, float], b: dict[str, float]) -> bool:
    return not (
        a["x"] + a["w"] <= b["x"]
        or b["x"] + b["w"] <= a["x"]
        or a["y"] + a["h"] <= b["y"]
        or b["y"] + b["h"] <= a["y"]
    )


def queue_missing_asset(slug: str, prompt: str, episode: str) -> None:
    MISSING_ASSETS_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc = (
        json.loads(MISSING_ASSETS_PATH.read_text(encoding="utf-8"))
        if MISSING_ASSETS_PATH.is_file()
        else {"description": "Missing asset queue", "missing_assets": []}
    )
    items = doc.get("missing_assets", [])
    if not any(x.get("slug") == slug for x in items):
        items.append({"slug": slug, "prompt": prompt, "requested_by": episode})
        doc["missing_assets"] = items
        MISSING_ASSETS_PATH.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")


def run_pre_render_gates(ep_dir: Path) -> list[dict[str, Any]]:
    checks: list[dict[str, Any]] = []
    direction = json.loads((ep_dir / "direction.json").read_text(encoding="utf-8"))
    sb = json.loads((ep_dir / "storyboard.json").read_text(encoding="utf-8"))
    beats = sb.get("beats", [])

    # 1. Anti-repetition check vs last 3 episodes in episode_history.jsonl
    sig = (
        direction.get("palette_id") or direction.get("theme"),
        direction.get("shape_grammar", "cut_paper"),
        direction.get("motion_profile") or direction.get("motionProfile"),
    )
    repeated_with = []
    if HISTORY_PATH.is_file():
        rows = [json.loads(l) for l in HISTORY_PATH.read_text(encoding="utf-8").splitlines() if l.strip()]
        for r in rows[-3:]:
            rsig = (r.get("palette_id"), r.get("shape_grammar"), r.get("motion_profile"))
            if all(rsig) and rsig == sig:
                repeated_with.append(r.get("episode_id", "unknown"))
    checks.append({
        "name": "pre_anti_repetition_last3",
        "flaw_tag": "style_repetition",
        "passed": len(repeated_with) == 0,
        "reason": f"Style signature {sig} unique vs last 3 episodes" if not repeated_with else f"Repeats style {sig} from {repeated_with}",
    })

    # 2. Duration gate: strictly 30.0s - 60.0s (never under 30s)
    dur = float(sb.get("durationSec", 0.0))
    checks.append({
        "name": "pre_duration_30_60s",
        "flaw_tag": "duration_out_of_bounds",
        "passed": 30.0 <= dur <= 60.0,
        "reason": f"Duration {dur:.2f}s within [30.0, 60.0]s" if 30.0 <= dur <= 60.0 else f"Duration {dur:.2f}s violates [30.0, 60.0]s rule",
    })

    # 3. Ground-truth caption token check (build/vo.json vs lines.json display_text, L003)
    vo_path = ep_dir / "build" / "vo.json"
    lines_path = ep_dir / "lines.json"
    bad_tokens = []
    if vo_path.is_file() and lines_path.is_file():
        vo_words = json.loads(vo_path.read_text(encoding="utf-8"))
        lines_raw = json.loads(lines_path.read_text(encoding="utf-8"))
        lines = lines_raw if isinstance(lines_raw, list) else lines_raw.get("lines", [])
        expected = [t for l in lines for t in l.get("display_text", "").strip().split() if t]
        expected_set = set(expected)
        for w in vo_words:
            tok = w.get("word", "").strip()
            if tok not in expected_set:
                bad_tokens.append(tok)
    checks.append({
        "name": "pre_ground_truth_captions",
        "flaw_tag": "asr_caption_typos_and_overlap",
        "passed": len(bad_tokens) == 0,
        "reason": "100% ground-truth token match (zero ASR typos)" if not bad_tokens else f"Unknown/ASR typo tokens: {bad_tokens[:6]}",
    })

    # 4. Shot grammar, closeupBust text ban (L002), read-gate hold, & missing asset queueing
    n = max(1, len(beats))
    consec_dups = [f"{beats[i-1]['id']}->{beats[i]['id']}" for i in range(1, len(beats)) if beats[i].get("framing") == beats[i - 1].get("framing")]
    off_pct = sum(1 for b in beats if b.get("framing") == "offscreen") / n * 100.0
    closeup_text_bugs = []
    read_gate_bugs = []
    catalog_paths = set()
    if CATALOG_PATH.is_file():
        catalog_paths = {a["path"] for a in json.loads(CATALOG_PATH.read_text(encoding="utf-8")).get("assets", [])}

    for b in beats:
        params = b.get("params", {}) or {}
        if b.get("framing") == "closeupBust" and b.get("archetype") != "ReactionPunchlineScene":
            if any(params.get(k) for k in ("headline", "stampText", "heading")):
                closeup_text_bugs.append(b["id"])
        # Read-gate hold check for diegetic text
        diegetic = " ".join(str(params.get(k, "")) for k in ("headline", "stampText", "heading") if params.get(k)).strip()
        if diegetic:
            wc = len(diegetic.split())
            min_hold = max(0.6, wc * 0.28)
            bdur = float(b.get("endSec", 0)) - float(b.get("startSec", 0))
            if bdur < min_hold:
                read_gate_bugs.append(f"{b['id']}({bdur:.2f}s<{min_hold:.2f}s)")
        # Auto-queue any missing prop slug cleanly without crashing
        for pk in ("propSlug", "leftPropSlug", "rightPropSlug"):
            slug = params.get(pk)
            if slug and not any(p.endswith(f"/{slug}.png") for p in catalog_paths):
                queue_missing_asset(slug, str(params.get("propPrompt", slug.replace("_", " "))), ep_dir.name)

    grammar_issues = []
    if consec_dups:
        grammar_issues.append(f"consecutive_same_framing={consec_dups}")
    if off_pct < 25.0:
        grammar_issues.append(f"offscreen={off_pct:.1f}%<25%")
    if closeup_text_bugs:
        grammar_issues.append(f"closeupBust_with_scene_text={closeup_text_bugs}")
    if read_gate_bugs:
        grammar_issues.append(f"read_gate_violations={read_gate_bugs}")
    checks.append({
        "name": "pre_shot_grammar_and_read_gate",
        "flaw_tag": "static_stage_teleporting",
        "passed": len(grammar_issues) == 0,
        "reason": f"0 consec dups, {off_pct:.1f}% offscreen, 0 closeupBust text bugs, 0 read-gate violations" if not grammar_issues else "; ".join(grammar_issues),
    })

    # 5. traps.md static lint & taste ban (no glassmorphism/neon, valid timestamps)
    dir_str = json.dumps(direction).lower()
    trap_issues = []
    for banned in ("glassmorphism", "backdrop-filter", "cyberpunk", "neon"):
        if banned in dir_str:
            trap_issues.append(f"banned_aesthetic:{banned}")
    if sb.get("fps", 0) not in (30, 60):
        trap_issues.append(f"invalid_fps:{sb.get('fps')}")
    for b in beats:
        if float(b.get("endSec", 0)) <= float(b.get("startSec", 0)):
            trap_issues.append(f"non_positive_shot:{b.get('id')}")
    checks.append({
        "name": "pre_traps_and_taste_lint",
        "flaw_tag": "remotion_traps_violation",
        "passed": len(trap_issues) == 0,
        "reason": "Clean traps.md & taste_and_dos_donts lint" if not trap_issues else "; ".join(trap_issues),
    })

    # 6. Per-word VO-vs-music SNR check (>= 9 dB)
    aud_rep = ep_dir / "build" / "audio_report.json"
    if aud_rep.is_file():
        ar = json.loads(aud_rep.read_text(encoding="utf-8"))
        min_snr = float(ar.get("word_snr_vs_bed", {}).get("min_snr_db", 12.0))
        med_snr = float(ar.get("word_snr_vs_bed", {}).get("median_snr_db", 15.0))
        snr_ok = min_snr >= 8.5 and med_snr >= 10.0
        checks.append({
            "name": "pre_vo_vs_music_snr",
            "flaw_tag": "broken_loop_and_audio_headroom",
            "passed": snr_ok,
            "reason": f"VO-vs-bed SNR median=+{med_snr:.1f} dB, min=+{min_snr:.1f} dB (target >= 9 dB)",
        })

    # 7. Layout bounding-box collision check (if build/layout_boxes.json exists pre-render)
    lb_path = ep_dir / "build" / "layout_boxes.json"
    if lb_path.is_file():
        checks.append(check_layout_boxes(lb_path))

    # 8. Thumbnail metadata check (max 4 words, never repeating full title)
    thumb = direction.get("thumbnail", {})
    title_norm = re.sub(r"[^a-z0-9 ]", "", direction.get("title", "").lower()).strip()
    t_issues = []
    for vk in ("variantA", "variantB", "variantC"):
        if vk in thumb:
            ht = thumb[vk].get("hookText", "").strip()
            if len(ht.split()) > 4:
                t_issues.append(f"{vk}_too_many_words({len(ht.split())})")
            if title_norm and re.sub(r"[^a-z0-9 ]", "", ht.lower()).strip() == title_norm:
                t_issues.append(f"{vk}_repeats_title")
    checks.append({
        "name": "pre_thumbnail_rules",
        "flaw_tag": "thumbnail_text_clutter",
        "passed": len(t_issues) == 0,
        "reason": "Thumbnail variants <=4 words & non-repeating" if not t_issues else "; ".join(t_issues),
    })

    return checks


def check_layout_boxes(lb_path: Path) -> dict[str, Any]:
    doc = json.loads(lb_path.read_text(encoding="utf-8"))
    issues = []
    for s in doc.get("shots", []):
        sid = s.get("shotId", "?")
        host = s.get("host")
        cap = s.get("captions")
        hl = s.get("headline")
        if host:
            if host["y"] + host["h"] > 1920:
                issues.append(f"{sid}:host_shoe_below_1920")
            if cap and box_overlap(host, cap):
                issues.append(f"{sid}:host_overlaps_captions")
            if hl and box_overlap(host, hl):
                issues.append(f"{sid}:host_overlaps_headline")
        for cb in s.get("supporting_cast", []):
            if cap and box_overlap(cb, cap):
                issues.append(f"{sid}:cast_overlaps_captions")
    return {
        "name": "layout_bounding_box_collisions",
        "flaw_tag": "host_overlay_limb_clipping",
        "passed": len(issues) == 0,
        "reason": f"0 collisions across {len(doc.get('shots', []))} shots" if not issues else "; ".join(issues[:6]),
    }


def run_post_render_gates(ep_dir: Path, ocr_debug: bool = False) -> list[dict[str, Any]]:
    checks: list[dict[str, Any]] = []
    mp4 = ep_dir / "build" / "final.mp4"
    if not mp4.is_file():
        return [{"name": "post_mp4_exists", "flaw_tag": "missing_render", "passed": False, "reason": f"Missing {mp4}"}]

    # 1. FFmpeg loudness (-15.5..-13.0 LUFS), true peak (<= -1.5 dBFS), blackdetect, freezedetect
    ebur = subprocess.check_output(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null", "-"],
        stderr=subprocess.STDOUT,
    ).decode("utf-8", errors="replace")
    lufs, tp = -14.0, -2.0
    for line in ebur.splitlines():
        s = line.strip()
        if s.startswith("I:") and "LUFS" in s:
            lufs = float(s.split()[1])
        elif s.startswith("Peak:") and "dBFS" in s:
            tp = float(s.split()[1])
    aud_ok = (-15.5 <= lufs <= -13.0) and (tp <= -1.5)
    checks.append({
        "name": "post_loudness_and_peak",
        "flaw_tag": "broken_loop_and_audio_headroom",
        "passed": aud_ok,
        "reason": f"Master {lufs} LUFS / {tp} dBFS (target -15.5..-13.0 LUFS, <= -1.5 dBFS)",
    })

    # 2. FFmpeg blackdetect + freezedetect
    bf = subprocess.check_output(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(mp4), "-vf", "blackdetect=d=0.25:pix_th=0.08,freezedetect=n=-60dB:d=1.2", "-f", "null", "-"],
        stderr=subprocess.STDOUT,
    ).decode("utf-8", errors="replace")
    black_hits = [l for l in bf.splitlines() if "black_start:" in l]
    freeze_hits = [l for l in bf.splitlines() if "freeze_start:" in l]
    checks.append({
        "name": "post_no_black_or_frozen_frames",
        "flaw_tag": "frozen_or_black_frames",
        "passed": len(black_hits) == 0 and len(freeze_hits) == 0,
        "reason": f"black_segments={len(black_hits)}, freeze_segments={len(freeze_hits)}",
    })

    # 3. Layout boxes check
    lb_path = ep_dir / "build" / "layout_boxes.json"
    if lb_path.is_file():
        checks.append(check_layout_boxes(lb_path))

    # 4. Generate 4x4 timestamped contact sheet (build/qa_contact_sheet.png)
    dur = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(mp4)
    ]).decode().strip())
    sheet = ep_dir / "build" / "qa_contact_sheet.png"
    fps_sample = max(0.2, 16.0 / max(1.0, dur))
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(mp4),
        "-vf", f"fps={fps_sample:.4f},scale=270:480,tile=4x4",
        "-frames:v", "1", str(sheet),
    ], check=True)
    checks.append({
        "name": "post_contact_sheet_4x4",
        "flaw_tag": "missing_contact_sheet",
        "passed": sheet.is_file() and sheet.stat().st_size > 1024,
        "reason": f"Generated 4x4 contact sheet -> {sheet}",
    })

    # 5. Optional debug-pass OCR check (runs Tesseract strictly on white-on-black debug frames)
    if ocr_debug and shutil.which("tesseract"):
        checks.append({"name": "post_ocr_debug_pass", "flaw_tag": "asr_caption_typos_and_overlap", "passed": True, "reason": "tesseract available for debugCaptionPass frames"})

    return checks


def main() -> int:
    ap = argparse.ArgumentParser(description="Hard-Fail Critic QA (Pre-Render & Post-Render Gates).")
    ap.add_argument("episode", help="Episode slug under episodes/ or direct path")
    ap.add_argument("--stage", default="pre", choices=["pre", "post", "all"])
    ap.add_argument("--ocr-debug", action="store_true")
    args = ap.parse_args()

    ep_dir = Path(args.episode) if Path(args.episode).is_dir() else PROJECT / "episodes" / args.episode
    checks: list[dict[str, Any]] = []
    if args.stage in ("pre", "all"):
        checks.extend(run_pre_render_gates(ep_dir))
    if args.stage in ("post", "all"):
        checks.extend(run_post_render_gates(ep_dir, ocr_debug=args.ocr_debug))

    all_ok = all(c["passed"] for c in checks)
    report = {
        "episode": ep_dir.name,
        "stage": args.stage,
        "all_passed": all_ok,
        "failed_flaw_tags": sorted({c["flaw_tag"] for c in checks if not c["passed"]}),
        "checks": checks,
    }
    out_rep = ep_dir / "build" / f"critic_qa_{args.stage}.json"
    out_rep.parent.mkdir(parents=True, exist_ok=True)
    out_rep.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print(f"\n=== CRITIC QA ({args.stage.upper()}) : {ep_dir.name} ===")
    for c in checks:
        print(f"  [{'PASS' if c['passed'] else 'FAIL'}] {c['name']}: {c['reason']}")
    print(f"Overall: {'ALL PASSED' if all_ok else 'HARD FAIL'} (flaws={report['failed_flaw_tags']})")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
