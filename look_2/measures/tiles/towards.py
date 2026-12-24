"""How wide the larger vessels are by their distance from the edge of the dark centre: length of vessel (mm per mm2) wider than 25, 35 and 45 um at half height, and
the 90th percentile of width, in rings of 0 to 0.15, 0.3, 0.5, 0.8, 1.2 mm.   python towards.py NAME=PIC ..."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import skeletonize
from by_rim import centre
from uneven import at_the_tissue, grey, reference
Z = 3; UM = 10 / Z
R = (0.0, 0.15, 0.30, 0.50, 0.80, 1.20)


def towards(path):
    p = at_the_tissue(grey(path), reference).astype(float); m = centre(p)
    off = nd.zoom(nd.distance_transform_edt(~m) * 0.01, Z, order=1)
    q = nd.zoom(p, Z, order=3); soft = nd.gaussian_filter(q, 0.8 * Z)
    wide = nd.binary_opening(soft > 128, structure=np.ones((3, 3)), iterations=int(0.62 * Z))
    lab, k = nd.label(wide); size = nd.sum(wide, lab, np.arange(1, k + 1)); wide = np.isin(lab, 1 + np.flatnonzero(size > 100 * Z))
    far = 2 * nd.distance_transform_edt(nd.binary_closing(soft > 128, iterations=1)) * UM
    line = skeletonize(wide); rows = []
    for a, b in zip(R[:-1], R[1:]):
        ring = (off > a) & (off <= b); area = ring.sum() * (UM / 1000) ** 2; w = far[line & ring]
        rows.append([(w > c).sum() * UM * 1.12 / 1000 / area for c in (25, 35, 45)] + [np.percentile(w[w > 25], 90) if (w > 25).sum() > 10 else np.nan])
    return np.array(rows)


if __name__ == "__main__":
    print(f"{'':10s}" + "".join(f"| {a:.2f}-{b:.2f} mm: >25 >35 >45  p90 " for a, b in zip(R[:-1], R[1:])))
    keep = {}
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); t = towards(path); keep.setdefault("real" if not n.startswith("e") else "sim", []).append(t)
        print(f"{n:10s}" + "".join(f"|         {r[0]:5.2f} {r[1]:4.2f} {r[2]:4.2f} {r[3]:4.0f} " for r in t))
    for k, v in keep.items():
        t = np.nanmean(v, axis=0); print(f"{k:10s}" + "".join(f"|         {r[0]:5.2f} {r[1]:4.2f} {r[2]:4.2f} {r[3]:4.0f} " for r in t))
