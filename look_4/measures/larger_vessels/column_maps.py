"""The blood along the way of the light (um) at every A-scan of a field, down to the bottom of the deep bed, from a kept network: all of it, and that of steep pieces alone (more than 45 degrees): python column_maps.py NETS OUT EYES"""
import sys, pickle
import numpy as np
from pathlib import Path
nets,out,eyes=Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3].split(",")
for e in eyes:
    nodes,seg,meta,grid=pickle.load(open(nets/f"pk_{e}.pkl","rb")); cx,cy=meta["field"]["centre"]; side=float(meta["field"]["side"] if "side" in meta["field"] else 3.0); X=nodes[["x","y","depth"]].to_numpy(float); a,b=X[seg["a"]],X[seg["b"]]; r=seg["radius"].to_numpy(float); L=np.linalg.norm(a-b,axis=1); steep=np.abs(a[:,2]-b[:,2])/np.maximum(L,1e-9)>.707; k=np.maximum(np.ceil(L/.004).astype(int),1); i=np.repeat(np.arange(len(L)),k); u=(np.concatenate([np.arange(n) for n in k])+.5)/k[i]; p=a[i]+u[:,None]*(b[i]-a[i]); v=np.pi*r[i]**2*L[i]/k[i]; n=300; ix=np.floor((p[:,0]-cx+.5*side)/side*n).astype(int); iy=np.floor((.5*side-(p[:,1]-cy))/side*n).astype(int); ok=(ix>=0)&(ix<n)&(iy>=0)&(iy<n); H=np.zeros((2,n,n)); np.add.at(H[0],(iy[ok],ix[ok]),v[ok]); q=ok&steep[i]; np.add.at(H[1],(iy[q],ix[q]),v[q]); H*=1000/(side/n)**2
    np.save(out/f"col_{e}.npy",H.astype(np.float32)); print(e,"blood column um: mean",H[0].mean().round(2),"steep",H[1].mean().round(2),"99 %",np.percentile(H[0],99).round(1),np.percentile(H[1],99).round(1), list(meta["field"].keys())[:6] if e==eyes[0] else "")
