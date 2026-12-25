"""How much of each bed (mm a mm2) lies in the deep slab for tops of it so many um above ZEISS_IPL, in rings about the fovea: python slab_share.py NETS_PREFIX EYES"""
import os, sys, pickle; L="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad"; sys.path[:0]=[L+"/capillary_look/look2p"]; os.environ["LOOK2_SRC"]=L+"/wt/whole/src"
from whole_camera import scene_of, camera_of
import numpy as np
from vivarium_eye_vessels.octa import surfaces
TOPS=(18,24,30,36,42,48,56,66); RINGS=((.3,.7),(.7,1.1),(1.1,1.5))
R={}
for e in sys.argv[2].split(","):
    nd,sg,meta,grid=pickle.load(open(sys.argv[1]+f"{e}.pkl","rb")); s=surfaces.from_layer_grid(grid)
    if e==sys.argv[2].split(",")[0]: print([m for m in dir(s) if not m.startswith("_")][:20])
    x,y,z=(nd[c].to_numpy() for c in ("x","y","depth")); a,b=sg.a.to_numpy(),sg.b.to_numpy(); mx,my,mz=.5*(x[a]+x[b]),.5*(y[a]+y[b]),.5*(z[a]+z[b])*1e3; ln=np.sqrt((x[a]-x[b])**2+(y[a]-y[b])**2); r=np.hypot(mx,my); cx,cy=meta["field"]["centre"]; inside=(np.abs(mx-cx)<1.5)&(np.abs(my-cy)<1.5)
    zi=np.asarray(s.boundary("ZEISS_IPL",mx,my))
    for ring in RINGS:
        k=inside&(r>=ring[0])&(r<ring[1]); g=np.random.default_rng(0); p=g.uniform(-1.5,1.5,(200000,2))+[cx,cy]; A=9*np.mean((np.hypot(*p.T)>=ring[0])&(np.hypot(*p.T)<ring[1]))
        for bed in (1,2,3): q=k&(sg.bed.to_numpy()==bed); R.setdefault((ring,bed),[]).append([ln[q].sum()/A]+[ln[q&(mz>zi-t)].sum()/A for t in TOPS])
print("ring, bed: whole | in the deep slab with its top above ZEISS_IPL by "+" ".join(f"{t:5d}" for t in TOPS)); [print(k,f"{np.mean(v,0)[0]:6.1f} |"," "*42+" ".join(f"{z:5.1f}" for z in np.mean(v,0)[1:])) for k,v in R.items()]
