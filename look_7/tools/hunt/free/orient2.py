# lines along the rows against upright lines, by sector and distance; and the deep picture under the lines of the upper one
import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from load import *
from prof import ridges, hess
from scipy import ndimage as ni
from sklearn.metrics import roc_auc_score
r,m=first(); P=r+m; A=[read(p) for p in P]; U=[read(p.replace('_deep','_upper')) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]; D=np.load('/dev/shm/d/hunt/work_free/D.npy')
def auc(v): 
    v=np.asarray(v); k=np.isfinite(v); return roc_auc_score(y[k],v[k])
def show(name,v):
    v=np.asarray(v,float); a,b=v[y==0],v[y==1]; u=auc(v); print(f'{name:52s} real {np.nanmean(a):8.3f} ({np.nanstd(a):.3f}) made {np.nanmean(b):8.3f} ({np.nanstd(b):.3f}) auc {u:.3f} {"***" if abs(u-.5)>.35 else ""}',flush=True)
rng=np.random.default_rng(0); b=np.zeros((300,300),np.float32); b[::9]=200; b=np.maximum(ni.gaussian_filter(b,1.2)+rng.normal(0,5,(300,300)),0).astype(np.float32); R,th,st=ridges(b); print('test: angle to the rows of lines along the rows',np.degrees(np.median(np.arccos(np.abs(np.cos(th[R]))))))
yy,xx=np.mgrid[:300,:300]
Q=[]
for a,d in zip(A,D):
    R,th,st=ridges(a); R[:8]=R[-8:]=False; R[:,:8]=R[:,-8:]=False
    M=d<=0; cy,cx=ni.center_of_mass(M) if M.any() else (150,150); sec=np.abs(yy-cy)>np.abs(xx-cx)  # above or below
    c2=np.cos(2*th)*st*R; s=st*R
    row=[]
    for lo,hi in ((.1,.35),(.35,.6),(.6,1.),(1.,9)):
        for S in (sec,~sec): K=(d>lo)&(d<=hi)&S; row.append(c2[K].sum()/s[K].sum())
    K=d>.1; row.append(c2[K].sum()/s[K].sum()); 
    for sg in (1.0,2.0,3.0):
        l1,l2,t2=hess(a,sg); w=np.maximum(-l1,0); w2=w*w; row.append((np.cos(2*t2)*w2)[K].sum()/w2[K].sum())
    gx=ni.gaussian_filter(a,.7,order=(0,1)); gy=ni.gaussian_filter(a,.7,order=(1,0)); row.append((gy**2)[K].mean()/(gx**2)[K].mean())
    I=d<-.08; row.append((gy**2)[I].mean()/(gx**2)[I].mean())
    Q.append(row)
Q=np.array(Q); k=0
print('mean of cos(2 angle to the rows) over lines, weighted by strength: + = along the rows')
for lo,hi in ((.1,.35),(.35,.6),(.6,1.),(1.,9)):
    for S in ('above/below','left/right'): show(f'{lo}-{hi} mm {S}',Q[:,k]); k+=1
for n in ('all lines >0.1 mm','hessian scale 10 um','hessian scale 20 um','hessian scale 30 um','gradient energy y/x, vessels','gradient energy y/x, middle'): show(n,Q[:,k]); k+=1
print('deep picture across the lines of the upper picture')
T=np.arange(0,13); C=[]
for a,u,d in zip(A,U,D):
    R,th,st=ridges(u,1.5); R&=d>.1; R[:14]=R[-14:]=False; R[:,:14]=R[:,-14:]=False; i,j=np.nonzero(R); t=th[i,j]; n=(-np.sin(t),np.cos(t)); 
    c=[np.mean([ni.map_coordinates(a,[i+s*q*n[1],j+s*q*n[0]],order=1).mean() for s in (1,-1)]) for q in T]; C.append(np.array(c)/a[d>.1].mean())
C=np.array(C); print('um   ',' '.join(f'{q*10:5d}' for q in T)); print('real ',' '.join(f'{v:5.3f}' for v in C[y==0].mean(0))); print('made ',' '.join(f'{v:5.3f}' for v in C[y==1].mean(0))); print('auc  ',' '.join(f'{auc(C[:,k]):5.2f}' for k in range(len(T))))
show('under the line / 40 um beside',C[:,0]/C[:,4])
