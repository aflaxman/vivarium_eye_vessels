import numpy as np, sys
sys.path.insert(0,'.')
from grow import grown
import build
from vivarium_eye_vessels.retina import ARTERY, VEIN
for seed in (2001, 57):
    state, table = grown(seed)
    w = float(np.asarray(state['mesh']['weight']).sum()); q = 44/60/w
    idx = table.index.to_numpy(); pos = {int(i): k for k, i in enumerate(idx)}
    par = table['parent'].to_numpy(); prow = np.array([pos[int(p)] if p >= 0 else -1 for p in par])
    xy = table[['x','y']].to_numpy(); r = table['radius'].to_numpy(); fl = table['flow'].to_numpy()*q
    L = np.where(prow>=0, np.linalg.norm(xy - xy[np.maximum(prow,0)], axis=1), 0)
    mu = 1.2*build.relative_viscosity(2000*r, 0.40)*7.50062e-6
    dp = 8*mu*L*fl/(np.pi*r**4)
    tot = dp.copy(); jump = prow.copy()
    for _ in range(40):
        m = jump >= 0
        if not m.any(): break
        tot = tot + np.where(m, tot[np.maximum(jump,0)], 0); jump = np.where(m, jump[np.maximum(jump,0)], -1)
    for vt, name in ((ARTERY,'artery'),(VEIN,'vein')):
        m = table['vtype'].to_numpy()==vt
        e = np.hypot(xy[:,0], xy[:,1])
        print(seed, name, 'root flow uL/min', fl[m & (prow<0)]*60, 'root diameter', 2000*r[m&(prow<0)])
        for lo, hi in ((0,1.5),(1.5,3),(3,6),(6,12)):
            mm = m & (e>=lo)&(e<hi)
            print(f'   ecc {lo}-{hi} mm: drop from root mmHg: median {np.median(tot[mm]):.1f} 5-95% {np.percentile(tot[mm],5):.1f} {np.percentile(tot[mm],95):.1f}; terminals {np.median(tot[mm & (r<0.0065)]):.1f}')
        d = 2000*r[m]; v = fl[m]/(np.pi*r[m]**2)
        for lo, hi in ((8,12),(12,20),(20,40),(40,80),(80,300)):
            mm = (d>=lo)&(d<hi)
            print(f'   d {lo}-{hi}: speed median {np.median(v[mm]):.1f} mm/s, dp/dx median {np.median((dp[m]/np.maximum(L[m],1e-9))[mm]):.2f} mmHg/mm')
