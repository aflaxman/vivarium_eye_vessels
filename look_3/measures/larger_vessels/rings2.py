"""Closed rings of larger vessels: python rings.py KIND=PIC ...   For rising thresholds of the answer of a vessel filter: rings that lie whole in the picture, their mean area, the length of vessel (mm a mm2), its pieces and its free ends a mm"""
import sys
sys.path[:0] = ["/dev/shm/look2"]
from larger import *
T = (0.07, 0.085, 0.10, 0.115, 0.13, 0.15, 0.17)


def of_picture(raw):
    p = at_the_tissue(raw, REF).astype(float) / 255.0; big, r, way = response(p); m, _, _ = middle_of(p * 255.0); m = nd.zoom(m.astype(float), r.shape[0] / m.shape[0], order=1) > 0.5; out = []
    for t in T:
        s = pruned(skeletonize(apply_hysteresis_threshold(r, t, max(1.3 * t, 0.16))), 100.0); s2 = nd.binary_dilation(s, iterations=1); off, n = nd.label(~s2); edge = np.unique(np.r_[off[0], off[-1], off[:, 0], off[:, -1]]); size = np.bincount(off.ravel()).astype(float) * UM**2 / 1e6; ok = np.ones(n + 1, bool); ok[0] = False; ok[edge] = False; ok &= size > 0.004; mid = np.unique(off[m]); 
        hold = [k for k in np.flatnonzero(ok) if (m & (off == k)).sum() < 0.5 * m.sum()]
        long = s.sum() * UM * 1.12 / 1000.0; nb = nd.convolve(s.astype(int), np.ones((3, 3), int), mode="constant") * s - s; ends = s & (nb == 1); ends[:12] = ends[-12:] = ends[:, :12] = ends[:, -12:] = False
        out += [len(hold), float(np.sum(size[hold])), long / 9.0, ends.sum() / long]
    return out


if __name__ == "__main__":
    kinds = {}
    for g in sys.argv[1:]:
        n, f = g.split("=", 1); kinds.setdefault(n.split("_")[0], []).append(of_picture(G(f)))
    print("threshold      " + "".join(f"{q:7.2f}" for q in T))
    for name, a in (("rings", 0), ("mm2 in them", 1), ("mm a mm2", 2), ("ends a mm", 3)):
        for k, v in kinds.items():
            v = np.array(v).reshape(len(v), len(T), 4); print(f"{name:11s}{k:4s}" + "".join(f"{q:7.2f}" for q in v.mean(0)[:, a]) + ("    sd" + "".join(f"{q:6.2f}" for q in v.std(0, ddof=1)[:, a]) if k == "pr" else ""))
