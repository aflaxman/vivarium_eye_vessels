import sys, numpy as np, interchange as ix
nodes, segs, meta = ix.load(sys.argv[1])
c, side = meta['field']['centre'], meta['field']['side']
xy = nodes[['x','y','depth']].to_numpy(); a, b = segs.a.to_numpy(), segs.b.to_numpy()
L = np.linalg.norm(xy[a]-xy[b], axis=1); mid = 0.5*(xy[a]+xy[b])
inf = (np.abs(mid[:,0]-c[0])<side/2)&(np.abs(mid[:,1]-c[1])<side/2)
names = meta['roles']
print('perfusion', meta['perfusion_mm3_per_s_per_mm2_demand']*1e6, 'pL/s per mm2 demand')
P = nodes.pressure.to_numpy()
for role in range(len(names)):
    for bed in sorted(segs.bed[segs.role==role].unique()):
        m = inf & (segs.role.to_numpy()==role) & (segs.bed.to_numpy()==bed)
        if not m.any(): continue
        sp = segs.speed.to_numpy()[m]; fl = np.abs(segs.flow.to_numpy()[m])*1e6; w = L[m]
        ok = np.isfinite(sp)
        if not ok.any(): print(names[role], bed, 'unsolved'); continue
        mean = np.average(sp[ok], weights=w[ok]); sd = np.sqrt(np.average((sp[ok]-mean)**2, weights=w[ok]))
        q = np.percentile(sp[ok], [5, 25, 50, 75, 95])
        print(f"{names[role]:11s} bed {bed}: length {w.sum()/side**2:6.2f} mm/mm2  d {2000*np.average(segs.radius.to_numpy()[m], weights=w):5.1f} um  speed mean {mean:5.2f} sd/mean {sd/mean:4.2f} pct5-95 {np.round(q,2)}  flow median {np.median(fl[ok]):7.1f} pL/s  slow(<0.1) {np.average(sp[ok]<0.1, weights=w[ok]):.3f} unsolved {1-ok.mean():.3f} P mean {np.nanmean(0.5*(P[a[m]]+P[b[m]])):.1f}")
tree = inf & (segs.role.to_numpy()==0)
for k, nm in ((1,'arteries'),(2,'veins')):
    m = tree & (segs.kind.to_numpy()==k)
    print(nm, 'pressure range', np.nanmin(P[a[m]]), np.nanmax(P[a[m]]), 'speed by diameter:')
    d = 2000*segs.radius.to_numpy()[m]; sp = segs.speed.to_numpy()[m]
    for lo, hi in ((0,12),(12,20),(20,40),(40,80),(80,300)):
        mm = (d>=lo)&(d<hi)&np.isfinite(sp)
        if mm.any(): print(f'   {lo}-{hi} um: n {mm.sum()} speed median {np.median(sp[mm]):.2f} mm/s')
