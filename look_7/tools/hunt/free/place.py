# the two bands by place; correlation between the numbers; what they give together
import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from nums import *
from sklearn.metrics import roc_auc_score
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import StratifiedGroupKFold
r,m=first(); P=r+m; A=[read(p) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]; D=np.load('/dev/shm/d/hunt/work_free/D.npy'); g=np.r_[np.arange(len(r)),1000+np.arange(len(m))//2]
fr=np.hypot(np.fft.fftfreq(300,.01)[:,None],np.fft.rfftfreq(300,.01)[None])
def bp(a,lo,hi): return np.fft.irfft2(np.fft.rfft2(a-a.mean())*((fr>=lo)&(fr<hi)),a.shape)
ed=[.1,.35,.6,1.,9]
lo=np.array([[ (bp(a,4,6)[(d>x)&(d<=z)]**2).mean()/a[(d>x)&(d<=z)].var() for x,z in zip(ed[:-1],ed[1:])] for a,d in zip(A,D)]); hi=np.array([[ (bp(a,11,15)[(d>x)&(d<=z)]**2).mean()/a[(d>x)&(d<=z)].var() for x,z in zip(ed[:-1],ed[1:])] for a,d in zip(A,D)])
for nm,V in (('170-250 um / all',lo),('67-91 um / all',hi),('ratio',lo/hi)):
    print(nm,'| distance',' '.join(f'{x}-{z}' for x,z in zip(ed[:-1],ed[1:])),'real',np.round(V[y==0].mean(0),4),'made',np.round(V[y==1].mean(0),4),'auc',np.round([roc_auc_score(y,V[:,k]) for k in range(4)],2))
print('finer: ratio of power made/real by band, >0.1 mm part')
b=[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,18,20,22,25]
W=np.array([[ (bp(a,x,z)[d>.1]**2).mean()/a[d>.1].var() for x,z in zip(b[:-1],b[1:])] for a,d in zip(A,D)])
for k in range(len(b)-1): print(f'  {b[k]}-{b[k+1]} /mm ({1000/b[k+1]:.0f}-{1000/b[k]:.0f} um): made/real {W[y==1,k].mean()/W[y==0,k].mean():.3f} auc {roc_auc_score(y,W[:,k]):.2f}')
z=np.load('first.npz'); X=z['X']; names=['ghost','cells','joints','bands','along','couple','haze','dark','ringsd','border']
Z=X.copy()
for t in (0,1): Z[y==t]=(Z[y==t]-Z[y==t].mean(0))/Z[y==t].std(0)
C=np.corrcoef(Z.T); print('correlation within a kind'); print('          '+' '.join(f'{n[:6]:>6s}' for n in names)); 
for k,n in enumerate(names): print(f'{n:9s} '+' '.join(f'{v:6.2f}' for v in C[k]))
def cv(X,C=.1):
    o=[]
    for s in range(5):
        p=np.zeros(len(y))
        for tr,te in StratifiedGroupKFold(6,shuffle=True,random_state=s).split(X,y,g): p[te]=make_pipeline(StandardScaler(),LogisticRegression(C=C)).fit(X[tr],y[tr]).decision_function(X[te])
        o.append(roc_auc_score(y,p))
    return np.mean(o)
print('together without ghost',round(cv(X[:,1:]),3),' without ghost,cells,joints,bands',round(cv(X[:,4:]),3),' bands+cells',round(cv(X[:,[1,3]]),3))
