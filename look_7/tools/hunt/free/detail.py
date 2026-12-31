import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from head_part import *
from load import first
from sklearn.metrics import roc_auc_score
import importlib.util
def mod(n):
    s=importlib.util.spec_from_file_location(n,f'/dev/shm/d/hunt/work_free/{n}.py'); q=importlib.util.module_from_spec(s); s.loader.exec_module(q); return q
n7,n4=mod('n7_gaps'),mod('n4_grain')
r,m=first(); P=r+m; A=[read(p) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]; D=[outline(a) for a in A]
print('BORDER: row k from an edge / mean of rows 5-24: mean, spread, black share; correlation with the row next to it'); 
def edge(a,k,side):
    b={'top':a,'bottom':a[::-1],'left':a.T,'right':a.T[::-1]}[side]; w=b[5:25]; return b[k].mean()/w.mean(), b[k].std()/w.std(1).mean(), (b[k]<=2).mean()/(w<=2).mean(), np.corrcoef(b[k],b[k+1])[0,1], np.percentile(b[k],90)/np.percentile(w,90)
for side in ('top','bottom','left','right'):
    for k in (0,1,2,8):
        V=np.array([edge(a,k,side) for a in A]); print(f'{side:7s}{k} real',np.round(V[y==0].mean(0),3),'made',np.round(V[y==1].mean(0),3),'auc',np.round([roc_auc_score(y,V[:,j]) for j in range(5)],2))
print('GAPS: share of the next lines by distance'); G=[n7.gaps(a,d) for a,d in zip(A,D)]; e=np.arange(4,17,1.)
H=np.array([[((g>=x)&(g<x+1)).mean() for x in e] for g in G]); 
for j,x in enumerate(e): print(f'  {x*10:.0f}-{x*10+10:.0f} um real {H[y==0,j].mean():.4f} made {H[y==1,j].mean():.4f} made/real {H[y==1,j].mean()/H[y==0,j].mean():.2f} auc {roc_auc_score(y,H[:,j]):.2f}')
print('median distance real %.1f made %.1f um'%(10*np.mean([np.nanmedian(g) for g,t in zip(G,y) if t==0]),10*np.mean([np.nanmedian(g) for g,t in zip(G,y) if t==1])))
print('GRAIN: made pictures blurred along the rows by a Gauss of s px (then the same number)')
for s in (0,.2,.3,.4,.5,.6):
    v=[n4.value(ni.gaussian_filter1d(a,s,axis=1) if s else a,d) for a,d,t in zip(A,D,y) if t==1]; print(f'  s {s}: {np.mean(v):.3f}')
print('  real %.3f'%np.mean([n4.value(a,d) for a,d,t in zip(A,D,y) if t==0]))
