"""Simulated slabs beside real slabs at the same scale (3 mm fields, 304 pixels)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import interchange as ix


def real_tile(path: str, pixels: int = 304) -> Image.Image:
    return Image.open(path).convert("L").resize((pixels, pixels), Image.LANCZOS)


def sheet(prefix: str, out: str, reals: list[tuple[str, str, str]], zoom: int = 2, slabs=("superficial", "deep")) -> None:
    """``reals``: (heading, path of the superficial slab, path of the deep slab)."""
    nodes, segments, meta = ix.load(prefix)
    centre, side = tuple(meta["field"]["centre"]), meta["field"]["side"]
    pixels = 304
    columns = [(f"simulated, seed {meta['seed']} (design 'mesh', crude instrument of the kit)", [Image.fromarray(ix.render(nodes, segments, s, centre, side, pixels, seed=meta["seed"])) for s in slabs])]
    for heading, superficial, deep in reals:
        columns.append((heading, [real_tile(superficial), real_tile(deep)]))
    size, gap, top = pixels * zoom, 10, 34
    canvas = Image.new("L", (len(columns) * size + (len(columns) + 1) * gap, 2 * size + 3 * gap + top), 255)
    draw = ImageDraw.Draw(canvas)
    for c, (heading, tiles) in enumerate(columns):
        x = gap + c * (size + gap)
        draw.text((x, 4), heading, fill=0)
        for r, tile in enumerate(tiles):
            draw.text((x, 18), "top: superficial slab; bottom: deep slab; each 3 x 3 mm", fill=90)
            canvas.paste(tile.resize((size, size), Image.NEAREST), (x, top + r * (size + gap)))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)


if __name__ == "__main__":
    data = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/data"
    octagon = f"{data}/octagon/unpacked/OCTAGON2.0/health_labeled"
    reals = []
    for age, subject, eye in (("20-29", "1", "ojo derecho"), ("30-39", "2", "ojo izquierdo")):
        folder = f"{octagon}/{age}/{subject}/{eye}"
        reals.append((f"real: OCTAGON (Topcon Triton), healthy, {age} y, CC BY-NC 4.0", f"{folder}/angio3superf.tif", f"{folder}/angio3prof.tif"))
    sheet(sys.argv[1], sys.argv[2], reals)
