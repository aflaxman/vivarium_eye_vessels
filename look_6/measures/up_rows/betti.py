"""Pieces and closed holes of the bright part of the fine net at many heights, for each mm2: python betti.py KIND=PIC ..."""
import sys
sys.path[:0] = ["SCRATCH/agents/up_rows/scripts"]
from larger import *
LEVELS = (0.12, 0.18, 0.24, 0.30, 0.36, 0.42, 0.48, 0.54, 0.60, 0.68)


def of_picture(raw):
    p, big, r, way, s = larger(raw); m, _, _ = middle_of(at_the_tissue(raw, REF).astype(float)); m = nd.zoom(m.astype(float), s.shape[0] / m.shape[0], order=1) > 0.5
    soft = nd.gaussian_filter(big, 1.0); field = (nd.distance_transform_edt(~s) * UM > 35) & (nd.distance_transform_edt(~m) * UM > 40); area = field.sum() * UM**2 / 1e6; b0, b1, longest = [], [], []
    for t in LEVELS:
        on = (soft > t); lab, n = nd.label(on & field, np.ones((3, 3))); size = np.bincount(lab.ravel())[1:]; size = size[size >= 6]; b0.append(len(size) / area)
        off = ~on & field; l2, k = nd.label(off); touch = np.unique(l2[nd.binary_dilation(~field) & off]); sz = np.bincount(l2.ravel()); ok = sz >= 4; ok[0] = False; ok[touch] = False; b1.append(ok.sum() / area); longest.append(float((size.astype(float) ** 2).sum() / max(size.sum(), 1)) * UM**2 / 1e3)
    return [*b0, *b1, *longest]


if __name__ == "__main__":
    kinds = {}
    for g in sys.argv[1:]:
        n, f = g.split("=", 1); kinds.setdefault(n.split("_")[0], []).append(of_picture(G(f)))
    for name, a in (("pieces a mm2", 0), ("holes a mm2", 10), ("mean piece 1000 um2", 20)):
        print(name, LEVELS)
        for k, v in kinds.items(): v = np.array(v); print(f"  {k:6s}" + " ".join(f"{q:7.1f}" for q in v.mean(0)[a : a + 10]) + ("   sd " + " ".join(f"{q:5.1f}" for q in v.std(0, ddof=1)[a : a + 10]) if k == "pr" else ""))
