"""Which step empties the holes of each bed (0.15 mm cells)."""
import sys
import numpy as np
from beds import Field, BED_CODE, MESH, RING
from grow_eye import grown

G = sys.argv[1]
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 2001
state, table = grown(seed, G + "/cache")
f = Field(state, table, seed, (0.0, 0.0), 3.0)
f.trees()
for bed in ("svp", "icp", "dcp"):
    f.plexus_of(bed)
for sheet in range(2):
    f.radial_capillaries(sheet)
f.wire()
xy, depth = f.g.nodes()
f.remodel()
e, alive, why = f.e, f.alive, f.why
a, b = e["a"], e["b"]
mid = 0.5 * (xy[a] + xy[b])
length = np.hypot(*(xy[a] - xy[b]).T)
cell, n = 0.15, 20
def grid(mask):
    i = np.floor((mid[mask, 0] + 1.5) / cell).astype(int)
    j = np.floor((mid[mask, 1] + 1.5) / cell).astype(int)
    ok = (i >= 0) & (i < n) & (j >= 0) & (j < n)
    out = np.zeros((n, n))
    np.add.at(out, (i[ok], j[ok]), length[mask][ok])
    return out / cell**2
gx, gy = np.meshgrid(-1.5 + cell * (np.arange(n) + 0.5), -1.5 + cell * (np.arange(n) + 0.5), indexing="ij")
for name in ("svp", "icp", "dcp"):
    m = (e["bed"] == BED_CODE[name]) & np.isin(e["role"], (MESH, RING))
    tot = length[m].sum()
    print(name, "primitive length %.0f mm; removed by remodelling %.1f %%, unperfused %.1f %%, blind %.1f %%" % (
        tot, 100 * length[m & (why == 1)].sum() / tot, 100 * length[m & (why == 2)].sum() / tot, 100 * length[m & (why == 3)].sum() / tot))
    target = f.target(name, np.column_stack([gx.ravel(), gy.ravel()])).reshape(n, n)
    before, after = grid(m), grid(m & alive)
    parts = [grid(m & (why == k)) for k in (1, 2, 3)]
    outside = target > 5
    ratio = after / np.maximum(target, 1e-9)
    print("  cells (0.15 mm) kept/target: 5th %.2f, 25th %.2f, median %.2f; below 0.5: %d of %d" % (
        *np.percentile(ratio[outside], (5, 25, 50)), (ratio[outside] < 0.5).sum(), outside.sum()))
    low = np.argwhere(outside & (ratio < 0.5))
    for i, j in low[:14]:
        print("   (%.2f, %.2f): target %.1f primitive %.1f kept %.1f | remodelled %.1f unperfused %.1f blind %.1f" % (
            gx[i, j], gy[i, j], target[i, j], before[i, j], after[i, j], parts[0][i, j], parts[1][i, j], parts[2][i, j]))
