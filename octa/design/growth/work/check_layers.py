import sys, time
sys.path.insert(0, '../proto')
import numpy as np
from vivarium_eye_vessels.retina import plexus
import layers, tissue

P = plexus.parameters()
def anat_of(seed):
    return plexus.anatomy(np.random.default_rng(seed), P)

# sector sample points
def sector(rlo, rhi, a0, a1, n=4000, rng=np.random.default_rng(0)):
    r = np.sqrt(rng.uniform(rlo**2, rhi**2, n)); a = np.deg2rad(rng.uniform(a0, a1, n))
    return r*np.cos(a), r*np.sin(a)
sectors = {'C': (0,0.5,0,360), 'iS': (0.5,1.5,45,135), 'iN': (0.5,1.5,-45,45), 'iI': (0.5,1.5,225,315), 'iT': (0.5,1.5,135,225),
           'oS': (1.5,3,45,135), 'oN': (1.5,3,-45,45), 'oI': (1.5,3,225,315), 'oT': (1.5,3,135,225)}
target = {'nfl': [9.9,22.6,20.1,24.4,16.3,35.9,46.8,39.5,17.5], 'gcl':[11.2,53.2,50.8,52.4,47.1,36.4,41.0,34.9,38.1],
          'ipl':[17.1,41.9,41.9,41.7,40.5,29.2,31.5,28.1,32.8], 'inl':[13.8,39.6,39.4,40.7,36.8,32.5,35.4,32.4,33.9],
          'opl':[20.8,32.2,29.5,34.7,32.0,25.6,27.9,27.3,27.5], 'total':[246.6,338.5,337.1,335.1,320.5,298.1,317.8,289.6,281.3]}
t0=time.time()
acc = {k: np.zeros(9) for k in target}
n=0
areas=[]; cthick=[]; pitd=[]
for seed in range(1, 201):
    L = layers.Layers(anat_of(seed), seed)
    for k,(name,sec) in enumerate(sectors.items()):
        x,y = sector(*sec)
        t = L.thickness(x,y)
        for key in ('nfl','gcl','ipl','inl','opl'):
            acc[key][k] += t[key].mean()*1000
        acc['total'][k] += sum(t[q] for q in t).mean()*1000
    n+=1
    th = np.linspace(-np.pi,np.pi,721); r = L.outline(th)
    areas.append(0.5*np.trapezoid(r**2, th))
    x = np.linspace(-1.6,1.6,321); tt = L.thickness(x, 0*x); tot = sum(tt[q] for q in tt)*1000
    cthick.append(tot[160]); pitd.append(0.5*(tot[:160].max()+tot[161:].max())-tot[160])
print('time per eye', (time.time()-t0)/n)
print('sector      ', '  '.join(f'{s:>5}' for s in sectors))
for key in target:
    print(f'{key:6} model', '  '.join(f'{v/n:5.1f}' for v in acc[key]))
    print(f'{key:6} najeeb', ' '.join(f'{v:5.1f}' for v in target[key]))
areas=np.array(areas); print('planned outline area mean %.3f sd %.3f min %.3f max %.3f' % (areas.mean(), areas.std(), areas.min(), areas.max()))
print('central thickness %.1f sd %.1f ; pit depth %.1f sd %.1f' % (np.mean(cthick), np.std(cthick), np.mean(pitd), np.std(pitd)))
# boundaries along temporal meridian for an average: seed loop mean
for xq in (-0.3,-0.36,-0.5,-1,-2,-3,-4,-6,-7,-8):
    vals=[]
    for seed in range(1,60):
        L = layers.Layers(anat_of(seed), seed)
        b = L.boundaries(np.array([xq]), np.array([0.0]))
        vals.append([b[k][0]*1000 for k in ('nfl','gcl','ipl','inl','opl','rpe')] + [L.bed_depth(bd, np.array([xq]), np.array([0.0]))[0]*1000 for bd in ('svp','icp','dcp')])
    v=np.mean(vals,axis=0)
    print(f'x={xq:5.2f}: nfl {v[0]:5.1f} gcl {v[1]:5.1f} ipl {v[2]:5.1f} inl {v[3]:5.1f} opl {v[4]:5.1f} rpe {v[5]:5.1f} | svp {v[6]:5.1f} icp {v[7]:5.1f} dcp {v[8]:5.1f} | svp-icp {v[7]-v[6]:4.1f} icp-dcp {v[8]-v[7]:4.1f} svp-dcp {v[8]-v[6]:5.1f}')
# NFL around disc at 1.7 mm and along arcade
L = layers.Layers(anat_of(3), 3)
d = L.disc
for ang in (180, 135, 110, 90, 70, 45, 0, -70, -90):
    a=np.deg2rad(ang)
    print('disc ring 1.7 at', ang, 'deg (0=nasal,180=temporal): nfl %.0f label %.0f' % (L.nfl(np.array([d[0]+1.7*np.cos(a)]), np.array([d[1]+1.7*np.sin(a)]))[0]*1000/L.traits['nfl_factor'], L.fibre_label(np.array([d[0]+1.7*np.cos(a)]), np.array([d[1]+1.7*np.sin(a)]))[0]))
for pt in [(0,4.4),(0,2.25),(-2,4.5),(2.4,0),(3.7,0),(-2.25,0),(-6,0),(-4.24,4.24),(2,2),(6.5,0.2),(4.7,2.5)]:
    print(pt, 'nfl %.1f label %.0f axis %.0f' % (L.nfl(np.array([pt[0]]),np.array([pt[1]]))[0]*1000/L.traits['nfl_factor'], L.fibre_label(np.array([pt[0]]),np.array([pt[1]]))[0], np.degrees(L.fibre_axis(np.array([pt[0]]),np.array([pt[1]]))[0])))
