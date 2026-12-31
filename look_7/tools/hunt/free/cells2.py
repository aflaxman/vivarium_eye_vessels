# do the closed cells come from the power spectrum? shape of the cells; map of local contrast; noise in the middle
import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from load import *
from scipy import ndimage as ni
from sklearn.metrics import roc_auc_score
r,m=first(); P=r+m; A=[read(p) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]; D=np.load('/dev/shm/d/hunt/work_free/D.npy')
def auc(v): 
    v=np.asarray(v); k=np.isfinite(v); return roc_auc_score(y[k],v[k])
def show(name,v):
    v=np.asarray(v,float); a,b=v[y==0],v[y==1]; u=auc(v); print(f'{name:52s} real {np.nanmean(a):8.3f} ({np.nanstd(a):.3f}) made {np.nanmean(b):8.3f} ({np.nanstd(b):.3f}) auc {u:.3f} {"***" if abs(u-.5)>.35 else ""}',flush=True)
def cells(a,o,q=65,lo=4,hi=100):
    B=a>np.percentile(a[o],q); H,n=ni.label(~B); ha=np.bincount(H.ravel())[1:]; c=np.array(ni.maximum(o,H,range(1,n+1))); return H,np.nonzero((ha>=lo)&(ha<hi)&(c>0))[0]+1,ha
def phase(a,seed):
    rng=np.random.default_rng(seed); f=np.fft.rfft2(a); q=np.fft.rfft2(rng.normal(size=a.shape)); return np.fft.irfft2(np.abs(f)*q/np.abs(q),a.shape)
n0=[];n1=[];El=[];Ang=[];Ar=[];U=[]
for i,(a,d) in enumerate(zip(A,D)):
    o=d>.1; H,k,ha=cells(a,o); mm=o.sum()*1e-4; n0.append(len(k)/mm)
    p=phase(a,i); _,k1,_=cells(p,np.ones_like(o)); n1.append(len(k1)/9)
    e=[];an=[]
    ob=ni.find_objects(H)
    for q in k:
        if ha[q-1]<10: continue
        s=ob[q-1]; yy,xx=np.nonzero(H[s]==q); c=np.cov(np.vstack([xx,yy])); w,v=np.linalg.eigh(c+np.eye(2)/12); e.append(np.sqrt(w[1]/w[0])); an.append(v[0,1]**2-v[1,1]**2)
    El.append(np.mean(e)); Ang.append(np.mean(an)); Ar.append(np.mean(ha[k-1]))
show('cells 4-99 px /mm2 at p65',n0); show('same after shuffling the phases',n1); show('elongation of the cells',El); show('long axis along rows (+) or upright (-)',Ang); show('mean area px',Ar)
# local contrast maps
for s in (6,10,16,25):
    V=[]
    for a,d in zip(A,D):
        o=(d>.15).astype(float); w=ni.gaussian_filter(o,s); mu=ni.gaussian_filter(a*o,s)/np.maximum(w,1e-6); q=ni.gaussian_filter(a*a*o,s)/np.maximum(w,1e-6)-mu*mu; sd=np.sqrt(np.maximum(q,0)); K=(d>.15)&(w>.5); V.append([sd[K].std()/sd[K].mean(),mu[K].std()/mu[K].mean(),np.corrcoef(mu[K],sd[K])[0,1],(sd[K]/mu[K]).std()])
    V=np.array(V)
    for j,n in enumerate(('spread of local sd','spread of local mean','corr local mean-sd','spread of sd/mean')): show(f'{n}, window {s*10} um',V[:,j])
# noise in the middle
Z=[]
for a,d in zip(A,D):
    I=d<-.08; mu,sd=a[I].mean(),a[I].std(); b=(a-mu)/sd
    c=lambda dy,dx:(b[:300-dy or None,:300-dx or None]*b[dy:,dx:])[I[:300-dy or None,:300-dx or None]&I[dy:,dx:]].mean()
    Z.append([mu,sd/mu,c(0,1),c(1,0),c(0,2),c(2,0),c(1,1),c(0,3),c(3,0),((b[I])**3).mean(),np.percentile(a[I],99)/mu])
Z=np.array(Z)
for j,n in enumerate(('middle mean','sd/mean','acf x1','acf y1','acf x2','acf y2','acf diag','acf x3','acf y3','skewness','p99/mean')): show('dark middle '+n,Z[:,j])
