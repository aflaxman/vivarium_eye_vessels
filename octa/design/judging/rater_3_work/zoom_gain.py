"""Enlarged crops with the grey levels stretched (to see texture in dark areas).
Usage: zoom_gain.py TILES OUT SCALE GAIN name:x:y:size ..."""

import os
import sys

import numpy as np
from PIL import Image, ImageDraw

TILES, OUT, SCALE, GAIN = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4])
crops = []
for spec in sys.argv[5:]:
    name, x, y, size = spec.split(":")
    x, y, size = int(x), int(y), int(size)
    a = np.asarray(Image.open(os.path.join(TILES, f"tile_{name}.png")).convert("L")).astype(float)
    c = np.clip(a[y : y + size, x : x + size] * GAIN, 0, 255).astype(np.uint8)
    crop = Image.fromarray(c).resize((size * SCALE, size * SCALE), Image.NEAREST)
    crops.append((f"{name} x{x} y{y} gain {GAIN}", crop))
gap = 6
per_row = 3 if len(crops) > 4 else len(crops)
rows = (len(crops) + per_row - 1) // per_row
w = max(c.size[0] for _, c in crops)
h = max(c.size[1] for _, c in crops) + 14
sheet = Image.new("L", (per_row * (w + gap) - gap, rows * (h + gap) - gap), 60)
draw = ImageDraw.Draw(sheet)
for k, (label, crop) in enumerate(crops):
    ox, oy = (k % per_row) * (w + gap), (k // per_row) * (h + gap)
    draw.text((ox + 2, oy + 1), label, fill=255)
    sheet.paste(crop, (ox, oy + 14))
sheet.save(OUT)
print(OUT, sheet.size)
