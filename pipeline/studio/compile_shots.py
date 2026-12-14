#!/usr/bin/env python3
"""
Stage 2: Zero-Hardcoding Beat-Locked Camera Compiler
Reads director_plan.json + audio_timeline.json and compiles exact 24fps Blender camera rigs
into shots.json:
- Separate Camera Rig per beat (switched via scene.timeline_markers -> ZERO teleport glitches)
- Sparse smooth BEZIER keyframe tracks (pos_keys, tgt_keys, lens_keys)
- Unsynced Graph Editor NOISE micro-float parameters
- Automatic lens psychology, Dolly Zoom, Motion-Blurred Whip Pans, and SFX-synced recoil kicks
"""
import argparse
import json
import os


RIG_PRESETS = {
    "establishing_crane": {"pos0": [-2.0, -4.4, 1.65], "pos1": [-0.9, -3.6, 1.12], "lens": 34.0, "fstop": 2.2},
    "two_shot_wide":      {"pos0": [-0.1, -4.6, 1.24], "pos1": [ 0.15,-4.4, 1.20], "lens": 32.0, "fstop": 2.4},
    "hero_mcu":           {"pos0": [ 0.0, -3.2, 1.05], "pos1": [ 0.0, -3.0, 1.08], "lens": 48.0, "fstop": 2.0},
    "tight_cu":           {"pos0": [ 0.0, -2.7, 1.18], "pos1": [ 0.0, -2.5, 1.18], "lens": 56.0, "fstop": 1.8},
    "dutch_cu":           {"pos0": [ 0.0, -2.8, 1.16], "pos1": [ 0.0, -2.6, 1.18], "lens": 54.0, "fstop": 1.8},
    "panic_wide_cu":      {"pos0": [ 0.0, -1.9, 1.15], "pos1": [ 0.0, -1.75,1.15], "lens": 28.0, "fstop": 2.0},
    "trapped_tele":       {"pos0": [ 0.0, -5.8, 1.15], "pos1": [ 0.0, -5.6, 1.15], "lens": 82.0, "fstop": 2.0},
    "low_action":         {"pos0": [-0.2, -3.9, 0.82], "pos1": [-0.5, -3.8, 0.92], "lens": 38.0, "fstop": 2.0},
    "tracking_dolly":     {"pos0": [-0.5, -4.6, 1.50], "pos1": [ 1.6, -4.7, 1.44], "lens": 32.0, "fstop": 2.4},
    "dolly_zoom":         {"pos0": [ 0.0, -2.8, 1.15], "pos1": [ 0.0, -5.4, 1.15], "lens": 35.0, "lens1": 80.0, "fstop": 2.0},
}


def vec_add(a, b):
    return [round(a[0] + b[0], 4), round(a[1] + b[1], 4), round(a[2] + b[2], 4)]


