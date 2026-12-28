"""Widths of the traced larger vessels in pictures: python st_width.py NAME=PICTURE ...
Width at a pixel of the trace: twice the median distance to where the picture falls below 0.55 (of white) over 60 um along. Printed: quartiles of the width by distance from the fovea (0.4-0.9, 0.9-1.5 mm), and for pieces between joints or ends of 0.25 mm or more the change of width along (um/mm, towards the fovea negative = thinner), and how often it stays within 15 %."""
import sys
sys.path.insert(0, "SCRATCH/agents/up_rows/scripts")
from larger import *


def widths(raw):
    p, big, r, way, s = larger(raw); m, _, _ = middle_of(at_the_tissue(raw, REF).astype(float)); m = nd.zoom(m.astype(float), s.shape[0] / m.shape[0], order=1) > 0.5; cy, cx = nd.center_of_mass(m)
    fine = nd.zoom(nd.gaussian_filter(p, 0.5), 5, order=3); d = nd.distance_transform_edt(fine > 0.55) * 2.0; wide = 2 * nd.zoom(nd.maximum_filter(d, 9), s.shape[0] / d.shape[0], order=1)
    nb = nd.convolve(s.astype(int), np.ones((3, 3), int), mode="constant") * s - s; joint = nd.binary_dilation(s & (nb >= 3), np.ones((3, 3)), iterations=3); lab, n = nd.label(s & ~joint, np.ones((3, 3))); out = []; w_at, r_at = [], []
    for k in range(1, n + 1):
        ys, xs = np.nonzero(lab == k)
        if len(ys) * UM * 1.12 < 250: continue
        # order along the piece by its farthest ends
        c = np.column_stack([ys, xs]).astype(float); e = c[np.argmax(((c - c.mean(0)) ** 2).sum(1))]; o = [int(np.argmin(((c - e) ** 2).sum(1)))]; left = np.ones(len(c), bool); left[o[0]] = False
        while left.any():
            q = np.flatnonzero(left); dd = ((c[q] - c[o[-1]]) ** 2).sum(1); j = q[np.argmin(dd)]
            if dd.min() > 9: break
            o.append(int(j)); left[j] = False
        c = c[o]; w = nd.median_filter(wide[c[:, 0].astype(int), c[:, 1].astype(int)], 13, mode="nearest"); l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))]) * UM / 1000; f = np.hypot(c[:, 0] - cy, c[:, 1] - cx) * UM / 1000
        if l[-1] < 0.25: continue
        if f[-1] > f[0]: w, f, l = w[::-1], f[::-1], l[-1] - l[::-1]
        a = np.polyfit(l, w, 1); out.append([a[0], w.std() / w.mean(), w.mean(), l[-1], f.mean()]); w_at += w.tolist(); r_at += f.tolist()
    return np.array(out), np.array(w_at), np.array(r_at)


if __name__ == "__main__":
    kinds = {}; print("widths um (10 50 90 %) at 0.4-0.9 | 0.9-1.5 mm | pieces: mean slope towards the fovea, median |slope| um/mm, sd/mean along, long pieces")
    for a in sys.argv[1:]:
        n, f = a.split("=", 1); o, w, r = widths(G(f)); v = [*np.percentile(w[(r > .4) & (r < .9)], (10, 50, 90)), *np.percentile(w[(r > .9) & (r < 1.5)], (10, 50, 90)), np.average(o[:, 0], weights=o[:, 3]), np.median(np.abs(o[:, 0])), np.average(o[:, 1], weights=o[:, 3]), len(o)]; kinds.setdefault(n.split("_")[0], []).append(v); print(f"{n:12s} " + " ".join(f"{q:7.2f}" for q in v))
    for k, v in kinds.items():
        print(f"MEAN {k:7s} " + " ".join(f"{q:7.2f}" for q in np.mean(v, 0))); print(f"sd   {k:7s} " + " ".join(f"{q:7.2f}" for q in np.std(v, 0, ddof=1)))
