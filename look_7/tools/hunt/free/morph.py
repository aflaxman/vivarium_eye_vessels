import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from load import *
from scipy import ndimage as ni
from skimage.morphology import skeletonize
from skimage.measure import label, regionprops_table, euler_number, perimeter
from sklearn.metrics import roc_auc_score
r,m=first(); P=r+m; A=[read(p) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]
def show(name,v):
    v=np.asarray(v,float); a,b=v[y==0],v[y==1]; u=roc_auc_score(y,np.nan_to_num(v,nan=np.nanmean(v)))
    print(f'{name:40s} real {np.nanmean(a):9.4f} ({np.nanstd(a):.4f}) made {np.nanmean(b):9.4f} ({np.nanstd(b):.4f}) auc {u:.3f} {"***" if abs(u-.5)>.35 else ""}',flush=True)
yy,xx=np.mgrid[:300,:300]
K=np.ones((3,3)); 
for sm in (0,0.7):
  for q in (75,85,90,95,98):
    rows=[]
    for a in A:
        g=ni.gaussian_filter(a,sm) if sm else a
        B=g>np.percentile(g,q)
        L=label(B,connectivity=2); n=L.max(); ar=np.bincount(L.ravel())[1:]
        S=skeletonize(B); nb=ni.convolve(S.astype(int),K,mode='constant')*S-1*S
        ends=((nb==1)&S).sum(); joints=label((nb>=3)&S,connectivity=2).max(); 
        t=regionprops_table(L,properties=('area','major_axis_length','minor_axis_length','solidity','eccentricity'))
        big=t['area']>=6
        hol=label(~B,connectivity=1); ha=np.bincount(hol.ravel())[1:]
        rows.append([n/9,np.mean(ar),np.sum(ar.astype(float)**2)/ar.sum(),(ar<=4).mean(),perimeter(B)/B.sum(),S.sum()/B.sum(),ends/S.sum(),joints/S.sum(),t['solidity'][big].mean(),t['eccentricity'][big].mean(),
            (np.pi/4*t['major_axis_length']*t['minor_axis_length']/np.maximum(t['area'],1))[big].mean(), ((ha>=2)&(ha<60)).sum()/9])
    R=np.array(rows); print(f'--- smooth {sm} top {100-q}%')
    for k,nm in enumerate(('pieces/mm2','mean area px','area weighted area','share <=4px','perimeter/area','skeleton/area','ends/skeleton','joints/skeleton','solidity','eccentricity','ellipse/area','small holes/mm2')): show(nm,R[:,k])
