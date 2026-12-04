import numpy as np, sys, time
sys.path.insert(0, '.')
import layers
from vivarium_eye_vessels.retina import plexus
p = plexus.parameters(None)
theta = np.linspace(0, 2*np.pi, 721)[:-1]
rows = []
t0 = time.time()
N = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
for seed in range(1, N+1):
    anat = plexus.anatomy(np.random.default_rng(seed), p)
    L = layers.Layers(seed, anat)
    r = L.faz_radius(theta); re = L.engine_zone_radius(theta)
    area = 0.5*np.mean(r**2)*2*np.pi; area_e = 0.5*np.mean(re**2)*2*np.pi
    # central subfield thickness: mean total within 0.5 mm
    rr = np.linspace(0.01, 0.5, 26)[:,None]; th = np.linspace(0, 2*np.pi, 25)[None,:-1]
    xy = np.column_stack([(rr*np.cos(th)).ravel(), (rr*np.sin(th)).ravel()])
    t = L.thickness(xy); w = (rr*np.ones_like(th)).ravel()
    tot = sum(t[k] for k in ('nfl','gcl','ipl','inl','opl','onl','pr'))
    inner = sum(t[k] for k in ('nfl','gcl','ipl','inl','opl'))
    cst = (tot*w).sum()/w.sum(); cst_in = (inner*w).sum()/w.sum()
    centre = float(sum(L.thickness(np.array([[0.0,0.0]]))[k][0] for k in ('nfl','gcl','ipl','inl','opl','onl','pr')))
    # check inner retina on the outline
    xo = np.column_stack([r*np.cos(theta), r*np.sin(theta)])[::30]
    tin = L.inner_retina(xo)
    rows.append((seed, area, area_e, cst, cst_in, centre, L.pit, L.eye['t_crit'], tin.mean(), tin.std(), (r/re).max()))
a = np.array(rows)
print('time', time.time()-t0)
print('capillary FAZ area mean %.3f sd %.3f min %.3f max %.3f median %.3f' % (a[:,1].mean(), a[:,1].std(), a[:,1].min(), a[:,1].max(), np.median(a[:,1])))
print('engine zone area mean %.3f sd %.3f' % (a[:,2].mean(), a[:,2].std()))
print('effective diameter um mean %.0f sd %.0f' % ((2e3*np.sqrt(a[:,1]/np.pi)).mean(), (2e3*np.sqrt(a[:,1]/np.pi)).std()))
print('CST mean %.1f sd %.1f; inner CST %.1f sd %.1f; centre %.1f sd %.1f' % (a[:,3].mean(), a[:,3].std(), a[:,4].mean(), a[:,4].std(), a[:,5].mean(), a[:,5].std()))
for col, name in ((3,'CST'),(4,'inner CST'),(5,'centre point')):
    r = np.corrcoef(a[:,1], a[:,col])[0,1]; slope = np.polyfit(a[:,col], a[:,1], 1)[0]
    print('FAZ area vs', name, 'r = %.3f slope %.4f mm2/um' % (r, slope))
print('pit factor mean %.3f sd %.3f min %.2f max %.2f' % (a[:,6].mean(), a[:,6].std(), a[:,6].min(), a[:,6].max()))
print('inner retina on the outline: mean %.1f sd between eyes %.1f, sd within eye %.2f; corr with area %.2f' % (a[:,8].mean(), a[:,8].std(), a[:,9].mean(), np.corrcoef(a[:,8], a[:,1])[0,1]))
print('max ratio capillary/engine radius', a[:,10].max())
print('corr capillary area vs engine area', np.corrcoef(a[:,1], a[:,2])[0,1])
