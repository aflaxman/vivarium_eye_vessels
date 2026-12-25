"""What parts the published deep pictures from a version of mine most: python scatter_read.py FILE.json VERSION [HOW_MANY] [OTHER VERSIONS]"""
import sys, json, numpy as np
D=json.load(open(sys.argv[1])); v=sys.argv[2]; most=int(sys.argv[3]) if len(sys.argv)>3 else 40; others=sys.argv[4:] or [k for k in D if k not in ("published",v)]
names=list(next(iter(D["published"].values()))); M={k:np.array([[p[n] for n in names] for p in D[k].values()],float) for k in D}
P=M["published"]; mp,sp=np.nanmean(P,0),np.nanstd(P,0,ddof=1)
def z(A): return (np.nanmean(A,0)-mp)/np.sqrt((sp**2+np.nanstd(A,0,ddof=1)**2)/2+(.01*np.abs(mp))**2+1e-12)
Z={k:z(M[k]) for k in M if k!="published"}; o=np.argsort(-np.abs(np.nan_to_num(Z[v])))
apart=lambda A,i: max(np.nanmin(A[:,i])-np.nanmax(P[:,i]),np.nanmin(P[:,i])-np.nanmax(A[:,i]))>0
print(f"{'':28s} published mean (least-most)      {v}: mean (least-most)   z  apart |",*[f"{k:>7s}" for k in others])
for i in o[:most]: print(f"{names[i]:28s} {mp[i]:7.3f} ({P[:,i].min():.3f}-{P[:,i].max():.3f})   {np.nanmean(M[v][:,i]):7.3f} ({np.nanmin(M[v][:,i]):.3f}-{np.nanmax(M[v][:,i]):.3f}) {Z[v][i]:+5.1f} {'*' if apart(M[v],i) else ' '} |",*[f"{Z[k][i]:+7.1f}" for k in others])
print("mean |z| over all:",{k:round(float(np.nanmean(np.abs(Z[k]))),2) for k in Z}); print("coefficients whose ranges do not meet, of",len(names),{k:sum(apart(M[k],i) for i in range(len(names))) for k in Z})
