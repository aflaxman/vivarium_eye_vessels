"""Look at single rows: the photographed rows that move most under the strict bound (unchanged table against the
variant's, rows matched by site and type), with their neighbours along the vessel.  vinspect.py SEED VARIANT [N]"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "code"))
import vmeasure as m  # noqa: E402

seed, variant = int(sys.argv[1]), sys.argv[2]
top = int(sys.argv[3]) if len(sys.argv) > 3 else 6
u, x = m.Eye(seed, "U"), m.Eye(seed, variant)


def by_site(e):
    rows = np.flatnonzero((e.site >= 0) & (e.parent >= 0))
    return {(int(e.vtype[r]), int(e.site[r])): int(r) for r in rows}


mu, mx = by_site(u), by_site(x)
found = []
for kind in (1, 2):
    t, tx = u.trees[kind], x.trees[kind]
    for site in np.flatnonzero(t["attached"] & (t["par"] >= 0) & (t["flow"] >= m.PHOTO) & (u.r_site < m.REACH)).tolist():
        ru, rx = mu.get((kind, site)), mx.get((kind, site))
        if ru is None or rx is None:
            continue
        found.append((float(np.hypot(*(u.xy[ru] - x.xy[rx]))), kind, site, ru, rx))
found.sort(reverse=True)
print(f"eye {seed}, {variant}: {len(found)} rows of held channels; moved > 50 um: {sum(f[0] > 0.05 for f in found)}; > 100 um: {sum(f[0] > 0.1 for f in found)}")
for move, kind, site, ru, rx in found[:top]:
    t, tx = u.trees[kind], x.trees[kind]
    print(f" {'artery' if kind == 1 else 'vein  '} site {site:5d} at r {u.r_site[site]:.2f} mm of the tissue; row U ({u.xy[ru][0]:+.3f},{u.xy[ru][1]:+.3f}) lumen {2000 * u.radius[ru]:.1f} flow(table) {u.nflow[ru]:.3f} flow(state) {t['flow'][site]:.3f}"
          f" | {variant} ({x.xy[rx][0]:+.3f},{x.xy[rx][1]:+.3f}) lumen {2000 * x.radius[rx]:.1f} flow(table) {x.nflow[rx]:.3f} flow(state) {tx['flow'][site]:.3f} | moved {1000 * move:.0f} um;"
          f" site lies at ({u.pts[site][0]:+.3f},{u.pts[site][1]:+.3f}); row off its site: U {1000 * np.hypot(*(u.xy[ru] - u.pts[site])):.0f} um, {variant} {1000 * np.hypot(*(x.xy[rx] - x.pts[site])):.0f} um;"
          f" same parent in the state: {t['par'][site] == tx['par'][site]}")
# how far do the rows of the held channels lie from their own tissue site, in the unchanged eye and in the variant?
for e, name in ((u, "U"), (x, variant)):
    off = []
    for kind in (1, 2):
        t = u.trees[kind]
        mm = by_site(e)
        for site in np.flatnonzero(t["attached"] & (t["par"] >= 0) & (t["flow"] >= m.PHOTO) & (u.r_site < m.REACH)).tolist():
            r = mm.get((kind, site))
            if r is not None:
                off.append(1000 * float(np.hypot(*(e.xy[r] - e.pts[site]))))
    off = np.array(off)
    print(f" rows of held channels off their own site, {name}: median {np.median(off):.0f} um, 90th {np.percentile(off, 90):.0f}, most {off.max():.0f}; over 100 um: {(off > 100).sum()}")
