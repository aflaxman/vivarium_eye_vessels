import pickle, numpy as np, pandas as pd, sys
from vivarium_eye_vessels.retina import plexus, geometry, network, ARTERY, VEIN
for seed in (2001, 57):
    state, nodes = pickle.load(open(f'../cache/eye{seed}.pkl','rb'))
    pts = state['pts']; w = state['mesh']['weight']
    r = np.hypot(nodes.x, nodes.y)
    ann = (r > 0.5) & (r < 1.4)
    area = np.pi*(1.4**2-0.5**2)
    d = 2000*nodes.radius.to_numpy()
    par = nodes.parent.to_numpy()
    idx = nodes.index.to_numpy()
    pos = pd.Series(np.arange(len(nodes)), index=idx)
    ppos = np.where(par>=0, pos.reindex(par).to_numpy(), -1).astype(int)
    dpar = np.where(ppos>=0, d[ppos], np.inf)
    for vt,name in ((ARTERY,'art'),(VEIN,'ven')):
        m = (nodes.vtype.to_numpy()==vt)
        for thr in (12, 15, 20):
            # pathway roots: node with d<thr whose parent has d>=thr
            roots = m & (d < thr) & (dpar >= thr) & ann.to_numpy()
            print(seed, name, 'thr', thr, 'pathway roots per mm2', roots.sum()/area)
        sites_on = m & (nodes.site.to_numpy()>=0) & ann.to_numpy()
        print(seed, name, 'drawn site nodes per mm2', sites_on.sum()/area, ' of which d>=15:', (sites_on & (d>=15)).sum()/area, ' d>=20:', (sites_on&(d>=20)).sum()/area, 'd<12', (sites_on&(d<12)).sum()/area)
        term = m & ~np.isin(idx, par) & ann.to_numpy()
        print(seed, name, 'terminals per mm2', term.sum()/area)
    rs = np.hypot(pts[:,0], pts[:,1]); sa = (rs>0.5)&(rs<1.4)
    print(seed, 'sites per mm2 in annulus', sa.sum()/area, 'demand per mm2', w[sa].sum()/area)
    # strahler orders of arterial tree with leaves = order 1 ... count order-3 segments per mm2
