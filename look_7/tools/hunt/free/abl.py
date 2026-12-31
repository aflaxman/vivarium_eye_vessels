# what does a small filter machine need? variants of the pictures
import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from load import *
import scipy.fft as sf, time
from scipy import ndimage as ni
from scipy.stats import rankdata
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold
r,m=first(); A=[read(p) for p in r+m]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]
g=np.r_[np.arange(len(r)),1000+np.arange(len(m))//2]
N=324
def machine(V,size=7,n=36,seed=0,mask=None,pool=None):
    rng=np.random.default_rng(seed)
    F=[]
    tries=0
    while len(F)<n and tries<20000:
        tries+=1
        k=rng.integers(len(V)); a=V[k]; i,j=rng.integers(0,300-size,2)
        if mask is not None and not mask[k][i:i+size,j:j+size].all(): continue
        f=a[i:i+size,j:j+size].copy(); f=f-f.mean(); s=np.sqrt((f**2).sum())
        if s<1e-3*a.std()*size: continue
        F.append(f/s)
    FF=[sf.rfft2(f[::-1,::-1],(N,N)) for f in F]
    X=[]
    h=size//2
    for k,a in enumerate(V):
        M=mask[k] if mask is not None else np.ones((300,300),bool)
        M=M.copy(); M[:h+1]=0; M[-h-1:]=0; M[:,:h+1]=0; M[:,-h-1:]=0
        mu,sd=a[M].mean(),a[M].std()
        fa=sf.rfft2((a-mu)/sd,(N,N))
        row=[]
        for f in FF:
            c=sf.irfft2(fa*f,(N,N))[h:300+h,h:300+h][M]
            p=np.maximum(c,0)
            row+=[p.mean(),(p*p).mean(),np.maximum(c-2,0).mean()]
        X.append(row)
    return np.log(np.array(X)+1e-3)
def auc(X,C=0.01):
    out=[]
    for s in range(4):
        p=np.zeros(len(y))
        for tr,te in StratifiedGroupKFold(6,shuffle=True,random_state=s).split(X,y,g):
            c=make_pipeline(StandardScaler(),LogisticRegression(C=C,max_iter=3000)).fit(X[tr],y[tr]); p[te]=c.decision_function(X[te])
        out.append(roc_auc_score(y,p))
    return np.mean(out)
def rank(a): return (rankdata(a.ravel()).reshape(a.shape)/a.size).astype(np.float32)
def phase(a,seed):
    rng=np.random.default_rng(seed); f=np.fft.rfft2(a); q=np.fft.rfft2(rng.normal(size=a.shape)); return np.fft.irfft2(np.abs(f)*q/np.abs(q),a.shape).astype(np.float32)
def local(a,s=8):
    mu=ni.gaussian_filter(a,s); sd=np.sqrt(ni.gaussian_filter((a-mu)**2,s)); return (a-mu)/(sd+1)
if __name__=='__main__':
    t=time.time()
    V={'as is':A,'rank':[rank(a) for a in A],'phase random':[phase(a,i) for i,a in enumerate(A)],
       'local contrast':[local(a) for a in A],
       'top20 binary':[(a>np.percentile(a,80)).astype(np.float32) for a in A],
       'top8 binary':[(a>np.percentile(a,92)).astype(np.float32) for a in A],
       'black binary':[(a<=np.percentile(a,30)).astype(np.float32) for a in A],
       'low greys':[np.minimum(a,25) for a in A],
       'smooth1.5':[ni.gaussian_filter(a,1.5) for a in A],
       'highpass1':[a-ni.gaussian_filter(a,1.0) for a in A]}
    for k,v in V.items():
        X=machine(v); print(f'{k:16s} {auc(X):.3f}  {time.time()-t:.0f}s',flush=True)