def compile_shots(plan, timeline):
    fps = int(timeline.get("fps", plan.get("fps", 24)))
    aspect = plan.get("aspect", "16:9")
    res = [1280, 720] if aspect == "16:9" else [720, 1280]

    beat_map = {b["id"]: b for b in plan.get("beats", [])}
    tl_beats = timeline.get("beats", [])
    compiled_shots = []

    for idx, tb in enumerate(tl_beats):
        bid = tb["id"]
        pb = beat_map.get(bid, {})
        cam = pb.get("camera", {})
        rig_type = cam.get("rig_type", "hero_mcu")
        preset = RIG_PRESETS.get(rig_type, RIG_PRESETS["hero_mcu"])

        f_start = max(1, int(round(tb["start_s"] * fps)) + 1)
        f_end = max(f_start + 1, int(round(tb["end_s"] * fps)))

        focus_xy = cam.get("focus_xy", [0.0, 0.25])
        focus_z = float(cam.get("focus_z", 1.08))
        anchor_offset = [focus_xy[0], 0.0, 0.0]

        pos0 = cam.get("pos0") or vec_add(preset["pos0"], anchor_offset)
        pos1 = cam.get("pos1") or vec_add(preset["pos1"], anchor_offset)
        tgt0 = cam.get("tgt0") or [focus_xy[0], focus_xy[1], focus_z]
        tgt1 = cam.get("tgt1") or [focus_xy[0] + (pos1[0] - pos0[0]) * 0.4, focus_xy[1], focus_z]

        lens0 = float(cam.get("lens_mm", preset["lens"]))
        lens1 = float(cam.get("lens_end_mm", preset.get("lens1", lens0)))
        move = cam.get("move", "subtle_push_in_3pct")

        pos_keys = [[f_start, pos0], [f_end, pos1]]
        tgt_keys = [[f_start, tgt0], [f_end, tgt1]]
        lens_keys = [[f_start, lens0], [f_end, lens1]]

        # Motion-blurred Whip Pan at end of beat if directed!
        if move in ("whip_pan_left", "whip_pan_right") and (f_end - f_start) > 10:
            dx = -1.65 if move == "whip_pan_left" else 1.65
            f_whip = f_end - 6
            pos_keys = [[f_start, pos0], [f_whip, pos1], [f_end, vec_add(pos1, [dx, 0.0, 0.0])]]
            tgt_keys = [[f_start, tgt0], [f_whip, tgt1], [f_end, vec_add(tgt1, [dx * 1.1, 0.0, 0.0])]]

        # Hero SFX recoil kicks resolved directly from audio_timeline.json!
        recoil_frames = []
        for s in tb.get("resolved_sfx", []):
            if s.get("loudness_tier") == "hero":
                rf = int(round(s["time_s"] * fps)) + 1
                if f_start + 1 < rf < f_end - 3:
                    recoil_frames.append(rf)

        char_tracks = []
        for a in pb.get("acting", []):
            char_tracks.append({
                "char": a["char"],
                "pos0": a.get("pos0", [0.0, 0.25]),
                "pos1": a.get("pos1", a.get("pos0", [0.0, 0.25])),
                "visible": bool(a.get("visible", True)),
                "pose": a.get("pose", "idle"),
            })

        compiled_shots.append({
            "shot_index": idx + 1,
            "beat_id": bid,
            "scene_set": pb.get("scene_set", "night_camp_wide"),
            "world_kit": pb.get("world_kit", plan.get("default_world_kit", "outback_sandbag_ambush")),
            "lighting": pb.get("lighting", "golden_day"),
            "frame_start": f_start,
            "frame_end": f_end,
            "camera_name": f"Cam_{idx+1:02d}_{bid}",
            "rig_type": rig_type,
            "fstop": float(cam.get("fstop", preset["fstop"])),
            "roll_deg": float(cam.get("roll_deg", 3.0 if rig_type == "dutch_cu" else 0.0)),
            "pos_keys": pos_keys,
            "tgt_keys": tgt_keys,
            "lens_keys": lens_keys,
            "recoil_frames": recoil_frames,
            "char_tracks": char_tracks,
            "noise_seed": round((idx + 1) * 1.73, 2),
        })

    return {
        "episode_id": plan.get("episode_id", "episode"),
        "aspect": aspect,
        "res": res,
        "fps": fps,
        "total_frames": int(timeline.get("total_frames_24fps", compiled_shots[-1]["frame_end"] if compiled_shots else 24)),
        "motion_blur_shutter": 0.45,
        "cast": plan.get("cast", []),
        "shots": compiled_shots,
    }


def main():
    ap = argparse.ArgumentParser(description="Stage 2: Compile director_plan + audio_timeline -> shots.json")
    ap.add_argument("--plan", required=True)
    ap.add_argument("--timeline", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    plan = json.load(open(args.plan, encoding="utf-8"))
    tl = json.load(open(args.timeline, encoding="utf-8"))
    shots = compile_shots(plan, tl)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(shots, f, indent=2)
    print(f"STAGE2_DONE {args.out} ({len(shots['shots'])} camera rigs, {shots['total_frames']} frames @ {shots['fps']}fps)")


if __name__ == "__main__":
    main()
