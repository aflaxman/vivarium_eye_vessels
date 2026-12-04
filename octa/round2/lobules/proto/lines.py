"""Plain line drawings of a network: one bed at a time with the drawn trees, no instrument.

    python lines.py NETWORK_PREFIX OUT.png [side_mm [cx cy [pixels]]]      three panels (superficial, intermediate, deep)
    python lines.py one NETWORK_PREFIX OUT.png BED [side cx cy pixels]     one panel

Drawn vessels of the node table red (arteries) and blue (veins), the arterioles and venules that the capillary model adds
orange and light blue, capillaries white, at their lumen (never thinner than one pixel).
"""
from __future__ import annotations

import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import interchange as ix

RED, BLUE, ORANGE, SKY, WHITE, GREY = (236, 70, 71), (60, 130, 235), (255, 170, 60), (120, 200, 255), (245, 245, 245), (120, 120, 120)
NAMES = {0: "nerve fibre layer", 1: "superficial", 2: "intermediate", 3: "deep", 4: "between beds"}


def panel(nodes, seg, beds: tuple[int, ...], centre=(0.0, 0.0), side=3.0, pixels=1200, trees=True, others=(), mono=False, widen=1.0) -> Image.Image:
    """One picture: the segments of ``beds`` (and of ``others`` in grey), with the drawn trees.
    Drawn at twice the size with round joints and reduced, so that a curved vessel is a smooth line."""
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    kind, bed, role, radius = (seg[c].to_numpy() for c in ("kind", "bed", "role", "radius"))
    over = 2
    scale = over * pixels / side
    left, top = centre[0] - side / 2, centre[1] + side / 2
    xa, ya, xb, yb = (x[a] - left) * scale, (top - y[a]) * scale, (x[b] - left) * scale, (top - y[b]) * scale
    size = over * pixels
    inside = (np.maximum(xa, xb) > -40) & (np.minimum(xa, xb) < size + 40) & (np.maximum(ya, yb) > -40) & (np.minimum(ya, yb) < size + 40)
    image = Image.new("RGB", (size, size), (0, 0, 0))
    draw = ImageDraw.Draw(image)
    is_tree = role == 0
    layers = []
    for o in others:
        layers.append((inside & (bed == o) & ~is_tree, GREY))
    chosen = inside & np.isin(bed, beds) & ~is_tree
    layers.append((chosen & (kind == 3), WHITE))
    layers.append((chosen & (kind == 1), WHITE if mono else ORANGE))
    layers.append((chosen & (kind == 2), WHITE if mono else SKY))
    if trees:
        layers.append((inside & is_tree & (kind == 2), WHITE if mono else BLUE))
        layers.append((inside & is_tree & (kind == 1), WHITE if mono else RED))
    for pick, colour in layers:
        for i in np.flatnonzero(pick):
            width = max(over, int(round(2.0 * radius[i] * scale * widen)))
            draw.line([(xa[i], ya[i]), (xb[i], yb[i])], fill=colour, width=width)
            if width >= 3:
                h = width / 2.0 - 0.5
                draw.ellipse((xb[i] - h, yb[i] - h, xb[i] + h, yb[i] + h), fill=colour)
                draw.ellipse((xa[i] - h, ya[i] - h, xa[i] + h, ya[i] + h), fill=colour)
    return image.resize((pixels, pixels), Image.LANCZOS)


def labelled(image: Image.Image, text: str) -> Image.Image:
    out = Image.new("RGB", (image.width, image.height + 28), (255, 255, 255))
    out.paste(image, (0, 28))
    ImageDraw.Draw(out).text((6, 6), text, fill=(0, 0, 0), font=ImageFont.load_default())
    return out


def three(prefix: str, path: str, side: float = 3.0, centre=(0.0, 0.0), pixels: int = 1000) -> None:
    nodes, seg, meta = ix.load(prefix)
    tiles = [
        labelled(panel(nodes, seg, (0, 1), centre, side, pixels), f"superficial bed and the bed of the nerve fibre layer, with the drawn trees; {side:g} mm"),
        labelled(panel(nodes, seg, (2,), centre, side, pixels), "intermediate bed, with the drawn trees"),
        labelled(panel(nodes, seg, (3,), centre, side, pixels), "deep bed, with the drawn trees"),
    ]
    sheet = Image.new("RGB", (sum(t.width for t in tiles) + 8 * (len(tiles) - 1), tiles[0].height), (255, 255, 255))
    left = 0
    for t in tiles:
        sheet.paste(t, (left, 0))
        left += t.width + 8
    sheet.save(path)


def one(prefix: str, path: str, bed: int, side: float = 3.0, centre=(0.0, 0.0), pixels: int = 1200, title: str | None = None) -> None:
    """One bed alone (by its label) with the drawn trees."""
    nodes, seg, meta = ix.load(prefix)
    image = panel(nodes, seg, (bed,), centre, side, pixels)
    (labelled(image, title) if title else image).save(path)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[0] == "one":
        prefix, path, bed = args[1], args[2], int(args[3])
        side = float(args[4]) if len(args) > 4 else 3.0
        centre = (float(args[5]), float(args[6])) if len(args) > 6 else (0.0, 0.0)
        pixels = int(args[7]) if len(args) > 7 else 1200
        one(prefix, path, bed, side, centre, pixels)
    else:
        prefix, path = args[0], args[1]
        side = float(args[2]) if len(args) > 2 else 3.0
        centre = (float(args[3]), float(args[4])) if len(args) > 4 else (0.0, 0.0)
        pixels = int(args[5]) if len(args) > 5 else 1000
        three(prefix, path, side, centre, pixels)
