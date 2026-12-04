"""Tiles of pictures with captions (Pillow only)."""
from __future__ import annotations
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw


def read_grey(path) -> np.ndarray:
    """A picture as float grey levels; colour files are reduced with the usual luminance weights."""
    im = Image.open(path)
    if im.mode != "L":
        im = im.convert("RGB").convert("L")
    return np.asarray(im).astype(np.float32)


def sheet(tiles: list[tuple[str, np.ndarray]], cols: int, out: str | Path, scale: int = 2, title: str = "") -> None:
    height = max(t[1].shape[0] for t in tiles) * scale + 16
    width = max(t[1].shape[1] for t in tiles) * scale + 4
    rows = (len(tiles) + cols - 1) // cols
    top = 18 if title else 0
    canvas = Image.new("RGB", (cols * width, rows * height + top), (30, 30, 60))
    draw = ImageDraw.Draw(canvas)
    if title:
        draw.text((4, 3), title, fill=(255, 255, 255))
    for i, (name, a) in enumerate(tiles):
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        if scale != 1:
            im = im.resize((a.shape[1] * scale, a.shape[0] * scale), Image.NEAREST)
        x, y = (i % cols) * width, (i // cols) * height + top
        canvas.paste(im, (x, y + 14))
        draw.text((x + 2, y + 1), name, fill=(255, 255, 0))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)
    print("wrote", out, canvas.size)
