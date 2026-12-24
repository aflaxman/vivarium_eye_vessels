"""Which share of the length of each bed lies in the deep slab, by the height of its top above ZEISS_IPL and the distance from the fovea."""
import os,sys,json,pickle; os.environ["LOOK2_SRC"]="/dev/shm/look2/src_x"; sys.path[:0]=["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p","/dev/shm/look2"]
import numpy as np
from vs_runs import BASE, camera_of
from whole_camera import scene_of
from vivarium_eye_vessels.octa import compose
np.set_printoptions(linewidth=200,suppress=True)
for f in sys.argv[1].split(","):
    net=pickle.load(open(f,"rb")); nd,sg=net[0],net[1]; s=scene_of(net,camera_of({**BASE,"slabs.deep.top":["ZEISS_IPL",0.0],"noise.1.top":["ZEISS_IPL",0.0]})); q=s.slabs["deep"]; top=np.asarray(q.top_um,float); bottom=np.asarray(q.bottom_um,float)
    x,y,z=(nd[c].to_numpy(float) for c in ("x","y","depth")); a,b=sg.iloc[:,0].to_numpy(int),sg.iloc[:,1].to_numpy(int); cx,cy=(float(v) for v in net[2]["field"]["centre"]); mx,my,mz=.5*(x[a]+x[b]),.5*(y[a]+y[b]),.5*(z[a]+z[b]); L=np.sqrt((x[a]-x[b])**2+(y[a]-y[b])**2+(z[a]-z[b])**2); n=top.shape[0]; j=np.clip(((mx-cx+1.5)/3*n).astype(int),0,n-1); i=np.clip(((cy+1.5-my)/3*n).astype(int),0,n-1); inside=(abs(mx-cx)<1.5)&(abs(my-cy)<1.5); zu=mz*(1000 if np.nanmax(abs(z))<5 else 1); bed=sg["bed"].to_numpy(); r=np.hypot(mx,my)
    print(f, "columns: heights 0 15 18 22 25 30 35 40 um")
    for lab in (1,2,3):
        for lo,hi in ((0.2,.5),(.5,.8),(.8,1.2),(1.2,2.2)):
            k=inside&(bed==lab)&(r>=lo)&(r<hi); w=L[k]; print("  bed",lab,f"{lo}-{hi} mm",f"{w.sum():6.1f} mm",np.round([w[(zu[k]>=top[i[k],j[k]]-T)&(zu[k]<=bottom[i[k],j[k]])].sum()/max(w.sum(),1e-9) for T in (0,15,18,22,25,30,35,40)],2))
