"""Where do the holes of the deep bed come from? Density of the deep bed on a 0.1 mm grid
before and after remodelling, and what removed the capillaries of the emptiest cells."""
import sys
import numpy as np
from beds import Field, BED_CODE, MESH, RING
from grow_eye import grown
import interchange as ix

G = sys.argv[1]
state, table = grown(2001, G + "/cache")
f = Field(state, table, 2001, (0.0, 0.0), 3.0)
f.trees()
for bed in ("svp", "icp", "dcp"):
    f.plexus_of(bed)
for sheet in range(2):
    f.radial_capillaries(sheet)
f.wire()
e0 = f.g.edges()
xy, depth = f.g.nodes()
f.remodel()
e, alive = f.e, f.alive
a, b = e["a"], e["b"]
mid = 0.5 * (xy[a] + xy[b])
length = np.hypot(*(xy[a] - xy[b]).T)
cell = 0.1
def grid(mask):
    i = np.floor((mid[mask, 0] + 1.5) / cell).astype(int)
    j = np.floor((mid[mask, 1] + 1.5) / cell).astype(int)
    ok = (i >= 0) & (i < 30) & (j >= 0) & (j < 30)
    out = np.zeros((30, 30))
    np.add.at(out, (i[ok], j[ok]), length[mask][ok])
    return out / cell**2
for name in ("svp", "icp", "dcp"):
    m = (e["bed"] == BED_CODE[name]) & np.isin(e["role"], (MESH, RING))
    before, after = grid(m), grid(m & alive)
    gx, gy = np.meshgrid(-1.5 + cell * (np.arange(30) + 0.5), -1.5 + cell * (np.arange(30) + 0.5), indexing="ij")
    target = f.target(name, np.column_stack([gx.ravel(), gy.ravel()])).reshape(30, 30)
    outside = target > 5
    print(name, "target mean %.1f, primitive %.1f, kept %.1f" % (target[outside].mean(), before[outside].mean(), after[outside].mean()))
    ratio = after[outside] / target[outside]
    print("  cells with kept/target below 0.5: %d of %d; below 0.3: %d; primitive/target below 0.7: %d" % (
        (ratio < 0.5).sum(), outside.sum(), (ratio < 0.3).sum(), (before[outside] / target[outside] < 0.7).sum()))
    low = np.argwhere(outside & (after / np.maximum(target, 1e-9) < 0.3))
    for i, j in low[:12]:
        print("   hole at (%.2f, %.2f): target %.1f primitive %.1f kept %.1f" % (gx[i, j], gy[i, j], target[i, j], before[i, j], after[i, j]))
np.savez(G + "/work/holes.npz", mid=mid, alive=alive, bed=e["bed"], role=e["role"], flow=np.nan_to_num(f.flow_local), xa=xy[a], xb=xy[b])
