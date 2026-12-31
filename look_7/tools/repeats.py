"""repeats.py OUT.npz A_PATTERN:B_PATTERN[,A:B ...] ... : what of a deep picture comes back in a second scan of the same eye. Each argument NAME=UP1|DEEP1|UP2|DEEP2;... (files) is one kind of pairs.
A pair is laid on each other (rotation and shift by the superficial and deep pictures, then a smooth field of local shifts), and the share of the power that repeats is read by wavelength: coherence = |mean A B*| / sqrt(mean |A|^2 mean |B|^2) over windows of 64 pixels outside the dark middle."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

load = lambda p: np.asarray(Image.open(p).convert("L"), float)


def prepared(a, lo=1.0, hi=8.0):
    a = a.copy(); a[[0, -1]] = np.median(a); a[:, [0, -1]] = np.median(a); a = np.log1p(a / max(np.median(a), 4)); b = ndimage.gaussian_filter(a, lo) - ndimage.gaussian_filter(a, hi); return b / np.sqrt(ndimage.gaussian_filter(b * b, 15) + .1 * (b * b).mean())


def warped(a, dy, dx, order=3):
    y, x = np.mgrid[:a.shape[0], :a.shape[1]]; return ndimage.map_coordinates(a, [y + dy, x + dx], order=order, mode="constant", cval=np.nan if order <= 1 else 0.0)


def whole(a, b):
    """Rotation (degrees) and shift that lay b on a: greatest cross-correlation."""
    n = a.shape[0]; w = np.outer(np.hanning(n), np.hanning(n)); fa = np.fft.fft2(a * w); best = (-9, 0, 0, 0)
    for deg in np.arange(-8, 8.01, .5):
        r = ndimage.rotate(b, deg, reshape=False, order=1, mode="constant"); c = np.fft.ifft2(np.conj(fa) * np.fft.fft2(r * w)).real / np.sqrt((np.abs(fa) ** 2).sum() * (np.abs(np.fft.fft2(r * w)) ** 2).sum()) * n * n
        k = np.unravel_index(np.argmax(c), c.shape); s = [(q + n // 2) % n - n // 2 for q in k]
        if c[k] > best[0]: best = (c[k], deg, *s)
    return best


def field(a, b, dy, dx, half=20, step=10, reach=5):
    """One round of local shifts: for windows of 2 half + 1 pixels the shift (within reach) with the greatest correlation between a and b (already warped by dy, dx), as a smooth field that is added."""
    n = a[0].shape[0]; bw = [warped(q, dy, dx) for q in b]; at = np.arange(half, n - half, step); Y, X, W = (np.full((len(at), len(at)), np.nan) for _ in range(3)); g = np.exp(-.5 * (np.arange(-half, half + 1) / (half / 2)) ** 2); g = np.outer(g, g)
    shifts = [(p, q) for p in range(-reach, reach + 1) for q in range(-reach, reach + 1)]; score = np.zeros((len(shifts), n, n))
    ker = np.exp(-.5 * (np.arange(-half, half + 1) / (half / 2)) ** 2); ker /= ker.sum(); sm = lambda z: ndimage.convolve1d(ndimage.convolve1d(z, ker, axis=0, mode="constant"), ker, axis=1, mode="constant")
    for A, B in zip(a, bw):
        va = sm(A * A)
        for i, (p, q) in enumerate(shifts):
            S = np.roll(B, (-p, -q), (0, 1)); score[i] += sm(A * S) / np.sqrt(va * sm(S * S) + 1e-9)
    side = 2 * reach + 1
    for i, y in enumerate(at):
        for j, x in enumerate(at):
            c = score[:, y, x].reshape(side, side); k = np.unravel_index(np.argmax(c), c.shape)
            if min(k) == 0 or max(k) == side - 1: continue
            p, q = k; sub = lambda m, o, z: .5 * (m - z) / (m - 2 * o + z) if (m - 2 * o + z) < 0 else 0.0
            Y[i, j] = p - reach + sub(c[p - 1, q], c[p, q], c[p + 1, q]); X[i, j] = q - reach + sub(c[p, q - 1], c[p, q], c[p, q + 1]); W[i, j] = c[p, q] / len(a)
    ok = np.isfinite(Y); W = np.where(ok, np.maximum(W, 0) ** 2, 0)
    med = lambda Z: ndimage.generic_filter(np.where(ok, Z, np.nan), np.nanmedian, size=5, mode="nearest")
    my, mx = med(Y), med(X); good = ok & (np.hypot(Y - my, X - mx) < 1.0); w = W * good
    grid = lambda Z: ndimage.gaussian_filter(np.where(good, Z, 0) * w, 1.0, mode="nearest") / (ndimage.gaussian_filter(w, 1.0, mode="nearest") + 1e-6)
    yy, xx = np.mgrid[:n, :n]; up = lambda Z: ndimage.map_coordinates(Z, [(yy - half) / step, (xx - half) / step], order=1, mode="nearest"); return dy + up(grid(Y)), dx + up(grid(X)), float(good.mean()), float(np.nanmean(np.where(good, np.sqrt(W), np.nan)))


def registered(up1, deep1, up2, deep2):
    a = [prepared(up1), prepared(deep1)]; b = [prepared(up2), prepared(deep2)]; c, deg, sy, sx = whole(a[0] + a[1], b[0] + b[1]); n = up1.shape[0]; y, x = np.mgrid[:n, :n]; m = (n - 1) / 2
    t = np.deg2rad(deg); # ndimage.rotate(b, deg): out[y, x] = b at R(t) (y - m, x - m) + m
    Yr, Xr = y + sy - m, x + sx - m; Y = np.cos(t) * Yr - np.sin(t) * Xr + m; X = np.sin(t) * Yr + np.cos(t) * Xr + m
    dy, dx = Y - y, X - x; c0 = np.nanmean(a[0] * warped(b[0], dy, dx))
    cands = []
    for sgn in (1, -1):
        t = np.deg2rad(sgn * deg); Y = np.cos(t) * Yr - np.sin(t) * Xr + m; X = np.sin(t) * Yr + np.cos(t) * Xr + m; cands.append((float((a[0] * warped(b[0], Y - y, X - x)).mean()), Y - y, X - x))
    c1, dy, dx = max(cands, key=lambda z: z[0]); said = []
    for k in range(5):
        dy, dx, good, s = field(a, b, dy, dx, half=(24, 20, 16, 14, 14)[k], reach=(6, 4, 3, 2, 2)[k]); said.append((round(good, 2), round(s, 2)))
    inside = (y + dy > 2) & (y + dy < n - 3) & (x + dx > 2) & (x + dx < n - 3) & (y > 1) & (y < n - 2) & (x > 1) & (x < n - 2)
    return dy, dx, inside, (round(float(c), 3), float(deg), int(sy), int(sx), said)


def coherence(a, b, use, size=48, step=12):
    """Cross spectrum over windows that lie in `use`: by wavelength bands."""
    n = a.shape[0]; w = np.outer(np.hanning(size), np.hanning(size)); pa = pb = 0.0; ab = 0j; k = 0
    for y in range(0, n - size + 1, step):
        for x in range(0, n - size + 1, step):
            if use[y:y + size, x:x + size].mean() < .97: continue
            p, q = a[y:y + size, x:x + size], b[y:y + size, x:x + size]; p, q = (p - p.mean()) / max(p.mean(), 1), (q - q.mean()) / max(q.mean(), 1); A, B = np.fft.fft2(p * w), np.fft.fft2(q * w); pa = pa + np.abs(A) ** 2; pb = pb + np.abs(B) ** 2; ab = ab + A * np.conj(B); k += 1
    f = np.fft.fftfreq(size); r = np.hypot(*np.meshgrid(f, f)); edges = [.02, .04, .06, .08, .10, .12, .14, .16, .18, .20, .23, .26, .30, .35, .40, .5]; out = []
    if k == 0: return np.full((len(edges) - 1, 3), np.nan), 0
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (r >= lo) & (r < hi); out.append((ab[m].sum().real / np.sqrt(pa[m].sum() * pb[m].sum()), pa[m].mean() / k, pb[m].mean() / k))
    return np.array(out), k


def middle(d, sigma=6):
    """The dark middle: the connected dark place next the centre of the smoothed deep picture, grown by 10 pixels."""
    s = ndimage.gaussian_filter(d, sigma); lab, _ = ndimage.label(s < .5 * np.median(s)); n = d.shape[0]; y, x = np.mgrid[:n, :n]; near = np.hypot(y - n / 2, x - n / 2) < 45; ids = np.unique(lab[near & (lab > 0)]); return ndimage.binary_dilation(np.isin(lab, ids[ids > 0]), iterations=8) if len(ids) else np.zeros(d.shape, bool)


def main():
    from multiprocessing import Pool
    out = sys.argv[1]; res = {}
    for arg in sys.argv[2:]:
        name, files = arg.split("=", 1); jobs = [p.split("|") for p in files.split(";") if p]
        with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool: got = pool.map(one, jobs, chunksize=1)
        res[name] = np.array([g[0] for g in got]); print(name)
        for j, g in zip(jobs, got): print("  ", os.path.basename(j[0]), os.path.basename(j[2]), g[1], "windows", g[2], flush=True)
    np.savez(out, **res); edges = np.array([.02, .04, .06, .08, .10, .12, .14, .16, .18, .20, .23, .26, .30, .35, .40, .5]); mid = (edges[1:] + edges[:-1]) / 2
    print("wavelength um ", *[f"{10 / m:5.0f}" for m in mid])
    for q, what in ((0, "superficial"), (1, "deep")):
        for name, r in res.items(): c = r[:, q, :, 0]; print(f"{what:12s}{name:10s}", *[f"{v:5.2f}" for v in np.nanmedian(c, 0)]); print(f"{'':12s}{'least':10s}", *[f"{v:5.2f}" for v in np.nanmin(c, 0)]); print(f"{'':12s}{'most':10s}", *[f"{v:5.2f}" for v in np.nanmax(c, 0)])


def one(job):
    u1, d1, u2, d2 = map(load, job); dy, dx, inside, said = registered(u1, d1, u2, d2); r = []
    use = inside & ~middle(d1)
    for p, q in ((u1, u2), (d1, d2)): c, k = coherence(p, warped(q, dy, dx, 5), use); r.append(c)
    return np.array(r), said, k


if __name__ == "__main__": main()
