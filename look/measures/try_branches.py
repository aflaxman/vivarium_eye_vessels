"""The branches of the package's trial copy on a base network: time and counts, and a drawing."""
import sys
import time

import numpy as np
from PIL import Image, ImageDraw

SRC, BASE, OUT = sys.argv[1:4]
sys.path.insert(0, SRC)
from vivarium_eye_vessels.retina import branches, interchange, tissue  # noqa: E402

nodes, seg, meta, grid = interchange.load(BASE)
half = meta["field"]["side"] / 2 + meta["field"]["margin"] - 1e-6
tree = np.isin(seg["role"].to_numpy(), interchange.TREE_ROLES) & (2000 * seg["radius"].to_numpy() >= 15.0)
a, b = seg["b"].to_numpy()[tree], seg["a"].to_numpy()[tree]  # a: away from the root
ids, inverse = np.unique(np.concatenate([a, b]), return_inverse=True)
a, b = inverse[: len(a)], inverse[len(a):]
radius, kind = np.zeros(len(ids)), np.zeros(len(ids), dtype=int)
for one in (b, a):
    radius[one], kind[one] = seg["radius"].to_numpy()[tree], seg["kind"].to_numpy()[tree]
x, y = nodes["x"].to_numpy()[ids], nodes["y"].to_numpy()[ids]
outline = np.asarray(meta["avascular_zone"]["outline_mm"], dtype=float)
began = time.time()
made = branches.grow(tissue.seed_key(int(meta["seed"])), x, y, radius, kind, a, b,
                     lambda u, v: (np.abs(u) < half - 0.02) & (np.abs(v) < half - 0.02), (-half, half, -half, half), 0.0072, None, outline)
print(f"{time.time() - began:.1f} s", made.record, "mm per mm2", round(len(made.x) * 0.008 / (4 * half**2), 2),
      "lumens um", np.round(1000 * np.quantile(made.lumen, (0.1, 0.5, 0.9, 0.99)), 1))
px, s = 1400, 1400 / (2 * 1.5)
im = Image.new("RGB", (px, px), (12, 12, 14))
pen = ImageDraw.Draw(im)
at = lambda u, v: (px / 2 + s * u, px / 2 - s * v)
for k in range(len(a)):
    pen.line([at(x[a[k]], y[a[k]]), at(x[b[k]], y[b[k]])], fill=(255, 90, 90) if kind[a[k]] == 1 else (90, 130, 255), width=max(2, int(round(2 * radius[a[k]] * s))))
for k in range(len(made.x)):
    m = made.parent[k]
    p = (made.x[m], made.y[m]) if m >= 0 else (made.port_x[made.tree[k]], made.port_y[made.tree[k]])
    colour = (255, 200, 90) if made.arriving[k] else ((230, 150, 150) if made.vtype[k] == 1 else (150, 180, 235))
    pen.line([at(*p), at(made.x[k], made.y[k])], fill=colour, width=max(1, int(round(made.lumen[k] * s))))
pen.line([at(*p) for p in made.rim] + [at(*made.rim[0])], fill=(240, 230, 80), width=2)
im.save(OUT)
