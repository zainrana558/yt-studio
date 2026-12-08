#!/home/azureuser/yt-studio/.venv/bin/python
"""Piecewise-linear time warp between the REFERENCE VO timeline (storyboard + scene animation timings,
assets/vo_ref.json) and the REAL final VO timeline (assets/vo.json, after Phase 5 pacing/silence tightening).

Writes remotion/public/timewarp.json: {"pairs": [[realSec, refSec], ...], "durationSec", "refDurationSec"}.
"""
from __future__ import annotations

import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
REF_JSON = PROJECT / "assets" / "vo_ref.json"
REAL_JSON = PROJECT / "assets" / "vo.json"
REAL_WAV = PROJECT / "assets" / "vo.wav"
REF_DURATION = 54.31
OUT = PROJECT / "remotion" / "public" / "timewarp.json"


def _norm(w: str) -> str:
    return re.sub(r"[^a-z0-9]", "", w.lower())


def _dur(p: Path) -> float:
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(p)]).decode())


def build() -> dict:
    ref = json.loads(REF_JSON.read_text())
    real = json.loads(REAL_JSON.read_text())
    dur = round(_dur(REAL_WAV), 3)
    sm = difflib.SequenceMatcher(a=[_norm(w["word"]) for w in real], b=[_norm(w["word"]) for w in ref], autojunk=False)
    pairs = [[0.0, 0.0]]
    matched = 0
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            r, f = real[blk.a + k]["start"], ref[blk.b + k]["start"]
            if r > pairs[-1][0] + 0.01 and f > pairs[-1][1] + 0.01:
                pairs.append([round(r, 3), round(f, 3)])
                matched += 1
    pairs.append([dur, REF_DURATION])
    doc = {"pairs": pairs, "durationSec": dur, "refDurationSec": REF_DURATION, "matchedWords": matched, "realWords": len(real), "refWords": len(ref)}
    OUT.write_text(json.dumps(doc, indent=1) + "\n")
    return doc


def _interp(t: float, xs: list[float], ys: list[float]) -> float:
    if t <= xs[0]:
        return ys[0]
    for i in range(1, len(xs)):
        if t <= xs[i]:
            u = (t - xs[i - 1]) / max(1e-9, xs[i] - xs[i - 1])
            return ys[i - 1] + u * (ys[i] - ys[i - 1])
    return ys[-1] + (t - xs[-1])


def load_pairs() -> tuple[list[float], list[float]]:
    d = json.loads(OUT.read_text())
    return [p[0] for p in d["pairs"]], [p[1] for p in d["pairs"]]


def ref_to_real(t: float) -> float:
    real, ref = load_pairs()
    return _interp(t, ref, real)


def real_to_ref(t: float) -> float:
    real, ref = load_pairs()
    return _interp(t, real, ref)


if __name__ == "__main__":
    d = build()
    print(f"[timewarp] {d['matchedWords']}/{d['refWords']} words anchored; real {d['durationSec']}s vs ref {d['refDurationSec']}s")
    sys.exit(0)
