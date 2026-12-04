import sys, numpy as np
sys.path.insert(0,'../proto')
import interchange as ix
from scipy.spatial import cKDTree
A = ix.load('../networks/2001_fovea3'); B = ix.load('../networks/2001_fovea6')
def mids(net):
    nodes, seg, meta = net
    x,y,d = nodes.x.to_numpy(), nodes.y.to_numpy(), nodes.depth.to_numpy()
    a,b = seg.a.to_numpy(), seg.b.to_numpy()
    m = np.column_stack([0.5*(x[a]+x[b]), 0.5*(y[a]+y[b]), 0.5*(d[a]+d[b])])
    inner = (np.abs(m[:,0])<1.5)&(np.abs(m[:,1])<1.5)
    return m[inner], seg[inner]
ma, sa = mids(A); mb, sb = mids(B)
dist, idx = cKDTree(mb).query(ma)
print('nearest-midpoint distance (mm) percentiles 50,90,99,100:', np.percentile(dist,[50,90,99,100]))
bad = dist > 1e-7
print('share off by more than 1e-7 mm:', bad.mean())
print('by role (share off):', sa.assign(bad=bad).groupby('role')['bad'].agg(['mean','size']))
print('by bed:', sa.assign(bad=bad).groupby('bed')['bad'].agg(['mean','size']))
d3 = np.abs(ma[bad] - mb[idx[bad]])
print('typical offsets x,y,depth (um):', 1000*np.median(d3,axis=0), ' max', 1000*d3.max(axis=0))
print(sa.assign(bad=bad, dist=dist, x=ma[:,0], y=ma[:,1])[bad][['role','bed','kind','edge','radius','x','y','dist']].head(40).to_string())
