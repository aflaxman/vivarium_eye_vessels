"""The slabs of a network through the crude instrument of the kit, side by side."""
from __future__ import annotations

import sys

import numpy as np
from PIL import Image, ImageDraw

import interchange as ix


def slab_sheet(prefix: str, out: str, slabs=("superficial", "intermediate", "deep"), label: bool = True) -> None:
    nodes, segments, meta = ix.load(prefix)
    centre, side = tuple(meta["field"]["centre"]), meta["field"]["side"]
    pixels = int(round(304 * side / 3.0))
    tiles = [ix.render(nodes, segments, slab, centre, side, pixels, seed=meta["seed"]) for slab in slabs]
    gap = 6
    sheet = Image.new("L", (len(tiles) * pixels + (len(tiles) - 1) * gap, pixels + (18 if label else 0)), 255)
    draw = ImageDraw.Draw(sheet)
    for k, (tile, slab) in enumerate(zip(tiles, slabs)):
        sheet.paste(Image.fromarray(tile), (k * (pixels + gap), 18 if label else 0))
        if label:
            draw.text((k * (pixels + gap) + 4, 3), f"seed {meta['seed']}  {side:g} mm at ({centre[0]:.2f}, {centre[1]:.2f})  {slab}", fill=0)
    sheet.save(out)


if __name__ == "__main__":
    slab_sheet(sys.argv[1], sys.argv[2])
