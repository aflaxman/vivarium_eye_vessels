"""Pictures of a network through the crude instrument of the kit."""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw

import interchange as ix


def slabs(nodes, segments, centre, side, pixels, seed=0, names=("superficial", "intermediate", "deep"), scale=1):
    tiles = [ix.render(nodes, segments, n, centre, side, pixels, seed=seed) for n in names]
    gap = 6
    sheet = Image.new("L", (len(tiles) * pixels * scale + (len(tiles) - 1) * gap, pixels * scale), 255)
    for k, tile in enumerate(tiles):
        image = Image.fromarray(tile)
        if scale != 1:
            image = image.resize((pixels * scale, pixels * scale), Image.LANCZOS)
        sheet.paste(image, (k * (pixels * scale + gap), 0))
    return sheet, tiles
