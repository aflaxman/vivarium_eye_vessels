"""From which sides the larger vessels come: where they cut the border of the field, and how their length lies by quarter and by direction to the fovea.
For every picture: cuts of 30 um and wider on the four sides, share of the two opposite sides that have most; share of the length of vessels of 25 um and wider, 0.5 to 1.4 mm from
the centre, in the upper and lower quarters (more of the two pairs of opposite quarters), and the spread of the length over twelve sectors (sd over mean).  python sides.py NAME=PIC ..."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import skeletonize
from by_rim import centre
from calibre import calibre
from uneven import at_the_tissue, grey, reference
Z = 3; UM = 10 / Z


def sides(path):
    p = at_the_tissue(grey(path), reference).astype(float); dark = centre(p)
    y0, x0 = np.argwhere(dark).mean(0)
    q = nd.zoom(p, Z, order=3); soft = nd.gaussian_filter(q, 0.8 * Z)
    wide = nd.binary_opening(soft > 128, structure=np.ones((3, 3)), iterations=int(0.62 * Z))
    lab, k = nd.label(wide); size = nd.sum(wide, lab, np.arange(1, k + 1)); wide = np.isin(lab, 1 + np.flatnonzero(size > 100 * Z))
    far = 2 * nd.distance_transform_edt(nd.binary_closing(soft > 128, iterations=1)) * UM
    yy, xx = np.argwhere(skeletonize(wide) & (far >= 25)).T
    dy, dx = -(yy / Z - y0) * 0.01, (xx / Z - x0) * 0.01; r = np.hypot(dx, dy); ok = (r > 0.5) & (r < 1.4); a = np.arctan2(dy, dx)[ok]
    h = np.histogram(a, np.linspace(-np.pi, np.pi, 13))[0].astype(float)
    updown = np.mean(np.abs(np.sin(a)) > np.sqrt(0.5))
    # second harmonic of the length by angle: 0 for all sides alike, 1 for one line through the centre; and its axis (degrees)
    two = np.mean(np.exp(2j * a)); one = np.mean(np.exp(1j * a))
    return updown, h.std() / h.mean(), abs(two), np.degrees(np.angle(two)) / 2 % 180, abs(one)


if __name__ == "__main__":
    rows = []
    print(f"{'':12s} top bot left right  two sides | upper and lower quarters  spread of twelve  second harmonic  axis  first harmonic")
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); s, pair = calibre(path)[2:]; u, v, t, ax, o = sides(path); rows.append((pair, u, v, t, o))
        print(f"{n:12s} {s[0]:3d} {s[1]:3d} {s[2]:3d} {s[3]:3d}      {pair:.2f}   |  {u:.2f}                      {v:.2f}              {t:.2f}         {ax:4.0f}   {o:.2f}")
    rows = np.array(rows); print("mean        ", np.round(rows.mean(0), 2)); print("sd          ", np.round(rows.std(0, ddof=1), 2))
