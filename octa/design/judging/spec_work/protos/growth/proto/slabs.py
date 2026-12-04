"""The three slabs of a network through the fixed crude instrument, side by side.

    python slabs.py PREFIX OUT.png [PIXELS_PER_3MM]
"""

from __future__ import annotations

import sys

import numpy as np
from PIL import Image, ImageDraw

import interchange as ix

SLABS = ("superficial", "intermediate", "deep")


def render_slabs(prefix: str, pixels_per_3mm: int = 304, slabs: tuple[str, ...] = SLABS) -> list[np.ndarray]:
    nodes, segments, meta = ix.load(prefix)
    centre, side = tuple(meta["field"]["centre"]), meta["field"]["side"]
    pixels = int(round(pixels_per_3mm * side / 3.0))
    return [ix.render(nodes, segments, slab, centre, side, pixels, seed=meta["seed"]) for slab in slabs]


def sheet(prefix: str, out: str, pixels_per_3mm: int = 304, scale: int = 1) -> None:
    images = render_slabs(prefix, pixels_per_3mm)
    _, _, meta = ix.load(prefix)
    h, w = images[0].shape
    gap, top = 8, 22
    canvas = Image.new("L", (len(images) * w * scale + (len(images) - 1) * gap, h * scale + top), 255)
    draw = ImageDraw.Draw(canvas)
    for k, (image, slab) in enumerate(zip(images, SLABS)):
        tile = Image.fromarray(image)
        if scale != 1:
            tile = tile.resize((w * scale, h * scale), Image.NEAREST)
        canvas.paste(tile, (k * (w * scale + gap), top))
        field = meta["field"]
        draw.text((k * (w * scale + gap) + 4, 5), f"seed {meta['seed']}, {field['side']:g} mm at ({field['centre'][0]:g}, {field['centre'][1]:g}): {slab}", fill=0)
    canvas.save(out)


if __name__ == "__main__":
    sheet(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 304, int(sys.argv[4]) if len(sys.argv) > 4 else 1)
