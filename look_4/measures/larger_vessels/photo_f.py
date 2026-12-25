"""Pictures of kept networks under a camera with the grey at the feet as the package will lay it (feet of the network itself, those beside the field among them; one strength; not held): python photo_f.py PATTERN OUT EYES WORKER WORKERS CAMERA.json NAME [CHANGE.json]   (CAMERA.json {NAME: {h5, s5, grey, loss}}; writes the upper picture too)"""
import os, sys, json, pickle, time; sys.path[:0]=["/dev/shm/look2"]
from pathlib import Path
import numpy as np
from PIL import Image
import haze_lab, haze_lab2
from net_try import changed
def feet(net):
    nodes,seg,meta,grid=net; X=nodes[["x","y","depth"]].to_numpy(float); A,B=seg["a"].to_numpy(),seg["b"].to_numpy(); five=seg["role"].to_numpy()==5; a,b=A[five],B[five]; lo=np.where(X[a,2]>X[b,2],a,b); deg=np.bincount(np.r_[a,b],minlength=len(X)); f=np.unique(lo[deg[lo]==1]); cx,cy=meta["field"]["centre"]; return (X[f,0]-cx+1.5)*100-.5,(1.5-(X[f,1]-cy))*100-.5
def foot_grey(net,shape,level,um):
    x,y=feet(net); s=um/10.; yy=np.exp(-((np.arange(shape[0])[:,None]-y)**2)/(2*s*s)); xx=np.exp(-((np.arange(shape[1])[:,None]-x)**2)/(2*s*s)); return level*(yy@xx.T)
if __name__=="__main__":
    from whole_camera import acquire; from numbers14 import as_print
    pat,out,eyes,w,n=sys.argv[1],Path(sys.argv[2]),sys.argv[3].split(","),int(sys.argv[4]),int(sys.argv[5]); C=json.load(open(sys.argv[6]))[sys.argv[7]]; c=json.loads(sys.argv[8]) if len(sys.argv)>8 else {}; out.mkdir(exist_ok=True)
    for i,e in enumerate(eyes):
        if i%n!=w or (out/f"pk_{e}_deep.png").exists(): continue
        t=time.time(); net=changed(pickle.load(open(pat.replace("*",e),"rb")),c,e); kept=haze_lab.keep(net,7000+int(e)); a,b=haze_lab2.shown(kept,foot_grey(net,kept["deep"][0].shape,C["h5"],C["s5"]),C["grey"],C["loss"]); Image.fromarray(a).save(out/f"pk_{e}_deep.export.png"); Image.fromarray(b).save(out/f"pk_{e}_deep.png"); Image.fromarray(kept["sup"]).save(out/f"pk_{e}.export.png"); Image.fromarray(as_print(kept["sup"])).save(out/f"pk_{e}.png"); print(out.name,e,round(time.time()-t),"s",flush=True)
