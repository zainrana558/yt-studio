#!/home/azureuser/yt-studio/.venv/bin/python
"""Scene Density, Safe-Zone, Scale-Chart & 3fps Contact Sheet QA for SetDressTest15s."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
STORYBOARD_PATH = PROJECT / "assets" / "library" / "setdress_test_15s.json"
PROPS_MANIFEST_PATH = PROJECT / "assets" / "library" / "props.json"
VO_PATH = PROJECT / "assets" / "setdress_vo.json"
VIDEO_PATH = PROJECT / "out" / "setdress_test_15s_draft.mp4"
SHEET_PATH = PROJECT / "out" / "setdress_test_3fps.png"
REPORT_PATH = PROJECT / "out" / "setdress_density_report.json"

# Exact safe zones in 1080x1920 coordinates
HOST_CORE_BOX = (340, 520, 700, 1460)  # x1, y1, x2, y2
CAPTION_TOP_Y = 1490
RIGHT_RAIL_MAX_X = 955


def prop_box_px(prop_id: str, manifest_map: dict, x: float, y: float, scale: float = 1.0) -> tuple[float, float, float, float]:
    u = manifest_map.get(prop_id, {}).get("size", 0.30)
    sz = max(135, min(245, round((78 + u * 270) * scale)))
    half = sz * 0.42  # visible silhouette radius inside 160x160 padded viewBox
    return (x - half, y - half, x + half, y + half)


def boxes_overlap(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> bool:
    return not (a[2] <= b[0] or a[0] >= b[2] or a[3] <= b[1] or a[1] >= b[3])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--render-sec", type=float, default=0.0, help="Measured wall-clock draft render seconds")
    args = ap.parse_args()

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import storyboard_qa
    if not storyboard_qa.report(storyboard_qa.run_checks()):
        return 1

    sb = json.loads(STORYBOARD_PATH.read_text(encoding="utf-8"))
    manifest = json.loads(PROPS_MANIFEST_PATH.read_text(encoding="utf-8"))
    manifest_map = {p["id"]: p for p in manifest["props"]}

    beats = sb["beats"]
    beat_reports = []
    all_props = []
    unique_backdrops = set()
    unique_animals = set()
    unique_cam_moves = set()
    total_reactions = 0
    overlaps = []
    scale_issues = []

    for b in beats:
        bd_id = f"{b['backdrop']['id']}_{b['backdrop']['variant']}"
        unique_backdrops.add(bd_id)
        unique_cam_moves.add(f"{b['camera']['shot']}:{b['camera']['move']}")

        props = b.get("props", [])
        animals = b.get("animals", [])
        ambient = b.get("ambient", [])
        crowd_count = b.get("extras", {}).get("count", 0) if b.get("extras") else 0
        sidekick_vis = 1 if b.get("sidekick", {}).get("visible") else 0
        title_vis = 1 if b.get("title") else 0
        captions_vis = 1

        # Distinct visible elements EXCLUDING backdrop layers!
        visible_elements = 1 + sidekick_vis + len(props) + crowd_count + len(animals) + len(ambient) + title_vis + captions_vis
        # Independently moving elements BESIDES the host
        moving_non_host = sidekick_vis + len(props) + (1 if crowd_count > 0 else 0) + len(animals) + len(ambient)
        keyword_popins = sum(1 for p in props if isinstance(p.get("at"), int) or isinstance(p.get("at"), dict))

        for an in animals:
            unique_animals.add(an["id"])
            if an["y"] + 85 > CAPTION_TOP_Y:
                overlaps.append(f"{b['id']}: animal '{an['id']}' bottom y={an['y']+85} intrudes into captions (>={CAPTION_TOP_Y})")

        for p in props:
            all_props.append(p["id"])
            if p.get("reaction"):
                total_reactions += 1
            if p["id"] not in manifest_map:
                scale_issues.append(f"{b['id']}: prop '{p['id']}' missing from assets/library/props.json")
            else:
                u = manifest_map[p["id"]]["size"]
                if not (0.15 <= u <= 1.10):
                    scale_issues.append(f"{b['id']}: prop '{p['id']}' size {u}u out of Style Bible range [0.15..1.10]")

            box = prop_box_px(p["id"], manifest_map, p["pos"]["x"], p["pos"]["y"], p.get("scale", 1.0))
            if box[3] > CAPTION_TOP_Y:
                overlaps.append(f"{b['id']}: prop '{p['id']}' bottom {box[3]:.0f} overlaps captions (>={CAPTION_TOP_Y})")
            if p["pos"]["layer"] in ("mid", "front") and boxes_overlap(box, HOST_CORE_BOX):
                overlaps.append(f"{b['id']}: prop '{p['id']}' {tuple(round(v) for v in box)} overlaps host core {HOST_CORE_BOX}")
            if box[2] > RIGHT_RAIL_MAX_X:
                overlaps.append(f"{b['id']}: prop '{p['id']}' right edge {box[2]:.0f} exceeds right rail ({RIGHT_RAIL_MAX_X})")

        beat_ok = (
            visible_elements >= 8
            and moving_non_host >= 3
            and len(ambient) >= 1
            and keyword_popins >= 1
        )
        beat_reports.append({
            "beat": b["id"],
            "backdrop": bd_id,
            "camera": f"{b['camera']['shot']}/{b['camera']['move']}",
            "visible_elements_excl_backdrop": visible_elements,
            "independent_movers_non_host": moving_non_host,
            "ambient_fx": ambient,
            "props_count": len(props),
            "animals": [a["id"] for a in animals],
            "crowd_count": crowd_count,
            "passed": beat_ok,
        })

    # Extract 3fps contact sheet from draft MP4
    sheet_tiles = 0
    if VIDEO_PATH.exists():
        # Probe duration
        dur_s = float(
            subprocess.check_output([
                "ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", str(VIDEO_PATH),
            ]).decode().strip()
        )
        sheet_tiles = int(round(dur_s * 3))
        cols = 8
        rows = (sheet_tiles + cols - 1) // cols
        subprocess.run(
            [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                "-i", str(VIDEO_PATH),
                "-vf", f"fps=3,scale=220:-1,tile={cols}x{rows}",
                "-frames:v", "1", str(SHEET_PATH),
            ],
            check=True,
        )

    realtime_x = (sb["durationSec"] / args.render_sec) if args.render_sec > 0 else 0.0

    checks = [
        {"name": "beat_density_8plus", "passed": all(r["visible_elements_excl_backdrop"] >= 8 for r in beat_reports),
         "reason": f"Min visible elements (excl. backdrop) = {min(r['visible_elements_excl_backdrop'] for r in beat_reports)} (target >= 8)"},
        {"name": "independent_movers_3plus", "passed": all(r["independent_movers_non_host"] >= 3 for r in beat_reports),
         "reason": f"Min non-host movers = {min(r['independent_movers_non_host'] for r in beat_reports)} (target >= 3)"},
        {"name": "ambient_fx_every_beat", "passed": all(len(r["ambient_fx"]) >= 1 for r in beat_reports),
         "reason": f"All {len(beat_reports)} beats have >= 1 ambient FX"},
        {"name": "asset_totals", "passed": len(beats) >= 6 and len(unique_backdrops) >= 4 and len(all_props) >= 20 and len(unique_animals) >= 2,
         "reason": f"beats={len(beats)}, backdrops={len(unique_backdrops)}, props={len(all_props)}, animals={len(unique_animals)} ({sorted(unique_animals)})"},
        {"name": "camera_variety", "passed": len(unique_cam_moves) >= 4,
         "reason": f"{len(unique_cam_moves)} distinct camera shot/move combos: {sorted(unique_cam_moves)}"},
        {"name": "host_prop_reactions", "passed": total_reactions >= 6,
         "reason": f"{total_reactions} prop-triggered host reactions across 6 beats"},
        {"name": "zero_caption_or_host_overlap", "passed": len(overlaps) == 0,
         "reason": "0 overlaps with captions, host core, or right rail" if not overlaps else "; ".join(overlaps)},
        {"name": "scale_chart_obedience", "passed": len(scale_issues) == 0,
         "reason": f"All {len(all_props)} props verified in assets/library/props.json scale chart" if not scale_issues else "; ".join(scale_issues)},
    ]

    report = {
        "video": str(VIDEO_PATH),
        "contact_sheet_3fps": str(SHEET_PATH),
        "duration_sec": sb["durationSec"],
        "draft_render_sec": round(args.render_sec, 2),
        "draft_realtime_multiplier": round(realtime_x, 2),
        "beats": beat_reports,
        "checks": checks,
        "all_passed": all(c["passed"] for c in checks),
    }
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print("\n=== SET DRESSING & DENSITY QA REPORT ===")
    for r in beat_reports:
        print(f"  {r['beat']:16s} | elems={r['visible_elements_excl_backdrop']:2d} | movers={r['independent_movers_non_host']:2d} | props={r['props_count']} | cam={r['camera']:18s} | fx={','.join(r['ambient_fx'])}")
    print("")
    for c in checks:
        print(f"  [{'PASS' if c['passed'] else 'FAIL'}] {c['name']}: {c['reason']}")
    if args.render_sec > 0:
        print(f"\nDraft Render Performance (--scale=0.667, cached 2x PNG sprites): {args.render_sec:.2f}s for {sb['durationSec']:.2f}s video = {realtime_x:.2f}x realtime")
    print(f"Overall: {'ALL PASSED' if report['all_passed'] else 'NEEDS FIX'}")
    print(f"3fps Contact Sheet: {SHEET_PATH}")
    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
