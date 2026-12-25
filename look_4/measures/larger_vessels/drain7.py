"""The net of the deep bed drains to the crowns by the shortest way; a piece is wider by what drains through it. A trial on kept networks."""
import numpy as np,pickle
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
def drained(net,arterial=False,within=np.inf):
    """mm of net that drain through every piece of the net of the deep bed (0 elsewhere), by the shortest ways to the crowns or, where arterial, to the feeding points."""
    nd,sg,_,_=net; a,b=sg.a.to_numpy(),sg.b.to_numpy(); bed,role=sg.bed.to_numpy(),sg.role.to_numpy(); x,y=nd.x.to_numpy(),nd.y.to_numpy(); L=np.hypot(x[a]-x[b],y[a]-y[b])+1e-9; n=len(nd); k=np.flatnonzero((bed==3)&(role==7)); s=np.zeros(n,bool)
    if arterial: q=(role==4)|(role==11); on=np.zeros(n,bool); on[a[k]]=on[b[k]]=True; s[a[q]]=s[b[q]]=True; s&=on
    else: q=(bed==3)&(role==3); s[a[q]]=s[b[q]]=True
    A,B,W=a[k],b[k],L[k]; g=coo_matrix((np.r_[W,W],(np.r_[A,B],np.r_[B,A])),shape=(n,n)).tocsr(); src=np.flatnonzero(s); d,p,_=dijkstra(g,directed=True,indices=src,min_only=True,return_predecessors=True)
    W0=W; W=np.where(np.maximum(d[A],d[B])<=within,W,0.); down=np.zeros(n); ab=(p[A]==B); ba=(p[B]==A)&~ab; free=~ab&~ba; np.add.at(down,A[free],.5*W[free]); np.add.at(down,B[free],.5*W[free]); child=np.where(ab,A,B); parent=np.where(ab,B,A); t=~free; of=np.zeros(len(k)); o=np.argsort(-d[child[t]]); kt=np.flatnonzero(t)[o]; ct,pt=child[kt],parent[kt]
    for i,c,q in zip(kt,ct,pt): of[i]=down[c]+.5*W[i]; down[q]+=down[c]+W[i]
    out=np.zeros(len(sg)); out[k]=of; return out,d
def factor(net,d0,power,cap,arterial=0.,within=np.inf):
    D,_=drained(net,False,within); f=np.minimum((1+D/d0)**power,cap)
    if arterial>0: E,_=drained(net,True); f=np.maximum(f,np.minimum((1+arterial*E/d0)**power,cap))
    return f
if __name__=="__main__":
    import time
    for e in ("2001","6001"):
        n=pickle.load(open(f"q5x/Q5_{e}.pkl","rb")); t=time.time(); D,d=drained(n); sg=n[1]; k=(sg.bed==3).to_numpy()&(sg.role==7).to_numpy(); x,y=n[0].x.to_numpy(),n[0].y.to_numpy(); L=np.hypot(x[sg.a]-x[sg.b],y[sg.a]-y[sg.b])[k]; o=np.argsort(D[k]); c=np.cumsum(L[o])/L.sum(); print(e,round(time.time()-t,1),"s; mm drained through a piece at 50,75,90,95,98,99.5 % of the length:",[round(float(D[k][o][np.searchsorted(c,q)]),3) for q in (.5,.75,.9,.95,.98,.995)],"way to a crown, mm, median and 95 %:",np.round(np.percentile(d[np.isfinite(d)&(d>0)],[50,95]),2))
        for d0,p,cap in ((.15,.39,1.8),(.3,.39,2.),(.3,.6,2.)): f=factor(n,d0,p,cap)[k]; print("   ",d0,p,cap,"mm per mm2 above 1.2, 1.4, 1.6:",[round(float(L[f>q].sum()/14.44),2) for q in (1.2,1.4,1.6)],"mean",round(float(np.average(f,weights=L)),3))
