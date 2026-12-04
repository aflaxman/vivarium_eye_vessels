import sys, numpy as np
sys.path.insert(0,'../proto')
import beds, interchange as ix
from scipy import ndimage
from grow_eye import grown
state, table = grown(2001, '../cache')
f = beds.Field(state, table, 2001, (0,0), 6.0)
f.trees()
for bed in ('svp','icp','dcp'): f.plexus_of(bed)
f.radial_capillaries(0)
f.wire()
e0 = f.g.edges(); xy = f.g.nodes()[0]
f.remodel()
e, alive = f.e, f.alive
a,b = e['a'], e['b']
mid = 0.5*(xy[a]+xy[b]); length = np.hypot(*(xy[a]-xy[b]).T)
cell = 0.05; x0,x1,y0,y1 = f.box; nx = int((x1-x0)/cell); ny = int((y1-y0)/cell)
for bed in ('svp','dcp'):
    code = beds.BED_CODE[bed]
    m0 = (e['bed']==code) & np.isin(e['role'], (3,4))
    def dens(mask):
        d = np.zeros((nx,ny)); ci = np.clip(((mid[mask,0]-x0)/cell).astype(int),0,nx-1); cj = np.clip(((mid[mask,1]-y0)/cell).astype(int),0,ny-1)
        np.add.at(d,(ci,cj),length[mask]); return ndimage.gaussian_filter(d/cell**2, 1.6)
    d_prim = dens(m0); d_alive = dens(m0&alive)
    gx,gy = np.meshgrid(x0+(np.arange(nx)+0.5)*cell, y0+(np.arange(ny)+0.5)*cell, indexing='ij')
    tgt = f.target(bed, np.column_stack([gx.ravel(),gy.ravel()])).reshape(nx,ny)
    inner = (np.abs(gx)<3)&(np.abs(gy)<3)&(tgt>5)
    holes_prim = (d_prim < 0.25*tgt) & inner; holes_alive = (d_alive < 0.25*tgt) & inner
    print(bed, 'share of area with density below a quarter of target: primitive %.4f, after remodelling %.4f' % (holes_prim[inner].mean(), holes_alive[inner].mean()))
    lab, n = ndimage.label(holes_alive)
    sizes = ndimage.sum(holes_alive, lab, range(1,n+1))*cell**2
    big = np.argsort(sizes)[::-1][:6]
    for k in big:
        cx,cy = ndimage.center_of_mass(holes_alive, lab, k+1)
        px,py = x0+(cx+0.5)*cell, y0+(cy+0.5)*cell
        dist, radius, node, _ = f.vessel_distance(np.array([[px,py]]), 'art')
        print('  hole area %.3f mm2 at (%.2f, %.2f); primitive there %.1f target %.1f; nearest artery %.0f um away, diameter %.0f um' % (sizes[k], px, py, d_prim[int(cx),int(cy)], tgt[int(cx),int(cy)], 1000*dist[0], 2000*radius[0]))
print(f.notes['remodelling'])
