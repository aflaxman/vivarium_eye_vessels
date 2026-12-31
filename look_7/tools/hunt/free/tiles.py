# WHERE does the machine see it: tiles of 0.5 mm, scores by place, groups held out
import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from abl import *
t=time.time()
def tilefeat(V,size=7,n=40,seed=1,ts=50):
    rng=np.random.default_rng(seed); F=[]
    while len(F)<n:
        k=rng.integers(len(V)); i,j=rng.integers(0,300-size,2); f=V[k][i:i+size,j:j+size].copy(); f-=f.mean(); s=np.sqrt((f**2).sum())
        if s<20: continue
        F.append(f/s)
    FF=[sf.rfft2(f[::-1,::-1],(N,N)) for f in F]; h=size//2; X=[]
    for a in V:
        fa=sf.rfft2((a-a.mean())/a.std(),(N,N)); row=[]
        for f in FF:
            c=sf.irfft2(fa*f,(N,N))[h:300+h,h:300+h]; p=np.maximum(c,0)
            for q in (p,p*p,np.maximum(-c,0)): row.append(q.reshape(6,ts,6,ts).mean((1,3)).ravel())
        X.append(np.array(row).T)
    return np.log(np.array(X)+1e-3)   # pics, 36, feat
X=tilefeat(A); print('features',X.shape,round(time.time()-t),flush=True)
sc=np.zeros((2,)+X.shape[:2])
inner=np.zeros((6,6),bool); inner[2:4,2:4]=True
use=~inner.ravel()
for s in range(2):
    for tr,te in StratifiedGroupKFold(5,shuffle=True,random_state=s).split(X[:,0],y,g):
        Z=X[tr][:,use].reshape(-1,X.shape[2]); yy=np.repeat(y[tr],use.sum())
        c=make_pipeline(StandardScaler(),LogisticRegression(C=0.003,max_iter=500)).fit(Z,yy)
        sc[s,te]=c.decision_function(X[te].reshape(-1,X.shape[2])).reshape(len(te),36)
S=sc.mean(0)
print('picture auc (mean over outer tiles)',roc_auc_score(y,S[:,use].mean(1)))
print('tile auc, one tile alone, by place'); print(np.round([roc_auc_score(y,S[:,k]) for k in range(36)],2).reshape(6,6))
np.savez('/dev/shm/d/hunt/work_free/tiles.npz',S=S,X=X,y=y)
o=np.argsort(S[:,use].mean(1)); names=[p[-17:-9] for p in r+m]
print('most real-like:',[names[i] for i in o[:8]]); print('most made-like',[names[i] for i in o[-8:]])
print('made most real-like:',[names[i] for i in o if y[i]==1][:6]); print('real most made-like',[names[i] for i in o if y[i]==0][-6:])
