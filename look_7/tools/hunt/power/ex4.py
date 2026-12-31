"""the 2D power as a table over |fx|,|fy|, real against made, outside the dark middle and inside it; and by angle at long waves"""
import numpy as np
from common import *
from scipy import ndimage as ndi
y=np.array([h.startswith('made') for h in HALF1])
n=300; inner=np.zeros((n,n),bool); inner[8:-8,8:-8]=True
f=np.fft.fftfreq(n); FY,FX=np.meshgrid(f,f,indexing='ij'); rad=np.hypot(FX,FY)
edges=np.array([0,.01,.02,.035,.05,.07,.1,.14,.19,.25,.32,.4,.5001])
ix=np.digitize(np.abs(FX),edges)-1; iy=np.digitize(np.abs(FY),edges)-1; K=len(edges)-1
def table(P): return np.bincount((iy*K+ix).ravel(),P.ravel(),K*K).reshape(K,K)/np.bincount((iy*K+ix).ravel(),minlength=K*K).reshape(K,K)
ang=np.degrees(np.arctan2(np.abs(FX),np.abs(FY)))    # 0: the wave runs along y, that is a line along x
TO,TI,AN=[],[],[]
from scipy.stats import skew
for h in HALF1:
    a=load(ROOT+h+'_deep.png'); d=distance(a)
    for L,reg in ((TO,inner&(d>12)),(TI,inner&(d<-8))):
        W=ndi.gaussian_filter(reg.astype(float),4)*reg
        mu=(a*W).sum()/W.sum(); b=(a-mu)*W
        P=np.abs(np.fft.fft2(b))**2/(W**2).sum()/mu**2
        L.append(table(P))
        if L is TO:
            AN.append([[P[(rad>1/l2)&(rad<=1/l1)&(ang>=t1)&(ang<t2)].mean() for t1,t2 in ((0,4),(4,10),(10,20),(20,35),(35,55),(55,70),(70,80),(80,86),(86,90.1))] for l1,l2 in ((2.2,3.2),(3.2,4.5),(4.5,6.5),(6.5,9),(9,13),(13,20),(20,33),(33,60))])
TO,TI,AN=map(np.array,(TO,TI,AN))
np.savez('ex4_tables.npz',TO=TO,TI=TI,AN=AN,y=y)
cen=(edges[:-1]+edges[1:])/2
for nm,T in (('OUTSIDE',TO),('INSIDE THE DARK MIDDLE',TI)):
    L=np.log(T); r,m=L[~y],L[y]
    print(nm,': mean power made / mean power real, columns = wave along x (1/px), rows = wave along y')
    print('        '+' '.join('%5.3f'%c for c in cen))
    for i in range(K): print('%5.3f   '%cen[i]+' '.join('%5.2f'%np.exp(m[:,i,j].mean()-r[:,i,j].mean()) for j in range(K)))
    print('   AUC')
    for i in range(K): print('%5.3f   '%cen[i]+' '.join('%5.2f'%auc(r[:,i,j],m[:,i,j]) for j in range(K)))
print('by angle of the wave from y (first = lines along x): made/real, then AUC')
L=np.log(AN); 
for i,l in enumerate(((2.2,3.2),(3.2,4.5),(4.5,6.5),(6.5,9),(9,13),(13,20),(20,33),(33,60))):
    print('wave %s px'%(l,),' '.join('%5.2f'%np.exp(L[y][:,i,j].mean()-L[~y][:,i,j].mean()) for j in range(9)),'   ',' '.join('%5.2f'%auc(L[~y][:,i,j],L[y][:,i,j]) for j in range(9)))
    print('        real power by angle, mean 1:',' '.join('%5.2f'%(np.exp(L[~y][:,i,j].mean())/np.exp(L[~y][:,i].mean())) for j in range(9)))
