from n7_whorls import *
from lib import REAL1, MADE1, auc
import sys
def run(L, fn): return np.array([number(fn(load(p), np.random.default_rng(i)))[:2] for i, p in enumerate(L)])
T = {'as they are': lambda a, r: a, 'blur 5 um': lambda a, r: ndi.gaussian_filter(a, .5), 'blur 8 um': lambda a, r: ndi.gaussian_filter(a, .8),
     'noise 6 grey levels, 10 um grain': lambda a, r: np.clip(a + 6 * ndi.gaussian_filter(r.normal(size=a.shape), .8) / .35, 0, 255), 'greys flattened (square root)': lambda a, r: 16 * np.sqrt(a)}
for k, f in list(T.items())[int(sys.argv[1])::2]:
    R, M = run(REAL1[::2], f), run(MADE1, f); print(f'{k:34s} real {R[:, 0].mean():.3f} made {M[:, 0].mean():.3f} AUC {auc(R[:, 0], M[:, 0]):.2f};  places over 0.33 a mm2: {R[:, 1].mean():.2f} {M[:, 1].mean():.2f}')
