"""rows_14_18_19.py published | nine : share of the places on a ridge from which it goes on for 200 um (beads.row, twelfth number), and the strongest and the eighth gathering place (star_ranks.row, first and eighth number), a line for each picture, then lowest, highest, mean.
How to run: OMP_NUM_THREADS=1 nice -n 5 /opt/vev/bin/python -B rows_14_18_19.py published"""
import sys, glob, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); which = sys.argv[1]; sys.argv = ["x"]
import numpy as np, warnings; warnings.filterwarnings("ignore")
import scatter, beads, star_ranks
from pictures import PAIRS
scatter.REF = beads.grey(beads.SPEC["greys"])
print("picture | goes on for 200 um | gathering places by rank 1 to 12 | mm2"); V = []
for k, (s, d) in PAIRS[which].items():
    a = beads.row(beads.g(d)); b = star_ranks.row(star_ranks.get(s), star_ranks.get(d)); V.append(np.r_[a[7:12], b[:12], b[-1]]); print(f"{k:12s}", " ".join(f"{x:.4f}" for x in V[-1][:5]), "|", " ".join(f"{x:.4f}" for x in V[-1][5:17]), "|", f"{V[-1][17]:.2f}", flush=True)
V = np.array(V)
for n, f in (("lowest", np.min), ("highest", np.max), ("mean", np.mean)):
    v = f(V, 0); print(f"{n:12s}", " ".join(f"{x:.4f}" for x in v[:5]), "|", " ".join(f"{x:.4f}" for x in v[5:17]), "|", f"{v[17]:.2f}")
