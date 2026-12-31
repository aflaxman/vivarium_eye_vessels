# closed dark cells: at which level, at which size; and the depth of cells without a level (flooding)
import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from load import *
from scipy import ndimage as ni
from sklearn.metrics import roc_auc_score
r,m=first(); P=r+m; A=[read(p) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]; D=np.load('/dev/shm/d/hunt/work_free/D.npy')
ed=[1,2,4,7,12,20,35,60,100,200,1000]
# test: a drawing with 5 closed squares of 6x6 inside and 1 open one
b=np.zeros((300,300),bool)
for k in range(6): b[40:48,40+30*k:48+30*k]=True; b[41:47,41+30*k:47+30*k]=False
b[40,42]=False
H,_=ni.label(~b); ha=np.bincount(H.ravel())[1:]; print('test: closed cells of 36 px (5 expected):',(ha==36).sum())
for q in (45,55,60,65,70,75,80):
    R=[]
    for a,d in zip(A,D):
        o=d>.1; B=a>np.percentile(a[o],q); H,n=ni.label(~B); ha=np.bincount(H.ravel())[1:]; c=np.array(ni.maximum(d,H,range(1,n+1)))
        ha=ha[c>.1]; R.append([((ha>=lo)&(ha<hi)).sum()/(o.sum()*1e-4) for lo,hi in zip(ed[:-1],ed[1:])]+[((ha>=4)&(ha<100)).sum()/(o.sum()*1e-4)])
    R=np.array(R)
    print(f'level p{q}: px ',' '.join(f'{lo:4d}-{hi:<4d}' for lo,hi in zip(ed[:-1],ed[1:])),'    4-99')
    for g,l in ((0,'real'),(1,'made')): print('   ',l,'   ',' '.join(f'{v:9.2f}' for v in R[y==g].mean(0)))
    print('    auc     ',' '.join(f'{roc_auc_score(y,R[:,k]):9.2f}' for k in range(R.shape[1])),flush=True)
