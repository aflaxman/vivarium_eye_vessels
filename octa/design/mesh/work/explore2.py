import numpy as np, sys
sys.path.insert(0, '.')
from grow import grown
from vivarium_eye_vessels.retina import geometry, plexus, ARTERY, VEIN
for seed in (2001, 57):
    state, nodes = grown(seed)
    anat = state['anat']; pts = state['pts']; n=len(pts)
    g = geometry._of_eye(geometry.parameters(None), anat)
    print('seed', seed, 'caliber', anat['eye']['caliber'], 'faz radius', anat['eye']['faz_radius'], 'disc', anat['disc'], anat['disc_radius'])
    for vt in (ARTERY, VEIN):
        t = state['trees'][vt]
        par, flow = t.par, t.flow
        d = geometry.diameter_um(flow, vt, g)
        for name, box in (('3mm',(0,0,1.5)),('6mm',(0,0,3.0)),('TS',(-4.24,4.24,1.5)),('disc',(anat['disc'][0],anat['disc'][1],2.25))):
            inf = (np.abs(pts[:,0]-box[0])<box[2])&(np.abs(pts[:,1]-box[1])<box[2])
            area = (2*box[2])**2
            out = []
            for D in (10, 12, 15, 20, 25):
                has = par>=0
                root = has & (d < D) & (d[np.maximum(par,0)] >= D)
                # flow of such roots
                out.append((D, round((root&inf).sum()/area,1), round(float(np.median(flow[root&inf]))/0.0346,1) if (root&inf).any() else None))
            print(' ', vt, name, 'subtrees leaving a vessel >= D [D, per mm2, median sites]:', out)
