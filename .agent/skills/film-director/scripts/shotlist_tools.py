#!/usr/bin/env python3
"""
shotlist_tools.py - check and convert a universal shot list (film-director skill).

  python3 shotlist_tools.py check  shotlist.json [--script script.json] [--timing timing.json] [--rhythm reel_fast]
  python3 shotlist_tools.py board  shotlist.json [--png rhythm.png]
  python3 shotlist_tools.py to-flipbook shotlist.json --profile camera_profile.json [--scene scenes/x.json] --out out.json
  python3 shotlist_tools.py to-director-plan shotlist.json --out camera_blocks.json

check     prints ERROR / WARN lines and exits 1 if any ERROR. Rules: cut rhythm, shot-size runs, establishing
          shots, the 180-degree line and screen direction, eyelines, acting per character, reaction shots,
          line coverage against the script, camera vocabulary and signature-move budget.
board     prints the shot table (what a director reads before stills) and optionally draws a rhythm strip.
to-flipbook  writes the "shots" list for a flipbook scene JSON (pipeline/flipbook_rig/studio/scene.py). With
          --scene it also copies the scene with those shots into --out (the input file is never overwritten).
to-director-plan  writes per-shot camera blocks for the Blender studio (pipeline/studio/compile_shots.py keys).

Universal: no scene values in this file. Profiles come from templates/rhythm_profiles.json, camera words from
cinematic-camera/templates/camera_vocab.json.
"""
import argparse
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(SKILLS, "cinematic-camera", "scripts"))
try:
    import camera_math as CM
except ImportError:                                  # the camera skill is missing: keep checks that don't need it
    CM = None

RHYTHM = os.path.join(HERE, "..", "templates", "rhythm_profiles.json")
WIDE = {"EWS", "WS"}
CLOSE = {"MCU", "CU", "ECU", "INSERT"}
SIDE_WORDS = {"left": -1, "center": 0, "right": 1, "offscreen_left": -2, "offscreen_right": 2}


def load(p):
    with open(p) as fh:
        return json.load(fh)


def shot_times(sh, fps):
    if "t" in sh:
        return float(sh["t"][0]), float(sh["t"][1])
    return sh["f"][0] / fps, sh["f"][1] / fps


def shot_size(sh):
    return ((sh.get("camera") or {}).get("size") or sh.get("size") or "?").upper()


def move_type(sh):
    mv = (sh.get("camera") or {}).get("move") or "static"
    return mv.get("type", "static") if isinstance(mv, dict) else mv


