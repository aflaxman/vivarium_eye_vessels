"""battery.py FROM TO : statistics of the filters for the pictures FROM..TO of the first half -> feat_NN.npz"""
import sys, numpy as np
from common import *
from bank import *
from scipy import ndimage as ndi
from scipy.stats import skew, kurtosis
from skimage.measure import perimeter
from skimage.morphology import convex_hull_image


def cc(u, v, w):
    u, v = u[w], v[w]
    u = u - u.mean(); v = v - v.mean()
    return float((u * v).sum() / np.sqrt((u * u).sum() * (v * v).sum() + 1e-12))


def features(a):
    f = {}
    d = distance(a)
    n = a.shape[0]
    B = 12
    inner = np.zeros_like(d, bool); inner[B:-B, B:-B] = True
    w = inner & (d > 10)
    m = d < 0
    # outline of the middle
    f['middle_area'] = m.sum() * 1e-4
    f['middle_perim'] = perimeter(m) / (2 * np.sqrt(np.pi * m.sum()))
    f['middle_solid'] = m.sum() / convex_hull_image(m).sum()
    # greys
    v = a[w]
    for q in (25, 50, 75, 90, 95, 99, 99.9):
        f['grey_p%s_over_mean' % q] = np.percentile(v, q) / v.mean()
    f['grey_mean'] = v.mean(); f['grey_cv'] = v.std() / v.mean(); f['grey_skew'] = skew(v); f['grey_kurt'] = kurtosis(v)
    f['grey_zero'] = (v == 0).mean()
    R = respond(a)
    A = {k: np.abs(r) for k, r in R.items()}
    L = len(LAM)
    P = np.array([[np.mean(A[s, o][w] ** 2) for o in range(NO)] for s in range(L)])
    T = P[1:9].sum()
    for s in range(L):
        f['pow_%s' % LAM[s]] = np.log(P[s].sum() / T)
        for o in range(NO):
            f['powdir_%s_%d' % (LAM[s], o * 30)] = P[s, o] / P[s].sum()
        c2 = (P[s] * np.exp(2j * np.deg2rad(np.arange(NO) * 30))).sum() / P[s].sum()
        c4 = (P[s] * np.exp(4j * np.deg2rad(np.arange(NO) * 30))).sum() / P[s].sum()
        f['dirc2x_%s' % LAM[s]] = c2.real; f['dirc2y_%s' % LAM[s]] = c2.imag
        f['dirc4x_%s' % LAM[s]] = c4.real; f['dirc4y_%s' % LAM[s]] = c4.imag
    # the energy at each place, over all directions
    E = np.array([np.sqrt(sum(A[s, o] ** 2 for o in range(NO))) for s in range(L)])
    for s in range(L):
        e = E[s][w]
        f['ecv_%s' % LAM[s]] = e.std() / e.mean()
        f['eskew_%s' % LAM[s]] = skew(e)
        # how one-directional a place is
        z = sum(A[s, o] ** 2 * np.exp(2j * np.deg2rad(o * 30)) for o in range(NO)) / (E[s] ** 2 + 1e-9)
        f['oneway_%s' % LAM[s]] = float((np.abs(z) * E[s] ** 2)[w].sum() / (E[s] ** 2)[w].sum())
        # four-fold: crossings / corners
        z4 = sum(A[s, o] ** 2 * np.exp(4j * np.deg2rad(o * 30)) for o in range(NO)) / (E[s] ** 2 + 1e-9)
        # how clustered the energy is at bigger sizes
        g = E[s] ** 2
        ww = ndi.gaussian_filter(w.astype(float), 1)
        for S in (3, 6, 12, 25):
            num = ndi.gaussian_filter(g * w, S); den = ndi.gaussian_filter(w.astype(float), S)
            q = (num / np.maximum(den, 1e-3))[w & (den > 0.5)]
            f['patchy_%s_at%d' % (LAM[s], S)] = q.std() / q.mean()
        # band-passed grey: sum of the real parts
        b = sum(R[s, o].real for o in range(NO))
        f['bskew_%s' % LAM[s]] = skew(b[w]); f['bkurt_%s' % LAM[s]] = kurtosis(b[w])
        for k in (1, 2, 3, 4):
            if s + k < L:
                f['escale_%s_%s' % (LAM[s], LAM[s + k])] = cc(E[s], E[s + k], w)
                b2 = sum(R[s + k, o].real for o in range(NO))
                f['elow_%s_%s' % (LAM[s], LAM[s + k])] = cc(E[s], b2, w)      # energy with the local brightness
    # strengths of two directions at one place, and at two scales
    for s in range(L):
        for dl in (1, 2, 3):
            f['dir_%s_d%d' % (LAM[s], dl * 30)] = np.mean([cc(A[s, o], A[s, (o + dl) % NO], w) for o in range(NO)])
        for k in (1, 2, 3):
            if s + k < L:
                for dl in (0, 1, 2, 3):
                    vals = [cc(A[s, o], A[s + k, (o + sg * dl) % NO], w) for o in range(NO) for sg in ((1, -1) if dl in (1, 2) else (1,))]
                    f['sc_%s_%s_d%d' % (LAM[s], LAM[s + k], dl * 30)] = np.mean(vals)
    # at the next place: along the line and across it, distances in wavelengths
    for s in range(8):
        for u in (0.5, 1, 1.5, 2, 3, 4):
            h = u * LAM[s]
            if h > 45 or h < 1.5: continue
            for way in ('along', 'across'):
                vals = []; sig = []
                for o in range(NO):
                    t = np.deg2rad(o * 30) + (np.pi / 2 if way == 'across' else 0)
                    dx, dy = int(round(h * np.cos(t))), int(round(-h * np.sin(t)))
                    y0, y1, x0, x1 = max(0, -dy), n - max(0, dy), max(0, -dx), n - max(0, dx)
                    U = A[s, o][y0:y1, x0:x1]; V = A[s, o][y0 + dy:y1 + dy, x0 + dx:x1 + dx]
                    W = w[y0:y1, x0:x1] & w[y0 + dy:y1 + dy, x0 + dx:x1 + dx]
                    vals.append(cc(U, V, W))
                f['next_%s_%s_%s' % (LAM[s], way, u)] = np.mean(vals)
    # phase of a scale with that of the scale twice as wide (Portilla and Simoncelli), and bright against dark lines
    for s in range(L):
        num = sum((A[s, o] * R[s, o].real)[w].sum() for o in range(NO))
        den = sum((A[s, o] ** 2)[w].sum() for o in range(NO))
        f['bright_%s' % LAM[s]] = num / den
        q = [np.mean(np.cos(np.angle(R[s, o]))[w & (A[s, o] > np.percentile(A[s, o][w], 80))]) for o in range(NO)]
        f['ridge_%s' % LAM[s]] = np.mean(q)
        if s + 2 < L:
            c = []
            for o in range(NO):
                z = R[s + 2, o] ** 2 / (A[s + 2, o] + 1e-9)      # phase doubled
                x = (R[s, o] * np.conj(z))[w]
                c.append(x.real.sum() / np.sqrt((A[s, o][w] ** 2).sum() * (A[s + 2, o][w] ** 2).sum()))
            f['phase_%s_%s' % (LAM[s], LAM[s + 2])] = np.mean(c)
    # rows and columns: neighbours
    b = a - a[w].mean()
    for h in (1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30):
        cx = cc(a[:, :-h], a[:, h:], w[:, :-h] & w[:, h:]); cy = cc(a[:-h], a[h:], w[:-h] & w[h:])
        c1 = cc(a[:-h, :-h], a[h:, h:], w[:-h, :-h] & w[h:, h:]); c2 = cc(a[h:, :-h], a[:-h, h:], w[h:, :-h] & w[:-h, h:])
        f['ac_x_%d' % h] = cx; f['ac_y_%d' % h] = cy; f['ac_xy_%d' % h] = cx - cy; f['ac_diag_%d' % h] = (c1 + c2) / 2; f['ac_diagdiff_%d' % h] = c1 - c2
        f['ac_diag_less_mean_%d' % h] = (c1 + c2) / 2 - (cx + cy) / 2
    # third order: skewness of the difference between neighbours, flat or steep
    for h in (1, 2, 3, 5):
        for nm, D, W in (('x', a[:, h:] - a[:, :-h], w[:, :-h] & w[:, h:]), ('y', a[h:] - a[:-h], w[:-h] & w[h:])):
            f['dkurt_%s_%d' % (nm, h)] = kurtosis(D[W]); f['dabs_%s_%d' % (nm, h)] = np.abs(D[W]).mean() / v.mean()
    # row jitter: the mean of each row and of each column after a slow curve is taken away
    M = np.where(w, a, np.nan)
    for nm, ax in (('row', 1), ('col', 0)):
        with np.errstate(all='ignore'):
            r = np.nanmean(M, axis=ax)
        ok = np.isfinite(r); r = r[ok]
        for S in (1, 3, 8, 20):
            hi = r - ndi.gaussian_filter1d(r, S)
            f['jit_%s_%d' % (nm, S)] = hi.std() / r.mean()
    # local mean and local spread
    W = w.astype(float)
    for S in (4, 8, 16, 32):
        den = np.maximum(ndi.gaussian_filter(W, S), 1e-3); ok = w & (den > 0.5)
        mu = ndi.gaussian_filter(a * W, S) / den; m2 = ndi.gaussian_filter(a * a * W, S) / den
        sd = np.sqrt(np.maximum(m2 - mu * mu, 0))
        f['lmean_cv_%d' % S] = mu[ok].std() / mu[ok].mean(); f['lsd_cv_%d' % S] = sd[ok].std() / sd[ok].mean()
        f['lcv_cv_%d' % S] = (sd / mu)[ok].std() / (sd / mu)[ok].mean(); f['lmean_lsd_cc_%d' % S] = cc(mu, sd, ok)
        f['lcv_mean_%d' % S] = (sd / mu)[ok].mean()
        z = ndi.gaussian_filter((a == 0) * W, S) / den
        f['lzero_sd_%d' % S] = z[ok].std()
        f['lzero_lsd_%d' % S] = cc(z, sd, ok)
    return {k: float(x) for k, x in f.items()}


if __name__ == '__main__':
    which = [int(q) for q in sys.argv[2:]] if sys.argv[1] == 'list' else range(int(sys.argv[1]), min(int(sys.argv[2]), len(HALF1)))
    for i in which:
        f = features(load(ROOT + HALF1[i] + '_deep.png'))
        np.savez('feat_%02d.npz' % i, **f)
    print('done', len(f))
