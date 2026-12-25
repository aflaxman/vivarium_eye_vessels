"""Which lower ends of the venules between beds lie in the deep slab of plex_3mm_matched"""
import sys, pickle, os
WT="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"; os.environ["LOOK2_SRC"]=WT; L="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"; sys.path[:0]=[L,WT]
import numpy as np
from vivarium_eye_vessels.octa import presets
from whole_camera import scene_of
for e in sys.argv[2].split(","):
    net=pickle.load(open(sys.argv[1].replace("*",e),"rb")); nodes,seg,meta,grid=net; A,B=seg["a"].to_numpy(),seg["b"].to_numpy(); role=seg["role"].to_numpy(); bed=seg["bed"].to_numpy(); X=nodes[["x","y","depth"]].to_numpy(float); n=len(X)
    six=role==5; lo=np.where(X[A[six],2]>X[B[six],2],A[six],B[six]); deg=np.bincount(np.r_[A[six],B[six]],minlength=n); f=np.unique(lo[deg[lo]==1]); cx,cy=meta["field"]["centre"]; c=(X[f,0]-cx+1.5)*100-.5; r=(1.5-(X[f,1]-cy))*100-.5; i=(c>0)&(c<299)&(r>0)&(r<299); f,c,r=f[i],c[i],r[i]
    sc=scene_of(net,presets.preset("plex_3mm_matched")); s=sc.slabs["deep"]; top=s.top_um[np.rint(r).astype(int),np.rint(c).astype(int)]; bot=s.bottom_um[np.rint(r).astype(int),np.rint(c).astype(int)]; z=X[f,2]*1000
    beds=[]
    for g in f:
        k=((A==g)|(B==g))&~six; beds.append(sorted(set(bed[k].tolist())))
    ins=(z>=top)&(z<bot); from collections import Counter
    print(e,"lower ends",len(f),"in the slab",ins.sum(),"by beds in the slab",dict(Counter(map(str,np.array(beds,object)[ins].tolist()))),"outside",dict(Counter(map(str,np.array(beds,object)[~ins].tolist()))),"above the top by um (outside)",np.sort((top-z)[~ins]).round().astype(int).tolist()[:20])
