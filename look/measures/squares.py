"""Squares of 1 mm of prints above and of ours below, at one distribution of greys.

    python squares.py OUT.png PICTURE:X,Y [...] -- PICTURE:X,Y [...]        (X, Y in pixels, upper left)
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
T = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(T))
from greys2 import at_the_tissue  # noqa: E402
from make_tiles import grey  # noqa: E402
reference = grey(str(T.parent / "controls_19" / "terheyden.png"))
out, rest = sys.argv[1], sys.argv[2:]
cut = rest.index("--")
rows = [rest[:cut], rest[cut + 1:]]
W, S = 640, 100
sheet = Image.new("L", (max(len(r) for r in rows) * (W + 6), len(rows) * (W + 6)), 90)
for i, row in enumerate(rows):
    for j, g in enumerate(row):
        path, at = g.rsplit(":", 1)
        x, y = (int(v) for v in at.split(","))
        p = at_the_tissue(grey(path), reference)[y : y + S, x : x + S]
        sheet.paste(Image.fromarray(p).resize((W, W), Image.BICUBIC), (j * (W + 6), i * (W + 6)))
sheet.save(out)
