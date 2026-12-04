"""The wide rows near the fovea (30 um and more in the unchanged table, site within 1.5 mm) whose lumen changes
most under a variant, and those that cross 40 um.   vwide.py SEED VARIANT"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "code"))
import vmeasure as m  # noqa: E402

seed, variant = int(sys.argv[1]), sys.argv[2]
u, x = m.Eye(seed, "U"), m.Eye(seed, variant)


def by_site(e):
    rows = np.flatnonzero((e.site >= 0) & (e.parent >= 0))
    return {(int(e.vtype[r]), int(e.site[r])): int(r) for r in rows}


mu, mx = by_site(u), by_site(x)
found = []
for (kind, site), ru in mu.items():
    lu = 2000.0 * u.radius[ru]
    if lu < 30.0 or u.r_site[site] >= 1.5 or (kind, site) not in mx:
        continue
    rx = mx[(kind, site)]
    lx = 2000.0 * x.radius[rx]
    found.append((abs(lx / lu - 1.0), kind, site, lu, lx, ru, rx))
found.sort(reverse=True)
print(f"eye {seed} {variant}: {len(found)} wide rows near the fovea; crossed 40 um upwards: {sum(f[3] < 40 <= f[4] for f in found)}")
for change, kind, site, lu, lx, ru, rx in found[:4] + [f for f in found[4:] if f[3] < 40 <= f[4]]:
    t, tx = u.trees[kind], x.trees[kind]
    dist = float(np.hypot(*u.xy[ru]))
    print(f" {'artery' if kind == 1 else 'vein'} site {site}: lumen {lu:.2f} -> {lx:.2f} um ({100 * (lx / lu - 1):+.1f} %), node {dist:.2f} mm from the fovea; flow in the table {u.nflow[ru]:.4f} -> {x.nflow[rx]:.4f}; flow of the channel {t['flow'][site]:.4f} -> {tx['flow'][site]:.4f}; same parent {t['par'][site] == tx['par'][site]}")
