import pickle, numpy as np, pandas as pd, sys
sys.path.insert(0, '../proto')
from vivarium_eye_vessels.retina import plexus, geometry, network, ARTERY, VEIN
for seed in (2001, 57):
    state, nodes = pickle.load(open(f'../cache/eye{seed}.pkl','rb'))
    anat = state['anat']
    print('seed', seed, 'disc', anat['disc'], 'r', anat['disc_radius'], 'cup', anat['cup_radius'])
    print(' eye', anat['eye'])
    print(' faz', anat['faz'])
    print(' nodes cols', list(nodes.columns), nodes.dtypes.to_dict())
    print(' attrs', list(nodes.attrs.keys()), nodes.attrs['stats'] if 'stats' in nodes.attrs else None)
    t = state['trees'][ARTERY]
    print(' art pressure finite', np.isfinite(t.pressure).sum(), 'range', np.nanmin(t.pressure[np.isfinite(t.pressure)]), np.nanmax(t.pressure[np.isfinite(t.pressure)]))
    tv = state['trees'][VEIN]
    print(' ven pressure range', np.nanmin(tv.pressure[np.isfinite(tv.pressure)]), np.nanmax(tv.pressure[np.isfinite(tv.pressure)]))
    w = state['mesh']['weight']
    print(' weight sum', w.sum(), 'unique small', np.unique(np.round(w,4))[:10])
    d = 2000*nodes['radius']
    print(' diameters um: min', d.min(), 'median', d.median(), 'max', d.max())
    seg = network.segments(nodes)
    print(' segs', len(seg), seg['length'].sum(), seg.columns.tolist())
    print(' key', geometry._eye_key(state))
    # flows
    print(' root flows', nodes.loc[nodes['parent']<0, ['vtype','flow','radius','x','y']])
