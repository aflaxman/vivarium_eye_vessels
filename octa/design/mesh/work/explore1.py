import numpy as np, sys
sys.path.insert(0, '.')
from grow import grown
from vivarium_eye_vessels.retina import geometry, plexus, ARTERY, VEIN
state, nodes = grown(2001)
print(state.keys())
print({k:(v.shape if hasattr(v,'shape') else type(v)) for k,v in state['mesh'].items()})
anat = state['anat']
print({k:(v if not isinstance(v,(dict,list)) else '...') for k,v in anat.items()})
print(anat['eye']); print(anat['faz'])
print(nodes.columns.tolist(), nodes.attrs.keys())
print(nodes.head())
pts = state['pts']; n=len(pts)
g = geometry.parameters(None)
print('q_min', g['q_min'], g['capillary'], g['twig'])
for vt in (ARTERY, VEIN):
    t = state['trees'][vt]
    par, flow = t.par, t.flow
    w = state['mesh']['weight']
    drawn = (flow >= g['q_min']) & t.attached
    drawn[t.root]=True
    infield = (np.abs(pts[:,0])<1.5)&(np.abs(pts[:,1])<1.5)
    r = np.hypot(pts[:,0], pts[:,1])
    # node table sites
    nt = nodes[(nodes.vtype==vt)&(nodes.site>=0)]
    sites_drawn = np.zeros(n,bool); sites_drawn[nt.site.values]=True
    print(vt, 'drawn by rule', drawn.sum(), 'in table', sites_drawn.sum(), 'agree', (drawn==sites_drawn).mean())
    nchild = np.bincount(par[par>=0], minlength=n)
    leaf_full = (nchild==0)
    dchild = np.bincount(par[(par>=0)&sites_drawn], minlength=n)
    term = sites_drawn & (dchild==0)
    subroot = (~sites_drawn) & (par>=0) & sites_drawn[np.maximum(par,0)]
    print(' in 3mm field: sites', infield.sum(), 'full leaves', (leaf_full&infield).sum()/9, '/mm2; drawn terminals', (term&infield).sum()/9, 'sub-qmin subtrees', (subroot&infield).sum()/9, 'sub on terminal', (subroot&infield&term[np.maximum(par,0)]).sum()/9)
    # weight in field
    print(' weight sum in field', w[infield].sum(), 'per mm2', w[infield].sum()/9, 'weights unique', np.unique(np.round(w[infield],4))[:5])
    print(' pressure range', np.nanmin(t.pressure[np.isfinite(t.pressure)]), np.nanmax(t.pressure[np.isfinite(t.pressure)]))
print('vascular_time', state['vascular_time'][:5], state['time_days'], state['step'])
print('total weight', state['mesh']['weight'].sum())
