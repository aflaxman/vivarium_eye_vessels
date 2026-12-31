import json,sys; from base import *
def show(rows,top,pat=''):
    L=[]
    for k in next(iter(rows.values())):
        if pat and pat not in k: continue
        r=[rows[x][k] for x in rows if x[:4]=='real']; m=[rows[x][k] for x in rows if x[:4]=='made']
        L.append((abs(auc(r,m)-.5),k,np.nanmean(r),np.nanstd(r),np.nanmean(m),np.nanstd(m),auc(r,m)))
    for _,k,a,b,c,d,e in sorted(L,reverse=True)[:top]: print(f'{k:34s} real {a:9.3f} +- {b:8.3f}  made {c:9.3f} +- {d:8.3f}  AUC {e:.3f}')
if __name__=='__main__': show(json.load(open(sys.argv[1])),int(sys.argv[2]),sys.argv[3] if len(sys.argv)>3 else '')
