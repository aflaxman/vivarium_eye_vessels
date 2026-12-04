import sys, numpy as np
sys.path.insert(0,'../proto')
import beds, interchange as ix
from grow_eye import grown
state, table = grown(2001, '../cache')
F = {}
for side in (3.0, 6.0):
    f = beds.Field(state, table, 2001, (0,0), side)
    f.trees()
    for bed in ('svp','icp','dcp'): f.plexus_of(bed)
    f.radial_capillaries(0)
    F[side] = f
def q(v): return np.round(np.asarray(v)*1e7).astype(np.int64)
def edge_set(f, mask_fn=None, alive=None):
    e = f.g.edges(); xy, depth = f.g.nodes()
    a,b = e['a'], e['b']
    mid = 0.5*(xy[a]+xy[b]); inner = (np.abs(mid[:,0])<1.5)&(np.abs(mid[:,1])<1.5)
    if alive is not None: inner &= alive
    out = {}
    for i in np.flatnonzero(inner):
        k = tuple(sorted([(q(xy[a[i],0]), q(xy[a[i],1])), (q(xy[b[i],0]), q(xy[b[i],1]))]))
        out[k] = (int(e['role'][i]), int(e['bed'][i]), int(e['key'][i]), float(e['given'][i]) if not np.isnan(e['given'][i]) else None)
    return out
def report(name, sa, sb):
    common = sa.keys() & sb.keys()
    diff_attr = sum(sa[k] != sb[k] for k in common)
    print(f'{name}: 3mm {len(sa)}, 6mm {len(sb)}, common {len(common)}, attr differ {diff_attr}')
    onlya = list(sa.keys()-common)[:3]; onlyb = list(sb.keys()-common)[:3]
    for k in onlya: print('   only 3mm:', k, sa[k])
    for k in onlyb: print('   only 6mm:', k, sb[k])
    for k in list(common):
        if sa[k]!=sb[k]:
            print('   attr:', k, sa[k], sb[k]); break
report('primitive', edge_set(F[3.0]), edge_set(F[6.0]))
for f in F.values(): f.wire()
report('wired', edge_set(F[3.0]), edge_set(F[6.0]))
# sources
def src_set(f):
    xy,_ = f.g.nodes(); out = {}
    for n,v in f.source.items():
        if abs(xy[n,0])<1.5 and abs(xy[n,1])<1.5: out[(q(xy[n,0]), q(xy[n,1]))] = round(v*1e9,3)
    return out
sa, sb = src_set(F[3.0]), src_set(F[6.0]); print('sources', len(sa), len(sb), 'common same', sum(1 for k in sa if k in sb and sa[k]==sb[k]))
for f in F.values(): f.remodel()
report('remodelled', edge_set(F[3.0], alive=F[3.0].alive), edge_set(F[6.0], alive=F[6.0].alive))
print({s: f.notes['remodelling'] for s,f in F.items()})
