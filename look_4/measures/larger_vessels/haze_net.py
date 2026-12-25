"""Deep pictures of kept networks under the camera with the grey at the rising venules: python haze_net.py PATTERN OUT EYES WORKER WORKERS [CHANGE.json]   (PATTERN with * for the eye; the feet are those of lab/; CHANGE as "net" of net_try.py)"""
import os, sys, json, pickle, time; sys.path[:0]=["/dev/shm/look2"]
from pathlib import Path
from PIL import Image
import haze_lab
from net_try import changed
H=dict(h5=.0274,s5=73.7,u5=.4,h1=.0235,s1=66.1,p1=3.21); G,LO=[.0781,4.42],[.6,.7]
if __name__=="__main__":
    pat,out,eyes,w,n=sys.argv[1],Path(sys.argv[2]),sys.argv[3].split(","),int(sys.argv[4]),int(sys.argv[5]); out.mkdir(exist_ok=True); c=json.loads(sys.argv[6]) if len(sys.argv)>6 else {}
    for i,e in enumerate(eyes):
        if i%n!=w or (out/f"pk_{e}_deep.png").exists(): continue
        t=time.time(); net=changed(pickle.load(open(pat.replace("*",e),"rb")),c,e); kept=haze_lab.keep(net,7000+int(e)); a,b=haze_lab.shown(kept,haze_lab.haze(kept,int(e),**H),G,None,None,LO); Image.fromarray(a).save(out/f"pk_{e}_deep.export.png"); Image.fromarray(b).save(out/f"pk_{e}_deep.png"); Image.fromarray(kept["sup"]).save(out/f"pk_{e}.export.png"); print(out.name,e,round(time.time()-t),"s",flush=True)
