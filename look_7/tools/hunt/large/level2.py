from n5_level_lines import *
from lib import REAL1, MADE1, auc
def lean(q, m, D):
    R, al = ridge(q); z = D > .1; return np.mean([(R[z & s] * np.cos(2 * al[z & s])).sum() / R[z & s].sum() for s in sides(m)])
def spec(a, D):
    o = D > .15; b = (a - a[o].mean()) * ndi.gaussian_filter(o * 1.0, 4); P = np.abs(np.fft.fft2(b))**2; fy = np.fft.fftfreq(300)[:, None]; fx = np.fft.fftfreq(300)[None]; f = np.hypot(fy, fx); th = np.rad2deg(np.arctan2(np.abs(fy), np.abs(fx) + 1e-12)); r = []
    for l0, l1 in ((25, 40), (40, 60), (60, 100), (100, 200), (200, 500)): q = (f > 10 / l1) & (f <= 10 / l0); r.append(np.log(P[q & (th < 30)].mean() / P[q & (th > 60)].mean()))
    return np.array(r)
np.set_printoptions(precision=3, suppress=True, linewidth=180)
def run(L, fn=None, up=False):
    o = []
    for i, p in enumerate(L):
        a = load(p); m = middle(a); D = outside(m); q = load(p.replace('_deep', '_upper')) if up else a
        if fn is not None: q = fn(q, np.random.default_rng(i))
        o.append(np.r_[lean(q, m, D), spec(q, D)])
    return np.array(o)
def jit(s):
    def g(q, r):
        x = np.arange(300.); return np.array([np.interp(x + d, x, q[i]) for i, d in enumerate(r.normal(0, s, 300))])
    return g
def gain(s):
    return lambda q, r: np.clip(q * np.exp(r.normal(0, s, 300))[:, None], 0, 255)
print('columns: lean to the rows; ln(power along x / along y) at 25-40, 40-60, 60-100, 100-200, 200-500 um')
R = run(REAL1); M = run(MADE1); print('real deep ', R.mean(0)); print('made deep ', M.mean(0), 'AUC', np.array([auc(R[:, j], M[:, j]) for j in range(6)]))
Ru = run(REAL1, up=True); Mu = run(MADE1, up=True); print('real upper', Ru.mean(0)); print('made upper', Mu.mean(0), 'AUC', np.array([auc(Ru[:, j], Mu[:, j]) for j in range(6)]))
for nm, fn in (('blur along the rows 4.5 um', lambda q, r: ndi.gaussian_filter1d(q, .45, axis=1)), ('rows shifted at random, 3 um', jit(.3)), ('rows shifted at random, 5 um', jit(.5)), ('gain of rows 5 %', gain(.05)), ('sharper down the rows', lambda q, r: np.clip(q + .5 * (q - ndi.gaussian_filter1d(q, .6, axis=0)), 0, 255))):
    print('made,', nm, run(MADE1, fn).mean(0))
