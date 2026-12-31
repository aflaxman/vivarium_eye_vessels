"""mean_table.py NAME ... : numbers of the layout read on the means of two scans of an eye (repeats_mean.py, all_stats.py -> /dev/shm/d/fit/mean_NAME.npz) beside those of the five saved pairs, with the spread of these."""
import sys
import numpy as np
F = lambda n: np.load(f"/dev/shm/d/fit/mean_{n}.npz", allow_pickle=True); r = F("saved"); names = [str(n) for n in r["names"]]; V = {n: F(n) for n in sys.argv[1:]}; print(f"{'':34s}{'saved':>9s}{'spread':>9s}" + "".join(f"{n:>9s}" for n in V))
rows = [n for n in names if n.startswith("stars ") or n.startswith("shape ")]; far = []
for n in rows:
    i = names.index(n); s = r["v"][:, i]; m, sd = np.nanmean(s), np.nanstd(s, ddof=1); o = [np.nanmean(v["v"][:, v["names"].tolist().index(n)]) for v in V.values()]; far.append((n, m, sd, o))
for n, m, sd, o in far:
    if n.startswith("stars ") or any(k in n for k in ("dens", "ends", "knots", "piece", "tree", "loop", "along", "turn", "onward", "beside", "gather", "power", "width", "beads", "bright", "wide", "hole")): print(f"{n:34s}{m:9.3f}{sd:9.3f}" + "".join(f"{x:9.3f}" + ("*" if abs(x - m) > 1.5 * sd else " ") for x in o))
