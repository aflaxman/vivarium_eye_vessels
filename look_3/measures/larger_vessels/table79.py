"""The rows of the table in docs/validation.md, 7.9: python table79.py KIND=PIC ...  (kind pr: published)  lowest, highest and middle of every kind"""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/dev/shm/look2", "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from outline import G
import threads5, neighbours2, long_lines, betti
from voids import voids
from pointing import share
from course5 import course
from core import core
from forks import forks_of
from larger import larger
from wander import wander


def rows(raw):
    t = threads5.threads(raw); nb = np.array(neighbours2.fine(raw)).reshape(-1, 3); l = long_lines.of_picture(raw); v = voids(raw); b = betti.of_picture(raw); c = course(raw); w = wander(raw); k = core(raw); s = larger(raw)[4]; f = forks_of(s)
    d = [q[0] for q in f] if len(f) and np.ndim(f[0]) else [np.nan]
    return {"followed, um": 100 * t[9], "brightness 80 um along": t[5], "parallel 30-34": nb[4, 1], "parallel 46-50": nb[8, 1], "steep 30-34": nb[4, 2], "long line 99 %": l[8], "empty 27 um a mm2": v[2], "empty 35 um a mm2": v[4], "closed holes a mm2": b[13], "pointing": share(raw), "beside": c[2], "white axis": k[4], "axis 26-36": k[1], "row to row um": 10 * w["across_px"][0], "turn at a branch": float(np.nanmedian(d))}


if __name__ == "__main__":
    kinds = {}
    for g in sys.argv[1:]: n, f = g.split("=", 1); kinds.setdefault(n.split("_")[0], []).append(rows(G(f)))
    names = list(next(iter(kinds.values()))[0]); print(f"{'':26s}" + "".join(f"{k + ' (' + str(len(v)) + ')':>30s}" for k, v in kinds.items()))
    for r in names: print(f"{r:26s}" + "".join(f"{np.nanmin([q[r] for q in v]):10.3f}{np.nanmax([q[r] for q in v]):10.3f}{np.nanmedian([q[r] for q in v]):10.3f}" for v in kinds.values()))