# ------------------------------------------------------------------ check
def check(a):
    sl = load(a.shotlist)
    meta = sl.get("meta", {})
    fps = float(meta.get("fps", 24))
    prof_all = load(RHYTHM)
    rname = a.rhythm or meta.get("rhythm", "reel_fast")
    if rname not in prof_all:
        print(f"ERROR unknown rhythm profile {rname!r}; have {[k for k in prof_all if not k.startswith('_')]}")
        return 1
    R = prof_all[rname]
    vocab = CM.load_vocab() if CM else None
    shots = sl.get("shots", [])
    scenes = {s["id"]: s for s in sl.get("scenes", [])}
    cast = sl.get("cast", {})
    errs, warns = [], []
    E = errs.append
    W = warns.append
    if not shots:
        E("no shots")
        return report(errs, warns)

    ids = [s.get("id") for s in shots]
    for i, c in Counter(ids).items():
        if c > 1:
            E(f"shot id {i} used {c} times")

    # --- timing and rhythm
    times = [shot_times(s, fps) for s in shots]
    durs = []
    for sh, (t0, t1) in zip(shots, times):
        d = t1 - t0
        durs.append(d)
        reason = sh.get("cut_reason", "")
        if d <= 0:
            E(f"{sh['id']}: zero or negative length")
        elif d < R["min"]:
            W(f"{sh['id']}: {d:.2f} s is shorter than {R['min']} s; a viewer can't read it (fine only for a flash cut)")
        elif d > R["max"]:
            if reason in R["long_ok_reasons"] and d <= R["long_max"]:
                pass
            else:
                W(f"{sh['id']}: {d:.2f} s is longer than {R['max']} s (allowed up to {R['long_max']} s only for {R['long_ok_reasons']})")
    for (s0, (a0, b0)), (s1, (a1, b1)) in zip(zip(shots, times), zip(shots[1:], times[1:])):
        if a1 < b0 - 1e-6:
            E(f"{s0['id']} and {s1['id']} overlap ({b0:.2f} > {a1:.2f})")
        elif a1 - b0 > 1.0 / fps + 1e-6:
            W(f"gap of {a1 - b0:.2f} s between {s0['id']} and {s1['id']} (black frames)")
    mean = sum(durs) / len(durs)
    if abs(mean - R["target_mean"]) > R["mean_tolerance"]:
        W(f"mean shot length {mean:.2f} s; profile {rname} wants {R['target_mean']} +/- {R['mean_tolerance']} s")
    if durs[0] > R["first_shot_max"]:
        W(f"first shot is {durs[0]:.2f} s; the hook shot should be <= {R['first_shot_max']} s")

    # --- sizes, establishing shots
    prev_scene, run = None, 0
    for i, sh in enumerate(shots):
        sz = shot_size(sh)
        if vocab and sz not in vocab["sizes"]:
            E(f"{sh['id']}: unknown size {sz!r}")
        scn = sh.get("scene")
        if scn not in scenes and scenes:
            E(f"{sh['id']}: scene {scn!r} is not in scenes[]")
        if scn != prev_scene:
            run = 1
            sc = scenes.get(scn, {})
            if R.get("establishing_required") and not sc.get("withhold_establishing") and sz not in WIDE:
                W(f"{sh['id']}: first shot of scene {scn} is {sz}; open a new place with EWS/WS, or set scenes[].withhold_establishing with a reason")
        else:
            run = run + 1 if sz == shot_size(shots[i - 1]) else 1
            if run > R["max_same_size_run"]:
                W(f"{sh['id']}: {run} {sz} shots in a row; change the size (jump-cut feel) or the angle by 30 deg or more")
        prev_scene = scn

    # --- 180-degree line, screen direction, eyelines
    order = {}                                   # scene -> (a, b) -> sign of (x_a - x_b)
    for sh in shots:
        scn = sh.get("scene")
        sc = scenes.get(scn, {})
        cam = sh.get("camera") or {}
        crossing = bool(sh.get("cross_line"))
        if crossing and not sh.get("cross_reason"):
            E(f"{sh['id']}: cross_line without cross_reason (say how the audience is carried across: a move on screen, a neutral shot, or a character walking across)")
        if cam.get("side") == "B" and not crossing:
            E(f"{sh['id']}: camera side B crosses the action line; set cross_line + cross_reason or use side A")
        scr = sh.get("screen") or {}
        ax = sc.get("axis") or {}
        pairs = []
        if ax.get("a") and ax.get("b"):
            pairs.append((ax["a"], ax["b"]))
        for p, q in pairs:
            if p in scr and q in scr and scr[p] in SIDE_WORDS and scr[q] in SIDE_WORDS:
                sgn = SIDE_WORDS[scr[p]] - SIDE_WORDS[scr[q]]
                if sgn == 0:
                    continue
                key = (scn, p, q)
                sg = 1 if sgn > 0 else -1
                if key not in order:
                    order[key] = sg
                elif order[key] != sg and not crossing:
                    E(f"{sh['id']}: {p} and {q} swap screen sides (180-degree rule). Keep {p} on the {'right' if order[key] > 0 else 'left'}, or mark cross_line with a reason")
                elif crossing:
                    order[key] = sg
        # travel direction
        tr_scene = sc.get("travel") or {}
        for who, d in (sh.get("travel") or {}).items():
            if who in tr_scene and tr_scene[who] != d and not crossing:
                E(f"{sh['id']}: {who} travels {d} but the scene says {tr_scene[who]}; a flipped direction reads as turning back")
        # eyelines: a single on screen looking at someone off screen should look toward where they are
        look = (cam.get("frame") or {}).get("look")
        acting = sh.get("acting") or {}
        for who, act in acting.items():
            tgt = (act or {}).get("look_at")
            if not tgt or who not in scr or scr.get(who) not in SIDE_WORDS:
                continue
            # where is the target? this shot's screen, else last known
            tside = scr.get(tgt)
            if tside is None:
                for p, q in pairs:
                    k = (scn, p, q)
                    if k in order and who in (p, q) and tgt in (p, q):
                        tside = "right" if (order[k] < 0) == (who == p) else "left"
            if tside in SIDE_WORDS and SIDE_WORDS[tside] != SIDE_WORDS[scr[who]]:
                want = "right" if SIDE_WORDS[tside] > SIDE_WORDS[scr[who]] else "left"
                if look and look != want and len(sh.get("subjects", [])) == 1:
                    W(f"{sh['id']}: {who} looks at {tgt} who is screen-{want}, but frame.look is {look!r}; eyelines will not match across the cut")

    # --- acting
    last_emotion = {}
    same_run = Counter()
    for sh in shots:
        acting = sh.get("acting") or {}
        for who in sh.get("subjects", []):
            if who.startswith("_"):
                continue
            kind = (cast.get(who) or {}).get("kind", "biped")
            act = acting.get(who)
            if kind in ("biped", "animal", "crowd") and not (act and act.get("emotion")):
                W(f"{sh['id']}: no acting.emotion for {who}; every visible character needs a feeling per shot")
                continue
            em = act.get("emotion")
            same_run[who] = same_run[who] + 1 if last_emotion.get(who) == em else 1
            last_emotion[who] = em
            if same_run[who] > 3 and kind != "crowd":
                W(f"{sh['id']}: {who} has been {em!r} for {same_run[who]} shots; change the face or body each beat")
            if kind == "crowd" and shot_size(sh) in {"CU", "ECU"} and len(sh.get("subjects", [])) == 1:
                W(f"{sh['id']}: a crowd in {shot_size(sh)}; pick one crowd member as a featured extra or go wider")
    n = R["reaction_every_n_shots"]
    for i in range(0, max(1, len(shots) - n + 1)):
        win = shots[i:i + n]
        if len(win) == n and not any(s.get("cut_reason") == "reaction" for s in win):
            W(f"no reaction shot in {win[0]['id']}..{win[-1]['id']}; a face reacting is how the viewer knows how to feel")
            break

    # --- camera vocabulary and signature moves
    if vocab:
        moves = Counter()
        for sh in shots:
            mt = move_type(sh)
            if mt not in vocab["moves"]:
                E(f"{sh['id']}: unknown camera move {mt!r}")
            moves[mt] += 1
            ang = (sh.get("camera") or {}).get("angle", "eye")
            if ang not in vocab["angles"]:
                E(f"{sh['id']}: unknown angle {ang!r}")
            cut = sh.get("cut_in", "cut")
            if cut not in vocab["transitions"]:
                E(f"{sh['id']}: unknown cut_in {cut!r}")
        minutes = max(1.0, (times[-1][1] - times[0][0]) / 60.0)
        for mv, cap in (("dolly_zoom", 1), ("whip_pan", 3), ("orbit", 2)):
            if moves[mv] > cap * minutes:
                W(f"{moves[mv]} x {mv} in {minutes:.1f} min; more than {cap}/min stops feeling special")
        if moves["static"] == len(shots):
            W("every shot is static; give the key beats one motivated move (push in on a realization, follow on a chase)")

    # --- script coverage
    if a.script:
        scr = load(a.script)
        line_ids = [l["id"] for b in scr.get("beats", []) for l in b.get("lines", [])]
        used = [l for s in shots for l in s.get("lines", [])]
        for lid in line_ids:
            if lid not in used:
                E(f"script line {lid} is in no shot")
        for lid in used:
            if lid not in line_ids:
                E(f"shot uses line {lid} that the script doesn't have")
        beat_ids = [b["id"] for b in scr.get("beats", [])]
        for sh in shots:
            if sh.get("beat") and sh["beat"] not in beat_ids:
                E(f"{sh['id']}: beat {sh['beat']} is not in the script")
    if a.timing:
        tm = load(a.timing)
        lt = {l["id"]: (l["t0"], l["t1"]) for l in tm.get("lines", [])}
        for sh, (t0, t1) in zip(shots, times):
            for lid in sh.get("lines", []):
                if lid in lt:
                    l0, l1 = lt[lid]
                    if l1 < t0 - 0.05 or l0 > t1 + 0.05:
                        E(f"{sh['id']}: line {lid} plays at {l0:.2f}-{l1:.2f} s, outside this shot ({t0:.2f}-{t1:.2f} s)")
        total = tm.get("total_s")
        if total and abs(times[-1][1] - total) > 0.5:
            W(f"shots end at {times[-1][1]:.2f} s but the voice track is {total:.2f} s")
    print(f"{len(shots)} shots, {times[-1][1] - times[0][0]:.2f} s, mean {mean:.2f} s, profile {rname}")
    return report(errs, warns)


