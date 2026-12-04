"""Plain line drawings of a network: each bed alone with the drawn trees.

    python lines.py PREFIX OUT.png [side] [cx cy] [pixels]
"""
from __future__ import annotations

import sys

import numpy as np
from PIL import Image, ImageDraw

import interchange as ix

COLOURS = {  # role -> colour
    0: None, 1: (255, 150, 60), 2: (90, 170, 255), 3: (235, 235, 235), 4: (255, 235, 90), 5: (60, 120, 255),
    6: (255, 90, 90), 7: (90, 90, 255), 8: (120, 220, 120), 9: (200, 200, 200), 10: (255, 200, 120),
}


def panel(nodes, segments, beds, centre, side, pixels, with_trees=True, title="", scale_um=None):
    canvas = Image.new("RGB", (pixels, pixels), (0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    left, top = centre[0] - side / 2, centre[1] + side / 2
    k = pixels / side
    seg = segments[segments["bed"].isin(beds) | ((segments["role"] == 0) if with_trees else False)]
    order = np.argsort(-(seg["role"].to_numpy() == 0).astype(int), kind="stable")  # trees first, beds over them
    a, b, role, kind, radius = (seg[c].to_numpy()[order] for c in ("a", "b", "role", "kind", "radius"))
    u0, v0, u1, v1 = (x[a] - left) * k, (top - y[a]) * k, (x[b] - left) * k, (top - y[b]) * k
    near = (np.maximum(u0, u1) > -5) & (np.minimum(u0, u1) < pixels + 5) & (np.maximum(v0, v1) > -5) & (np.minimum(v0, v1) < pixels + 5)
    for i in np.flatnonzero(near):
        if role[i] == 0:
            colour = (150, 40, 40) if kind[i] == 1 else (40, 60, 160)
            width = max(1, int(round(2 * radius[i] * k)))
        else:
            colour = COLOURS.get(int(role[i]), (235, 235, 235))
            width = max(1, int(round(2 * radius[i] * k * 0.8)))
        draw.line([(u0[i], v0[i]), (u1[i], v1[i])], fill=colour, width=width)
    if title:
        draw.text((6, 4), title, fill=(255, 255, 255))
    return canvas


def sheet(prefix, out, side=3.0, centre=(0.0, 0.0), pixels=1000):
    nodes, segments, meta = ix.load(prefix)
    panels = [
        panel(nodes, segments, (1,), centre, side, pixels, True, "superficial bed (1) with the drawn trees"),
        panel(nodes, segments, (0, 1), centre, side, pixels, True, "nerve fibre bed (0) and superficial bed (1)"),
        panel(nodes, segments, (2,), centre, side, pixels, True, "intermediate bed (2)"),
        panel(nodes, segments, (3,), centre, side, pixels, True, "deep bed (3)"),
    ]
    full = Image.new("RGB", (2 * pixels + 8, 2 * pixels + 8), (60, 60, 60))
    for n, im in enumerate(panels):
        full.paste(im, ((n % 2) * (pixels + 8), (n // 2) * (pixels + 8)))
    full.save(out)


if __name__ == "__main__":
    args = sys.argv[1:]
    side = float(args[2]) if len(args) > 2 else 3.0
    centre = (float(args[3]), float(args[4])) if len(args) > 4 else (0.0, 0.0)
    pixels = int(args[5]) if len(args) > 5 else 1000
    sheet(args[0], args[1], side, centre, pixels)
