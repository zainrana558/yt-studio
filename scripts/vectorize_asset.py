#!/home/azureuser/yt-studio/.venv/bin/python
"""VTracer 1.0 Palette-Lock Helper (100% local, MIT license, zero API keys).

Converts any alpha-matted PNG prop, animal, or costume part into clean SVG vector
paths using VTracer 1.0 (`clustering='watershed'`, `hierarchical='cutout'`, `simplify`),
then optionally snaps every traced color to the nearest color in `--palette <direction.json>`
using perceptual OKLab distance so raster-forged parts match vector ink seamlessly.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

import vtracer

DEFAULT_STYLE_LOCK_PALETTE = [
    "#221B24",  # espresso ink
    "#FFF4E4",  # warm cream
    "#E3C79E",  # sand
    "#D95D39",  # terracotta
    "#2E5B9A",  # royal cobalt
    "#F4B942",  # saffron gold
    "#3D6B7D",  # muted teal slate
    "#8EAD72",  # warm olive/meadow
]

HEX_RE = re.compile(r"#([0-9a-fA-F]{6})\b")


def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_oklab(hex_color: str) -> tuple[float, float, float]:
    h = hex_color.lstrip("#")
    r = srgb_to_linear(int(h[0:2], 16) / 255.0)
    g = srgb_to_linear(int(h[2:4], 16) / 255.0)
    b = srgb_to_linear(int(h[4:6], 16) / 255.0)

    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b

    l_ = math.cbrt(max(0.0, l))
    m_ = math.cbrt(max(0.0, m))
    s_ = math.cbrt(max(0.0, s))

    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    b_ = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return (L, a, b_)


def oklab_dist_sq(c1: tuple[float, float, float], c2: tuple[float, float, float]) -> float:
    return (c1[0] - c2[0]) ** 2 + (c1[1] - c2[1]) ** 2 + (c1[2] - c2[2]) ** 2


def load_palette(palette_path: Path | None) -> list[str]:
    if not palette_path:
        return list(DEFAULT_STYLE_LOCK_PALETTE)
    raw = json.loads(palette_path.read_text(encoding="utf-8"))
    found: list[str] = []

    def walk(obj):
        if isinstance(obj, str):
            for m in HEX_RE.findall(obj):
                found.append(f"#{m.upper()}")
        elif isinstance(obj, dict):
            for v in obj.values():
                walk(v)
        elif isinstance(obj, list):
            for v in obj:
                walk(v)

    walk(raw)
    # Deduplicate preserving order
    uniq = list(dict.fromkeys(found))
    return uniq if uniq else list(DEFAULT_STYLE_LOCK_PALETTE)


def snap_svg_palette_oklab(svg_text: str, palette: list[str]) -> tuple[str, int]:
    pal_lab = [(hx.upper(), hex_to_oklab(hx)) for hx in palette]
    cache: dict[str, str] = {}
    snapped_count = 0

    def repl(match: re.Match[str]) -> str:
        nonlocal snapped_count
        src = f"#{match.group(1).upper()}"
        if src not in cache:
            src_lab = hex_to_oklab(src)
            best_hx = min(pal_lab, key=lambda item: oklab_dist_sq(src_lab, item[1]))[0]
            cache[src] = best_hx
        dst = cache[src]
        if dst != src:
            snapped_count += 1
        return dst

    out_svg = HEX_RE.sub(repl, svg_text)
    return out_svg, snapped_count


def vectorize_png(
    in_png: Path,
    out_svg: Path,
    palette: list[str] | None = None,
    simplify: float = 1.5,
    filter_speckle: int = 4,
    color_precision: int = 6,
) -> dict:
    cfg = vtracer.Config(
        clustering="watershed",
        hierarchical="cutout",
        mode="spline",
        filter_speckle=filter_speckle,
        color_precision=color_precision,
        simplify=simplify,
        path_precision=2,
    )
    svg_text = cfg.convert_bytes(in_png.read_bytes(), format="png")
    snapped = 0
    if palette:
        svg_text, snapped = snap_svg_palette_oklab(svg_text, palette)

    out_svg.parent.mkdir(parents=True, exist_ok=True)
    out_svg.write_text(svg_text, encoding="utf-8")
    path_count = svg_text.count("<path")
    return {
        "input": str(in_png),
        "output": str(out_svg),
        "paths": path_count,
        "palette_colors": len(palette) if palette else 0,
        "colors_snapped_oklab": snapped,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Vectorize matted PNG assets via VTracer 1.0 + OKLab palette snapping.")
    ap.add_argument("input_png", type=Path, help="Input alpha-matted PNG")
    ap.add_argument("output_svg", type=Path, help="Output SVG path")
    ap.add_argument("--palette", type=Path, default=None, help="Optional direction.json palette file for OKLab snapping")
    ap.add_argument("--no-palette-snap", action="store_true", help="Disable OKLab palette snapping")
    ap.add_argument("--simplify", type=float, default=1.5, help="VTracer path simplification tolerance (default: 1.5)")
    ap.add_argument("--filter-speckle", type=int, default=4, help="VTracer speckle filter size (default: 4)")
    args = ap.parse_args()

    if not args.input_png.is_file():
        print(f"ERROR: Missing input PNG: {args.input_png}", file=sys.stderr)
        return 2

    palette = None if args.no_palette_snap else load_palette(args.palette)
    res = vectorize_png(
        args.input_png,
        args.output_svg,
        palette=palette,
        simplify=args.simplify,
        filter_speckle=args.filter_speckle,
    )
    print(f"[vectorize_asset] {res['input']} -> {res['output']} ({res['paths']} paths, {res['colors_snapped_oklab']} colors OKLab-snapped to {res['palette_colors']} palette tokens)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
