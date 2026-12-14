#!/usr/bin/env python3
"""
script_tools.py - check, time and hand off a universal script (screenwriter skill).

  python3 script_tools.py check    script.json [--research research.json]
  python3 script_tools.py timing   script.json --out timing.json [--measured measured.json]
  python3 script_tools.py lines    script.json --out lines.json          # repo lines.json for the voice stage
  python3 script_tools.py skeleton script.json --timing timing.json --out shotlist.json [--cut 2.5]

check     ERROR / WARN lines, exit 1 on any ERROR: hook, but/therefore connectors, fact sourcing, length,
          caption-friendly sentences, speakers, loop ending, long-format chapters.
timing    estimates when every line starts and ends from words per second (meta.wps), punctuation and
          [pause x] marks. After the voice is recorded, pass --measured {line_id: [start, end]} to use real times.
lines     writes the lines.json the existing voice stage reads (id, speaker, beat_type, delivery, display_text,
          spoken_text) so yt-voice-and-lipsync keeps working.
skeleton  writes a first-draft shot list (film-director format): shots cut at sentence ends near --cut seconds,
          every line covered, sizes alternating. The director then rewrites it; it is a starting point only.

Universal: topic, era, cast and lengths all come from the script's own JSON.
"""
import argparse
import json
import math
import re
import sys

CONNECTORS = {"HOOK", "BUT", "THEREFORE", "PAYOFF", "MEANWHILE", "REVEAL", "CHAPTER"}
WEAK = re.compile(r"^\s*(and then|and so|also|next|after that)\b", re.I)
PAUSE = re.compile(r"\[pause\s+([0-9.]+)\]", re.I)
TAG = re.compile(r"\[[^\]]*\]")
HEDGES = ("about", "around", "roughly", "reportedly", "accounts say", "some say", "probably", "may have",
          "according to", "legend says", "nearly", "almost", "estimated")


def load(p):
    with open(p) as fh:
        return json.load(fh)


def spoken(text):
    return re.sub(r"\s+", " ", TAG.sub(" ", text)).strip()


