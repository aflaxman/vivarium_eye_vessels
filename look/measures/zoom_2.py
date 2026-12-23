"""Squares of 0.6 mm at a high enlargement, all at the greys of one real picture (my own view).

    python zoom.py OUT.png TIMES COLUMNS NAME=PICTURE@X,Y[,SIDE] [...]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_tiles import grey
from greys2 import at_the_tissue as at_the_greys  # noqa: E402

reference = grey(str(HERE.parent / "controls_19" / "terheyden.png"))
out, times, columns = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
tiles = []
for given in sys.argv[4:]:
    name, rest = given.split("=", 1)
    path, place = rest.rsplit("@", 1)
    numbers = [int(v) for v in place.split(",")]
    x, y, side = numbers[0], numbers[1], (numbers[2] if len(numbers) > 2 else 60)
    picture = at_the_greys(grey(path), reference)
    tiles.append((f"{name} {x},{y}", Image.fromarray(picture[y : y + side, x : x + side]).resize((side * times, side * times), Image.BICUBIC)))
show = tiles[0][1].width
rows = (len(tiles) + columns - 1) // columns
sheet = Image.new("L", (columns * (show + 8), rows * (show + 22)), 70)
pen = ImageDraw.Draw(sheet)
for k, (name, tile) in enumerate(tiles):
    left, top = (k % columns) * (show + 8), (k // columns) * (show + 22)
    sheet.paste(tile, (left, top))
    pen.text((left + 6, top + show + 5), name, fill=235)
sheet.save(out)
print(out, sheet.size)
