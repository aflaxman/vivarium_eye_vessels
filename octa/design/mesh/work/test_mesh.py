import numpy as np, sys, time
sys.path.insert(0, '.')
import mesh, hashing
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
box = (-0.9, -0.9, 0.9, 0.9)
fig, axes = plt.subplots(2, 3, figsize=(18, 12))
cases = [
    ('isotropic kappa 1', dict(), lambda xy: (np.tile([1.0, 0.0], (len(xy), 1)), np.full(len(xy), 1.0))),
    ('kappa 1.6 along x', dict(), lambda xy: (np.tile([1.0, 0.0], (len(xy), 1)), np.full(len(xy), 1.6))),
    ('radial towards centre, kappa 1.8', dict(), lambda xy: (-xy/np.maximum(np.linalg.norm(xy,axis=1,keepdims=True),1e-9), np.full(len(xy), 1.8))),
    ('kappa 5 (fibres)', dict(star_sizes=(0.3,0.4,0.2,0.1), pair_share=0.3), lambda xy: (np.tile([1.0, 0.0], (len(xy), 1)), np.full(len(xy), 5.0))),
    ('no merging', dict(star_sizes=(1.0,0,0,0), pair_share=0.0), lambda xy: (np.tile([1.0, 0.0], (len(xy), 1)), np.full(len(xy), 1.0))),
    ('void disc r=0.3', dict(), lambda xy: (np.tile([1.0, 0.0], (len(xy), 1)), np.full(len(xy), 1.3))),
]
for ax, (title, kw, dirf) in zip(axes.ravel(), cases):
    t0 = time.time()
    void = (lambda xy: np.where(np.hypot(xy[:,0], xy[:,1]) < 0.3, 0.036, 0.0)) if 'void' in title else (lambda xy: np.zeros(len(xy)))
    m = mesh.build(7, 100, box, lambda xy: np.full(len(xy), 25.0), dirf, void, 1.7, **kw)
    L = mesh.length_per_area(m, (-0.6,-0.6,0.6,0.6))
    nseed = ((np.abs(m.seeds)<0.6).all(axis=1) & ~m.seed_void).sum()/1.44
    print(title, 'time %.2f' % (time.time()-t0), 'nodes', len(m.xy), 'L', round(L,2), 'seeds/mm2', round(nseed,1), 'c =', round(L/np.sqrt(nseed),3))
    segs = np.stack([m.xy[m.a], m.xy[m.b]], axis=1)
    ax.add_collection(LineCollection(segs, colors='k', linewidths=0.8))
    ax.set_xlim(-0.5, 0.5); ax.set_ylim(-0.5, 0.5); ax.set_aspect('equal'); ax.set_title(f'{title}: L={L:.1f} mm/mm2')
fig.tight_layout(); fig.savefig('../work/test_mesh.png', dpi=70)
