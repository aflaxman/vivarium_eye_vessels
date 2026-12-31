# cross correlation deep-upper by lag and by band of the upper picture
import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from load import *
from scipy import ndimage as ni
from sklearn.metrics import roc_auc_score
r,m=first(); P=r+m; A=[read(p) for p in P]; U=[read(p.replace('_deep','_upper')) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]
yy,xx=np.mgrid[:300,:300]; ring=np.hypot(yy-150,xx-150)>75
def pcorr(a,u,dy,dx,M):
    b=np.roll(np.roll(u,dy,0),dx,1); K=M.copy(); 
    if dy>0:K[:dy]=0
    if dy<0:K[dy:]=0
    if dx>0:K[:,:dx]=0
    if dx<0:K[:,dx:]=0
    return np.corrcoef(a[K],b[K])[0,1]
lags=[0,1,2,3,4,5,6,8,10,15,20,30]
for name,fu in (('all',lambda u:u),('fine (u - gauss3)',lambda u:u-ni.gaussian_filter(u,3)),('coarse gauss3',lambda u:ni.gaussian_filter(u,3))):
    V=[fu(u) for u in U]
    print(name); 
    for ax in ('x','y'):
        T=np.array([[np.mean([pcorr(a,v,*( (0,s*l) if ax=='x' else (s*l,0)),ring) for s in ((1,-1) if l else (1,))]) for l in lags] for a,v in zip(A,V)])
        print(ax,'lag um ',' '.join(f'{l*10:6d}' for l in lags)); 
        for k in (0,1): print('real' if k==0 else 'made',' '.join(f'{v:6.3f}' for v in T[y==k].mean(0)),'sd0 %.3f'%T[y==k,0].std())
        print('auc    ',' '.join(f'{roc_auc_score(y,T[:,j]):6.2f}' for j in range(len(lags))),flush=True)
