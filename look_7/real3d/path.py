"""path.py: um of lumen above, for the vessels of the upper slab by the quantiles of shade.py, in simulated eyes; and the length that gives the real shadow."""
import sys; S='SCRATCH'; sys.path.insert(0,S+'/wt/src'); import pickle,numpy as np
from scipy.ndimage import gaussian_filter as G; from vivarium_eye_vessels.octa import truth,depth_scan
from scipy.optimize import brentq
real=(.71,.56,.43)
for e in sys.argv[1:]:
    n,s,meta,L=pickle.load(open(f'{S}/t3c/eyes/pk_{e}.pkl','rb'))[:4]; A=truth.volume(n,s,meta,L,(0.,0.),2.4,456); lum=A['lumen'].astype(np.float32)/truth.UNITS; P=(lum.sum(0)*abs(A['step_mm'][0])*1000)
    f=np.load(f'{S}/t3c/data/{e}.npz'); g=np.exp(f['E'].astype(np.float32)); r=f['r']; q=(r>.6)&(r<1.3); top=G(g[...,20:46].max(-1),(.5,1)); c=np.quantile(top[q],[.9,.95,.98,1.]); P=G(P,(3.27/5.26,)*2)[::2]
    out=[]
    B=P[q&(top<c[0])]; ls=np.arange(8,200,2.)
    for lo,hi,t in zip(c[:-1],[c[1],c[2],1e9],real):
        p=P[q&(top>=lo)&(top<hi)]; R=np.array([np.exp(-p/l).mean()/np.exp(-B/l).mean() for l in ls]); out+=[round(float(np.median(p))),float(ls[np.argmin(abs(R-t))]),round(float(R.min()),2)]
    b=np.median(B)
    print(e,'um of lumen, length (um) for .90-.95, .95-.98, .98-1:',out,'beside',round(float(b)),flush=True)
