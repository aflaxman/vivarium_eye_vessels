"""How much of the deep bed (its lines and crowns) lies inside the deep slab, and how far its vessels lie from the two bounds, by the distance from the fovea"""
import os, sys, pickle; WT="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"; os.environ["LOOK2_SRC"]=WT; sys.path[:0]=["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p",WT,"/dev/shm/look2"]
import numpy as np
from vivarium_eye_vessels.octa import presets
from whole_camera import scene_of
cam=presets.PRESETS["plex_3mm_matched"]; R=[]
for e in sys.argv[1].split(","):
    net=pickle.load(open(f"/dev/shm/look2/k1/K2_{e}.pkl","rb")); nodes,seg,meta,grid=net; sc=scene_of(net,cam); s=sc.slabs["deep"]; g=sc.grid
    if e==sys.argv[1].split(",")[0]: print([a for a in dir(sc) if not a.startswith("_")][:40]); print(type(s),s._fields if hasattr(s,"_fields") else [a for a in dir(s) if not a.startswith("_")]); print("top",np.shape(s.top_um),"grid",[a for a in dir(g) if not a.startswith("_")][:30])
    X=nodes[["x","y"]].to_numpy(float); d=nodes["depth"].to_numpy(float)*1000; a,b=seg["a"].to_numpy(),seg["b"].to_numpy(); role,bed=seg["role"].to_numpy(),seg["bed"].to_numpy(); L=np.hypot(*(X[a]-X[b]).T)
    m=(X[a]+X[b])/2; dm=(d[a]+d[b])/2; from scipy.ndimage import map_coordinates as mc
    cx,cy=g.centre_mm; n=g.a_scans; col=(m[:,0]-cx+g.field_mm/2)/g.field_mm*n-.5; row=(cy+g.field_mm/2-m[:,1])/g.field_mm*n-.5; ok=(col>1)&(col<n-2)&(row>1)&(row<n-2)
    inner=lambda k: mc(np.asarray(k,float),[row,col],order=1,mode="nearest"); ilm=0.
    top,bot=inner(s.top_um),inner(s.bottom_um)
    for q,name in (((bed==3)&((role==7)|(role==3)),"deep"),((bed==2)&(role==7),"middle")):
        r=np.hypot(m[:,0],m[:,1]); o=[]
        for lo in np.arange(.5,2.1,.2): w=q&ok&(r>=lo)&(r<lo+.2); o.append([np.average((dm<bot)[w]&(dm>top)[w],weights=L[w]) if w.sum()>50 else np.nan, np.average((bot-dm)[w],weights=L[w]) if w.sum()>50 else np.nan, np.average((bot-top)[w],weights=L[w]) if w.sum()>50 else np.nan])
        R.append((e,name,np.array(o)))
for name in ("deep","middle"):
    M=np.nanmean([o for _,n_,o in R if n_==name],0); print(name,"by r .5 .7 .9 .. mm: share inside",np.round(M[:,0],2),"bottom less depth um",np.round(M[:,1],0),"slab um",np.round(M[:,2],0))
