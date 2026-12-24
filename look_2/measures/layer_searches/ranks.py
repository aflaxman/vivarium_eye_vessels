"""Few bright long vessels over many dim ones? Greys brought to one distribution (greys2, reference Terheyden et al. deep); outside 0.75 mm of the middle. For four heights of the picture smoothed
by 0.8 px: mm of middle line per mm2 above the height, the share of it in connected pieces of 0.15 mm and more and of 0.3 mm and more; and the ratio of the brightness of a line to that of its neighbour lines.
python ranks.py NAME=PICTURE ..."""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles")
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.morphology import skeletonize
import greys2
CUT = (45, 75, 105, 140); G = lambda p: np.asarray(Image.open(p).convert("L")); REF = G("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/controls_deep/terheyden.png")


def ranks(p):
    away, greys2.AWAY = greys2.AWAY, 75
    try:
        q = greys2.at_the_tissue(np.asarray(p, np.uint8), REF).astype(float)
    finally:
        greys2.AWAY = away
    n = q.shape[0]; yy, xx = np.mgrid[:n, :n]; ok = (np.hypot(yy - n / 2, xx - n / 2) > 75) & ~((yy < 45) & (xx < 45)); area = ok.sum() * 1e-4; s = nd.gaussian_filter(q, 0.8); out = []
    for c in CUT:
        line = skeletonize(s > c) & ok; lab, k = nd.label(line, np.ones((3, 3))); size = nd.sum(line, lab, np.arange(1, k + 1)) * 0.0112 if k else np.zeros(1); tot = max(size.sum(), 1e-9); out += [float(tot / area), float(size[size >= 0.15].sum() / tot), float(size[size >= 0.3].sum() / tot)]
    # crests: how much brighter a crest is than the mean of the crests within 80 um of it
    crest = skeletonize(s > 30) & ok; v = np.where(crest, s, 0.0); w = nd.uniform_filter(crest.astype(float), 17); m = nd.uniform_filter(v, 17) / np.maximum(w, 1e-6); r = np.log(np.maximum(s[crest], 1) / np.maximum(m[crest], 1)); long = nd.uniform_filter1d
    return out + [float(r.std()), float(np.percentile(r, 95)), float(np.std(np.log(np.maximum(nd.gaussian_filter(np.where(ok, q, 0.0), 12)[ok & (nd.gaussian_filter(ok.astype(float), 12) > 0.9)], 1.0))))]


if __name__ == "__main__":
    print(f"{'':16s}" + " ".join(f"over {c}: mm, .15, .3".rjust(22) for c in CUT) + "  | crest over its neighbours sd, 95th | patchiness")
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); v = ranks(G(path)); print(f"{n:16s}" + " ".join(f"{v[3 * i]:9.2f} {v[3 * i + 1]:5.2f} {v[3 * i + 2]:5.2f} " for i in range(4)) + f" | {v[12]:.3f} {v[13]:.3f} | {v[14]:.3f}")
