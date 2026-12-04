import sys, numpy as np, interchange as ix
sys.path.insert(0,'.')
import layers
from grow import grown
nodes, segs, meta = ix.load(sys.argv[1])
state, table = grown(meta['seed']); L = layers.Layers(meta['seed'], state['anat'])
xyz = nodes[['x','y','depth']].to_numpy(); a, b = segs.a.to_numpy(), segs.b.to_numpy()
ln = np.linalg.norm(xyz[a]-xyz[b], axis=1); mid = 0.5*(xyz[a]+xyz[b])
rpc = (segs.bed.to_numpy()==0) & (2000*segs.radius.to_numpy() < 10)
dx, dy = mid[:,0]-L.disc[0], mid[:,1]-L.disc[1]; r = np.hypot(dx, dy); th = np.degrees(np.arctan2(dy, -dx))  # from temporal
for lo, hi in ((1.0,1.4),(1.4,2.0),(2.0,2.6)):
    for name, c in (('T',0),('S',90),('N',180),('I',-90)):
        ang = np.abs(((th - c + 180) % 360) - 180) < 45
        ring = (r>=lo)&(r<hi)&ang
        area = np.pi*(hi**2-lo**2)/4
        # clip area to the field
        g = np.random.default_rng(0).uniform(-1,1,(40000,2))*hi; gr = np.hypot(g[:,0], g[:,1]); gt = np.degrees(np.arctan2(g[:,1], -g[:,0]))
        sel = (gr>=lo)&(gr<hi)&(np.abs(((gt - c + 180) % 360) - 180) < 45)
        pts = g[sel] + L.disc; half = meta['field']['side']/2
        infield = (np.abs(pts[:,0]-meta['field']['centre'][0])<half)&(np.abs(pts[:,1]-meta['field']['centre'][1])<half)
        ringf = ring & (np.abs(mid[:,0]-meta['field']['centre'][0])<half)&(np.abs(mid[:,1]-meta['field']['centre'][1])<half)
        area_f = area*infield.mean()
        if area_f <= 0: continue
        nfl = L.nfl(pts[infield]).mean(); target = L.bed_density('rpc', pts[infield]).mean()
        print(f"r {lo}-{hi} {name}: NFL {nfl:5.0f} um  RPC {ln[ringf & rpc].sum()/area_f:5.1f} mm/mm2  target {target:5.1f}  spacing {1000/max(ln[ringf&rpc].sum()/area_f,1e-9):5.0f} um; depth mean {1000*np.average(mid[ringf&rpc,2], weights=ln[ringf&rpc]) if (ringf&rpc).any() else 0:5.0f} um")
