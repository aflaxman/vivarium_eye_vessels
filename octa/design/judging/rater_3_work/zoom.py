"""Side-by-side enlarged crops of tiles. Usage: zoom.py TILES OUT SCALE name:x:y:size ..."""

import os
import sys

from PIL import Image, ImageDraw

TILES, OUT, SCALE = sys.argv[1], sys.argv[2], int(sys.argv[3])
specs = sys.argv[4:]
crops = []
for spec in specs:
    name, x, y, size = spec.split(":")
    x, y, size = int(x), int(y), int(size)
    image = Image.open(os.path.join(TILES, f"tile_{name}.png")).convert("L")
    crop = image.crop((x, y, x + size, y + size)).resize((size * SCALE, size * SCALE), Image.NEAREST)
    crops.append((f"{name} x{x} y{y}", crop))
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
