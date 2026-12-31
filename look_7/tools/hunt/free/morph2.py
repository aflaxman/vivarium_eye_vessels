import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from load import *
from scipy import ndimage as ni
from skimage.morphology import skeletonize
from sklearn.metrics import roc_auc_score
import time
t0=time.time()
r,m=first(); P=r+m; A=[read(p) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]
def show(name,v):
    v=np.asarray(v,float); a,b=v[y==0],v[y==1]; u=roc_auc_score(y,np.nan_to_num(v,nan=np.nanmean(v)))
    print(f'{name:34s} real {np.nanmean(a):9.4f} ({np.nanstd(a):.4f}) made {np.nanmean(b):9.4f} ({np.nanstd(b):.4f}) auc {u:.3f} {"***" if abs(u-.5)>.35 else ""}',flush=True)
K=np.ones((3,3)); s8=np.ones((3,3),int)
ne=np.array([[1,1],[1,1]])
for q in (65,75,85,90,95,98):
    rows=[]
    for a in A:
        B=a>np.percentile(a,q)
        L,n=ni.label(B,s8); ar=np.bincount(L.ravel())[1:].astype(float)
        S=skeletonize(B); nb=ni.convolve(S.astype(np.int16),K.astype(np.int16),mode='constant')*S-S
        ends=((nb==1)&S).sum(); joints=ni.label((nb>=3)&S,s8)[1]
        H,_=ni.label(~B); ha=np.bincount(H.ravel())[1:]
        # neighbours inside: core pixels (all 8 neighbours bright)
        core=ni.binary_erosion(B,s8).sum()/B.sum()
        hx=(B[:,1:]&B[:,:-1]).sum()/B.sum(); hy=(B[1:]&B[:-1]).sum()/B.sum(); d1=(B[1:,1:]&B[:-1,:-1]).sum()/B.sum()
        run_x=1/(1-hx); run_y=1/(1-hy)
        rows.append([n/9,(ar<=2).sum()/9,(ar<=4).mean(),(ar[ar>=30].sum())/ar.sum(),(ar[ar>=80].sum())/ar.sum(),S.sum()/B.sum(),ends/S.sum(),joints/S.sum(),((ha>=1)&(ha<=3)).sum()/9,((ha>=4)&(ha<=20)).sum()/9,((ha>20)&(ha<=100)).sum()/9,core,run_x,run_y,run_x/run_y])
    R=np.array(rows); print(f'--- top {100-q}%  {time.time()-t0:.0f}s')
    for k,nm in enumerate(('pieces/mm2','pieces <=2 px /mm2','share pieces <=4px','area in pieces>=30','area in pieces>=80','skeleton/area','ends/skeleton','joints/skeleton','holes 1-3 px/mm2','holes 4-20 px/mm2','holes 21-100/mm2','core share','mean run along x px','mean run along y px','run x / run y')): show(nm,R[:,k])
