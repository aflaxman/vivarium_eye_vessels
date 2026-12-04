import sys, numpy as np, json
sys.path.insert(0,'../proto')
import beds, interchange as ix
from grow_eye import grown
state, table = grown(2001, '../cache')
def stats(params, label):
    f = beds.Field(state, table, 2001, (0,0), 3.0, params=params)
    nodes, seg, meta = f.build()
    x,y,d = nodes.x.to_numpy(), nodes.y.to_numpy(), nodes.depth.to_numpy()
    a,b = seg.a.to_numpy(), seg.b.to_numpy()
    L = np.sqrt((x[a]-x[b])**2+(y[a]-y[b])**2+(d[a]-d[b])**2)
    mx,my = 0.5*(x[a]+x[b]), 0.5*(y[a]+y[b]); inner = (np.abs(mx)<1.5)&(np.abs(my)<1.5)
    out = [label]
    for bed in (1,2,3):
        m = (seg.bed==bed).to_numpy() & (seg.kind==3).to_numpy() & inner
        sp = np.nan_to_num(seg.speed.to_numpy()[m]); w = L[m]; q = np.abs(seg.flow.to_numpy()[m])*1e6
        mean = np.average(sp, weights=w); sd = np.sqrt(np.average((sp-mean)**2, weights=w))
        mall = (seg.bed==bed).to_numpy() & inner & (seg.role!=0).to_numpy()
        out.append(f'bed{bed}: Lcap {w.sum()/9:5.1f} Lall {L[mall].sum()/9:5.1f} v {mean:4.2f} cv {sd/mean:4.2f} q med {np.median(q):4.1f} slow<.1 {np.average(sp<0.1,weights=w):4.2f} <.03 {np.average(sp<0.03,weights=w):4.2f}')
    pr = nodes.pressure.to_numpy(); capn = np.unique(np.r_[a[(seg.kind==3).to_numpy()], b[(seg.kind==3).to_numpy()]])
    out.append('P cap 5-95: %s' % np.nanpercentile(pr[capn],[5,50,95]).round(1))
    out.append('feed %d drain %d' % (meta['notes']['feeding']['pathways'], meta['notes']['wiring']['draining_pathways']))
    print(' | '.join(out), flush=True)
base = dict(pathways=32.0, capillary_flow=30e-6)
stats(base, 'p32 ref30')
stats(dict(base, flow_weight=1.0, oxygen_weight=1.0, unperfused=0.5e-6), 'p32 ref30 flowprune')
stats(dict(base, flow_weight=1.0, oxygen_weight=1.0, unperfused=0.5e-6, primitive_excess=dict(svp=1.16, icp=1.18, dcp=1.15)), 'p32 ref30 flowprune excess16')
stats(dict(base, capillary_flow=45e-6, flow_weight=1.0, oxygen_weight=1.0, unperfused=0.5e-6), 'p32 ref45 flowprune')
