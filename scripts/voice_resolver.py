#!/home/azureuser/yt-studio/.venv/bin/python
"""Tag-indexed weighted voice resolver for YT-Studio Teacher-Student Voice Bank.

Never hardcodes voice filenames. Resolves `(speaker, cast_profile, delivery)` against
`assets/voice_bank/voice_catalog.json` via weighted tag matching:
  1. Exact identity + delivery match
  2. Same identity + closest delivery
  3. Closest species / accent / gender / age / archetype match

If an exact state or accent/species match is missing on disk, automatically appends a
forge request to `colab/missing_voices.json` and continues without halting.
Explicitly bans Kyutai's CC BY-NC preset voices.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parent.parent
CATALOG_PATH = PROJECT / "assets" / "voice_bank" / "voice_catalog.json"
MISSING_PATH = PROJECT / "colab" / "missing_voices.json"

DELIVERY_NORMALIZE = {
    "high_energy_hook": "hook",
    "whisper_secret": "whisper",
    "fast_chaos": "fast",
    "dramatic_drop": "slow",
    "deadpan_comic": "deadpan",
}

TAG_WEIGHTS = {
    "identity": 40.0,
    "species": 30.0,
    "accent": 18.0,
    "gender": 12.0,
    "age": 10.0,
    "archetype": 10.0,
    "delivery": 16.0,
}


def load_catalog() -> dict[str, Any]:
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def queue_missing_voice(req: dict[str, Any], reason: str) -> None:
    MISSING_PATH.parent.mkdir(parents=True, exist_ok=True)
    if MISSING_PATH.exists():
        doc = json.loads(MISSING_PATH.read_text(encoding="utf-8"))
    else:
        doc = {"description": "Missing voice forge queue", "missing_voices": []}

    items: list[dict[str, Any]] = doc.get("missing_voices", [])
    key = (
        req.get("speaker", ""),
        req.get("species", "human"),
        req.get("accent", "neutral_us"),
        req.get("delivery", "neutral"),
    )
    existing_keys = {
        (x.get("speaker", ""), x.get("species", ""), x.get("accent", ""), x.get("delivery", ""))
        for x in items
    }
    if key not in existing_keys:
        items.append({
            "speaker": req.get("speaker", "unknown"),
            "gender": req.get("gender", "neutral"),
            "age": req.get("age", "adult"),
            "species": req.get("species", "human"),
            "accent": req.get("accent", "neutral_us"),
            "archetype": req.get("archetype", "storyteller"),
            "delivery": req.get("delivery", "neutral"),
            "reason": reason,
        })
        doc["missing_voices"] = items
        MISSING_PATH.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")


def resolve_voice(
    speaker: str,
    cast_profile: dict[str, Any] | None = None,
    delivery: str = "neutral",
    catalog: dict[str, Any] | None = None,
) -> dict[str, Any]:
    cat = catalog or load_catalog()
    banned = set(cat.get("banned_presets", []))
    voices = [v for v in cat.get("voices", []) if v.get("id") not in banned]

    prof = dict(cast_profile or {})
    norm_delivery = DELIVERY_NORMALIZE.get(delivery, delivery or "neutral")
    is_main_host = speaker in {"narrator", "host", "main_host", "cyrus"}
    # Keep the Main Character's core voice identity strictly exclusive to the narrator
    if not is_main_host:
        voices = [v for v in voices if v.get("identity") != "main_host"]

    query = {
        "speaker": speaker,
        "identity": "main_host" if is_main_host else prof.get("identity"),
        "gender": prof.get("gender", "male" if is_main_host else "neutral"),
        "age": prof.get("age", "adult"),
        "species": prof.get("species", "human"),
        "accent": prof.get("accent", "british_rp" if is_main_host else "neutral_us"),
        "archetype": prof.get("archetype", "storyteller" if is_main_host else "storyteller"),
        "delivery": norm_delivery,
    }

    def score(v: dict[str, Any]) -> float:
        s = 0.0
        for field, weight in TAG_WEIGHTS.items():
            qv = query.get(field)
            if qv and v.get(field) == qv:
                s += weight
        # Prefer entries whose .safetensors state file actually exists locally
        st = PROJECT / v.get("state_file", "")
        if st.is_file():
            s += 5.0
        return s

    best = max(voices, key=score)
    state_exists = (PROJECT / best.get("state_file", "")).is_file()
    exact_tags = (
        best.get("species") == query["species"]
        and best.get("accent") == query["accent"]
        and best.get("delivery") == query["delivery"]
    )
    if not exact_tags or not state_exists:
        reason = "missing_safetensors_state" if exact_tags else "no_exact_tag_match"
        queue_missing_voice(query, reason)

    return {
        "speaker": speaker,
        "requested_delivery": delivery,
        "resolved_id": best["id"],
        "identity": best.get("identity", best["id"]),
        "state_file": str(PROJECT / best["state_file"]),
        "state_exists": state_exists,
        "ref_wav": str(PROJECT / best["ref_wav"]),
        "kokoro_fallback": best.get("kokoro_fallback", "bm_george"),
        "pace": float(best.get("pace", 1.0)),
        "formant_shift": float(best.get("formant_shift", 0.0)),
        "is_main_host": is_main_host,
        "accent": best.get("accent", "neutral_us"),
        "species": best.get("species", "human"),
        "exact_match": exact_tags and state_exists,
    }


if __name__ == "__main__":
    for sp, prof, deliv in [
        ("narrator", {}, "dramatic_drop"),
        ("napoleon", {"gender": "male", "accent": "french", "archetype": "ruler"}, "fast_chaos"),
        ("rabbit", {"species": "small_animal", "archetype": "hyper_sidekick"}, "fast_chaos"),
    ]:
        r = resolve_voice(sp, prof, deliv)
        print(f"  {sp:10s} ({deliv:14s}) -> {r['resolved_id']:24s} | fallback={r['kokoro_fallback']} | state_exists={r['state_exists']}")
