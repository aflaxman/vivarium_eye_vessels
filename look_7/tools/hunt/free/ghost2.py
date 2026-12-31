import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from nums import *
from sklearn.metrics import roc_auc_score
r,m=first(); P=r+m; A=[read(p) for p in P]; U=[read(p.replace('_deep','_upper')) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]; D=np.load('/dev/shm/d/hunt/work_free/D.npy')
def auc(v): 
    v=np.asarray(v,float); k=np.isfinite(v); return roc_auc_score(y[k],v[k])
hpA=[a-ni.gaussian_filter(a,3) for a in A]; hpU=[u-ni.gaussian_filter(u,3) for u in U]
M=np.zeros((len(A),7,7))
for i,(a,u,d) in enumerate(zip(hpA,hpU,D)):
    o=(d>.1); o[:4]=o[-4:]=False; o[:,:4]=o[:,-4:]=False; ii,jj=np.nonzero(o); x=a[ii,jj]; x=(x-x.mean())/x.std()
    for p in range(-3,4):
        for q in range(-3,4): z=u[ii+p,jj+q]; M[i,p+3,q+3]=(x*(z-z.mean())/z.std()).mean()
print('correlation deep(y,x) with upper(y+p,x+q), rows p -3..3, columns q -3..3'); 
for t,n in ((0,'real'),(1,'made')): print(n); print(np.array2string(M[y==t].mean(0),precision=3,suppress_small=True,floatmode='fixed'))
def prof(a,R,th):
    i,j=np.nonzero(R); 
    if len(i)<40: return np.full(9,np.nan)
    t=th[i,j]; nx,ny=-np.sin(t),np.cos(t); return np.array([np.mean([ni.map_coordinates(a,[i+s*q*ny,j+s*q*nx],order=1).mean() for s in (1,-1)]) for q in range(0,17,2)])
res={k:[] for k in ('wide vessels (gauss 3 px ridge, top 4%)','bright fine lines (top third)','middle third','weak third','fine, 0.1-0.4 mm','fine, 0.4-0.9 mm','fine, >0.9 mm')}
for a,u,d in zip(A,U,D):
    mu=a[d>.1].mean(); E=np.zeros((300,300),bool); E[17:-17,17:-17]=True; o=(d>.1)&E
    R,th,st=ridges(u,3.0); s=np.where(R&o,st,0); W=s>np.quantile(st[o],.96); ks=list(res); res[ks[0]].append(prof(a,W,th)/mu)
    far=ni.distance_transform_edt(~W)>8; R,th,st=ridges(u,1.5); R=R&o&far; q1,q2=np.quantile(st[R],[1/3,2/3])
    for n,K in zip(ks[1:],(R&(st>=q2),R&(st>=q1)&(st<q2),R&(st<q1),R&(d<=.4),R&(d>.4)&(d<=.9),R&(d>.9))): res[n].append(prof(a,K,th)/mu)
print('deep grey (over its mean) at 0,20,..160 um beside the lines of the upper picture')
for n,v in res.items():
    v=np.array(v); print(f'{n:42s} real',' '.join(f'{x:.2f}' for x in np.nanmean(v[y==0],0)),'| made',' '.join(f'{x:.2f}' for x in np.nanmean(v[y==1],0)),'| auc at 0: %.2f, 0/40um: %.2f'%(auc(v[:,0]),auc(v[:,0]/v[:,2])))
