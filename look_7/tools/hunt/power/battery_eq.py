"""the battery on pictures whose greys outside and inside the dark middle were given one common histogram (that of the mean real picture)"""
import sys, os, numpy as np
from common import *
import battery
n = 300; inner = np.zeros((n, n), bool); inner[12:-12, 12:-12] = True
qs = np.linspace(0, 100, 2001)
if not os.path.exists('ref_hist.npy'):
    R = []
    for h in HALF1[:34]:
        a = load(ROOT + h + '_deep.png'); w = inner & (distance(a) > 10); R.append(np.percentile(a[w], qs) / a[w].mean())
    np.save('ref_hist.npy', np.mean(R, 0))
ref = np.load('ref_hist.npy')
rng = np.random.default_rng(0)
def equal(a):
    d = distance(a); w = inner & (d > 10); v = a[w]
    s = np.sort(v + rng.uniform(0, .5, v.size)); r = np.searchsorted(s, a.ravel() + rng.uniform(0, .5, a.size)) / v.size * 100
    return np.interp(r, qs, ref).reshape(a.shape) * 31.0
if __name__ == '__main__':
    for i in [int(q) for q in sys.argv[2:]]:
        a = load(ROOT + HALF1[i] + '_deep.png'); d0 = distance(a)
        battery.distance = lambda b, d0=d0: d0
        np.savez('eq_%02d.npz' % i, **battery.features(equal(a)))
    print('done')
