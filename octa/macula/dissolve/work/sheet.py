"""A sheet: pictures side by side, the 3 mm field above and its middle 1.2 mm below.

    ../py.sh work/sheet.py OUT.png "title=PATH" "title=PATH" ...

Every picture is taken as a 3 x 3 mm field (whatever its pixel count), shown at 480 px; the lower row is the
middle 1.2 mm of the same picture enlarged to 480 px (bicubic). No ROSE picture may be given.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

out = Path(sys.argv[1])
items = [a.split("=", 1) for a in sys.argv[2:]]
for _, path in items:
    if "rose" in str(path).lower() or "restricted" in str(path).lower():
        raise SystemExit("no ROSE picture goes into a sheet")
S, PAD, HEAD = 480, 8, 34
sheet = Image.new("L", (PAD + len(items) * (S + PAD), HEAD + 2 * (S + PAD) + 4), 255)
draw = ImageDraw.Draw(sheet)
for k, (title, path) in enumerate(items):
    im = Image.open(path)
    arr = np.asarray(im.convert("L"), dtype=np.uint8)
    h, w = arr.shape
    side = min(h, w)
    arr = arr[(h - side) // 2:(h - side) // 2 + side, (w - side) // 2:(w - side) // 2 + side]
    full = Image.fromarray(arr).resize((S, S), Image.BICUBIC)
    c0 = int(round(side * (0.5 - 0.2)))
    c1 = int(round(side * (0.5 + 0.2)))
    mid = Image.fromarray(arr[c0:c1, c0:c1]).resize((S, S), Image.BICUBIC)
    x = PAD + k * (S + PAD)
    sheet.paste(full, (x, HEAD))
    sheet.paste(mid, (x, HEAD + S + PAD))
    draw.text((x + 2, 2), title[:78], fill=0)
    draw.text((x + 2, 16), f"{Path(path).name[:74]}", fill=90)
out.parent.mkdir(parents=True, exist_ok=True)
sheet.save(out)
print(out, sheet.size)
