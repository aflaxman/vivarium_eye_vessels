"""Small helper: paste pictures side by side for a look (work files, no ROSE picture)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image


def grey(path) -> np.ndarray:
    im = Image.open(path)
    if im.mode != "L":
        im = im.convert("RGB").convert("L")
    return np.asarray(im)


def sheet(items: list[np.ndarray], out, columns: int = 4, zoom: int = 2, pad: int = 6) -> None:
    tiles = [Image.fromarray(np.asarray(a).astype(np.uint8)).resize((a.shape[1] * zoom, a.shape[0] * zoom), Image.NEAREST) for a in items]
    w = max(t.size[0] for t in tiles)
    h = max(t.size[1] for t in tiles)
    rows = (len(tiles) + columns - 1) // columns
    canvas = Image.new("L", (columns * (w + pad) + pad, rows * (h + pad) + pad), 128)
    for i, t in enumerate(tiles):
        canvas.paste(t, (pad + (i % columns) * (w + pad), pad + (i // columns) * (h + pad)))
    canvas.save(out)


if __name__ == "__main__":
    out, zoom, columns = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    sheet([grey(p) for p in sys.argv[4:]], out, columns, zoom)
