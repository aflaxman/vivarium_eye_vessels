"""The deep picture under and beside the larger superficial vessels of the same scan: mean grey of the deep picture (over that beyond 200 um) by the distance from the middle line of a vessel
that is at least 35 um wide in the superficial picture, outside 0.9 mm of the centre.  python lanes.py NAME=SUPERFICIAL:DEEP ..."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port"]
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.morphology import skeletonize
from uneven import at_the_tissue, grey, reference
E = (0, 15, 30, 45, 60, 90, 130, 200, 400)


def axis(path, least=35):
    p = at_the_tissue(grey(path), reference).astype(float); q = nd.zoom(p, 3, order=3); soft = nd.gaussian_filter(q, 2.4); wide = nd.binary_opening(soft > 128, structure=np.ones((3, 3)), iterations=2); lab, k = nd.label(wide); size = nd.sum(wide, lab, np.arange(1, k + 1)); wide = np.isin(lab, 1 + np.flatnonzero(size > 300))
    far = 2 * nd.distance_transform_edt(nd.binary_closing(soft > 128, iterations=1)) * 10 / 3; line = skeletonize(wide) & (far >= least); m = np.zeros((300, 300), bool); i, j = np.nonzero(line); m[np.minimum(i // 3, 299), np.minimum(j // 3, 299)] = True; return m


if __name__ == "__main__":
    print(f"{'um from the axis':16s}" + " ".join(f"{a}-{b}".rjust(8) for a, b in zip(E[:-1], E[1:])))
    for g in sys.argv[1:]:
        n, two = g.split("=", 1); a, b = two.split(":"); d = np.asarray(Image.open(b).convert("L").resize((300, 300), Image.LANCZOS), float); m = axis(a); far = 10 * nd.distance_transform_edt(~m); yy, xx = np.mgrid[:300, :300]; ok = (np.hypot(yy - 150, xx - 150) > 90) & ~((yy < 45) & (xx < 45)); v = [d[ok & (far >= p) & (far < q)].mean() for p, q in zip(E[:-1], E[1:])]
        print(f"{n:16s}" + " ".join(f"{x / v[-1]:8.2f}" for x in v), f"   {m.sum()} px of axis")
