"""row_18_by_the_cut.py : how far row 18 (displacement of a row against its neighbours) hangs on the cut by which an export becomes a print. The exports of the nine pictures are printed again (tools/print3.py: up to half a pixel off every side, at random) with the seed that was used (eye * 2) and with 20 others, in memory alone, and measured. Only that measure is run."""
import sys
sys.path[:0] = ["SCRATCH/agents/up_rows/scripts", "SCRATCH/tools"]
import numpy as np
from PIL import Image
from print3 import as_print3
from wander import wander
um = lambda a: 10 * wander(a)["across_px"][0]; N = "/dev/shm/d/out/N9/pk_%d"; low, high = [], []
R = []
for e in (355, 357, 369, 377, 382, 384, 387, 393, 399):
    x = np.asarray(Image.open(N % e + ".export.png")); p = np.asarray(Image.open(N % e + ".png")); same = as_print3(x, 2 * e); v = [um(as_print3(x, 100000 + 1000 * k + e)) for k in range(20)]; R.append([um(p)] + v)
    print(e, "export", x.shape, "| printed again as it was: same picture", bool((same == p).all()), "| as it lies", round(um(p), 3), "| 20 other cuts: %.3f to %.3f, mean %.3f" % (min(v), max(v), np.mean(v)), flush=True)
R = np.array(R); print("highest of the nine: as it lies %.2f; with other cuts %.2f to %.2f; lowest %.2f; %.2f to %.2f" % (R[:, 0].max(), R[:, 1:].max(0).min(), R[:, 1:].max(0).max(), R[:, 0].min(), R[:, 1:].min(0).min(), R[:, 1:].min(0).max()))
