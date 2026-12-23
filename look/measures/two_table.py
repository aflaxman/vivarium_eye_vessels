import sys, numpy as np
sys.path.insert(0, ".")
from scatter8 import scatter, targets8, load, PICTURES, PRINTS
names, mean, sd = targets8()
cols = {}
for n in PRINTS: cols[n] = scatter(load(str(PICTURES[n][0])), PICTURES[n][1])[0]
for g in sys.argv[1:]:
    n, path = g.split("=", 1); cols[n] = scatter(load(path))[0]
print(f"{'':26s}{'mean':>8s}{'sd':>7s} " + "".join(f"{n[-8:]:>9s}" for n in cols))
for k, name in enumerate(names):
    print(f"{name:26s}{mean[k]:8.3f}{sd[k]:7.3f} " + "".join(f"{v[k] - mean[k]:+9.3f}" for v in cols.values()))