def report(errs, warns):
    for e in errs:
        print("ERROR", e)
    for w in warns:
        print("WARN ", w)
    print(f"{len(errs)} errors, {len(warns)} warnings")
    return 1 if errs else 0


# ------------------------------------------------------------------ board
COLORS = {"EWS": (60, 90, 140), "WS": (80, 120, 170), "FS": (90, 150, 120), "MFS": (110, 165, 110),
          "MS": (190, 170, 90), "2S": (200, 160, 80), "OTS": (210, 140, 80), "MCU": (215, 120, 80),
          "CU": (200, 80, 80), "ECU": (150, 50, 70), "INSERT": (120, 90, 150), "POV": (100, 100, 100)}


def board(a):
    sl = load(a.shotlist)
    fps = float(sl.get("meta", {}).get("fps", 24))
    rows = []
    for sh in sl["shots"]:
        t0, t1 = shot_times(sh, fps)
        cam = sh.get("camera") or {}
        rows.append((sh["id"], f"{t0:5.2f}-{t1:5.2f}", f"{t1 - t0:4.2f}", shot_size(sh), cam.get("angle", "eye"),
                     move_type(sh), str(cam.get("lens_mm", "")), ",".join(sh.get("subjects", [])),
                     (sh.get("action") or "")[:60]))
    hdr = ("shot", "time", "dur", "size", "angle", "move", "lens", "subjects", "action")
    wid = [max(len(r[i]) for r in rows + [hdr]) for i in range(len(hdr))]
    for r in [hdr] + rows:
        print("  ".join(c.ljust(wid[i]) for i, c in enumerate(r)))
    if a.png:
        from PIL import Image, ImageDraw, ImageFont
        total = shot_times(sl["shots"][-1], fps)[1]
        Wd, Hd = 1600, 220
        im = Image.new("RGB", (Wd, Hd), (250, 248, 244))
        dr = ImageDraw.Draw(im)
        try:
            ft = ImageFont.truetype("DejaVuSans.ttf", 15)
            fb = ImageFont.truetype("DejaVuSans-Bold.ttf", 18)
        except OSError:
            ft = fb = ImageFont.load_default()
        x0, x1, y0, y1 = 40, Wd - 40, 70, 150
        dr.text((40, 20), f"{sl.get('meta', {}).get('slug', '')}: cut rhythm ({len(sl['shots'])} shots, {total:.1f} s)", fill=(30, 30, 30), font=fb)
        for sh in sl["shots"]:
            t0, t1 = shot_times(sh, fps)
            xa, xb = x0 + (x1 - x0) * t0 / total, x0 + (x1 - x0) * t1 / total
            dr.rectangle([xa, y0, xb - 2, y1], fill=COLORS.get(shot_size(sh), (128, 128, 128)))
            dr.text((xa + 4, y0 + 6), shot_size(sh), fill=(255, 255, 255), font=ft)
            dr.text((xa + 4, y0 + 28), f"{t1 - t0:.1f}s", fill=(255, 255, 255), font=ft)
        for s in range(0, int(total) + 1):
            xs = x0 + (x1 - x0) * s / total
            dr.line([xs, y1 + 4, xs, y1 + 12], fill=(60, 60, 60))
            if s % 5 == 0:
                dr.text((xs - 6, y1 + 14), f"{s}s", fill=(60, 60, 60), font=ft)
        im.save(a.png)
        print("wrote", a.png)
    return 0


