import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from nums import *
from sklearn.metrics import roc_auc_score
r,m=first(); P=r+m; A=[read(p) for p in P]; U=[read(p.replace('_deep','_upper')) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]; D=np.load('/dev/shm/d/hunt/work_free/D.npy')
hp=[u-ni.gaussian_filter(u,3) for u in U]; K=[]
for a,h,d in zip(A,hp,D):
    o=d>.1; b=a-ni.gaussian_filter(a,3); K.append((b[o]*h[o]).sum()/(h[o]**2).sum())
K=np.array(K); print('slope deep per upper (fine part): real %.3f (%.3f) made %.3f (%.3f)'%(K[y==0].mean(),K[y==0].std(),K[y==1].mean(),K[y==1].std()))
dk=K[y==1].mean()-K[y==0].mean()
B=[np.clip(a+(dk if t==0 else -dk)*h,0,255).astype(np.float32) for a,h,t in zip(A,hp,y)]
X=np.array([[ghost(a,u,d)]+[f(a,d) for f in ALL.values()] for a,u,d in zip(A,U,D)]); Y=np.array([[ghost(a,u,d)]+[f(a,d) for f in ALL.values()] for a,u,d in zip(B,U,D)])
np.savez('/dev/shm/d/hunt/work_free/first.npz',X=X,Y=Y,y=y)
print(f'{"number":9s} real  (sd)      made  (sd)     auc  | real+ghost  made-ghost  auc real vs made-ghost   auc real+ghost vs made')
for k,n in enumerate(['ghost']+list(ALL)):
    a,b,c,e=X[y==0,k],X[y==1,k],Y[y==0,k],Y[y==1,k]
    print(f'{n:9s} {a.mean():.3f} ({a.std():.3f})  {b.mean():.3f} ({b.std():.3f}) {roc_auc_score(y,X[:,k]):.3f} | {c.mean():.3f}  {e.mean():.3f}  {roc_auc_score(y,np.r_[a,e]):.3f}  {roc_auc_score(y,np.r_[c,b]):.3f}')
