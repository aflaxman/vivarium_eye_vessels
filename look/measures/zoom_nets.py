"""My own view: squares of 1 mm of prints above and of ours below, greys of one print, 6 times enlarged.

    python zoom_nets.py OUT.png real:NAME:x,y ... -- NAME=PICTURE:x,y ...
"""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from PIL import Image, ImageDraw
from uneven import at_the_tissue, grey, reference, PICTURES
out, rest = sys.argv[1], sys.argv[2:]
k = rest.index("--")
rows = []
for part, real in ((rest[:k], True), (rest[k + 1 :], False)):
    row = []
    for g in part:
        if real:
            _, n, at = g.split(":"); raw = grey(str(PICTURES[n][0]))
        else:
            n, tail = g.split("=", 1); path, at = tail.rsplit(":", 1); raw = grey(path)
        x, y = (int(v) for v in at.split(","))
        p = at_the_tissue(raw, reference)[y : y + 100, x : x + 100]
        row.append((n + " " + at, Image.fromarray(p).resize((620, 620), Image.BICUBIC)))
    rows.append(row)
W = max(len(r) for r in rows)
sheet = Image.new("L", (W * 628, len(rows) * 644), 70); pen = ImageDraw.Draw(sheet)
for i, row in enumerate(rows):
    for j, (n, im) in enumerate(row):
        sheet.paste(im, (j * 628, i * 644)); pen.text((j * 628 + 5, i * 644 + 624), n, fill=240)
sheet.save(out); print(out, sheet.size)
