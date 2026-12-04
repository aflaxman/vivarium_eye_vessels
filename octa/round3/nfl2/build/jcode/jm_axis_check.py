import numpy as np, grow, layers as L, nfl as NF, jm_bed as B
from beds import PARAMS
rng = np.random.default_rng(5)
for seed in (6001, 6004):
    state, _ = grow.grown(seed); eye = L.eye_traits(seed, state["anat"]); m = NF.Model(eye, PARAMS["nfl"])
    x, y = rng.uniform(-3, 6, 20000), rng.uniform(-3, 3, 20000)
    ux, uy = m.fibre(x, y); vx, vy = B.fibre_axis(x, y, np.asarray(eye["disc"], float))
    print(seed, "largest difference of the fibre axis, builder's Model.fibre against the judge's writing of 2.1:", float(np.abs(ux - vx).max()), float(np.abs(uy - vy).max()))
