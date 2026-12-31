import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from head_part import *
from load import first
from sklearn.metrics import roc_auc_score
r,m=first(); P=r+m; A=[read(p) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]; D=[outline(a) for a in A]
def auc(v): return roc_auc_score(y,v)
def show(name,v):
    v=np.asarray(v,float); a,b=v[y==0],v[y==1]; u=auc(v); print(f'{name:60s} real {a.mean():8.4f} ({a.std():.4f}) made {b.mean():8.4f} ({b.std():.4f}) auc {u:.3f}',flush=True)
def runs(a,d,q):
    o=d>.1; B=(a>np.percentile(a[o],q)); hx=(B[:,1:]&B[:,:-1]&o[:,1:]&o[:,:-1]).sum()/(B[:,:-1]&o[:,1:]&o[:,:-1]).sum(); hy=(B[1:]&B[:-1]&o[1:]&o[:-1]).sum()/(B[:-1]&o[1:]&o[:-1]).sum(); return (1-hy)/(1-hx)
for q in (40,50,60,65,70): show(f'mean run along rows / along columns, above p{q}',[runs(a,d,q) for a,d in zip(A,D)])
def gaps(a,d,s=1.3):
    R,th,st=ridges(a,s); K=R&(d>.15); K[:26]=K[-26:]=False; K[:,:26]=K[:,-26:]=False; i,j=np.nonzero(K); nx,ny=-np.sin(th[i,j]),np.cos(th[i,j]); RD=ni.binary_dilation(R,np.array([[0,1,0],[1,1,1],[0,1,0]],bool)); g=[]
    for t in (1,-1):
        f=np.full(len(i),np.nan)
        for q in np.arange(3,26,.5):
            h=RD[np.round(i+t*q*ny).astype(int),np.round(j+t*q*nx).astype(int)]&np.isnan(f); f[h]=q
        g.append(f)
    return np.concatenate(g)
for s in (1.0,1.3,1.6):
    G=[gaps(a,d,s) for a,d in zip(A,D)]
    show(f's{s} narrow (30-45)/ (60-100)',[((g>=3)&(g<4.5)).sum()/((g>=6)&(g<10)).sum() for g in G]); show(f's{s} cv',[np.nanstd(g)/np.nanmean(g) for g in G]); show(f's{s} share within 40 um of the median',[(np.abs(g-np.nanmedian(g))<2).sum()/np.isfinite(g).sum() for g in G])
fr=np.hypot(np.fft.fftfreq(300,.01)[:,None],np.fft.rfftfreq(300,.01)[None])
def bands(a,l0,l1,h0,h1): f=np.abs(np.fft.rfft2(a-a.mean()))**2; return f[(fr>=l0)&(fr<l1)].sum()/f[(fr>=h0)&(fr<h1)].sum()
for b in ((4,6,11,15),(4,6,10,15),(3,6,10,15),(3,7,10,15),(4,6,12,17),(3,6,12,17)): show('bands %s'%(b,),[bands(a,*b) for a in A])
def bmask(a,d,l0,l1,h0,h1):
    K=np.clip((d-.05)/.1,0,1); return bands((a-a[d>.1].mean())*K,l0,l1,h0,h1)
for b in ((4,6,11,15),(3,6,10,15),(3,7,10,15)): show('bands without the middle %s'%(b,),[bmask(a,d,*b) for a,d in zip(A,D)])
show('border rows only',[(a[0].mean()/a[5:25].mean()+a[-1].mean()/a[-25:-5].mean())/2 for a in A]); show('border cols only',[(a[:,0].mean()/a[:,5:25].mean()+a[:,-1].mean()/a[:,-25:-5].mean())/2 for a in A]); show('border all',[np.mean([a[0].mean()/a[5:25].mean(),a[-1].mean()/a[-25:-5].mean(),a[:,0].mean()/a[:,5:25].mean(),a[:,-1].mean()/a[:,-25:-5].mean()]) for a in A])
def bsd(a): return np.mean([a[0].std()/a[5:25].std(),a[-1].std()/a[-25:-5].std(),a[:,0].std()/a[:,5:25].std(),a[:,-1].std()/a[:,-25:-5].std()])
show('border spread',[bsd(a) for a in A])
show('border black share',[np.mean([(a[0]<=2).mean(),(a[-1]<=2).mean(),(a[:,0]<=2).mean(),(a[:,-1]<=2).mean()])/(a[5:-5,5:-5]<=2).mean() for a in A])
