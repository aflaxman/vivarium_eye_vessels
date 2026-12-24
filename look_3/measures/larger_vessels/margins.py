"""How dark the margin of every larger vessel is, vessel by vessel: python margins.py KIND=PIC ...  (mean brightness of the bands 5-15, 15-25, 25-40, 40-60 um beyond the wall over that of the net; its spread between stretches of 0.25 mm)"""
import sys
sys.path[:0] = ["/dev/shm/look2"]
from larger import *
BANDS = ((5, 15), (15, 25), (25, 40), (40, 60))


def of_picture(raw):
    p, big, r, way, s = larger(raw); m, _, _ = middle_of(at_the_tissue(raw, REF).astype(float)); m = nd.zoom(m.astype(float), s.shape[0] / m.shape[0], order=1) > 0.5; away = nd.distance_transform_edt(~m) * UM
    soft = nd.gaussian_filter(big, 1.0); body = (soft > 0.5 * nd.gaussian_filter(nd.maximum_filter(soft * s, 9), 2)) & nd.binary_dilation(s, iterations=8)
    lab, n = nd.label(body); keep = np.unique(lab[s]); body = np.isin(lab, keep[keep > 0]); body = nd.binary_opening(body, iterations=1) | nd.binary_dilation(s)
    dist, (iy, ix) = nd.distance_transform_edt(~body, return_indices=True); dist = dist * UM; near = nd.distance_transform_edt(~s, return_indices=True)[1]
    nb = nd.convolve(s.astype(int), np.ones((3, 3), int), mode="constant") * s - s; cut = s & ~nd.binary_dilation(s & (nb >= 3), np.ones((3, 3))); seg, n = nd.label(cut, np.ones((3, 3)))
    net = big[(dist > 60) & (away > 80)].mean(); whose = seg[near[0], near[1]]; field = (away > 80); field[:8] = field[-8:] = field[:, :8] = field[:, -8:] = False; rows = []
    width = nd.distance_transform_edt(body) * UM * 2
    for k in range(1, n + 1):
        on = seg == k; long = on.sum() * UM * 1.12
        if long < 180 or away[on].mean() < 120: continue
        mine = (whose == k) & field & ~body; v = []
        for a, b in BANDS: w = mine & (dist >= a) & (dist < b); v.append(big[w].mean() / net if w.sum() > 60 else np.nan)
        rows.append((long, float(np.median(width[on])), *v))
    R = np.array(rows); w = R[:, 0] / R[:, 0].sum(); mean = np.nansum(R[:, 2:] * w[:, None], 0); sd = np.sqrt(np.nansum((R[:, 2:] - mean) ** 2 * w[:, None], 0)); order = np.argsort(R[:, 3]); c = np.cumsum(w[order]); q = [float(R[order[np.searchsorted(c, t)], 3]) for t in (0.1, 0.25, 0.5, 0.75, 0.9)]
    return [len(R), *mean, *sd, *q, float(np.corrcoef(R[:, 1], R[:, 3])[0, 1])]


if __name__ == "__main__":
    kinds = {}; print(" " * 9 + " n | mean of the bands 5-15 15-25 25-40 40-60 | spread between stretches | 15-25 um: 10 25 50 75 90 % of length | with width")
    for g in sys.argv[1:]:
        n, f = g.split("=", 1); v = of_picture(G(f)); kinds.setdefault(n.split("_")[0], []).append(v); print(f"{n:9s}" + " ".join(f"{q:5.2f}" for q in v), flush=True)
    for k, v in kinds.items(): print(f"MEAN {k:4s}" + " ".join(f"{q:5.2f}" for q in np.mean(v, 0)))
