"""Whole pictures side by side at the greys of one real picture, enlarged alike (my own view).

    python whole.py OUT.png TIMES COLUMNS NAME=PICTURE [...]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_tiles import at_the_greys, grey  # noqa: E402

reference = grey(str(HERE.parent / "controls_19" / "terheyden.png"))
out, times, columns = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
side = int(300 * times)
given = [g.split("=", 1) for g in sys.argv[4:]]
rows = (len(given) + columns - 1) // columns
sheet = Image.new("L", (columns * (side + 8) - 8, rows * (side + 22)), 70)
pen = ImageDraw.Draw(sheet)
for k, (name, path) in enumerate(given):
    picture = at_the_greys(grey(path), reference)
    image = Image.fromarray(picture)
    image = image.resize((int(image.width * times), int(image.height * times)), Image.BICUBIC)
    left, top = (k % columns) * (side + 8), (k // columns) * (side + 22)
    sheet.paste(image, (left, top))
    pen.text((left + 6, top + side + 5), name, fill=235)
sheet.save(out)
print(out, sheet.size)