# ------------------------------------------------------------------ converters
def to_flipbook(a):
    if CM is None:
        print("ERROR cinematic-camera/scripts/camera_math.py not found next to this skill")
        return 1
    sl = load(a.shotlist)
    meta = sl.get("meta", {})
    fps = float(meta.get("fps", 24))
    w, h = int(meta.get("w", 1080)), int(meta.get("h", 1920))
    prof = load(a.profile) if a.profile else None
    scene = load(a.scene) if a.scene else None
    followable = None
    if scene:
        # scene.py can only follow animals and mounted riders (their x comes from the animal's track)
        followable = {k for k, v in scene.get("cast", {}).items() if "animal" in v or v.get("mount")}
    out, notes = [], []
    for sh in sl["shots"]:
        t0, t1 = shot_times(sh, fps)
        f0, f1 = (sh["f"] if "f" in sh else (int(round(t0 * fps)), int(round(t1 * fps))))
        subj = sh.get("subjects") or []
        follow = True
        if followable is not None and not all(s in followable for s in subj):
            follow = False
            if subj:
                notes.append(f"{sh['id']}: {subj} can't be followed by scene.py (only animals and mounted riders); camera keys are absolute, using profile x_u")
        r = CM.flipbook_keys(sh, f0, f1, w, h, prof, follow=follow)
        name = f"{sh['id']} {r['size']}: {(sh.get('action') or '')[:40]}".strip()
        out.append({"name": name, "f": [f0, f1], "cam": r["cam"]})
        notes += [f"{sh['id']}: {n}" for n in r["notes"]]
    if any((sh.get("camera") or {}).get("lens_mm") for sh in sl["shots"]):
        notes.append("all: lens_mm doesn't change the flipbook layer (it is orthographic); it sets the Blender background camera")
    if scene:
        scene = dict(scene)
        scene["shots"] = out
        frames = out[-1]["f"][1]
        scene.setdefault("format", {})["frames"] = max(scene["format"].get("frames", 0), frames)
        result = scene
    else:
        result = {"shots": out}
    if os.path.abspath(a.out) in {os.path.abspath(a.shotlist), os.path.abspath(a.scene or "")}:
        print("ERROR --out must be a new file; inputs are never overwritten")
        return 1
    with open(a.out, "w") as fh:
        json.dump(result, fh, indent=1)
    for n in notes:
        print("NOTE", n)
    print(f"wrote {a.out} ({len(out)} shots)")
    return 0


