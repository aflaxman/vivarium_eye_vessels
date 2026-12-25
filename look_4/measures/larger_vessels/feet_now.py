import sys; sys.path[:0]=["/dev/shm/look2","/dev/shm/look2/src_x"]
import pickle, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
for q in sys.argv[1:]:
    n=pickle.load(open(q,"rb")); N,S,L,M=n; x,y=N.x.to_numpy(),N.y.to_numpy(); k=((S.role==3)&(S.bed==3)).to_numpy(); a,b=S.a.to_numpy()[k],S.b.to_numpy()[k]; r=S.radius.to_numpy()[k]*2000
    m=len(N); c,lab=connected_components(coo_matrix((np.ones(len(a)),(a,b)),shape=(m,m)),directed=False); l=np.hypot(x[a]-x[b],y[a]-y[b]); g=lab[a]; u,inv=np.unique(g,return_inverse=True); length=np.bincount(inv,l); cx=np.bincount(inv,l*(x[a]+x[b])/2)/length; cy=np.bincount(inv,l*(y[a]+y[b])/2)/length; wide=np.array([r[inv==i].max() for i in range(len(u))])
    x0,y0=np.median(x),np.median(y); X0=(x.min()+x.max())/2; Y0=(y.min()+y.max())/2; f=(np.abs(cx-X0)<1.5)&(np.abs(cy-Y0)<1.5); big=f&(length>.6)
    P=np.c_[cx[f],cy[f]]; D=np.hypot(P[:,None,0]-P[None,:,0],P[:,None,1]-P[None,:,1])+np.eye(len(P))*9
    print(q, "crowns in 3x3:",int(f.sum()),"a mm2",round(f.sum()/9,2),"longer than .6 mm:",int(big.sum()),"length mm 10/50/90:",np.round(np.percentile(length[f],[10,50,90]),2),"nearest neighbour mm",np.round(np.percentile(D.min(1),[10,50,90]),2),"widest piece um 50/90",np.round(np.percentile(wide[f],[50,90]),1),"from the fovea, nearest:",np.round(np.sort(np.hypot(cx[f],cy[f]))[:6],2))
