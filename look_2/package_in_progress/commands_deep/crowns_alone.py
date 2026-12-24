"""crowns_alone.py OUT.png: crowns of made-up feet: what the docstring of the module promises, counted on 30 tissues of 40 feet;
a picture of one tissue; the seconds."""
import sys
import time

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import crowns, tissue

np.seterr(all="raise")
rule = crowns.Rule()
allowed = lambda x, y: np.hypot(x, y) > 0.5
total = dict(nodes=0, far=0.0, near_other=9.0, inside=0, cross=0, seconds=0.0, bare=0)
least = 9.0
for seed in range(30):
    rng = np.random.default_rng(seed)
    p = rng.uniform(-2, 2, (60, 2))
    p = p[np.hypot(*p.T) > 0.5][:40]
    names = tissue.hash_u64(tissue.seed_key(seed), tissue.STREAMS["crown"], np.arange(len(p)))
    t = time.time()
    c = crowns.grow(names, p[:, 0], p[:, 1], allowed, 0.0062, rule)
    total["seconds"] += time.time() - t
    q = np.column_stack([c.x, c.y])
    n = len(p)
    total["nodes"] += len(q) - n
    own = np.hypot(*(q - p[c.foot]).T)
    total["far"] = max(total["far"], own.max())
    total["inside"] += int((np.hypot(*q[n:].T) < 0.5 - 0.0071).sum())
    d, k = cKDTree(q).query(q[n:], k=40)
    other = np.where(c.foot[k] != c.foot[n:, None], d, 9.0).min()
    total["near_other"] = min(total["near_other"], other)
    hangs = np.flatnonzero(c.parent >= 0)
    total["bare"] += n - len(np.unique(c.foot[hangs]))
    a, b = q[hangs], q[c.parent[hangs]]
    pairs = cKDTree(0.5 * (a + b)).query_pairs(0.0101, output_type="ndarray")
    i, j = pairs.T
    share = (hangs[i] == c.parent[hangs[j]]) | (hangs[j] == c.parent[hangs[i]]) | (c.parent[hangs[i]] == c.parent[hangs[j]])
    i, j = i[~share], j[~share]
    side = lambda u, v, w: np.sign((v[:, 0] - u[:, 0]) * (w[:, 1] - u[:, 1]) - (v[:, 1] - u[:, 1]) * (w[:, 0] - u[:, 0]))
    hit = (side(a[i], b[i], a[j]) * side(a[i], b[i], b[j]) < 0) & (side(a[j], b[j], a[i]) * side(a[j], b[j], b[i]) < 0)
    total["cross"] += int(hit.sum())
    if seed == 0:
        L = Image.new("L", (1200, 1200), 0)
        D = ImageDraw.Draw(L)
        for h in hangs:
            u, v = q[h], q[c.parent[h]]
            D.line([(300 * (u[0] + 2), 300 * (2 - u[1])), (300 * (v[0] + 2), 300 * (2 - v[1]))], fill=255, width=max(1, int(round(c.lumen[h] * 390))))
        for f in p:
            D.ellipse([300 * (f[0] + 2) - 6, 300 * (2 - f[1]) - 6, 300 * (f[0] + 2) + 6, 300 * (2 - f[1]) + 6], outline=160)
        L.save(sys.argv[1])
print(total)
