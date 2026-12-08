#!/usr/bin/env python3
"""Validate episodes/<slug>/shots.json against Schema v2 + semantic rules."""
from __future__ import annotations
import json
import sys
from pathlib import Path

VALID_KITS = {"night_sky_plane", "trench", "castle_courtyard", "desert_ruins"}
VALID_CAMERAS = {"aerial_tilt", "dolly_in", "corridor_dolly", "orbit", "face_push", "top_down"}
VALID_LIGHTING = {"night_moon", "golden_hour", "lantern_night", "overcast"}
VALID_EMOTIONS = {"neutral_lidded", "smug", "angry", "shocked", "laugh", "panic_sweat", "sad", "smirk"}
VALID_ACTIONS = {"idle", "talk", "point", "wave", "hold_prop", "shrug", "cower"}


def validate_shots(data: dict, strict_reel: bool = False) -> list[str]:
    errs: list[str] = []
    if data.get("schema_version") != "2.0":
        errs.append(f"schema_version must be '2.0', got {data.get('schema_version')!r}")
    for key in ("episode_slug", "title", "fps", "width", "height", "duration_sec", "shots"):
        if key not in data:
            errs.append(f"Missing top-level field: {key}")
    if data.get("fps") != 30:
        errs.append(f"fps must be 30, got {data.get('fps')}")
    if data.get("width") != 720 or data.get("height") != 1280:
        errs.append(f"resolution must be 720x1280, got {data.get('width')}x{data.get('height')}")

    shots = data.get("shots", [])
    if not isinstance(shots, list) or not shots:
        errs.append("shots must be a non-empty list")
        return errs

    prev_end = 0.0
    prev_cam = None
    flash_cuts = 0
    seen_cams = set()

    for idx, s in enumerate(shots):
        sid = s.get("id", f"shot_{idx}")
        start, end = s.get("start"), s.get("end")
        if start is None or end is None or end <= start:
            errs.append(f"{sid}: invalid start/end ({start}..{end})")
        elif idx > 0 and abs(start - prev_end) > 0.15:
            errs.append(f"{sid}: gap/overlap vs previous shot ({prev_end:.2f} -> {start:.2f})")
        prev_end = end if end is not None else prev_end

        if s.get("kit") not in VALID_KITS:
            errs.append(f"{sid}: invalid kit {s.get('kit')!r}")
        cam = s.get("camera_preset")
        if cam not in VALID_CAMERAS:
            errs.append(f"{sid}: invalid camera_preset {cam!r}")
        else:
            seen_cams.add(cam)
            if strict_reel and cam == prev_cam:
                errs.append(f"{sid}: consecutive duplicate camera_preset {cam!r}")
            prev_cam = cam
        if s.get("lighting_preset") not in VALID_LIGHTING:
            errs.append(f"{sid}: invalid lighting_preset {s.get('lighting_preset')!r}")
        if s.get("flash_cut_in"):
            flash_cuts += 1

        if strict_reel and idx == 0 and end is not None and start is not None and (end - start) > 1.35:
            errs.append(f"{sid}: hook shot exceeds 1.3s ({end - start:.2f}s)")
        if strict_reel and end is not None and start is not None and (end - start) > 7.1:
            errs.append(f"{sid}: shot exceeds 7.0s ({end - start:.2f}s)")

        anchors = s.get("anchors")
        if not isinstance(anchors, list):
            errs.append(f"{sid}: anchors must be a list")
        else:
            for a in anchors:
                if not str(a.get("name", "")).startswith("anchor_"):
                    errs.append(f"{sid}: anchor name must start with 'anchor_', got {a.get('name')!r}")
                if a.get("emotion") not in VALID_EMOTIONS:
                    errs.append(f"{sid}: invalid emotion {a.get('emotion')!r}")
                if a.get("action") not in VALID_ACTIONS:
                    errs.append(f"{sid}: invalid action {a.get('action')!r}")

        chunks = s.get("caption_chunks")
        if not isinstance(chunks, list):
            errs.append(f"{sid}: caption_chunks must be a list")
        else:
            for c in chunks:
                txt = str(c.get("text", "")).strip()
                words = [w for w in txt.split() if w]
                if not words:
                    errs.append(f"{sid}: empty caption chunk")
                elif len(words) > 3 and not (idx == 0 and len(words) <= 5):
                    errs.append(f"{sid}: caption chunk > 3 words: {txt!r}")

    if flash_cuts > 1:
        errs.append(f"At most 1 flash_cut_in allowed per reel, found {flash_cuts}")
    if strict_reel:
        dur = float(data.get("duration_sec", 0))
        if not (55.0 <= dur <= 62.5):
            errs.append(f"duration_sec outside 55..62s: {dur}")
        if not (22 <= len(shots) <= 32):
            errs.append(f"shot count outside 22..32: {len(shots)}")
        for req_cam in ("aerial_tilt", "face_push", "corridor_dolly"):
            if req_cam not in seen_cams:
                errs.append(f"missing required camera_preset across reel: {req_cam}")
    return errs


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: validate_shots_v2.py <shots.json> [--strict-reel]")
        return 2
    p = Path(sys.argv[1])
    strict = "--strict-reel" in sys.argv[2:]
    data = json.loads(p.read_text(encoding="utf-8"))
    errs = validate_shots(data, strict_reel=strict)
    if errs:
        print(f"FAIL ({len(errs)} errors) in {p}:")
        for e in errs:
            print(" -", e)
        return 1
    print(f"OK: {p} ({len(data['shots'])} shots, {data['duration_sec']:.2f}s, schema v2.0)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
