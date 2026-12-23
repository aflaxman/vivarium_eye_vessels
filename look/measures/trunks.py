"""How a larger vessel runs and how even its width is: vessels at least 30 um wide in the picture, their two walls at half height along
normals to an evened axis (steps of 5 um); of the axis the stray by length of wave (um rms of what lies between two Gaussians: 25 to 60, 60 to 150,
150 to 400 um), of the width the same (um rms), and the slope of each wall.   python trunks.py NAME=PIC ..."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import skeletonize
from by_rim import centre
from curl import ordered
from uneven import at_the_tissue, grey, reference
Z = 3
UM = 10 / Z


def bands(v, step=5.0):
    """What a course v (samples every ``step`` um) has between Gaussians of these full waves."""
    s = lambda wave: nd.gaussian_filter1d(v, wave / (2 * np.pi) / step, axis=0, mode="nearest")
    g = [s(w) for w in (25.0, 60.0, 150.0, 400.0)]
    return [g[k] - g[k + 1] for k in range(3)]


def trunks(path, least=250.0):
    p = at_the_tissue(grey(path), reference).astype(float)
    out = nd.zoom(nd.binary_dilation(centre(p), iterations=2).astype(float), Z, order=0) > 0.5
    q = nd.zoom(p, Z, order=3)
    soft = nd.gaussian_filter(q, 1.0 * Z)
    wide = nd.binary_opening(soft > 150, structure=np.ones((3, 3)), iterations=int(0.9 * Z))
    line = skeletonize(nd.binary_closing(wide, iterations=2)); line &= ~out
    n = nd.convolve(line.astype(int), np.ones((3, 3), int)) - 1
    lab, k = nd.label(line & ~nd.binary_dilation(line & (n >= 3), iterations=5), np.ones((3, 3)))
    A, W, long = [[], [], []], [[], [], []], 0.0
    for i, box in enumerate(nd.find_objects(lab), 1):
        pix = np.argwhere(lab[box] == i)
        if len(pix) * UM < least:
            continue
        c = ordered(pix)
        if c is None:
            continue
        c = (c + (box[0].start, box[1].start)).astype(float)
        c = nd.gaussian_filter1d(c, 60 / 2.355 / UM, axis=0, mode="nearest")
        at = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))] * UM
        if at[-1] < least:
            continue
        g = np.arange(0, at[-1], 5.0); f = np.stack([np.interp(g, at, c[:, a]) for a in (0, 1)], 1)
        t = np.gradient(f, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9; m = np.stack([-t[:, 1], t[:, 0]], 1)
        r = np.arange(-60, 60.1, 1.0) / UM
        prof = nd.map_coordinates(q, [(f[:, :1] + r * m[:, :1]), (f[:, 1:] + r * m[:, 1:])], order=1, mode="nearest")
        half = 128.0; mid = len(r) // 2; left, right = np.full(len(f), np.nan), np.full(len(f), np.nan)
        for j, v in enumerate(prof):
            lo = mid + np.argmax(v[mid - 8 : mid + 9]) - 8
            a = lo
            while a > 0 and v[a] > half:
                a -= 1
            b = lo
            while b < len(v) - 1 and v[b] > half:
                b += 1
            if 0 < a and b < len(v) - 1 and b > a + 3:
                left[j] = a + (half - v[a]) / (v[a + 1] - v[a] + 1e-9); right[j] = b - 1 + (v[b - 1] - half) / (v[b - 1] - v[b] + 1e-9)
        w = right - left; ax = 0.5 * (right + left)
        ok = np.isfinite(w) & (np.abs(w - np.nanmedian(w)) < 14)
        if ok.mean() < 0.75 or np.nanmedian(w) < 24:
            continue
        idx = np.arange(len(w)); w, ax = np.interp(idx, idx[ok], w[ok]), np.interp(idx, idx[ok], ax[ok])
        # the axis in the plane, less its own evened course
        xy = f * UM + ((ax - mid)[:, None]) * m
        for b, v in enumerate(bands(xy)):
            e = np.abs((v * m).sum(1))[4:-4]; A[b].append(e)
        for b, v in enumerate(bands(w)):
            W[b].append(np.abs(v)[4:-4])
        long += at[-1]
    R = lambda q: float(np.sqrt(np.mean(np.concatenate(q) ** 2))) if q else np.nan
    return [R(a) for a in A], [R(a) for a in W], long / 1000


if __name__ == "__main__":
    print(f"{'':12s} axis strays (um): waves 25-60  60-150  150-400 | width changes: 25-60  60-150  150-400 | mm of vessel")
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); a, w, long = trunks(path)
        print(f"{n:12s} {a[0]:28.2f} {a[1]:7.2f} {a[2]:8.2f} | {w[0]:20.2f} {w[1]:7.2f} {w[2]:8.2f} | {long:6.1f}")
