"""Maps of the vessels that rise from the deep bed: the blood column of the venules between beds (role 5) and of the arterioles between beds (role 4) at every A-scan, and the places of the feet: python feet_maps.py NETS OUT EYES"""
import sys, pickle
import numpy as np
from pathlib import Path
from scipy import ndimage as nd
nets,out,eyes=Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3].split(",")
for e in eyes:
    nodes,seg,meta,grid=pickle.load(open(nets/f"pk_{e}.pkl","rb")); cx,cy=meta["field"]["centre"]; side=3.0; X=nodes[["x","y","depth"]].to_numpy(float); A,B=seg["a"].to_numpy(),seg["b"].to_numpy(); role=seg["role"].to_numpy(); r=seg["radius"].to_numpy(float); n=300; M=np.zeros((2,n,n))
    for j,ro in enumerate((5,4)):
        k=role==ro; a,b=X[A[k]],X[B[k]]; L=np.linalg.norm(a-b,axis=1); c=np.maximum(np.ceil(L/.003).astype(int),1); i=np.repeat(np.arange(len(L)),c); u=(np.concatenate([np.arange(q) for q in c])+.5)/c[i]; p=a[i]+u[:,None]*(b[i]-a[i]); v=np.pi*r[k][i]**2*L[i]/c[i]; ix=np.floor((p[:,0]-cx+1.5)/side*n).astype(int); iy=np.floor((1.5-(p[:,1]-cy))/side*n).astype(int); ok=(ix>=0)&(ix<n)&(iy>=0)&(iy<n); np.add.at(M[j],(iy[ok],ix[ok]),v[ok])
    M*=1000/(side/n)**2; six=role==5; lo=np.where(X[A[six],2]>X[B[six],2],A[six],B[six]); deg=np.bincount(np.r_[A[six],B[six]],minlength=len(X)); feet=np.unique(lo[(deg[lo]==1)]); fx=(X[feet,0]-cx+1.5)*100-.5; fy=(1.5-(X[feet,1]-cy))*100-.5; inside=(fx>0)&(fx<299)&(fy>0)&(fy<299)
    np.savez(out/f"feet_{e}.npz",venules=M[0].astype(np.float32),arterioles=M[1].astype(np.float32),x=fx[inside],y=fy[inside]); G=nd.gaussian_filter(M[0],4.); print(e,"feet",inside.sum(),"lumen of collecting um",(2000*np.percentile(r[six],(5,50,95))).round(1),"length",(np.linalg.norm(X[A[six]]-X[B[six]],axis=1).sum()/max(len(feet),1)*1000).round(0),"um a foot; column under 40 um at a foot",G[np.clip(np.rint(fy[inside]).astype(int),0,299),np.clip(np.rint(fx[inside]).astype(int),0,299)].mean().round(2),"mean",G.mean().round(3))
