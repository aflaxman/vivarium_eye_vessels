"""My own view: squares of real pictures (first row) above squares of trials (rows below), all at
the greys of one real picture, enlarged alike.

    python my_tiles.py OUT.png NAME=PICTURE [...]      three squares of every trial
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # the tiles of the test
from make_tiles import at_the_greys, grey  # noqa: E402

REAL = HERE.parent / "controls_19"
PRINTS = HERE.parent / "look10_reader_kit" / "real"
reference = grey(str(REAL / "terheyden.png"))
rows = [
    ("real", [
        (at_the_greys(grey(str(PRINTS / "real_1.png")), reference), (180, 190)),
        (at_the_greys(grey(str(PRINTS / "real_2.png")), reference), (10, 60)),
        (at_the_greys(grey(str(REAL / "kawai_234um_scale.png")), reference), (134, 134)),
        (reference, (190, 10)),
    ])
]
places = [(185, 175), (15, 185), (190, 15), (15, 15)]
for given in sys.argv[2:]:
    name, path = given.split("=", 1)
    picture = at_the_greys(grey(path), reference)
    rows.append((name, [(picture, p) for p in places]))
show = 400
sheet = Image.new("L", (4 * (show + 8), len(rows) * (show + 22)), 70)
pen = ImageDraw.Draw(sheet)
for r, (name, tiles) in enumerate(rows):
    for c, (picture, (x, y)) in enumerate(tiles):
        tile = Image.fromarray(picture[y : y + 100, x : x + 100]).resize((show, show), Image.BICUBIC)
        sheet.paste(tile, (c * (show + 8), r * (show + 22)))
        pen.text((c * (show + 8) + 6, r * (show + 22) + show + 4), f"{name} {x},{y}", fill=235)
sheet.save(sys.argv[1])
print(sys.argv[1], sheet.size)
