"""How the grain of a dark middle hangs together: python worms.py [shown] NAME=PICTURE ...
In the inner part of the middle (beyond 150 um from the first vessels; for superficial pictures 60 um: option in=60), above the 50th, 65th and 80th percentile of its greys (ties broken by the smoothed picture): connected places a mm2, their mean size weighted by size (px), and the length of thread (skeleton px) a mm2 of the largest tenth.  And the greys: quantiles 50 65 80 90 97 over the mean."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as nd
from deep_signs import G, UM, as_shown, middle


def worms(p, inner=150, m=None):
    m = middle(p) if m is None else m; core = nd.distance_transform_edt(m) * UM > inner; big = nd.zoom(p, 3, order=3); c3 = nd.zoom(core.astype(float), 3, order=0) > 0.5; h, w = np.minimum(big.shape, c3.shape); big, c3 = big[:h, :w], c3[:h, :w]; area = c3.sum() * (UM / 3) ** 2 / 1e6; out = []
    for q in (50, 65, 80):
        t = np.percentile(big[c3], q); hot = (big > max(t, 0.5)) & c3; lab, n = nd.label(hot); size = np.bincount(lab.ravel())[1:].astype(float) / 9.0; size = size[size > 0.3]; out += [len(size) / area, float((size**2).sum() / size.sum())]
    g = p[core]; return out + [float(v) for v in np.percentile(g, (50, 65, 80, 90, 97)) / g.mean()] + [float(g.mean())]


if __name__ == "__main__":
    shown = "shown" in sys.argv; inner = next((int(a[3:]) for a in sys.argv if a.startswith("in=")), 150); kinds = {}
    for g in sys.argv[1:]:
        if "=" not in g or g.startswith("in="):
            continue
        n, path = g.split("=", 1); p = G(path); v = worms(as_shown(p) if shown else p, inner); kinds.setdefault(n.split("_")[0], []).append(v); print(f"{n:16s}", np.array2string(np.array(v), precision=2, suppress_small=True, max_line_width=180))
    for k, v in kinds.items():
        print("MEAN", k, np.array2string(np.mean(v, 0), precision=2, suppress_small=True, max_line_width=180)); print("  sd", k, np.array2string(np.std(v, 0, ddof=1) if len(v) > 1 else np.zeros(len(v[0])), precision=2, suppress_small=True, max_line_width=180))
