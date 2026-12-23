"""The new numbers of pictures in one table: python quick.py NAME=PIC ..."""
import sys, warnings
sys.path[:0] = ["."]
warnings.filterwarnings("ignore")
import numpy as np
from holes import holes
from strand_spread import strands
from streams import streams
from barbs import read as barbs
from scatter8 import scatter, targets8, load, GROUPS
names, mean, sd = targets8()
rows = {}
for g in sys.argv[1:]:
    n, path = g.split("=", 1)
    o, k, e, s = holes(path)
    size, m, sds, joints, long = strands(path); ok = size >= 35; w = size[ok]
    mu = np.average(m[ok], weights=w); b = np.sqrt(np.average((m[ok] - mu) ** 2, weights=w)) / mu; a = np.sqrt(np.average(sds[ok] ** 2, weights=w)) / mu
    st = streams(path)[11.0]; al = barbs(path)[1]
    z = (scatter(load(path))[0] - mean) / sd
    rows[n] = [k, s, b, a, joints, long, st[2], st[4], al[1], al[3], o[0][3], o[1][3], o[1][6], *(np.sqrt(np.mean(np.clip(z[q], -8, 8) ** 2)) for q in GROUPS.values())]
head = ["cells", "solid", "between", "along", "joints", "mm/mm2", "str p50", "str p90", "alike120", "alike315", "holes22", "rim22", "rimdark%", *GROUPS]
print(f"{'':10s}" + "".join(f"{n[-9:]:>10s}" for n in rows))
for i, h in enumerate(head):
    print(f"{h:10s}" + "".join(f"{v[i]:10.3f}" if abs(v[i]) < 10 else f"{v[i]:10.0f}" for v in rows.values()))
