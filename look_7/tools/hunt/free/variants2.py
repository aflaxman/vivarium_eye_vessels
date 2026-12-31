import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from head_part import *
from load import first
from sklearn.metrics import roc_auc_score
r,m=first(); P=r+m; A=[read(p) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]; D=[outline(a) for a in A]
def show(name,v):
    v=np.asarray(v,float); a,b=v[y==0],v[y==1]; u=roc_auc_score(y,v); print(f'{name:60s} real {a.mean():8.4f} ({a.std():.4f}) made {b.mean():8.4f} ({b.std():.4f}) auc {u:.3f}',flush=True)
def runs(B,o):
    hx=(B[:,1:]&B[:,:-1]&o[:,1:]&o[:,:-1]).sum()/(B[:,:-1]&o[:,1:]&o[:,:-1]).sum(); hy=(B[1:]&B[:-1]&o[1:]&o[:-1]).sum()/(B[:-1]&o[1:]&o[:-1]).sum(); return 1/(1-hx),1/(1-hy)
for nm,I in (('outside >0.1 mm',lambda d:d>.1),('0.1-0.6',lambda d:(d>.1)&(d<=.6)),('>0.6',lambda d:d>.6),('in the middle',lambda d:d<-.05)):
    for q in (20,30,40,50):
        V=np.array([runs(a>np.percentile(a[I(d)],q),I(d)) for a,d in zip(A,D)]); W=np.array([runs(a<=np.percentile(a[I(d)],q),I(d)) for a,d in zip(A,D)])
        show(f'{nm}: bright side p{q} x/y',V[:,0]/V[:,1]); show(f'{nm}: dark side p{q} x/y',W[:,0]/W[:,1])
        if q==40 : show('   dark run along x px',W[:,0]); show('   dark run along y px',W[:,1]); show('   bright run along x px',V[:,0]); show('   bright run along y px',V[:,1])
# correlation of neighbours in greys below the median only
def c1(a,d,o):
    b=np.minimum(a,np.median(a[o])); f=lambda dy,dx: np.corrcoef(b[:300-dy,:300-dx][o[:300-dy,:300-dx]&o[dy:,dx:]],b[dy:,dx:][o[:300-dy,:300-dx]&o[dy:,dx:]])[0,1]; return [f(0,1),f(1,0),f(0,2),f(2,0),f(0,3),f(3,0)]
V=np.array([c1(a,d,d>.1) for a,d in zip(A,D)])
for k,n in enumerate(('x1','y1','x2','y2','x3','y3')): show('greys clipped at the median, correlation '+n,V[:,k])
show('x1-y1',V[:,0]-V[:,1]); show('x2-y2',V[:,2]-V[:,3]); show('x3-y3',V[:,4]-V[:,5])
