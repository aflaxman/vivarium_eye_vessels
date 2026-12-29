import sys, time; sys.path[:0] = ["SCRATCH/mend/src"]
import numpy as np
from vivarium_eye_vessels.octa import acquire as a
for vol in (0, 1):
    for rule in ("chain", "beam"):
        t = time.time(); z = [a.speckle_normals(5, "speckle", vol, k, (304, 304), 0.7, 0.0, rule) for k in range(40)]; t = (time.time() - t) / 40
        z = np.array(z); ax = 2 if vol == 0 else 1; r = [np.mean(np.take(z, range(0, 304 - m), ax) * np.take(z, range(m, 304), ax)).round(3) for m in range(5)]; o = 3 - ax; q = [np.mean(np.take(z, range(0, 304 - m), o) * np.take(z, range(m, 304), o)).round(3) for m in range(3)]
        print(vol, rule, round(1000 * t, 2), "ms a cell", r, q, z[:, :, 0].std().round(3), z[:, 0].std().round(3), z.mean().round(4))
print(len(a._beam_weights(0.7)))
for bad in ((0.99995, "beam"), (0.5, "chains")):
    try: a.speckle_normals(5, "speckle", 0, 3, (8, 8), bad[0], 0.0, bad[1])
    except ValueError as e: print(e)
