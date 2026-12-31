# small machine: random patches as filters (zca-less, normalised), rectified responses pooled over tiles -> logistic with leave-pictures-out CV
import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from load import *
from scipy.signal import fftconvolve
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold
import time
t=time.time()
rng=np.random.default_rng(0)
r,m=first()
A=[read(p) for p in r+m]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]
def filt(size,n):
    F=[]
    while len(F)<n:
        a=A[rng.integers(len(A))]; i,j=rng.integers(0,300-size,2)
        f=a[i:i+size,j:j+size].copy(); f-=f.mean(); s=np.sqrt((f**2).sum())
        if s<20: continue
        F.append(f/s)
    return F
res={}
for size,n in ((3,24),(5,32),(7,40),(11,40),(17,32)):
    F=filt(size,n)
    X=[]
    for a in A:
        b=(a-a.mean())/a.std()
        row=[]
        for f in F:
            c=fftconvolve(b,f[::-1,::-1],mode='valid')
            row+= [np.maximum(c,0).mean(), (np.maximum(c,0)**2).mean(), (np.maximum(-c,0)).mean()]
        X.append(row)
    X=np.array(X); res[size]=X
    aucs=[]
    for s in range(3):
        p=np.zeros(len(y))
        for tr,te in StratifiedKFold(6,shuffle=True,random_state=s).split(X,y):
            c=make_pipeline(StandardScaler(),LogisticRegression(C=0.01,max_iter=2000)).fit(X[tr],y[tr]); p[te]=c.decision_function(X[te])
        aucs.append(roc_auc_score(y,p))
    print(size,n,np.round(aucs,3),round(time.time()-t,1),flush=True)
np.savez('/dev/shm/d/hunt/work_free/clf1.npz',**{f's{k}':v for k,v in res.items()},y=y)
