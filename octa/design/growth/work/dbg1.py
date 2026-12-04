import sys, numpy as np
sys.path.insert(0,'../proto')
import beds, interchange as ix
from grow_eye import grown
state, table = grown(2001, '../cache')
f = beds.Field(state, table, 2001, (0,0), 3.0)
f.trees(); f.sprouts()
f.plexus_of('nfl', 0)
for bed in ('svp','icp','dcp'): f.plexus_of(bed)
f.wire()
e0 = f.g.edges(); xy0 = f._xy_now()
f.remodel()
e, alive = f.e, f.alive
xy = f._xy_now()
a,b = e['a'], e['b']
length = np.hypot(*(xy[a]-xy[b]).T)
mid = 0.5*(xy[a]+xy[b])
inner = (np.abs(mid[:,0])<1.5)&(np.abs(mid[:,1])<1.5)
nodes, segs, meta = f.finish()
tl = f.final['true_len']
for name in ('nfl','svp','icp','dcp'):
    code = beds.BED_CODE[name]
    m = (e['bed']==code)
    for role in range(11):
        mm = m & (e['role']==role)
        if mm.any():
            print(name, 'role', role, 'primitive %.1f alive %.1f final %.1f' % (length[mm&inner].sum()/9, length[mm&alive&inner].sum()/9, tl[mm&alive&inner].sum()/9), 'prunable', e['prunable'][mm].mean())
    g = np.linspace(-1.5,1.5,61); gx,gy = np.meshgrid(g,g); t = f.target(name, np.column_stack([gx.ravel(),gy.ravel()]))
    print(name, 'target mean', t.mean())
    mm = alive & m & np.isin(e['role'], (3,4,5))
    deg = np.bincount(a[mm], minlength=len(xy)) + np.bincount(b[mm], minlength=len(xy))
    degall = np.bincount(a[alive], minlength=len(xy)) + np.bincount(b[alive], minlength=len(xy))
    sel = deg>0
    print(name, 'in-bed degree hist', np.bincount(deg[sel])[:7], 'all-degree hist of those nodes', np.bincount(degall[sel])[:7])
    E = mm.sum(); V = sel.sum(); print(name, 'E', E, 'V', V, 'loops approx', E-V, 'per mm2', (E-V)/16)
