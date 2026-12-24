"""asked_of_a_field.py EYE X Y SIDE [...]: what is asked of the two deeper beds where their lines may stand, in what a field saves and in its built box:
the share of the cells of 5 um with less than 3 mm per mm^2, and with less than the distance between lines can give."""

import sys

import numpy as np
from common import built, clock, plan_of

from vivarium_eye_vessels.retina import capillaries

words = sys.argv[1:]
for k in range(0, len(words), 4):
    seed, x, y, side = int(words[k]), *(float(word) for word in words[k + 1 : k + 4])
    plan = plan_of(seed)
    build = built(seed, (x, y), side, plan=plan, until="_side_trees_of_the_box")
    of_box, p = build.fields, build.params
    print(clock(), f"eye {seed}, {side} mm at ({x}, {y}), near the fovea {of_box.near_fovea}")
    for name, box in (("saved", build.saved), ("built", of_box.padded_box)):
        x0, x1, y0, y1 = box
        at_x, at_y = np.meshgrid(np.arange(x0, x1, 0.005) + 0.0025, np.arange(y0, y1, 0.005) + 0.0025)
        for bed in (2, 3):
            edge, off = capillaries._edge_of_the_lines(build, bed), capillaries._off_the_disc(build)
            may = off(at_x, at_y)
            outside = np.full(at_x.shape, np.inf) if edge is None else edge(at_x, at_y)
            may &= outside > 0
            asked = of_box.length(bed, at_x, at_y)
            rule = capillaries._line_rule(p, bed)
            most = rule.amount / rule.between[1]
            low = may & (asked < p["least_length"])
            print(
                f"  {name} bed {bed}: a line may stand on {may.mean():.3f}; asked there {np.percentile(asked[may], [0, 1, 5, 25, 50]).round(1)}; under 3 on "
                f"{low.sum() / may.sum():.5f} ({low.sum()} cells, outside the edge by {outside[low].max(initial=0):.3f} mm at the most); under {most:.1f}, where the "
                f"lines lie {rule.between[1]} mm apart, on {(may & (asked < most)).sum() / may.sum():.4f} (outside the edge by "
                f"{np.percentile(outside[may & (asked < most)], [50, 99]).round(3) if (may & (asked < most)).any() else '-'})",
                flush=True,
            )
