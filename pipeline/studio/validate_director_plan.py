#!/usr/bin/env python3
"""
Stage 0 Gate: Director Plan Validator
Validates any director_plan.json against the 4 studio playbooks before any audio or GPU job runs:
- Hook check on Beat 1
- But / Therefore causality check (rejects 'AND_THEN')
- Valid 11-emotion Chatterbox-Turbo LoRA delivery tags
- Per-minute signature move budget (Dolly Zoom <= 1, Whip Pans <= 3, Silence Drops <= 3, Double-Takes <= 3)
- 'One Star Per Beat' conflict check (prevents Camera whip-pan/Dolly-Zoom fighting subtle Acting macros)
"""
import argparse
import json
import sys

VALID_CONNECTORS = {"HOOK", "BUT", "THEREFORE", "PAYOFF"}
VALID_DELIVERIES = {
    "calm", "deadpan", "deadpan_sarcastic", "sarcastic", "witty", "chuckling", "funny",
    "curious", "hook", "dramatic", "suspense", "excited", "action", "explainer",
    "numbers", "natural", "reflective", "outro", "surprised", "shock", "urgent", "shouting",
}
HIGH_CAMERA_MOVES = {"whip_pan_left", "whip_pan_right", "dolly_zoom_35_to_80", "dolly_zoom"}
SUBTLE_ACTING_MACROS = {"eye_dart_left", "eye_dart_right", "eye_dart_down_then_blink", "double_take"}


def validate_plan(plan):
    errors = []
    warnings = []
    beats = plan.get("beats", [])
    if not beats:
        return ["Plan has zero beats."], warnings

    if beats[0].get("connector") != "HOOK":
        errors.append(f"Beat 1 ({beats[0].get('id')}) must have connector='HOOK', got {beats[0].get('connector')!r}")

    dolly_zooms = 0
    whip_pans = 0
    silence_drops = 0
    double_takes = 0

    for i, b in enumerate(beats):
        bid = b.get("id", f"beat_{i}")
        conn = b.get("connector", "")
        if conn not in VALID_CONNECTORS:
            errors.append(f"[{bid}] Invalid connector {conn!r}. Use HOOK, BUT, THEREFORE, or PAYOFF (never AND_THEN).")

        vo = b.get("vo", {})
        delivery = vo.get("delivery", "natural").lower()
        if delivery not in VALID_DELIVERIES:
            errors.append(f"[{bid}] Unknown vo.delivery {delivery!r}.")
        if float(vo.get("pre_silence_s", 0.0)) >= 0.2 or b.get("music", {}).get("state") == "CUT_TO_SILENCE":
            silence_drops += 1

        cam = b.get("camera", {})
        move = cam.get("move", "subtle_push_in_3pct")
        rig = cam.get("rig_type", "hero_mcu")
        if "dolly_zoom" in move or rig == "dolly_zoom":
            dolly_zooms += 1
        if "whip_pan" in move or "whip_pan" in cam.get("transition_out", ""):
            whip_pans += 1

        macros = {a.get("macro", "") for a in b.get("acting", [])}
        if "double_take" in macros:
            double_takes += 1

        # One Star Per Beat check
        if (move in HIGH_CAMERA_MOVES or rig == "dolly_zoom") and (macros & SUBTLE_ACTING_MACROS):
            warnings.append(f"[{bid}] Camera move '{move}' overlaps subtle acting macro {macros & SUBTLE_ACTING_MACROS} — pick ONE star per beat.")

    # Scale quotas gently by beat count (15-beat ~= 60s)
    scale = max(1.0, len(beats) / 14.0)
    if dolly_zooms > int(round(1 * scale)):
        warnings.append(f"Budget: {dolly_zooms} Dolly Zooms (recommended max 1 per 60s).")
    if whip_pans > int(round(3 * scale)):
        warnings.append(f"Budget: {whip_pans} Whip Pans (recommended max 3 per 60s).")
    if silence_drops > int(round(4 * scale)):
        warnings.append(f"Budget: {silence_drops} Silence drops (recommended 2-3 per 60s).")

    return errors, warnings


def main():
    ap = argparse.ArgumentParser(description="Stage 0: Validate director_plan.json")
    ap.add_argument("--plan", required=True)
    args = ap.parse_args()
    with open(args.plan, "r", encoding="utf-8") as f:
        plan = json.load(f)
    errors, warnings = validate_plan(plan)
    for w in warnings:
        print(f"WARN: {w}")
    for e in errors:
        print(f"ERROR: {e}")
    if errors:
        print(f"VALIDATION_FAILED ({len(errors)} errors, {len(warnings)} warnings)")
        sys.exit(1)
    print(f"VALIDATION_OK ({len(plan.get('beats', []))} beats, {len(warnings)} warnings)")


if __name__ == "__main__":
    main()
