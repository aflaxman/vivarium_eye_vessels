from base import *
import pickle
d = pickle.load(open('bat5.pkl', 'rb')); kr = [f['K_0.05_0.3/0.5'] for f in d['real']]; km = [f['K_0.05_0.3/0.5'] for f in d['made']]
print('real K', np.round(kr, 2)); print('made K', np.round(km, 2))
r = [int(i) for i in np.argsort(kr)[[8, 17, 26, 31]]]; m = [int(i) for i in np.argsort(km)[[3, 8, 14, 20]]]
print('real', [i + 1 for i in r], 'made', [i + 1 for i in m])
ims, labs = [], []
for L, idx, nm in ((REAL1, r, 'real'), (MADE1, m, 'made')):
    for i in idx:
        a = load(L[i]); mk, lo, hi = middle(a); b = measure.regionprops(mk.astype(int))[0].bbox
        # window of 1.2 mm to the right (outer end at the border) at the height of the middle
        r0 = int(np.clip((b[0] + b[2]) // 2 - 60, 0, 180)); c0 = int(np.clip(b[3] - 25, 0, 180)); ims.append(a[r0:r0+120, c0:c0+120] * 1.4); labs.append(f'{nm} {i+1} y{r0} x{c0} K{(kr if nm == "real" else km)[i]:.2f}')
print(sheet(ims, labs, 4, 4, 'edge.png'))
