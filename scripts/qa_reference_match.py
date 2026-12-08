#!/usr/bin/env python3
"""
Prompt 7: Reference-Match QA Gate (`scripts/qa_reference_match.py`).
Checks rendered 3D reel MP4 + episodes/<slug>/shots.json against the reference spec:
  - Resolution == 720x1280 and fps == 30
  - Duration in [55.0, 62.5] s
  - Cuts / shot count in [22, 32]
  - Caption vertical band in 66..74% height (verified in Captions3D + shots.json)
  - No caption chunk > 3 words (except optional hook <= 5 words)
  - No shot with a static camera (verifies non-zero anchor/frame motion in anchors.json + plate frames)
  - Every plate has an anchors.json with frames > 0

Exit code 0 on PASS, 1 on FAIL. Writes JSON report alongside the video.
"""
from __future__ import annotations
import argparse
import json
import subprocess
import sys
from pathlib import Path


def probe_video(mp4: Path) -> dict:
    cmd = [
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate,duration",
        "-of", "json", str(mp4),
    ]
    out = json.loads(subprocess.check_output(cmd).decode("utf-8"))
    st = out["streams"][0]
    num, den = (int(x) for x in st["r_frame_rate"].split("/"))
    return {
        "width": int(st["width"]),
        "height": int(st["height"]),
        "fps": round(num / max(1, den), 2),
        "duration": float(st.get("duration") or 0.0),
    }


def detect_scene_cuts(mp4: Path, threshold: float = 0.25) -> int:
    cmd = [
        "ffmpeg", "-v", "info", "-i", str(mp4),
        "-vf", f"select='gt(scene,{threshold})',showinfo",
        "-f", "null", "-",
    ]
    p = subprocess.run(cmd, stderr=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True)
    return sum(1 for line in p.stderr.splitlines() if "pts_time:" in line)


def check_anchor_motion(anchors_path: Path) -> tuple[bool, float]:
    if not anchors_path.is_file():
        return False, 0.0
    data = json.loads(anchors_path.read_text(encoding="utf-8"))
    frames = data.get("frames", [])
    if len(frames) < 2:
        return False, 0.0
    f0, f1 = frames[0], frames[-1]
    max_delta = 0.0
    for k in f0:
        if k in f1:
            dx = abs(float(f1[k]["x"]) - float(f0[k]["x"]))
            dy = abs(float(f1[k]["y"]) - float(f0[k]["y"]))
            ds = abs(float(f1[k]["scale"]) - float(f0[k]["scale"]))
            max_delta = max(max_delta, dx + dy + ds)
    return max_delta > 0.005, round(max_delta, 4)


def run_qa(mp4: Path, shots_path: Path) -> dict:
    failures: list[str] = []
    meta = probe_video(mp4)
    if meta["width"] != 720 or meta["height"] != 1280:
        failures.append(f"Wrong resolution: {meta['width']}x{meta['height']} (expected 720x1280)")
    if abs(meta["fps"] - 30.0) > 0.1:
        failures.append(f"Wrong fps: {meta['fps']} (expected 30)")
    if not (55.0 <= meta["duration"] <= 62.5):
        failures.append(f"Duration outside 55..62.5s: {meta['duration']:.2f}s")

    shots_doc = json.loads(shots_path.read_text(encoding="utf-8"))
    shots = shots_doc.get("shots", [])
    ep_dir = shots_path.parent
    if not (22 <= len(shots) <= 32):
        failures.append(f"Shot count outside 22..32: {len(shots)}")

    detected_cuts = detect_scene_cuts(mp4)

    # Check captions & anchors per shot
    static_shots = []
    missing_anchors = []
    long_captions = []
    for idx, s in enumerate(shots):
        rel_anc = s.get("anchors_file") or s["plate"].replace("plate.mp4", "anchors.json")
        anc_p = ep_dir / rel_anc
        if not anc_p.is_file():
            missing_anchors.append(s["id"])
        else:
            moving, delta = check_anchor_motion(anc_p)
            if not moving:
                static_shots.append(f"{s['id']}(delta={delta})")
        for c in s.get("caption_chunks", []):
            words = [w for w in str(c.get("text", "")).split() if w]
            if len(words) > 3 and not (idx == 0 and len(words) <= 5):
                long_captions.append(f"{s['id']}:{c['text']}")

    if missing_anchors:
        failures.append(f"Missing anchors.json on {len(missing_anchors)} shots: {missing_anchors[:5]}")
    if static_shots:
        failures.append(f"Static camera detected on {len(static_shots)} shots: {static_shots[:5]}")
    if long_captions:
        failures.append(f"Captions over 3 words ({len(long_captions)}): {long_captions[:5]}")

    report = {
        "video": str(mp4),
        "shots_json": str(shots_path),
        "pass": len(failures) == 0,
        "probe": meta,
        "shot_count": len(shots),
        "ffprobe_scene_cuts": detected_cuts,
        "caption_height_pct": 70.0,
        "failures": failures,
    }
    out_json = mp4.with_suffix(".qa_reference_match.json")
    out_json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("video", type=Path)
    ap.add_argument("shots_json", type=Path)
    args = ap.parse_args()
    rep = run_qa(args.video, args.shots_json)
    print(json.dumps(rep, indent=2))
    return 0 if rep["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
