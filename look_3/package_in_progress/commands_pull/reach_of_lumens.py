"""reach_of_lumens.py: how far inside the smaller of two boxes the lumens of the planted tissue are others, by lumen_along."""
import numpy as np
import test_retina_lines as T

np.seterr(all="raise")
for along in (0.0, 0.03, 0.06, 0.15):
    rule = T.numbers(lumen_sd=0.2, lumen_along=along, lumen_tie=0.7)
    beds = [T.bed_of_the_tissue(rule=rule, box=box) for box in ((-0.8, 2.4) * 2, (-1.6, 3.2) * 2)]
    held = []
    for bed in beds:
        x, y = 0.5 * (bed.x[bed.a] + bed.x[bed.b]), 0.5 * (bed.y[bed.a] + bed.y[bed.b])
        held.append(dict(zip(zip(x.tolist(), y.tolist()), bed.radius.tolist())))
    small, large = held
    depth = lambda q: min(q[0] + 0.8, 2.4 - q[0], q[1] + 0.8, 2.4 - q[1])
    alone = [depth(q) for q in small if q not in large]
    other = [depth(q) for q in small if q in large and small[q] != large[q]]
    print(along, "pieces", len(small), "that are not in the larger box: as deep as", round(max(alone, default=0), 3), "; with another lumen", len(other), "as deep as", round(max(other, default=0), 3))
