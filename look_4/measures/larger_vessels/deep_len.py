"""Length of the deep bed, its strands and its ends in the field: python deep_len.py FILE.pkl ..."""
import sys, pickle, numpy as np
for f in sys.argv[1:]:
    nodes,seg,meta,grid=pickle.load(open(f,"rb")); X=nodes[["x","y","depth"]].to_numpy(float); A,B=seg["a"].to_numpy(),seg["b"].to_numpy(); cx,cy=meta["field"]["centre"]; m=(X[A]+X[B])/2; i=(np.abs(m[:,0]-cx)<1.5)&(np.abs(m[:,1]-cy)<1.5); L=np.linalg.norm(X[A]-X[B],axis=1); bed=seg["bed"].to_numpy(); role=seg["role"].to_numpy(); r=2000*seg["radius"].to_numpy(float); s=seg["strand"].to_numpy(); o=[]
    for b in (1,2,3):
        k=i&(bed==b)&(role==7); st=np.bincount(np.unique(s[k],return_inverse=True)[1],L[k]); o.append(f"bed {b}: {L[k].sum()/9:5.2f} mm/mm2, strands {len(st)/9:5.0f}/mm2 of {1000*st.mean():4.0f} um, lumen {np.average(r[k],weights=L[k]):.2f}")
    k=i&(bed==3)&(role==3); print(f.split("/")[-1],"|",*o,"| crowns",round(L[k].sum()/9,2),"mm/mm2 lumen",round(float(np.average(r[k],weights=L[k])),2))
