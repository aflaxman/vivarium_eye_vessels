import sys, numpy as np
sys.path.insert(0,'../proto')
import beds, interchange as ix
from grow_eye import grown
state, table = grown(2001, '../cache')
def q(v): return np.round(np.asarray(v)*1e7).astype(np.int64)
res = {}
for side in (3.0, 6.0):
    f = beds.Field(state, table, 2001, (0,0), side)
    f.trees()
    for bed in ('svp','icp','dcp'): f.plexus_of(bed)
    f.radial_capillaries(0)
    f.wire()
    e = f.g.edges(); xy, depth = f.g.nodes()
    f._geometry = (xy, depth); f._stretch = np.ones(len(e['a'])); f._bc = f._boundary_conditions(len(xy))
    a,b = e['a'], e['b']; mid = 0.5*(xy[a]+xy[b])
    out = {}
    for (i,j) in [(-2,2),(-2,3),(-3,2),(-1,2),(-2,1)]:
        tile, halo = 0.5, 0.4
        box = (i*tile-halo, (i+1)*tile+halo, j*tile-halo, (j+1)*tile+halo)
        member = np.flatnonzero((mid[:,0]>=box[0])&(mid[:,0]<box[1])&(mid[:,1]>=box[2])&(mid[:,1]<box[3]))
        r = f._remodel_region(e, member, box)
        d = {}
        for k,m in enumerate(member):
            key = tuple(sorted([(q(xy[a[m],0]), q(xy[a[m],1]), q(depth[a[m]])), (q(xy[b[m],0]), q(xy[b[m],1]), q(depth[b[m]]))]))
            d[key] = (bool(r['alive'][k]), float(r['flow'][k]), int(e['role'][m]), int(e['bed'][m]), float(e['radius'][m]), None if np.isnan(e['given'][m]) else float(e['given'][m]))
        src = {}
        nodes = np.unique(np.r_[a[member], b[member]])
        for n in nodes:
            if f._bc[0][n] != 0 or f._bc[1][n]:
                src[(q(xy[n,0]), q(xy[n,1]), q(depth[n]))] = (float(f._bc[0][n]), bool(f._bc[1][n]), float(f._bc[2][n]))
        out[(i,j)] = (d, src)
    res[side] = out
for t in res[3.0]:
    da, sa = res[3.0][t]; db, sb = res[6.0][t]
    common = da.keys() & db.keys()
    alive_diff = sum(da[k][0] != db[k][0] for k in common)
    attr_diff = sum(da[k][2:] != db[k][2:] for k in common)
    flow_rel = max((abs(da[k][1]-db[k][1])/max(abs(da[k][1]),1e-12) for k in common), default=0)
    print(t, 'members', len(da), len(db), 'common', len(common), 'alive differ', alive_diff, 'attr differ', attr_diff, 'max rel flow diff %.2e' % flow_rel, '| bc', len(sa), len(sb), 'same', sum(1 for k in sa if k in sb and sa[k]==sb[k]))
    for k in list(da.keys()-common)[:3]: print('   only 3:', k, da[k])
    for k in list(db.keys()-common)[:3]: print('   only 6:', k, db[k])
