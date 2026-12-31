import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
from feat1 import auc
import numpy as np
from PIL import Image
from scipy import ndimage as nd
H='/dev/shm/d/hunt/'
P={k:[np.array(Image.open(f'{H}{k}/{i:02d}_deep.png')).astype(float) for i in range(1,n+1)] for k,n in (('real',34),('made',24))}
def row(name,fn):
    r=np.array([fn(a) for a in P['real']]);m=np.array([fn(a) for a in P['made']]); print(f'{name:44s} real {r.mean():8.4f} +- {r.std():7.4f} made {m.mean():8.4f} +- {m.std():7.4f} AUC {auc(r,m):.3f}'); return r,m
for p in (90,95,98,99,99.5,99.8,99.9,99.95,99.99,100): row(f'p{p}',lambda a:np.percentile(a,p))
for p in (99.5,99.8,99.9,99.95,99.99,100): row(f'p{p}/p99',lambda a:np.percentile(a,p)/np.percentile(a,99))
for k in (1.1,1.2,1.3,1.4,1.5): row(f'share of pixels > {k} p99 (per 1000)',lambda a:1000*(a>k*np.percentile(a,99)).mean())
print('mean quantile map: level of made -> level of real')
qs=[50,70,80,90,95,97,98,99,99.5,99.8,99.9,99.95,99.99]
print(' '.join(f'p{q}:{np.mean([np.percentile(a,q) for a in P["made"]]):.0f}->{np.mean([np.percentile(a,q) for a in P["real"]]):.0f}' for q in qs))
# bright spots: local maxima
def spots(a,k=1.25):
    t=k*np.percentile(a,99); mx=(a==nd.maximum_filter(a,3))&(a>t); lab,n=nd.label(a>t,np.ones((3,3))); sz=np.bincount(lab.ravel())[1:] if n else np.array([0]); return n,sz.mean(),sz.max() if n else 0
row('bright spots >1.25 p99 number/mm2',lambda a:spots(a)[0]/9); row('bright spots mean px',lambda a:spots(a)[1]); row('bright spot largest px',lambda a:spots(a)[2])
def peakshape(a):
    t=1.1*np.percentile(a,99); m=(a==nd.maximum_filter(a,3))&(a>t); m[:3]=m[-3:]=0; m[:,:3]=m[:,-3:]=0; y,x=np.nonzero(m); c=a[y,x]
    nb=np.array([a[y+i,x+j]/c for i,j in ((0,1),(0,-1),(1,0),(-1,0))]); return nb[:2].mean(),nb[2:].mean(),np.sort(nb,0)[:2].mean(),np.sort(nb,0)[2:].mean()
for j,nm in enumerate(('beside in x','above/below','two lower','two higher')): row('neighbour of a bright peak, '+nm,lambda a:peakshape(a)[j])
def isolated(a):
    t=1.25*np.percentile(a,99); y,x=np.nonzero(a>t); return np.mean(np.hypot(y-149.5,x-149.5))/100
row('mean distance of bright px from middle mm',isolated)
