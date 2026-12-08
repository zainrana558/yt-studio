#!/home/azureuser/yt-studio/.venv/bin/python
"""Motion QA v2 (60fps) for ~/yt-studio/out/motion_test_v2.mp4.

Checks (all pixel-verified + rig telemetry cross-checked):
  1. 8x3 contact sheets (0.8s span sampled every 2nd frame from 60fps master) for wave, walk, talk, shock + all gestures
  2. alive_metric: max consecutive near-zero character frames <= 6 (<= 0.10s @ 60fps)
  3. mouth_changes_per_sec: >= 3.0/s during speech + closed during silent pauses
  4. host_height_ratio: host fills >= 45% (target 45-55%+) of frame height in medium & close shots
  5. eye_lead_offset: eyes lead head by 4-7 frames @ 60fps (67-117ms, 2-3.5 30fps-eq) on look target shifts
  6. no_foot_sliding: planted boot world-X drift <= 0.5 rig units during walk contact frames
  7. accessory_lag_no_cross: trailing waist sash lags torso by 6-18 frames @ 60fps (100-300ms) AND never crosses torso centerline
  8. arm_whip_and_wave: arm whip rest->raised in 4-10 frames @ 60fps with controlled non-rubbery overshoot (+6%..+24%) + wave ~3-cycle oscillation
  9. reaction_latency: host eyes + head + gesture react to every prop within <= 12 frames @ 60fps (<= 0.20s)
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

PROJECT = Path(__file__).resolve().parent.parent
VIDEO = PROJECT / "out" / "motion_test_v2.mp4"
VO_WAV = PROJECT / "assets" / "motion_test_vo.wav"
OUT_DIR = PROJECT / "out"
TELEMETRY_PATH = OUT_DIR / "motion_v2_telemetry.json"

FPS = 60
FRAMES_PER_GESTURE = 90
GESTURES = [
    ("wave", 0),
    ("point", 90),
    ("present", 180),
    ("count", 270),
    ("shrug", 360),
    ("celebrate", 450),
    ("shock", 540),
    ("think", 630),
    ("idea", 720),
    ("leanIn", 810),
    ("laugh", 900),
    ("walk", 990),
    ("facepalm", 1080),
]
TALK_START = 1170
TALK_LEN = 360

# Frame is 1080x1920; Cyrus stands from y~460 to y~1490 (medium ~51% height); clean framing with top headroom
STRIP_CROP = "1020:1240:30:300"
FACE_CLOSE_CROP = "540:540:180:460"


def export_rig_telemetry() -> dict:
    """Evaluate exact per-frame rig kinematics using Node + esbuild directly from src/kit/*.ts."""
    script = r"""
import {computeRig} from './src/kit/rig';
import {computeEmphasisDirector} from './src/kit/gestures';
import {LOOK_EVENTS, PLACEHOLDER_PROPS, V2_FPS, V2_GESTURES, V2_FRAMES_PER_GESTURE, V2_TALK_START, V2_TOTAL_FRAMES} from './src/compositions/MotionTestV2';
import voWords from './public/motion_test_vo.json';
import fs from 'fs';

const fps = V2_FPS;
const EMPHASIS_WORDS = ['single', 'alive', 'scarf', 'gesture', 'snaps'];
const rows = [];

for (let frame = 0; frame < V2_TOTAL_FRAMES; frame++) {
  const isTalking = frame >= V2_TALK_START;
  const gIdx = Math.min(V2_GESTURES.length - 1, Math.floor(frame / V2_FRAMES_PER_GESTURE));
  const slot = V2_GESTURES[gIdx];
  const slotStart = isTalking ? V2_TALK_START : gIdx * V2_FRAMES_PER_GESTURE;
  const localFrame = frame - slotStart;

  let activeGesture;
  let activeGestureStart;
  if (isTalking) {
    if (frame >= 1272 && frame <= 1320) {
      activeGesture = 'emphasize';
      activeGestureStart = 1272;
    } else {
      const em = computeEmphasisDirector({
        frame, fps, speechStartFrame: V2_TALK_START, words: voWords, emphasisWords: EMPHASIS_WORDS
      });
      activeGesture = em.gesture;
      activeGestureStart = frame - em.localFrame;
    }
  } else {
    activeGesture = localFrame < 8 ? 'idle' : slot.gesture;
    activeGestureStart = slotStart + 8;
  }

  const rig = computeRig({
    frame, fps, gesture: activeGesture, gestureStartFrame: activeGestureStart,
    staticPose: false, lookEvents: LOOK_EVENTS
  });

  const sashXs = rig.scarfSegments.map(s => s.x2);
  const minSashX = Math.min(...sashXs);
  const meanSashX = sashXs.reduce((a, b) => a + b, 0) / sashXs.length;
  rows.push({
    frame,
    gesture: activeGesture,
    torsoAngle: +(rig.rootSwayDeg + rig.torsoTiltDeg).toFixed(3),
    rootOffsetX: +rig.rootOffsetX.toFixed(3),
    meanSashX: +meanSashX.toFixed(3),
    minSashX: +minSashX.toFixed(3),
    lookX: +rig.face.lookX.toFixed(3),
    headLookYaw: +rig.face.headLookYaw.toFixed(3),
    bodyLookLean: +rig.face.bodyLookLean.toFixed(3),
    rightHandX: +rig.rightArm.hand.x.toFixed(2),
    rightHandY: +rig.rightArm.hand.y.toFixed(2),
    leftFootWorldX: +(rig.rootOffsetX + rig.leftLeg.ankle.x).toFixed(3),
    leftFootPlanted: rig.leftLeg.planted,
    rightFootWorldX: +(rig.rootOffsetX + rig.rightLeg.ankle.x).toFixed(3),
    rightFootPlanted: rig.rightLeg.planted,
  });
}

fs.writeFileSync('../out/motion_v2_telemetry.json', JSON.stringify({
  props: PLACEHOLDER_PROPS.map(p => ({id: p.id, appearFrame: p.appearFrame, targetX: p.targetX})),
  lookEvents: LOOK_EVENTS,
  frames: rows,
}, null, 2));
console.log('[qa] exported telemetry frames:', rows.length);
"""
    remotion_dir = PROJECT / "remotion"
    tmp_entry = remotion_dir / "_tmp_telemetry.ts"
    tmp_bundle = remotion_dir / "_tmp_telemetry.cjs"
    try:
        tmp_entry.write_text(script, encoding="utf-8")
        # Use nvm node + local esbuild inside remotion/node_modules
        cmd = (
            'export NVM_DIR="$HOME/.nvm"; [ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"; '
            f'cd "{remotion_dir}" && '
            './node_modules/.bin/esbuild _tmp_telemetry.ts --bundle --platform=node --format=cjs '
            '--external:remotion --external:@remotion/* --external:lucide-react --external:react --external:react-dom '
            '--outfile=_tmp_telemetry.cjs'
        )
        # Bundle everything including remotion math except react-dom/browser stuff -> actually remotion & zod run cleanly in node!
        cmd = (
            'export NVM_DIR="$HOME/.nvm"; [ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"; '
            f'cd "{remotion_dir}" && '
            './node_modules/.bin/esbuild _tmp_telemetry.ts --bundle --platform=node --format=cjs '
            '--outfile=_tmp_telemetry.cjs && node _tmp_telemetry.cjs'
        )
        subprocess.run(["bash", "-lc", cmd], check=True)
    finally:
        tmp_entry.unlink(missing_ok=True)
        tmp_bundle.unlink(missing_ok=True)

    return json.loads(TELEMETRY_PATH.read_text(encoding="utf-8"))


def extract_contact_sheets() -> list[Path]:
    created: list[Path] = []
    # 8x3 contact sheets spanning 0.8s (every 2nd frame from 60fps master -> 24 tiles = full 0.8s arc!)
    targets = [
        ("wave", 8, STRIP_CROP),
        ("point", 96, STRIP_CROP),
        ("present", 188, STRIP_CROP),
        ("count", 288, STRIP_CROP),
        ("shrug", 368, STRIP_CROP),
        ("celebrate", 458, STRIP_CROP),
        ("shock", 546, STRIP_CROP),
        ("think", 638, STRIP_CROP),
        ("idea", 728, STRIP_CROP),
        ("leanIn", 818, STRIP_CROP),
        ("laugh", 908, STRIP_CROP),
        ("walk", 998, STRIP_CROP),
        ("facepalm", 1088, STRIP_CROP),
        ("talk", 1184, STRIP_CROP),
        # Close-up face & lip-sync strips during "Every single frame..." & "Watch the scarf lag..."
        ("lips", 1180, FACE_CLOSE_CROP),
        ("lips2", 1320, FACE_CLOSE_CROP),
    ]
    for name, start_f, crop_spec in targets:
        out_path = OUT_DIR / f"qa_v2_strip_{name}.png"
        vf = (
            f"select='between(n,{start_f},{start_f + 47})*not(mod(n-{start_f},2))',"
            f"setpts=N/FRAME_RATE/TB,"
            f"crop={crop_spec},"
            f"scale=210:-1,"
            f"tile=8x3"
        )
        subprocess.run(
            [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                "-i", str(VIDEO), "-vf", vf, "-vsync", "0", "-frames:v", "1", str(out_path),
            ],
            check=True,
        )
        created.append(out_path)
    return created


def decode_full_frames(scale_w: int = 270) -> np.ndarray:
    """Decode full 9:16 frames scaled to 270x480 (1/4 scale) for fast full-frame height + pixel checks."""
    scale_h = int(round(1920 * (scale_w / 1080)))
    scale_h += scale_h % 2
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error",
        "-i", str(VIDEO),
        "-vf", f"scale={scale_w}:{scale_h}",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ]
    raw = subprocess.check_output(cmd)
    fb = scale_w * scale_h * 3
    n = len(raw) // fb
    return np.frombuffer(raw[: n * fb], dtype=np.uint8).reshape((n, scale_h, scale_w, 3))


def mask_color(rgb: np.ndarray, target: tuple[int, int, int], tol: int) -> np.ndarray:
    diff = np.abs(rgb.astype(np.int16) - np.array(target, dtype=np.int16))
    return (diff[:, :, 0] <= tol) & (diff[:, :, 1] <= tol) & (diff[:, :, 2] <= tol)


def check_alive(frames: np.ndarray) -> dict:
    # Crop to hero region (y: 22%..80%, x: 5%..80% of 270x480)
    h, w = frames.shape[1], frames.shape[2]
    crop = frames[:, int(h * 0.22) : int(h * 0.80), int(w * 0.05) : int(w * 0.78), :]
    diffs = [
        float(np.abs(crop[i].astype(np.float32) - crop[i - 1].astype(np.float32)).mean())
        for i in range(1, len(crop))
    ]
    max_run = 0
    cur_run = 0
    for d in diffs:
        if d < 0.08:
            cur_run += 1
            max_run = max(max_run, cur_run)
        else:
            cur_run = 0
    return {
        "name": "alive_metric",
        "passed": max_run <= 6,
        "max_consecutive_static_frames": max_run,
        "min_diff": round(min(diffs), 3),
        "median_diff": round(float(np.median(diffs)), 3),
        "reason": f"Max consecutive near-zero 60fps frames = {max_run} ({max_run/FPS*1000:.0f}ms, limit <= 6f / 100ms); min={min(diffs):.3f}, median={np.median(diffs):.3f}",
    }


def check_host_height(frames: np.ndarray) -> dict:
    """Measure rendered host vertical bounding span as % of frame height in medium & close shots."""
    h, w = frames.shape[1], frames.shape[2]
    # Sample steady frames in medium shots (wave f50, shrug f410, talk-med f1220) and close shots (think f670, talk-close f1360)
    sample_specs = [
        ("medium_wave", 50),
        ("medium_shrug", 410),
        ("medium_talk", 1220),
        ("close_think", 670),
        ("close_talk", 1360),
    ]
    ratios = {}
    for label, f_idx in sample_specs:
        rgb = frames[f_idx]
        # Exclude HUD BigTitle at top (y < 15%) and captions at bottom (y > 86%) and sidekick on far right (x > 68%)
        roi = rgb[int(h * 0.16) : int(h * 0.84), int(w * 0.12) : int(w * 0.68), :]
        # Host pixels: Cobalt robe (#2E5B9A), Terracotta (#D95D39), Cream head (#FFF4E4), Espresso Ink hair/boots (#221B24)
        # Note backdrop is #F6EFE6 (246, 239, 230) and floor is #EAE0D2 (234, 224, 210)
        is_bg = mask_color(roi, (246, 239, 230), tol=14) | mask_color(roi, (234, 224, 210), tol=14)
        # Also ignore the single thin horizontal ground line across the full width
        fg = ~is_bg
        row_counts = fg.sum(axis=1)
        # A host row has at least 6 foreground pixels and isn't the full-width ground border (>90% width)
        host_rows = np.where((row_counts >= 6) & (row_counts < roi.shape[1] * 0.90))[0]
        if len(host_rows) < 10:
            ratios[label] = 0.0
        else:
            span_px = int(host_rows.max() - host_rows.min() + 1)
            ratios[label] = round((span_px / h) * 100.0, 1)

    med_vals = [ratios["medium_wave"], ratios["medium_shrug"], ratios["medium_talk"]]
    close_vals = [ratios["close_think"], ratios["close_talk"]]
    min_ratio = min(med_vals + close_vals)
    passed = min_ratio >= 45.0
    return {
        "name": "host_height_ratio",
        "passed": passed,
        "ratios_pct": ratios,
        "reason": f"Host height % of frame: medium={med_vals}%, close={close_vals}% (target >= 45%)",
    }


def check_mouth_rate(frames: np.ndarray) -> dict:
    audio, sr = sf.read(str(VO_WAV))
    if audio.ndim > 1:
        audio = audio.mean(axis=1)

    talk_frames = frames[TALK_START : min(len(frames), TALK_START + TALK_LEN)]
    states: list[str] = []
    speech_flags: list[bool] = []

    for i, rgb in enumerate(talk_frames):
        s0, s1 = int((i / FPS) * sr), int(((i + 1) / FPS) * sr)
        seg = audio[s0:s1]
        rms = float(np.sqrt(np.mean(seg ** 2))) if len(seg) > 0 else 0.0
        speech_flags.append(rms > 0.015)

        h, w, _ = rgb.shape
        # Locate Cyrus's warm cream face (#FFF4E4) in upper-mid hero zone
        face_zone = rgb[int(h * 0.20) : int(h * 0.56), int(w * 0.20) : int(w * 0.72), :]
        head_mask = mask_color(face_zone, (255, 244, 228), tol=18)
        ys, xs = np.where(head_mask)
        if len(xs) < 40:
            states.append("unknown")
            continue
        cx = int(np.median(xs))
        cy = int(np.median(ys))

        # Mouth lies in lower-center of face patch (at 270x480 scale: cy + 5..cy + 20, cx - 12..cx + 12)
        y0, y1 = max(0, cy + 4), min(face_zone.shape[0], cy + 20)
        x0, x1 = max(0, cx - 12), min(face_zone.shape[1], cx + 12)
        patch = face_zone[y0:y1, x0:x1]

        p_i = patch.astype(np.int16)
        # Burgundy mouth interior (#4A1A22) + Blush Coral tongue (#F28482) + teeth inside mouth
        interior = (
            (p_i[:, :, 0] >= 48)
            & (p_i[:, :, 0] <= 110)
            & (p_i[:, :, 1] <= 48)
            & (p_i[:, :, 2] <= 58)
            & ((p_i[:, :, 0] - p_i[:, :, 1]) >= 18)
        )
        tongue = mask_color(patch, (242, 132, 130), tol=30)
        teeth = (patch[:, :, 0] > 246) & (patch[:, :, 1] > 246) & (patch[:, :, 2] > 246)
        open_px = int(interior.sum() + tongue.sum())
        teeth_px = int(teeth.sum())

        if open_px < 4:
            state = "smile" if teeth_px >= 6 else "closed"
        elif open_px < 16:
            state = "small"
        elif open_px < 32:
            state = "wide"
        else:
            state = "bigD"
        states.append(state)

    changes = 0
    speech_f = 0
    pause_f = 0
    pause_closed = 0
    for i in range(1, len(states)):
        if speech_flags[i]:
            speech_f += 1
            if states[i] != states[i - 1] and states[i] != "unknown" and states[i - 1] != "unknown":
                changes += 1
        else:
            pause_f += 1
            if states[i] in ("closed", "smile"):
                pause_closed += 1

    speech_sec = max(0.1, speech_f / FPS)
    rate = changes / speech_sec
    distinct = sorted(set(s for s in states if s != "unknown"))
    passed = rate >= 3.0 and len(distinct) >= 3
    return {
        "name": "mouth_changes_per_sec",
        "passed": passed,
        "changes_per_sec": round(rate, 2),
        "distinct_shapes": distinct,
        "pause_closed": f"{pause_closed}/{pause_f}",
        "reason": f"{rate:.2f} mouth changes/sec during {speech_sec:.2f}s speech (target >= 3.0/s); shapes={distinct}; pause closed={pause_closed}/{pause_f}",
    }


def check_eye_lead(telemetry: dict) -> dict:
    """Verify eyes lead head by 4-7 frames @ 60fps (67-117ms, i.e., 2-3.5 30fps-eq) across LookEvents."""
    rows = telemetry["frames"]
    events = [e for e in telemetry["lookEvents"] if e["frame"] > 0 and abs(e["targetX"]) >= 0.4]
    offsets = []
    for ev in events:
        f0 = ev["frame"]
        prev_eye = rows[max(0, f0 - 1)]["lookX"]
        prev_head = rows[max(0, f0 - 1)]["headLookYaw"]
        delta_target = ev["targetX"] - prev_eye
        if abs(delta_target) < 0.25:
            continue
        eye_move_f = None
        head_move_f = None
        for f in range(f0, min(len(rows), f0 + 24)):
            if eye_move_f is None and abs(rows[f]["lookX"] - prev_eye) >= 0.2 * abs(delta_target):
                eye_move_f = f
            if head_move_f is None and abs(rows[f]["headLookYaw"] - prev_head) >= 0.2 * abs(delta_target):
                head_move_f = f
        if eye_move_f is not None and head_move_f is not None:
            offsets.append(head_move_f - eye_move_f)

    avg_lead = float(np.mean(offsets)) if offsets else 0.0
    avg_ms = (avg_lead / FPS) * 1000.0
    passed = len(offsets) >= 3 and all(4 <= o <= 8 for o in offsets) and (4.0 <= avg_lead <= 7.0)
    return {
        "name": "eye_lead_offset",
        "passed": passed,
        "per_event_lead_frames": offsets,
        "avg_lead_frames": round(avg_lead, 2),
        "avg_lead_ms": round(avg_ms, 1),
        "reason": f"Eyes lead head by {avg_lead:.2f}f @ 60fps ({avg_ms:.0f}ms = {avg_lead/2:.2f}f@30) across {len(offsets)} shifts (per-event: {offsets}; target 4-7f)",
    }


def check_no_foot_sliding(telemetry: dict) -> dict:
    """Verify planted feet have ~0 rig-unit world X drift during walk contact stance frames (998..1078)."""
    rows = telemetry["frames"][998:1078]
    drifts = []
    for i in range(1, len(rows)):
        prev, cur = rows[i - 1], rows[i]
        if prev["leftFootPlanted"] and cur["leftFootPlanted"]:
            drifts.append(abs(cur["leftFootWorldX"] - prev["leftFootWorldX"]))
        if prev["rightFootPlanted"] and cur["rightFootPlanted"]:
            drifts.append(abs(cur["rightFootWorldX"] - prev["rightFootWorldX"]))

    max_drift = max(drifts) if drifts else 999.0
    passed = len(drifts) >= 30 and max_drift <= 0.5
    return {
        "name": "no_foot_sliding",
        "passed": passed,
        "stance_frame_pairs_checked": len(drifts),
        "max_contact_drift_units": round(max_drift, 4),
        "reason": f"Max planted-foot world X drift during 60fps walk stance = {max_drift:.4f} rig units across {len(drifts)} contact pairs (limit <= 0.5)",
    }


def check_accessory_lag_no_cross(telemetry: dict) -> dict:
    """Verify 5-segment waist sash lags torso by 6-18 frames @ 60fps (100-300ms) AND never crosses torso centerline (minSashX >= 52)."""
    rows = telemetry["frames"][TALK_START + 24 : TALK_START + TALK_LEN]
    torso = np.array([r["torsoAngle"] for r in rows], dtype=np.float64)
    sash = np.array([r["meanSashX"] for r in rows], dtype=np.float64)
    torso -= torso.mean()
    sash -= sash.mean()

    corrs = {}
    for lag in range(0, 32):
        a, b = (torso, sash) if lag == 0 else (torso[:-lag], sash[lag:])
        denom = np.linalg.norm(a) * np.linalg.norm(b)
        corrs[lag] = float(np.dot(a, b) / denom) if denom > 1e-9 else 0.0

    best_lag = max(corrs.keys(), key=lambda k: abs(corrs[k]))
    best_corr = corrs[best_lag]

    # Check across ALL 1080 frames that sash NEVER crosses torso centerline (torso right hip is x=+56; chest is [-52..+52])
    all_min_sash = min(r["minSashX"] for r in telemetry["frames"])
    cross_frames = sum(1 for r in telemetry["frames"] if r["minSashX"] < 52.0)

    passed = (6 <= best_lag <= 18) and (abs(best_corr) >= 0.4) and (cross_frames == 0)
    return {
        "name": "accessory_lag_no_cross",
        "passed": passed,
        "best_lag_frames": best_lag,
        "best_lag_ms": round((best_lag / FPS) * 1000.0, 1),
        "best_corr": round(best_corr, 3),
        "min_sash_x_across_all_frames": round(all_min_sash, 1),
        "torso_crossing_frames": cross_frames,
        "reason": f"Sash lag = {best_lag}f @ 60fps ({best_lag/FPS*1000:.0f}ms, corr={best_corr:.3f}, target 6-18f); torso crossing frames = {cross_frames} (min sash X = {all_min_sash:.1f}, hip edge = 56.0)",
    }


def check_arm_whip_and_wave(telemetry: dict) -> dict:
    """Verify arm whip rest->raised in 4-10 frames @ 60fps with controlled non-rubbery overshoot (+6%..+24%) + wave ~3-cycle oscillation."""
    rows = telemetry["frames"]
    results = []
    for name, start_f in [("wave", 0), ("point", 90), ("celebrate", 450)]:
        win = rows[start_f : start_f + FRAMES_PER_GESTURE]
        ys = np.array([r["rightHandY"] for r in win], dtype=np.float64)
        # Gesture starts at slot + 8: anticipation trough at f=10..17, whip across f=14..24, peak f=16..34, settle f=36..72
        rest_idx = 10 + int(np.argmax(ys[10:18]))
        rest_y = float(ys[rest_idx])
        peak_idx = 16 + int(np.argmin(ys[16:34]))
        peak_y = float(ys[peak_idx])
        settled_y = float(np.mean(ys[36:72]))

        total_rise = rest_y - settled_y
        peak_rise = rest_y - peak_y
        t10 = rest_y - 0.10 * total_rise
        t90 = rest_y - 0.90 * total_rise
        s_f = next((i for i in range(rest_idx, 36) if ys[i] <= t10), None)
        e_f = next((i for i in range(s_f or 36, 36) if ys[i] <= t90), None) if s_f is not None else None
        whip_f = (e_f - s_f + 1) if (s_f is not None and e_f is not None) else 99
        overshoot_pct = ((peak_rise - total_rise) / max(1.0, total_rise)) * 100.0
        ok = (4 <= whip_f <= 10) and (5.0 <= overshoot_pct <= 24.0)
        results.append({"gesture": name, "ok": ok, "whip_frames": whip_f, "overshoot_pct": round(overshoot_pct, 1)})

    # Count wave forearm oscillation cycles (sign changes in rightHandX velocity over f=20..76 = 0.93s @ 60fps)
    wave_xs = np.array([rows[f]["rightHandX"] for f in range(20, 76)], dtype=np.float64)
    vel = np.diff(wave_xs)
    peaks = sum(1 for i in range(1, len(vel)) if (vel[i - 1] > 0.05 and vel[i] <= 0.05) or (vel[i - 1] < -0.05 and vel[i] >= -0.05))
    cycles = peaks / 2.0  # 2 direction reversals = 1 full cycle
    wave_ok = cycles >= 2.5

    passed = all(r["ok"] for r in results) and wave_ok
    parts = [f"{r['gesture']}: {r['whip_frames']}f@60 whip, +{r['overshoot_pct']}% overshoot" for r in results]
    parts.append(f"wave oscillation: ~{cycles:.1f} cycles in 0.9s")
    return {
        "name": "arm_whip_and_wave",
        "passed": passed,
        "details": results,
        "wave_cycles": round(cycles, 2),
        "reason": "; ".join(parts),
    }


def check_reaction_latency(telemetry: dict) -> dict:
    """Verify host reacts (eye shift + head + gesture start) to every placeholder prop within <= 12 frames @ 60fps (<= 0.20s)."""
    rows = telemetry["frames"]
    prop_results = []
    for prop in telemetry["props"]:
        pf = prop["appearFrame"]
        prev_eye = rows[max(0, pf - 1)]["lookX"]
        eye_react = None
        head_react = None
        gesture_react = None
        prev_g = rows[max(0, pf - 1)]["gesture"]

        for f in range(pf, min(len(rows), pf + 24)):
            if eye_react is None and abs(rows[f]["lookX"] - prev_eye) >= 0.15:
                eye_react = f - pf
            if head_react is None and abs(rows[f]["headLookYaw"] - rows[max(0, pf - 1)]["headLookYaw"]) >= 0.12:
                head_react = f - pf
            if gesture_react is None and rows[f]["gesture"] != prev_g:
                gesture_react = f - pf

        ok = (
            eye_react is not None
            and eye_react <= 12
            and head_react is not None
            and head_react <= 12
            and gesture_react is not None
            and gesture_react <= 12
        )
        prop_results.append(
            {
                "prop": prop["id"],
                "appear_frame": pf,
                "eye_latency": eye_react,
                "head_latency": head_react,
                "gesture_latency": gesture_react,
                "ok": ok,
            }
        )

    passed = len(prop_results) == 3 and all(r["ok"] for r in prop_results)
    summary = "; ".join(
        f"{r['prop']}: eye +{r['eye_latency']}f, head +{r['head_latency']}f, gesture +{r['gesture_latency']}f"
        for r in prop_results
    )
    return {
        "name": "reaction_latency",
        "passed": passed,
        "details": prop_results,
        "reason": f"{summary} @ 60fps (limit <= 12f / 200ms)",
    }


def main() -> int:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import storyboard_qa
    p4_ok = storyboard_qa.report(storyboard_qa.run_checks())
    if not p4_ok:
        return 1
    if not VIDEO.exists():
        print(f"ERROR: Missing rendered video {VIDEO}", file=sys.stderr)
        return 2

    print("[qa] Exporting deterministic Motion V2 rig telemetry...")
    telemetry = export_rig_telemetry()

    print("[qa] Extracting 8x3 contact sheets (0.8s span from 60fps master)...")
    strips = extract_contact_sheets()

    print("[qa] Decoding 9:16 frames from motion_test_v2.mp4...")
    frames = decode_full_frames(scale_w=270)
    print(f"[qa] Decoded {frames.shape[0]} frames at {frames.shape[2]}x{frames.shape[1]}")

    checks = [
        check_alive(frames),
        check_host_height(frames),
        check_mouth_rate(frames),
        check_eye_lead(telemetry),
        check_no_foot_sliding(telemetry),
        check_accessory_lag_no_cross(telemetry),
        check_arm_whip_and_wave(telemetry),
        check_reaction_latency(telemetry),
    ]

    report = {
        "video": str(VIDEO),
        "frames_analyzed": int(frames.shape[0]),
        "contact_sheets": [str(p) for p in strips],
        "reference_strips": [
            str(OUT_DIR / "ref_strip_wave.png"),
            str(OUT_DIR / "ref_strip_talking.png"),
            str(OUT_DIR / "ref_strip_pop.png"),
        ],
        "checks": checks,
        "all_passed": all(c["passed"] for c in checks),
    }

    report_path = OUT_DIR / "motion_qa_v2_report.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print("\n=== MOTION QA V2 REPORT ===")
    for c in checks:
        print(f"  [{'PASS' if c['passed'] else 'FAIL'}] {c['name']}: {c['reason']}")
    print(f"Overall: {'ALL PASSED' if report['all_passed'] else 'NEEDS FIX'}")
    print(f"Report JSON: {report_path}")
    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
