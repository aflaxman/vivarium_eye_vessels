import numpy as np, sys
sys.path.insert(0, '.')
from grow import grown
import layers
from vivarium_eye_vessels.retina import plexus
state, nodes = grown(2001)
p = plexus.parameters(None)
anat2 = plexus.anatomy(np.random.default_rng(2001), p)
print('anatomy reproducible without growth:', np.allclose(anat2['disc'], state['anat']['disc']), anat2['faz']['radius'], state['anat']['faz']['radius'])
# a reference eye: no traits
anat_ref = dict(disc=np.array([4.7, 0.0]), disc_radius=0.95, faz=dict(radius=0.42, oval=0.0, axis=0.0, lobes=[(0.0,0.0),(0.0,0.0)]))
L = layers.Layers(0, anat_ref)
L.eye.update(thickness=1.0, nfl=1.0, central=0.0, density=1.0, density_svp=1.0, density_icp=1.0, density_dcp=1.0)
L.eye['faz_radius_cap'] = 0.42*0.69; L.eye['t_crit'] = 67.0
ref = L._reference_radius(67.0); fade = np.exp(-((L.eye['faz_radius_cap']/0.7)**2)); L.pit = (L.eye['faz_radius_cap']/ref)**(1/fade)
print('reference radius of 67 um', ref, 'pit factor', L.pit)
def sector(fun, lo, hi, deg, centre=(0,0), n=60):
    r = np.linspace(lo, hi, n)[:,None]; th = np.deg2rad(deg + np.linspace(-45,45,46))[None,:]
    xy = np.column_stack([(centre[0]+r*np.cos(th)).ravel(), (centre[1]+r*np.sin(th)).ravel()])
    w = (r*np.ones_like(th)).ravel()
    v = fun(xy)
    return float((v*w).sum()/w.sum())
ANG = dict(S=90, N=0, I=270, T=180)
print('NFL at 1.7 mm ring around the disc (targets T 72, S 128, N 79, I 133):')
for q, deg in dict(T=180, S=90, N=0, I=270).items():
    th = np.deg2rad(deg + np.linspace(-45,45,91))
    xy = np.column_stack([4.7+1.7*np.cos(th), 1.7*np.sin(th)])
    print('  ', q, round(float(L.nfl(xy).mean()),1), 'slope 1.7->2.5 mm um/mm', round(float((L.nfl(np.column_stack([4.7+2.5*np.cos(th), 2.5*np.sin(th)])).mean()-L.nfl(xy).mean())/0.8),1))
tar = {'nfl': ((22.6,20.1,24.4,16.3),(35.9,46.8,39.5,17.5)), 'gcl': ((53.2,50.8,52.4,47.1),(36.4,41.0,34.9,38.1)), 'ipl': ((41.9,41.9,41.7,40.5),(29.2,31.5,28.1,32.8)), 'inl': ((39.6,39.4,40.7,36.8),(32.5,35.4,32.4,33.9)), 'opl': ((32.2,29.5,34.7,32.0),(25.6,27.9,27.3,27.5)), 'onl': ((67.6,72.6,60.9,66.1),(59.9,57.4,50.7,55.0))}
for name in tar:
    f = lambda xy: L.thickness(xy)[name]
    print(name, 'centre', round(sector(f, 0.001, 0.5, 0)*0.25+sector(f, 0.001, 0.5, 90)*0.25+sector(f, 0.001, 0.5, 180)*0.25+sector(f, 0.001, 0.5, 270)*0.25,1),
          'inner SNIT', [round(sector(f, 0.5, 1.5, ANG[q]),1) for q in 'SNIT'], tar[name][0], 'outer', [round(sector(f, 1.5, 3.0, ANG[q]),1) for q in 'SNIT'], tar[name][1])
tot = lambda xy: sum(L.thickness(xy)[k] for k in ('nfl','gcl','ipl','inl','opl','onl','pr'))
print('total: centre point', tot(np.array([[0.0,0.0]])), 'at 0.5/1/1.5/2 T', [round(float(tot(np.array([[-e,0.0]]))[0]),0) for e in (0.5,1,1.5,2,3)], 'N', [round(float(tot(np.array([[e,0.0]]))[0]),0) for e in (0.5,1,1.5,2,3)])
print('ETDRS totals inner SNIT', [round(sector(tot, 0.5, 1.5, ANG[q]),0) for q in 'SNIT'], '(338.5,337.1,335.1,320.5) outer', [round(sector(tot, 1.5, 3.0, ANG[q]),0) for q in 'SNIT'], '(298,318,290,281)')
# arcades: NFL along the hump ridge
for d in (2,3,4,5,5.5,6,7,8):
    # find max NFL on circle radius d around disc in the superior temporal quadrant
    th = np.deg2rad(np.linspace(90, 180, 181)); xy = np.column_stack([4.7+d*np.cos(th), d*np.sin(th)])
    v = L.nfl(xy); k = v.argmax(); print('  arcade ridge at', d, 'mm from disc centre: NFL', round(float(v[k]),1), 'at', xy[k].round(2))
# depths at 1 mm temporal etc
for e in (0.3, 0.36, 0.5, 1, 2, 3, 4, 5, 6, 7, 8, 10):
    xy = np.array([[-e, 0.02]])
    d = {b: 1000*float(L.bed_depth(b, xy)[0]) for b in ('svp','icp','dcp')}
    t = L.thickness(xy)
    dens = {b: round(float(L.bed_density(b, xy)[0]),1) for b in ('rpc','svp','icp','dcp')}
    print('temporal', e, 'mm: nfl %.0f gcl %.0f ipl %.0f inl %.0f | svp %.0f icp %.0f dcp %.0f | sep s-i %.0f i-d %.0f s-d %.0f | density %s' % (t['nfl'][0], t['gcl'][0], t['ipl'][0], t['inl'][0], d['svp'], d['icp'], d['dcp'], d['icp']-d['svp'], d['dcp']-d['icp'], d['dcp']-d['svp'], dens))
for name, xy in (('2 mm nasal', [2.0, 0.0]), ('3 mm sup of disc', [4.7, 3.0]), ('(0, 0.95)', [0, 0.95])):
    xy = np.array([xy]); t = L.thickness(xy)
    print(name, {k: round(float(v[0]),1) for k, v in t.items()}, {b: round(float(L.bed_density(b, xy)[0]),1) for b in ('rpc','svp','icp','dcp')})
