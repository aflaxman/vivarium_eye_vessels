"""Forty eyes: vessels of the network that cross the lines 60 um inside the border of the 3 mm field, by lumen, beside what calibre.py counts in their pictures."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port"]
import numpy as np, pandas as pd
from calibre import calibre
L = (13, 15, 17, 19, 21, 25)
nets, pics = [], []
for e in range(101, 141, 2):
    p = f"/dev/shm/forty/set/networks/e{e:05d}_ffovea_p6"; nd = pd.read_parquet(p + "_nodes.parquet"); sg = pd.read_parquet(p + "_segments.parquet")
    if e == 101:
        print(list(nd.columns), list(sg.columns))
    x, y = nd["x"].to_numpy(), nd["y"].to_numpy(); x = x - 0.0; a, b = sg["a"].to_numpy(), sg["b"].to_numpy(); d = 2000 * sg["radius"].to_numpy(); row = []
    for u, v, s in ((y, x, 1.44), (y, x, -1.44), (x, y, -1.44), (x, y, 1.44)):
        c = ((u[a] - s) * (u[b] - s) < 0); t = (s - u[a][c]) / (u[b][c] - u[a][c]); z = v[a][c] + t * (v[b][c] - v[a][c]); ok = np.abs(z) <= 1.5; row.append([int(np.sum(d[c][ok] >= q)) for q in L])
    nets.append(row); pics.append(calibre(f"/dev/shm/forty/nominal/e{e:05d}.png")[2])
nets, pics = np.array(nets), np.array(pics); m = nets.mean(0)
for j, q in enumerate(L):
    print(f"network, lumen from {q} um: top {m[0, j]:.1f} bottom {m[1, j]:.1f} left {m[2, j]:.1f} right {m[3, j]:.1f}   up+down {m[:2, j].sum():.1f} sides {m[2:, j].sum():.1f}")
q = pics.mean(0); print(f"pictures (from 30 um): top {q[0]:.1f} bottom {q[1]:.1f} left {q[2]:.1f} right {q[3]:.1f}   up+down {q[:2].sum():.1f} sides {q[2:].sum():.1f}")
