import sys,time,json; from base import *
import importlib
mod=importlib.import_module(sys.argv[1]); out=sys.argv[2]; part=sys.argv[3] if len(sys.argv)>3 else 'all'
R=range(1,35); M=range(1,25)
rows={}; t0=time.time()
for kind,ns in (('real',R),('made',M)):
    for n in ns:
        rows[f'{kind}{n:02d}']=mod.numbers(path(kind,n))
json.dump(rows,open(out,'w'))
def show(rows,top=60):
    ks=list(next(iter(rows.values())))
    L=[]
    for k in ks:
        r=[rows[x][k] for x in rows if x[:4]=='real']; m=[rows[x][k] for x in rows if x[:4]=='made']
        m1=[rows[x][k] for x in rows if x[:4]=='made' and int(x[4:])<=12]; 
        L.append((abs(auc(r,m)-.5),k,np.nanmean(r),np.nanstd(r),np.nanmean(m),np.nanstd(m),auc(r,m)))
    for _,k,a,b,c,d,e in sorted(L,reverse=True)[:top]: print(f'{k:34s} real {a:9.3f} +- {b:8.3f}  made {c:9.3f} +- {d:8.3f}  AUC {e:.3f}')
show(rows); print('s',round(time.time()-t0,1))
