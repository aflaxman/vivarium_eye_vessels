"""With which other values of way_lumen the planted tissue has another bed, for several shares of the calm."""
import numpy as np
import test_retina_lines as T
from vivarium_eye_vessels.retina import lines

np.seterr(all="raise")
tiles = ((0.0, 0.8, 0.0, 0.8), (0.0, 0.8, 0.8, 1.6))
below = lambda x, y: x > 0.4
for calm in (0.0, 0.3, 0.5, 0.7):
    of = {**T.THE_NUMBERS_OF_THE_TESTS, "left_out": 0.2, "edge_calm": calm}
    bed = lambda **c: [T.digest(T.bed_of_the_tissue(rule=lines.Rule(**{**of, **c}), box=box, can_dive=below)) for box in tiles]
    before = bed()
    print(calm, {w: [a != b for a, b in zip(bed(way_lumen=w), before)] for w in (2.4, 2.6, 3.0, 4.0)}, {m: [a != b for a, b in zip(bed(edge_calm_mm=m), before)] for m in (0.2,)}, flush=True)
