import sys, numpy as np
sys.path.insert(0,'.')
import build, layers
from grow import grown
import interchange as ix
rows = []
for seed in (2001, 57, 2003):
    eye = grown(seed)
    L = layers.Layers(seed, eye[0]['anat'])
    for (cx, cy) in ((2.0, 0.0), (-2.0, 0.3), (0.2, 2.1)):
        n, s, m = build.make_network(seed, (cx, cy), 1.0, eye=eye, with_flow=False)
        xyz = n[['x','y','depth']].to_numpy(); a, b = s.a.to_numpy(), s.b.to_numpy()
        ln = np.linalg.norm(xyz[a]-xyz[b], axis=1); mid = 0.5*(xyz[a]+xyz[b]); half = 0.5
        inside = (np.abs(mid[:,0]-cx)<half)&(np.abs(mid[:,1]-cy)<half)
        gx, gy = np.meshgrid(np.linspace(cx-half, cx+half, 15), np.linspace(cy-half, cy+half, 15)); pts = np.column_stack([gx.ravel(), gy.ravel()])
        d = 2000*s.radius.to_numpy()
        row = [seed, cx, cy]
        for bed, key in ((1,'svp'),(2,'icp'),(3,'dcp'),(0,'rpc')):
            mm = inside & (s.bed.to_numpy()==bed)
            mesh = mm & np.isin(s.role.to_numpy(), [2, 3, 4, 10]) & (s.strand.to_numpy() >= 0)
            cap = mm & (d < 10.0)
            row += [ln[mesh].sum(), ln[cap].sum(), L.bed_density(key, pts).mean()]
        rows.append(row)
        print(seed, (cx, cy), ' '.join(f"{k}: mesh {row[3+3*i]:5.1f} <10um {row[4+3*i]:5.1f} target {row[5+3*i]:5.1f} |" for i, k in enumerate(('svp','icp','dcp','rpc'))), flush=True)
r = np.array(rows)
for i, k in enumerate(('svp','icp','dcp','rpc')):
    print(k, 'mean mesh/target', (r[:,3+3*i]/np.maximum(r[:,5+3*i],1e-9)).mean().round(3), ' <10um/target', (r[:,4+3*i]/np.maximum(r[:,5+3*i],1e-9)).mean().round(3))
