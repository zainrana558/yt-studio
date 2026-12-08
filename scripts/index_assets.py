#!/home/azureuser/yt-studio/.venv/bin/python
"""Scan local asset vaults and build .agent/memory/asset_catalog.json.

100% local, zero API keys. Indexes props, backdrops, textures, SFX, music,
voice_bank states, and sprites with tags, dimensions/durations, and file sizes.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import struct
import wave
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
ASSETS_DIR = PROJECT / "assets"
PUBLIC_SFX_DIR = PROJECT / "remotion" / "public" / "sfx"
PUBLIC_VAULT_DIR = PROJECT / "remotion" / "public" / "vault"
OUT_CATALOG = PROJECT / ".agent" / "memory" / "asset_catalog.json"

MEDIA_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".svg", ".wav", ".mp3", ".ogg", ".flac", ".safetensors"}


def png_dimensions(path: Path) -> tuple[int, int] | None:
    try:
        with path.open("rb") as f:
            head = f.read(24)
        if len(head) == 24 and head[:8] == b"\x89PNG\r\n\x1a\n":
            w, h = struct.unpack(">II", head[16:24])
            return int(w), int(h)
    except Exception:
        pass
    return None


def wav_duration(path: Path) -> float | None:
    try:
        with wave.open(str(path), "rb") as wf:
            sr = wf.getframerate()
            if sr > 0:
                return round(wf.getnframes() / float(sr), 3)
    except Exception:
        pass
    return None


def classify(rel_posix: str, ext: str) -> str:
    low = rel_posix.lower()
    if "voice_bank" in low or ext == ".safetensors":
        return "voice_state"
    if "/sfx/" in low or low.startswith("sfx/"):
        return "sfx"
    if "/music/" in low or "music_bed" in low:
        return "music"
    if "backdrop" in low:
        return "backdrop"
    if "prop" in low or "cutout" in low:
        return "prop"
    if "sprite" in low:
        return "sprite"
    if ext in {".wav", ".mp3", ".ogg", ".flac"} and ("vo" in low or "tts" in low):
        return "vo"
    if ext in {".png", ".jpg", ".jpeg", ".webp", ".svg"}:
        return "image"
    return "audio" if ext in {".wav", ".mp3", ".ogg", ".flac"} else "other"


def extract_tags(rel_posix: str) -> list[str]:
    stem = Path(rel_posix).stem.lower()
    parent_parts = [p.lower() for p in Path(rel_posix).parts[:-1] if p.lower() not in {"assets", "remotion", "public"}]
    raw_tokens = re.split(r"[^a-z0-9]+", " ".join(parent_parts + [stem]))
    return sorted({t for t in raw_tokens if len(t) >= 2})


def main() -> int:
    entries: list[dict] = []
    seen_paths: set[str] = set()

    scan_roots = [ASSETS_DIR]
    if PUBLIC_VAULT_DIR.exists():
        scan_roots.append(PUBLIC_VAULT_DIR)
    if PUBLIC_SFX_DIR.exists():
        scan_roots.append(PUBLIC_SFX_DIR)

    for root in scan_roots:
        if not root.exists():
            continue
        for p in sorted(root.rglob("*")):
            if not p.is_file():
                continue
            ext = p.suffix.lower()
            if ext not in MEDIA_EXTS:
                continue
            rel = p.relative_to(PROJECT).as_posix()
            if rel in seen_paths:
                continue
            seen_paths.add(rel)

            cat = classify(rel, ext)
            meta: dict = {
                "id": f"{cat}:{p.stem}",
                "path": rel,
                "category": cat,
                "ext": ext,
                "size_bytes": p.stat().st_size,
                "tags": extract_tags(rel),
                "commercial_safe": True,
            }
            if ext == ".png":
                dims = png_dimensions(p)
                if dims:
                    meta["width"], meta["height"] = dims
            elif ext == ".wav":
                dur = wav_duration(p)
                if dur is not None:
                    meta["duration_sec"] = dur
            entries.append(meta)

    counts = dict(sorted(Counter(e["category"] for e in entries).items()))
    catalog = {
        "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total_assets": len(entries),
        "counts": counts,
        "assets": entries,
    }
    OUT_CATALOG.parent.mkdir(parents=True, exist_ok=True)
    OUT_CATALOG.write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
    print(f"[index_assets] Indexed {len(entries)} local assets -> {OUT_CATALOG}")
    print(f"  Categories: {counts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
