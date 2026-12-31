import numpy as np
import n1_imprint as n1, n7_row_shift as n7, n6_along_x as n6
from common import auc
from scipy import ndimage as ndi
D='/dev/shm/d/hunt/'; n=300; rng=np.random.default_rng(0)
Y,X=np.mgrid[-7:8,-10:11]; ker=np.exp(-X**2/2/1.2**2)-.5*np.exp(-X**2/2/2.4**2); ker-=ker.mean()
def jit(a,ok):
    """the ten plainest upright pieces of line, 15 px long: how far the middle of the line in a row lies from the mean of the rows before and after"""
    r=np.where(ok,ndi.convolve(a,ker),-1e9); J=[]
    for _ in range(10):
        cy,cx=np.unravel_index(r.argmax(),r.shape); s=a[cy-7:cy+8,cx-3:cx+4]; c=((s**2+1e-3)*np.arange(-3,4)).sum(1)/(s**2+1e-3).sum(1); J.append((c[1:-1]-(c[:-2]+c[2:])/2).std()); r[max(cy-15,0):cy+16,max(cx-6,0):cx+7]=-1e9
    return np.mean(J)
S={'real':[],'made':[]}
for k,N in (('real',34),('made',24)):
    for i in range(1,N+1):
        a=n1.load(D+'%s/%02d_deep.png'%(k,i)); ok=n1.frame(a,20)&(n1.distance(a)>15); S[k].append([jit(a,ok),jit(a.T,ok.T)])
R,M=np.array(S['real']),np.array(S['made'])
for j,nm in enumerate(('upright lines, row to row','level lines, column to column')): print('%.3f %s real %.3f (%.3f) made %.3f (%.3f) px'%(auc(R[:,j],M[:,j]),nm,R[:,j].mean(),R[:,j].std(ddof=1),M[:,j].mean(),M[:,j].std(ddof=1)))
T={}
for i in range(1,25,3):
    a=n1.load(D+'made/%02d_deep.png'%i)
    for sd in (0,3,6,9): b=np.clip(a+ndi.gaussian_filter1d(rng.normal(0,sd,a.shape),.7,axis=1),0,None) if sd else a; T.setdefault(sd,[]).append((n7.number(b),n6.number(b)))
print('made with noise of its own in every row, sd 0 3 6 9 greys -> n7, n6',{k:np.mean(v,0).round(3).tolist() for k,v in T.items()})
