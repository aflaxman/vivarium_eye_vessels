"""Form of the grain: python worms2.py NAME=PICTURE ...   above the 70th and 85th percentile of the inner dark middle: length over width of the places (by size), their thread length (skeleton) a mm2, mean width (area over thread), share of the thread in places longer than 40 um; and the ratio of the second derivative across to along the crest (ridge-likeness: mean of 1 - |l2/l1| at the crests, l1 the stronger curvature)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as nd
from skimage.measure import regionprops
from skimage.morphology import skeletonize
from deep_signs import G, UM, middle


def form(p, inner=150, m=None):
    m = middle(p) if m is None else m; core = nd.distance_transform_edt(m) * UM > inner; big = nd.zoom(p, 4, order=3); c = nd.zoom(core.astype(float), 4, order=0) > 0.5; h, w = np.minimum(big.shape, c.shape); big, c = big[:h, :w], c[:h, :w]; um = UM / 4; area = c.sum() * um**2 / 1e6; out = []
    for q in (70, 85):
        hot = (big > np.percentile(big[c], q)) & c; lab, n = nd.label(hot); props = [r for r in regionprops(lab) if r.area * um**2 > 60]; a = np.array([r.area for r in props], float); asp = np.array([r.axis_major_length / max(r.axis_minor_length, 1) for r in props]); long = np.array([r.axis_major_length * um for r in props]); sk = skeletonize(hot).sum() * um * 1.12; out += [float((asp * a).sum() / a.sum()), sk / 1000 / area, float(hot.sum() * um**2 / sk), float(a[long > 40].sum() / a.sum())]
    s = nd.gaussian_filter(big, 2.0); yy, xx, xy = nd.gaussian_filter(big, 3.0, order=(2, 0)), nd.gaussian_filter(big, 3.0, order=(0, 2)), nd.gaussian_filter(big, 3.0, order=(1, 1)); d = np.sqrt((yy - xx) ** 2 / 4 + xy**2); l1, l2 = (yy + xx) / 2 - d, (yy + xx) / 2 + d; crest = c & (s > np.percentile(s[c], 85)) & (l1 < 0); out.append(float(np.mean(np.clip(l2[crest] / l1[crest], -1, 1))))
    return out


if __name__ == "__main__":
    kinds = {}; print("70th: length/width, thread mm/mm2, width um, share in long places | 85th: the same | roundness of crests (1 dot, 0 ridge)")
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); v = form(G(path)); kinds.setdefault(n.split("_")[0], []).append(v); print(f"{n:16s}", np.array2string(np.array(v), precision=3, suppress_small=True, max_line_width=180))
    for k, v in kinds.items():
        print("MEAN", f"{k:8s}", np.array2string(np.mean(v, 0), precision=3, suppress_small=True, max_line_width=180)); print("  sd", f"{k:8s}", np.array2string(np.std(v, 0, ddof=1), precision=3, suppress_small=True, max_line_width=180))
