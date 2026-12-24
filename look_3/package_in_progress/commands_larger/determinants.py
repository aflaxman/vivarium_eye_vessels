"""How the determinant of the map of the eddies comes out by differences, for the greatest turns and several lattices: what a test can ask."""
import math

import numpy as np
import test_retina_drawn_table as T
from common import eye

from vivarium_eye_vessels.retina.layers import Layers

state, nodes = eye(12)
of_eye, anat = Layers.of_state(state), nodes.attrs["anat"]
draws = np.random.default_rng(10)
x, y = draws.uniform(-4.0, 4.0, (2, 20_000))
for mm, every in ((0.6, 0.4), (0.6, 0.6), (0.6, 0.8), (0.5, 0.8), (0.42, 0.9)):
    turns = T.meander_of(of_eye, anat, meander_um=0.0, eddy=1.5, eddy_mm=mm, eddy_every=every, eddy_within=4.0)
    e = turns.eddies
    near = (np.hypot(np.subtract.outer(x, e[:, 0]), np.subtract.outer(y, e[:, 1])) < 2.0 * e[:, 3]).sum(axis=1)
    to = np.stack(turns.moved(x, y))
    back = T.meander_of(of_eye, anat, meander_um=0.0)
    back.eddies = e[::-1] * (1.0, 1.0, -1.0, 1.0)
    was = np.stack(back.moved(*to))
    line = [f"mm {mm} every {every}: {len(e)} eddies, near {near.mean():.1f} at most {near.max()}, back to {np.abs(was - [x, y]).max():.1e}"]
    for half in (1e-5, 1e-6, 1e-7):
        by_x, by_y = ((np.stack(turns.moved(x + a, y + b)) - np.stack(turns.moved(x - a, y - b))) / (2 * half) for a, b in ((half, 0.0), (0.0, half)))
        d = by_x[0] * by_y[1] - by_x[1] * by_y[0]
        size = np.maximum(np.hypot(*by_x), np.hypot(*by_y))
        line.append(f"  half {half:.0e}: stretch median {np.median(size):.1f} most {size.max():.0f}; det off by, median {np.median(np.abs(d - 1)):.1e} 99.9% {np.quantile(np.abs(d - 1), 0.999):.1e} most {np.abs(d - 1).max():.1e}")
    print("\n".join(line), flush=True)
    for spacing in (0.001, 0.0002):
        for corner_x, corner_y in ((0.8, 0.5), (-1.6, -0.2), (-0.3, -1.9)):
            side = spacing * np.arange(400)
            at = np.stack(turns.moved(*(v.ravel() for v in np.meshgrid(corner_x + side, corner_y + side)))).reshape(2, 400, 400)
            here, right, above, across = (at[:, i:i + 399, j:j + 399] for i, j in ((0, 0), (0, 1), (1, 0), (1, 1)))
            areas = [(b - a)[0] * (c - a)[1] - (b - a)[1] * (c - a)[0] for a, b, c in ((here, right, above), (across, above, right))]
            print("   ", spacing, corner_x, corner_y, "least", min(a.min() for a in areas) / spacing**2, "turned over", sum(int((a <= 0).sum()) for a in areas), "sum", sum(a.sum() for a in areas) / (2.0 * (399 * spacing) ** 2), flush=True)