def word_count(text):
    n = 0
    for tok in spoken(text).split():
        digits = re.sub(r"\D", "", tok)
        if digits and len(digits) >= 3:
            n += max(2, len(digits) // 2 + 1)    # "1932" -> "nineteen thirty-two"
        elif tok.strip(".,;:!?\"'()-"):
            n += 1
    return n


def line_seconds(line, wps):
    t = line.get("text", "")
    s = word_count(t) / wps
    s += sum(float(x) for x in PAUSE.findall(t))
    body = spoken(t)
    s += 0.12 * len(re.findall(r"[,;:]", body)) + 0.25 * max(0, len(re.findall(r"[.!?]", body)) - 1)
    return s + float(line.get("pre_s", 0.0)) + float(line.get("post_s", 0.15))


def all_lines(sc):
    for b in sc.get("beats", []):
        for ln in b.get("lines", []):
            yield b, ln


# ------------------------------------------------------------------ timing
def compute_timing(sc, measured=None):
    meta = sc.get("meta", {})
    wps = float(meta.get("wps", 2.6))
    t = 0.0
    lines, beats = [], []
    for b in sc.get("beats", []):
        b0 = t
        for ln in b.get("lines", []):
            if measured and ln["id"] in measured:
                l0, l1 = measured[ln["id"]]
                t = l1
            else:
                l0 = t + float(ln.get("pre_s", 0.0))
                t = t + line_seconds(ln, wps)
                l1 = t - float(ln.get("post_s", 0.15))
            lines.append({"id": ln["id"], "beat": b["id"], "speaker": ln.get("speaker"), "t0": round(l0, 3), "t1": round(l1, 3),
                          "words": word_count(ln.get("text", ""))})
        hold = float(b.get("hold_s", 0.0))         # a beat may hold picture after its last line (a gag, a reaction)
        t += hold
        beats.append({"id": b["id"], "t0": round(b0, 3), "t1": round(t, 3)})
    return {"wps": wps, "total_s": round(t, 3), "lines": lines, "beats": beats,
            "source": "measured" if measured else "estimated from words per second"}


def timing(a):
    sc = load(a.script)
    measured = load(a.measured) if a.measured else None
    tm = compute_timing(sc, measured)
    with open(a.out, "w") as fh:
        json.dump(tm, fh, indent=1)
    for l in tm["lines"]:
        print(f"{l['id']:>5} {l['beat']:>5} {l['t0']:6.2f}-{l['t1']:6.2f}  {l['speaker']}")
    print(f"total {tm['total_s']:.2f} s ({tm['source']}) -> {a.out}")
    return 0


# ------------------------------------------------------------------ check
def check(a):
    sc = load(a.script)
    meta = sc.get("meta", {})
    errs, warns = [], []
    E, W = errs.append, warns.append
    beats = sc.get("beats", [])
    if not beats:
        E("no beats")
        return report(errs, warns)
    chars = {c["id"]: c for c in sc.get("characters", [])}
    fmt = meta.get("format", "short")
    tm = compute_timing(sc)
    total = tm["total_s"]

    # hook
    if beats[0].get("connector") != "HOOK":
        E(f"first beat {beats[0]['id']} must be connector HOOK")
    first = next((ln for ln in beats[0].get("lines", [])), None)
    if first:
        first_sentence = re.split(r"(?<=[.!?])\s", spoken(first.get("text", "")))[0]
        if word_count(first_sentence) > 14:
            W(f"hook sentence has {word_count(first_sentence)} words; land the paradox in about 12 words (under 4 s)")
        if re.match(r"^\s*(today|in this video|welcome|hi|hello|have you ever)", spoken(first.get("text", "")), re.I):
            E("the hook opens with a warm-up ('today', 'in this video', 'have you ever'); start on the strange fact itself")
    else:
        W("hook beat has no line; a silent visual hook must be in 'visual' and under 2 s")

    # connectors
    for b in beats:
        c = b.get("connector", "")
        if c not in CONNECTORS:
            E(f"{b['id']}: connector {c!r}; use HOOK, BUT, THEREFORE, PAYOFF (long videos also CHAPTER, REVEAL, MEANWHILE)")
        if c == "AND_THEN":
            E(f"{b['id']}: AND_THEN is not a story link; find the BUT or the THEREFORE, or cut the beat")
        for ln in b.get("lines", []):
            if WEAK.match(spoken(ln.get("text", ""))):
                W(f"{ln['id']}: starts with a weak link ('and then', 'next'); rewrite as but/so")
        if not b.get("visual"):
            E(f"{b['id']}: no 'visual' (what the screen shows); write visual-first so it works on mute")
    nb = sum(1 for b in beats if b.get("connector") == "BUT")
    if len(beats) >= 4 and nb == 0:
        W("no BUT beats; without a turn the story is a list")

    # facts
    facts = {}
    if a.research or meta.get("research"):
        try:
            facts = {f["id"]: f for f in load(a.research or meta["research"]).get("facts", [])}
        except FileNotFoundError:
            W("research file not found; fact checks skipped")
    for b in beats:
        for fid in b.get("fact_ids", []):
            if facts and fid not in facts:
                E(f"{b['id']}: fact {fid} is not in research.json")
            f = facts.get(fid)
            if f:
                nsrc = len([s for s in f.get("sources", []) if s.get("url") and "..." not in s.get("url", "")])
                txt = " ".join(spoken(l.get("text", "")).lower() for l in b.get("lines", []))
                hedged = any(h in txt for h in HEDGES)
                if f.get("confidence") == "disputed" and not hedged:
                    E(f"{b['id']}: fact {fid} is disputed; the line needs a hedge ('reportedly', 'accounts say')")
                elif nsrc < 2 and not hedged:
                    W(f"{b['id']}: fact {fid} has {nsrc} real source(s); find a 2nd source or hedge the line")
        has_num = any(re.search(r"\d", spoken(l.get("text", ""))) for l in b.get("lines", []))
        if has_num and not b.get("fact_ids"):
            W(f"{b['id']}: a number or date with no fact_ids; every figure must trace to research")

    # lines, speakers, captions
    for b, ln in all_lines(sc):
        sp = ln.get("speaker")
        if chars and sp not in chars:
            E(f"{ln['id']}: speaker {sp!r} is not in characters[]")
        if ln.get("kind") == "dialogue" and chars.get(sp, {}).get("role") == "narrator":
            W(f"{ln['id']}: narrator marked as dialogue; use kind vo")
        for sent in re.split(r"(?<=[.!?])\s", spoken(ln.get("text", ""))):
            if word_count(sent) > 22:
                W(f"{ln['id']}: a {word_count(sent)}-word sentence; split it (captions show 1-3 words, ears lose long sentences)")
        if not ln.get("delivery"):
            W(f"{ln['id']}: no delivery tag")
    ids = [ln["id"] for _, ln in all_lines(sc)]
    for i in set(ids):
        if ids.count(i) > 1:
            E(f"line id {i} used twice")

    # length
    lo, hi = float(meta.get("min_s", 0)), float(meta.get("max_s", 1e9))
    if total < lo:
        E(f"estimated {total:.1f} s is under the {lo} s minimum")
    if total > hi:
        E(f"estimated {total:.1f} s is over the {hi} s maximum")
    tgt = meta.get("target_s")
    if tgt and abs(total - tgt) > 0.15 * tgt:
        W(f"estimated {total:.1f} s vs target {tgt} s")
    if fmt == "short" and first:
        fs = re.split(r"(?<=[.!?])\s", spoken(first.get("text", "")))[0]
        hook_s = word_count(fs) / tm["wps"] + float(first.get("pre_s", 0.0))
        if hook_s > 4.0:
            W(f"the hook's first sentence takes about {hook_s:.1f} s; land it by 3-4 s")
    if meta.get("loop"):
        last = [ln for _, ln in all_lines(sc)][-1]
        end = spoken(last.get("text", "")).rstrip()
        if end.endswith("."):
            W(f"{last['id']}: loop video ends with a full stop; end on an open clause that runs into the first line")
    if fmt == "long":
        chapters = [b for b in beats if b.get("connector") == "CHAPTER"]
        if not chapters:
            W("long video with no CHAPTER beats; split into 3-7 chapters, each with its own question")
        for b in chapters:
            if not b.get("question"):
                W(f"{b['id']}: chapter without a 'question' (the open loop it promises to answer)")
    print(f"{len(beats)} beats, {len(ids)} lines, estimated {total:.1f} s at {tm['wps']} words/s")
    return report(errs, warns)


def report(errs, warns):
    for e in errs:
        print("ERROR", e)
    for w in warns:
        print("WARN ", w)
    print(f"{len(errs)} errors, {len(warns)} warnings")
    return 1 if errs else 0


# ------------------------------------------------------------------ handoffs
def lines_out(a):
    sc = load(a.script)
    out = []
    for b, ln in all_lines(sc):
        out.append({"id": ln["id"], "speaker": ln.get("speaker"), "beat_type": b.get("act", b.get("connector", "")).lower(),
                    "delivery": ln.get("delivery", "neutral"),
                    "display_text": ln.get("display_text") or spoken(ln.get("text", "")),
                    "spoken_text": spoken(ln.get("text", "")),
                    "pauses": [float(x) for x in PAUSE.findall(ln.get("text", ""))]})
    with open(a.out, "w") as fh:
        json.dump(out, fh, indent=2)
    print(f"wrote {a.out} ({len(out)} lines)")
    return 0


SIZE_CYCLE = ["WS", "MS", "CU", "MFS", "MCU", "FS", "CU"]


def skeleton(a):
    sc = load(a.script)
    tm = load(a.timing) if a.timing else compute_timing(sc)
    meta = sc.get("meta", {})
    asp = meta.get("aspect", "9:16")
    w, h = (1080, 1920) if asp == "9:16" else (1920, 1080) if asp == "16:9" else (1080, 1080)
    beats = {b["id"]: b for b in sc.get("beats", [])}
    loc_scene = {}
    scenes, shots = [], []
    cut = a.cut
    i = 0
    tb = {b["id"]: (b["t0"], b["t1"]) for b in tm["beats"]}
    lines_by_beat = {}
    for l in tm["lines"]:
        lines_by_beat.setdefault(l["beat"], []).append(l)
    for bid, (b0, b1) in tb.items():
        b = beats[bid]
        loc = b.get("location", "loc")
        if loc not in loc_scene:
            loc_scene[loc] = f"s{len(loc_scene) + 1:02d}"
            scenes.append({"id": loc_scene[loc], "location": loc, "beats": [], "axis": {}, "travel": {},
                           "time_of_day": next((x.get("time_of_day") for x in sc.get("locations", []) if x["id"] == loc), ""),
                           "weather": next((x.get("weather") for x in sc.get("locations", []) if x["id"] == loc), "")})
        sid = loc_scene[loc]
        scn = next(s for s in scenes if s["id"] == sid)
        scn["beats"].append(bid)
        # split the beat at line ends so no shot is much longer than `cut`
        bounds = [b0]
        for l in lines_by_beat.get(bid, []):
            if l["t1"] - bounds[-1] >= cut * 0.8:
                bounds.append(l["t1"])
        if b1 - bounds[-1] < cut * 0.4 and len(bounds) > 1:
            bounds[-1] = b1
        else:
            bounds.append(b1)
        segs = list(zip(bounds, bounds[1:]))
        if not shots and segs and segs[0][1] - segs[0][0] > a.first:
            s0, s1 = segs[0]                        # the very first shot is the hook image: keep it short
            segs = [(s0, s0 + a.first), (s0 + a.first, s1)] + segs[1:]
        new = []
        for s0, s1 in segs:                         # split long segments evenly
            n = max(1, math.ceil((s1 - s0) / (cut * 1.2)))
            for k in range(n):
                new.append((s0 + (s1 - s0) * k / n, s0 + (s1 - s0) * (k + 1) / n))
        for s0, s1 in new:
            ls = [l["id"] for l in lines_by_beat.get(bid, []) if l["t0"] < s1 - 0.05 and l["t1"] > s0 + 0.05]
            speakers = [l["speaker"] for l in lines_by_beat.get(bid, []) if l["id"] in ls and l["speaker"] != meta.get("narrator")]
            size = "WS" if not any(sh["scene"] == sid for sh in shots) else SIZE_CYCLE[i % len(SIZE_CYCLE)]
            i += 1
            shots.append({"id": f"sh{len(shots) + 1:03d}", "scene": sid, "beat": bid, "lines": ls,
                          "t": [round(s0, 3), round(s1, 3)], "subjects": sorted(set(speakers)) or [], "screen": {},
                          "action": b.get("visual", ""), "acting": {},
                          "camera": {"size": size, "angle": "eye", "move": {"type": "static"}},
                          "cut_in": "cut", "cut_reason": "line", "draft": True})
    out = {"meta": {"slug": meta.get("slug"), "aspect": asp, "w": w, "h": h, "fps": meta.get("fps", 24),
                    "rhythm": a.rhythm, "script": a.script, "timing": a.timing},
           "cast": {c["id"]: {"kind": c.get("kind", "crowd" if c.get("role") == "crowd" else "biped"), "role": c.get("role"),
                              "want": c.get("want", "")} for c in sc.get("characters", []) if c.get("role") != "narrator"},
           "scenes": scenes, "shots": shots}
    with open(a.out, "w") as fh:
        json.dump(out, fh, indent=1)
    print(f"wrote {a.out}: {len(shots)} draft shots over {tm['total_s']:.1f} s; now direct it (film-director)")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check"); p.add_argument("script"); p.add_argument("--research")
    p = sub.add_parser("timing"); p.add_argument("script"); p.add_argument("--out", required=True); p.add_argument("--measured")
    p = sub.add_parser("lines"); p.add_argument("script"); p.add_argument("--out", required=True)
    p = sub.add_parser("skeleton"); p.add_argument("script"); p.add_argument("--timing"); p.add_argument("--out", required=True)
    p.add_argument("--cut", type=float, default=2.5); p.add_argument("--rhythm", default="reel_fast")
    p.add_argument("--first", type=float, default=1.8, help="length of the opening hook shot")
    a = ap.parse_args()
    sys.exit({"check": check, "timing": timing, "lines": lines_out, "skeleton": skeleton}[a.cmd](a))


if __name__ == "__main__":
    main()