RIG_FOR_SIZE = {"EWS": "establishing_crane", "WS": "two_shot_wide", "FS": "two_shot_wide", "MFS": "two_shot_wide",
                "2S": "two_shot_wide", "MS": "hero_mcu", "OTS": "hero_mcu", "MCU": "hero_mcu", "CU": "tight_cu",
                "ECU": "tight_cu", "INSERT": "tight_cu", "POV": "hero_mcu"}


def to_director_plan(a):
    """Camera blocks for pipeline/studio/compile_shots.py (beats[].camera: rig_type, move, lens_mm, fstop)."""
    sl = load(a.shotlist)
    vocab = CM.load_vocab() if CM else {"size_default_lens": {}, "size_default_fstop": {}}
    blocks = []
    for sh in sl["shots"]:
        cam = sh.get("camera") or {}
        sz = shot_size(sh)
        mt = move_type(sh)
        rig = RIG_FOR_SIZE.get(sz, "hero_mcu")
        if cam.get("angle") == "low":
            rig = "low_action"
        if cam.get("angle") == "dutch":
            rig = "dutch_cu"
        if mt == "dolly_zoom":
            rig = "dolly_zoom"
        if mt in ("follow", "truck"):
            rig = "tracking_dolly"
        lens = cam.get("lens_mm") or vocab["size_default_lens"].get(sz, 35)
        if lens >= 75 and sz in ("MS", "MCU", "CU"):
            rig = "trapped_tele"
        if lens <= 28 and sz in ("CU", "MCU"):
            rig = "panic_wide_cu"
        move = {"push_in": "subtle_push_in_3pct", "whip_pan": "whip_pan_right" if (cam.get("move") or {}).get("direction", "right") == "right" else "whip_pan_left",
                "dolly_zoom": "dolly_zoom_35_to_80"}.get(mt, mt)
        blocks.append({"shot": sh["id"], "beat": sh.get("beat"), "camera": {
            "rig_type": rig, "move": move, "lens_mm": lens,
            "fstop": cam.get("fstop") or vocab["size_default_fstop"].get(sz, 2.8),
            "roll_deg": cam.get("roll_deg", 0.0)}})
    with open(a.out, "w") as fh:
        json.dump({"_about": "paste each camera block into the matching beat of director_plan.json", "blocks": blocks}, fh, indent=1)
    print(f"wrote {a.out} ({len(blocks)} blocks)")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check"); p.add_argument("shotlist"); p.add_argument("--script"); p.add_argument("--timing"); p.add_argument("--rhythm")
    p = sub.add_parser("board"); p.add_argument("shotlist"); p.add_argument("--png")
    p = sub.add_parser("to-flipbook"); p.add_argument("shotlist"); p.add_argument("--profile"); p.add_argument("--scene"); p.add_argument("--out", required=True)
    p = sub.add_parser("to-director-plan"); p.add_argument("shotlist"); p.add_argument("--out", required=True)
    a = ap.parse_args()
    sys.exit({"check": check, "board": board, "to-flipbook": to_flipbook, "to-director-plan": to_director_plan}[a.cmd](a))


if __name__ == "__main__":
    main()
