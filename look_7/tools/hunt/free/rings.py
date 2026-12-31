import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from faz import *
from skimage.morphology import skeletonize
from sklearn.metrics import roc_auc_score
r,m=first(); P=r+m; A=[read(p) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]
Ms=[middle(a) for a in A]; D=[dist(M) for M in Ms]
np.save('/dev/shm/d/hunt/work_free/D.npy',np.array(D,np.float32))
ar=np.array([M.sum()*1e-4 for M in Ms]); print('middle mm2 real',np.round(np.sort(ar[y==0]),2),'made',np.round(np.sort(ar[y==1]),2))
ed=[-9,-.1,0,.1,.2,.35,.6,1.,9]
names=['mean/outer','black<=2','sd7/outer','joints/mm sk','cells4-100/mm2','specks<=2px/mm2','run x/run y at 35%','dy/dx grad ratio']
R=np.full((len(A),len(names),len(ed)-1),np.nan); s8=np.ones((3,3),int)
for i,(a,d) in enumerate(zip(A,D)):
    o=d>.6; q=np.percentile(a,65); B=a>q
    S=skeletonize(B); nb=ni.convolve(S.astype(np.int16),np.ones((3,3),np.int16),mode='constant')*S-S
    J,n=ni.label((nb>=3)&S,s8); jc=np.array(ni.center_of_mass(J>0,J,range(1,n+1))).round().astype(int) 
    H,n=ni.label(~B); ha=np.bincount(H.ravel())[1:]; hk=np.nonzero((ha>=4)&(ha<=100))[0]+1; hc=np.array(ni.center_of_mass(~B,H,hk)).round().astype(int)
    L,n=ni.label(B,s8); la=np.bincount(L.ravel())[1:]; lk=np.nonzero(la<=2)[0]+1; lc=np.array(ni.center_of_mass(B,L,lk)).round().astype(int)
    mu=ni.uniform_filter(a,7); sd=np.sqrt(np.maximum(ni.uniform_filter(a*a,7)-mu*mu,0))
    gx=np.abs(np.diff(a,axis=1,append=a[:,-1:])); gy=np.abs(np.diff(a,axis=0,append=a[-1:]))
    hx=np.zeros_like(B); hx[:,:-1]=B[:,1:]&B[:,:-1]; hy=np.zeros_like(B); hy[:-1]=B[1:]&B[:-1]
    for k,(lo,hi) in enumerate(zip(ed[:-1],ed[1:])):
        M=(d>lo)&(d<=hi); mm=M.sum()*1e-4
        if mm<0.03: continue
        c=lambda pts: M[pts[:,0],pts[:,1]].sum()
        rx=1/(1-hx[M].sum()/max(B[M].sum(),1)); ry=1/(1-hy[M].sum()/max(B[M].sum(),1))
        R[i,:,k]=[a[M].mean()/a[o].mean(),(a[M]<=2).mean(),sd[M].mean()/sd[o].mean(),c(jc)/max(S[M].sum()*.01,.1),c(hc)/mm,c(lc)/mm,rx/ry,gy[M].mean()/gx[M].mean()]
print('distance from the outline mm:',' '.join(f'{lo:>5}..{hi:<5}' for lo,hi in zip(ed[:-1],ed[1:])))
for j,nm in enumerate(names):
    for g,l in ((0,'real'),(1,'made')): print(f'{nm:22s}{l} ',' '.join(f'{v:12.3f}' for v in np.nanmean(R[y==g,j],0)))
    print(f'{"":22s}auc  ',' '.join(f'{roc_auc_score(y[np.isfinite(R[:,j,k])],R[np.isfinite(R[:,j,k]),j,k]):12.2f}' for k in range(len(ed)-1)))
