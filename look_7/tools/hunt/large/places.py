from base import *
from n8_both_dull import middle as mid2, outside, ridge
yy, xx = np.mgrid[0:300, 0:300]
def loc(p, what):
    a = load(p); m = mid2(a); D = outside(m); R, al = ridge(a); G = lambda q, s: ndi.gaussian_filter(q, s, mode='constant'); inn = (yy > 25) & (yy < 275) & (xx > 25) & (xx < 275)
    if what == 'level': q = G(R * np.cos(2 * al), 20) / G(R, 20); q[~(inn & (D > .25))] = -9; i = np.unravel_index(q.argmax(), q.shape); return i, q[i], q[inn & (D > .25)].mean()
    if what == 'upright': q = -G(R * np.cos(2 * al), 20) / G(R, 20); q[~(inn & (D > .25))] = -9; i = np.unravel_index(q.argmax(), q.shape); return i, -q[i], q[inn & (D > .25)].mean()
    if what == 'dull': C = G(R * ~m, 10) / np.maximum(G(a * ~m, 10), 1e-3); C = C / np.median(C[D > .3]); C[~(D > .3)] = 9; C[(yy < 12) | (yy > 287) | (xx < 12) | (xx > 287)] = 9; i = np.unravel_index(C.argmin(), C.shape); return i, C[i]
    if what == 'core': c = ndi.center_of_mass(m); r = np.hypot(yy - c[0], xx - c[1]) < 20; return (int(c[0]), int(c[1])), (a[r] < 1).mean(), a[r].mean()
for w in ('level', 'upright', 'dull', 'core'):
    for k, L in (('real', REAL1), ('made', MADE1)):
        o = [(i + 1,) + loc(p, w) for i, p in enumerate(L)]; o.sort(key=lambda t: t[2]); f = lambda t: (t[0], 'y', int(t[1][0]), 'x', int(t[1][1])) + tuple(round(float(v), 3) for v in t[2:]); print(w, k, 'lowest', [f(t) for t in o[:3]], 'highest', [f(t) for t in o[-3:]], 'mean', round(float(np.mean([t[2] for t in o])), 3))
