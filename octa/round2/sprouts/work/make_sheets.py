"""The line-drawing sheet of one eye and the sheet of the rounds of looking."""
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work")
import renderlib as RL
import drawlib as D
R = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/"
nodes, seg, meta, layers = RL.load(R + "networks/eye6001_3mm_fovea")
names = ((1, "superficial bed"), (2, "intermediate bed"), (3, "deep bed"))
top = D.row([D.label(D.draw_bed(nodes, seg, (b,), (0.0, 0.0), 3.0, 1300, trees=True, colour=True), f"eye 6001, {n} with the drawn trees, 3 mm (red arterial, blue venous, yellow ring, green inner border)") for b, n in names])
mid = D.row([D.label(D.draw_bed(nodes, seg, (b,), (0.0, 0.0), 1.0, 1300, trees=True, colour=True), f"{n}, 1 mm at the fovea") for b, n in names])
low = D.row([D.label(D.draw_bed(nodes, seg, (b,), (1.0, 0.0), 1.0, 1300, trees=True, colour=True), f"{n}, 1 mm centred 1 mm nasal of the fovea") for b, n in names])
D.column([top, mid, low]).save(R + "sheets/eye6001_each_bed_as_lines.png")
rounds = (("r0", "1 first field: crumpled lines"), ("r2", "2 axis from two smooth fields; ring by rays"), ("r3", "3 fusion at once; crossings get a junction"),
          ("r5", "4 density tied to wanted length"), ("r6", "5 sprouts leave the plane; wide rim axis"), ("cur", "6 loop drawn on the edge (dropped)"),
          ("r7", "7 tip at the edge branches both ways"), ("r8", "8 deeper beds join the bed above"), ("final", "9 final: longer, smoother, combed"))
rows = []
for part, word in ((0, "superficial bed with trees"), (2, "deep bed")):
    tiles = []
    for tag, text in rounds:
        with Image.open(R + f"work/look/zoom_6001_{tag}.png") as im:
            w = (im.width - 12) // 3
            tile = im.crop((part * (w + 6), 0, part * (w + 6) + w, im.height)).resize((560, 560), Image.LANCZOS)
        tiles.append(D.label(tile, f"{text}", 13))
    rows.append(D.label(D.row(tiles), f"{word}, 1 mm at the fovea of eye 6001, after each round of looking", 15))
D.column(rows).save(R + "sheets/rounds_of_looking.png")
print("saved")
