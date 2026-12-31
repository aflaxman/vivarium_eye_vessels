import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from load import *
from scipy import ndimage as ni
from scipy.stats import rankdata
from sklearn.metrics import roc_auc_score
r,m=first(); P=r+m; A=[read(p) for p in P]; U=[read(p.replace('_deep','_upper')) for p in P]; y=np.r_[np.zeros(len(r)),np.ones(len(m))]; D=np.load('/dev/shm/d/hunt/work_free/D.npy')
def auc(v): 
    v=np.asarray(v,float); k=np.isfinite(v); return roc_auc_score(y[k],v[k])
def show(name,v):
    v=np.asarray(v,float); a,b=v[y==0],v[y==1]; u=auc(v); print(f'{name:52s} real {np.nanmean(a):8.3f} ({np.nanstd(a):.3f}) made {np.nanmean(b):8.3f} ({np.nanstd(b):.3f}) auc {u:.3f} {"***" if abs(u-.5)>.35 else ""}',flush=True)
print('F: borders: mean of a column or row over the mean of the 20 next to it')
for k in (0,1,2,3): 
    show(f'column {k} from the left',[a[:,k].mean()/a[:,5:25].mean() for a in A]); show(f'column {k} from the right',[a[:,299-k].mean()/a[:,275:295].mean() for a in A])
    show(f'row {k} from the top',[a[k].mean()/a[5:25].mean() for a in A]); show(f'row {k} from the bottom',[a[299-k].mean()/a[275:295].mean() for a in A])
print('A: haze'); V=[]
for a,d,u in zip(A,D,U):
    o=d>.15; f=lambda z,n: ni.uniform_filter(z.astype(np.float32),n)
    row=[]
    for n in (9,13):
        mu=f(a,n); sd=np.sqrt(np.maximum(f(a*a,n)-mu*mu,0)); bl=f(a<=2,n); M,Sd=np.median(mu[o]),np.median(sd[o])
        row+=[((mu>.9*M)&(sd<.75*Sd)&o).sum()/o.sum(),((bl<.03)&o).sum()/o.sum(),((mu<.7*M)&o).sum()/o.sum(),((mu>1.1*M)&(sd>1.25*Sd)&o).sum()/o.sum()]
    us=ni.gaussian_filter(u,2.); q=np.zeros_like(us); q[o]=rankdata(us[o])/o.sum(); K=o&(q<.9); mu=ni.gaussian_filter(a,6); sd=np.sqrt(np.maximum(ni.gaussian_filter(a*a,6)-mu*mu,0))
    row+=[np.corrcoef(mu[o],sd[o])[0,1],np.corrcoef(mu[K],sd[K])[0,1]]
    V.append(row)
V=np.array(V); k=0
for n in (90,130):
    for t in ('bright enough but low contrast','no black at all (<3%)','dark (<70% of median mean)','bright and contrasted'): show(f'share of windows {n} um: {t}',V[:,k]); k+=1
show('corr local mean - local sd',V[:,k]); show('the same without the widest 10% of the upper picture',V[:,k+1])
print('B: voids'); W=[]
for a,d in zip(A,D):
    o=d>.15; g=ni.gaussian_filter(a,.7); row=[]
    for q in (75,85):
        B=g>np.percentile(g[o],q); e=ni.distance_transform_edt(~B)[o]; row+=[e.mean()*10,(e>=4).mean()*100,(e>=6).mean()*100,(e>=9).mean()*100]
    K,n=ni.label(a<=3); ka=np.bincount(K.ravel())[1:]; c=np.array(ni.maximum(d,K,range(1,n+1))); ka=ka[c>.15]; row+=[(ka>=3).sum()/(o.sum()*1e-4),np.average(ka,weights=ka),ka[ka>=60].sum()/ka.sum()]
    W.append(row)
W=np.array(W); k=0
for q in (25,15):
    for t in ('mean distance um','area farther than 40 um %','farther than 60 um %','farther than 90 um %'): show(f'to the brightest {q}%: {t}',W[:,k]); k+=1
for t in ('black patches >=3 px /mm2','black patch size, area weighted px','share of black in patches >=60 px'): show(t,W[:,k]); k+=1
