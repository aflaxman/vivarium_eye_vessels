from base import *
yy, xx = np.mgrid[0:300, 0:300]
def dirx4(a):
    m, lo, hi = middle(a); D = ndi.distance_transform_edt(~m) / 100; cy, cx = ndi.center_of_mass(m); an = np.rad2deg(np.arctan2(-(yy - cy), xx - cx)) % 360; R, al, _ = hessian_ridge(a, 1.5); z = R * np.cos(2 * al)
    v = [z[u].sum() / R[u].sum() for u in [(D > .1) & (np.abs((an - c + 180) % 360 - 180) <= 45) for c in (0, 90, 180, 270)]]
    d = lambda ax: np.abs(np.diff(a, axis=ax)).mean()
    return np.mean(v), d(1) / d(0)
print('real', np.mean([dirx4(load(p)) for p in REAL1], 0).round(3))
for s in (0, .3, .4, .5, .6, .7):
    print('made, blurred along x, sigma', s * 10, 'um', np.mean([dirx4(ndi.gaussian_filter1d(load(p), s, axis=1) if s else load(p)) for p in MADE1], 0).round(3))
r = load(REAL1[0]); print('test, real 1 and turned by 90 degrees', np.round(dirx4(r), 3), np.round(dirx4(np.rot90(r)), 3))
