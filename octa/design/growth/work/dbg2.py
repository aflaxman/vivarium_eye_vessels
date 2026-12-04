import sys, numpy as np, pandas as pd
sys.path.insert(0,'../proto')
import beds, interchange as ix, hemo
prefix = sys.argv[1]
nodes, seg, meta = ix.load(prefix)
x,y,d = nodes.x.to_numpy(), nodes.y.to_numpy(), nodes.depth.to_numpy()
a,b = seg.a.to_numpy(), seg.b.to_numpy()
L = np.sqrt((x[a]-x[b])**2+(y[a]-y[b])**2+(d[a]-d[b])**2)
mx,my = 0.5*(x[a]+x[b]), 0.5*(y[a]+y[b])
c = meta['field']['centre']; side = meta['field']['side']
inner = (np.abs(mx-c[0])<side/2)&(np.abs(my-c[1])<side/2)
print('roles:')
for role in range(11):
    m = (seg.role==role).to_numpy() & inner
    if m.any():
        q = np.abs(seg.flow.to_numpy()[m])*1e6
        dia = 2000*seg.radius.to_numpy()[m]
        sp = seg.speed.to_numpy()[m]
        w = L[m]
        print(f' {role:2d} {beds.ROLE_NAMES[role][:38]:38s} len/area {w.sum()/side**2:6.2f}  lumen {np.average(dia,weights=w):5.1f} ({np.percentile(dia,5):4.1f}-{np.percentile(dia,95):4.1f})  flow pL/s med {np.nanmedian(q):7.1f}  speed mm/s mean {np.average(np.nan_to_num(sp),weights=w):5.2f}')
print('beds (capillaries of each bed, by length):')
for bed,name in ((0,'nfl'),(1,'svp'),(2,'icp'),(3,'dcp'),(4,'conn')):
    m = (seg.bed==bed).to_numpy() & (seg.kind==3).to_numpy() & inner
    if not m.any(): continue
    q = np.abs(seg.flow.to_numpy()[m])*1e6; dia = 2000*seg.radius.to_numpy()[m]; sp = np.nan_to_num(seg.speed.to_numpy()[m]); w = L[m]
    mean = np.average(sp, weights=w); sd = np.sqrt(np.average((sp-mean)**2, weights=w))
    print(f' {name}: L {w.sum()/side**2:5.2f} lumen mean {np.average(dia,weights=w):4.2f} sd {np.sqrt(np.average((dia-np.average(dia,weights=w))**2,weights=w)):4.2f}; flow pL/s mean {np.average(q,weights=w):6.1f} med {np.median(q):6.1f}; speed mean {mean:5.2f} sd {sd:4.2f} cv {sd/mean:4.2f}; share<0.1mm/s {np.average(sp<0.1,weights=w):5.3f} <0.3 {np.average(sp<0.3,weights=w):5.3f}')
pr = nodes.pressure.to_numpy()
capn = np.unique(np.r_[a[(seg.kind==3).to_numpy()], b[(seg.kind==3).to_numpy()]])
print('capillary node pressure mmHg: pct 1,5,50,95,99', np.nanpercentile(pr[capn],[1,5,50,95,99]).round(1))
tn = nodes.tree_node.to_numpy()>=0
art = np.zeros(len(nodes),bool); art[np.r_[a[(seg.kind==1).to_numpy()&(seg.role==0).to_numpy()], b[(seg.kind==1).to_numpy()&(seg.role==0).to_numpy()]]] = True
ven = np.zeros(len(nodes),bool); ven[np.r_[a[(seg.kind==2).to_numpy()&(seg.role==0).to_numpy()], b[(seg.kind==2).to_numpy()&(seg.role==0).to_numpy()]]] = True
print('arterial tree pressure pct 5,50,95', np.nanpercentile(pr[art],[5,50,95]).round(1), ' venous', np.nanpercentile(pr[ven],[5,50,95]).round(1))
print('notes', meta['notes']['remodelling'], meta['notes']['feeding'])
print('flow per area field (mm3/s per mm2):', meta['notes']['feeding']['inflow_mm3_s']/(side+2*meta['field']['margin'])**2, ' = nL/s per mm2', 1e3*meta['notes']['feeding']['inflow_mm3_s']/(side+2*meta['field']['margin'])**2)
