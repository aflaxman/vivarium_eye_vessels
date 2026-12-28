"""from_the_words.py NAME=PICTURE ... : NOT the scripts of the table. The scripts of its rows 7 and 13 are in none of the folders; this is ONE version of each, written from the words of the table and of the package before it was run, with every open choice taken from a script that stands nearest. It was run once on the published pictures; it decides nothing unless it gives the printed numbers, and it was not changed afterwards.
Row 7 (printed 119 to 135 um): proto/look/measures/supply.py as it stands (greys at the tissue, held at 204, softened over 15 um; pieces of the thinned branches of 0.25 mm and more; the tissue 80 um and more outside the dark centre), with the two things that the words ask for otherwise: a branch is brighter than 1.75 times the mean of that tissue, not than a quantile, and the mean of the distance is given, not quantiles.
Row 13 (printed 24 to 40 degrees): the lean of tests/test_retina_engine.py (test_the_vessels_above_and_below_the_fovea_come_from_the_side_of_the_disc: direction as an angle that counts for both ends, what lies below the fovea turned over, 90 degrees less the mean) on the trace of larger.py, 0.5 to 1.45 mm from the centroid of the dark middle, where the height over the fovea is more than the way beside it; each half for itself, the mean of the two halves, to whichever side."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import skeletonize
from larger import G, REF, UM, at_the_tissue, larger, middle_of
from zone_of_belt import zone_of


def far_from_a_branch(raw):
    p = np.minimum(at_the_tissue(raw, REF).astype(float), 204.0); d = nd.distance_transform_edt(~zone_of(raw)); ok = d > 8; soft = nd.gaussian_filter(p, 1.5)
    sk = skeletonize((soft > 1.75 * p[ok].mean()) & (d > 4)); lab, n = nd.label(sk, np.ones((3, 3))); size = np.bincount(lab.ravel()); size[0] = 0; sk = size[lab] >= 25
    return float((nd.distance_transform_edt(~sk)[ok] * 10.0).mean())


def lean_from_the_upright(raw):
    p, big, r, way, s = larger(raw); m, _, _ = middle_of(at_the_tissue(raw, REF).astype(float)); m = nd.zoom(m.astype(float), s.shape[0] / m.shape[0], order=1) > 0.5; cy, cx = nd.center_of_mass(m); ys, xs = np.nonzero(s); y, x = (cy - ys) * UM, (xs - cx) * UM; out = np.hypot(x, y); t = -way[ys, xs]; halves = []
    for sign in (1, -1):  # above, below (turned over)
        k = (out > 500) & (out < 1450) & (np.abs(y) > np.abs(x)) & (np.sign(y) == sign); turn = 2 * np.arctan2(sign * np.sin(t[k]), np.cos(t[k])); mean = 0.5 * np.degrees(np.arctan2(np.sin(turn).sum(), np.cos(turn).sum())); halves.append(90.0 - mean % 180.0)
    return halves


if __name__ == "__main__":
    for a in sys.argv[1:]:
        n, f = a.split("=", 1); raw = G(f); h = lean_from_the_upright(raw); print(f"{n:12s} row 7: {far_from_a_branch(raw):6.1f} um   row 13: above {h[0]:+6.1f}, below {h[1]:+6.1f}, mean of the two {np.mean(h):+6.1f} degrees (+ to the right)", flush=True)
