import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from load import *
from scipy import ndimage as ni
from scipy.stats import rankdata
from sklearn.metrics import roc_auc_score
r,m=first(); P=r+m; A=[read(p) for p in P]; U=[read(p.replace('_deep','_upper')) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]
def show(name,v):
    v=np.asarray(v,float); a,b=v[y==0],v[y==1]
    print(f'{name:46s} real {np.nanmean(a):8.3f} ({np.nanstd(a):.3f}) made {np.nanmean(b):8.3f} ({np.nanstd(b):.3f}) auc {roc_auc_score(y,np.nan_to_num(v,nan=np.nanmean(v))):.3f}',flush=True)
rows=[]
yy,xx=np.mgrid[:300,:300]
for a,u in zip(A,U):
    us=ni.gaussian_filter(u,2.0)     # wide vessels of the superficial layer
    ring=(np.hypot(yy-150,xx-150)>75)
    q=np.zeros_like(us); q[ring]=rankdata(us[ring])/ring.sum()
    a1=ni.gaussian_filter(a,2.0); 
    mu=ni.uniform_filter(a,7); sd=np.sqrt(np.maximum(ni.uniform_filter(a*a,7)-mu*mu,0))
    bl=ni.uniform_filter((a<=2).astype(np.float32),7)
    out=[]
    for lo,hi in ((0,.25),(.25,.5),(.5,.75),(.75,.9),(.9,.97),(.97,1.01)):
        M=ring&(q>lo)&(q<=hi)
        out+=[a[M].mean()/a[ring].mean(), sd[M].mean()/sd[ring].mean(), bl[M].mean()]
    out+=[np.corrcoef(a[ring],u[ring])[0,1], np.corrcoef(a1[ring],us[ring])[0,1], np.corrcoef(sd[ring],us[ring])[0,1],np.corrcoef(bl[ring],us[ring])[0,1]]
    rows.append(out)
R=np.array(rows); k=0
for lo in ('0-.25','.25-.5','.5-.75','.75-.9','.9-.97','.97-1'):
    for n in ('mean rel','local sd rel','black share 7x7'):
        show(f'upper rank {lo} deep {n}',R[:,k]); k+=1
for n in ('corr grey','corr smooth','corr localsd-upper','corr black-upper'):
    show(n,R[:,k]); k+=1
