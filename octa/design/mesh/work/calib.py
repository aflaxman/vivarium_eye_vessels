import sys, numpy as np, interchange as ix
sys.path.insert(0,'.')
import layers
from grow import grown
prefix = sys.argv[1]
nodes, segs, meta = ix.load(prefix)
state, table = grown(meta['seed'])
L = layers.Layers(meta['seed'], state['anat'])
xy = nodes[['x','y']].to_numpy(); a, b = segs.a.to_numpy(), segs.b.to_numpy()
ln = np.linalg.norm(nodes[['x','y','depth']].to_numpy()[a]-nodes[['x','y','depth']].to_numpy()[b], axis=1); mid = 0.5*(xy[a]+xy[b])
d = 2000*segs.radius.to_numpy()
print('eye traits', {k: round(v,3) for k,v in L.eye.items()})
for name, (cx, cy, half) in {'2 mm nasal': (2.0, 0.0, 0.5), '2 mm temporal': (-2.0, 0, 0.5), '2 mm superior': (0, 2.0, 0.5), '1 mm temporal': (-1.0, 0, 0.3), '2.5 mm inf-nasal': (1.8,-1.8,0.5)}.items():
    inside = (np.abs(mid[:,0]-cx)<half)&(np.abs(mid[:,1]-cy)<half); area = (2*half)**2
    gx, gy = np.meshgrid(np.linspace(cx-half, cx+half, 15), np.linspace(cy-half, cy+half, 15)); pts = np.column_stack([gx.ravel(), gy.ravel()])
    out = []
    for bed, key in ((0,'rpc'),(1,'svp'),(2,'icp'),(3,'dcp')):
        m = inside & (segs.bed.to_numpy()==bed)
        mesh = m & np.isin(segs.role.to_numpy(), [2, 10])
        cap = m & (d < 10.0)
        target = L.bed_density(key, pts).mean()
        out.append(f"{key}: mesh {ln[mesh].sum()/area:5.1f} (<10um all kinds {ln[cap].sum()/area:5.1f}; lumen area {100*(ln[cap]*d[cap]/1000).sum()/area:4.1f}%) target {target:5.1f}")
    print(name, ' | '.join(out))
