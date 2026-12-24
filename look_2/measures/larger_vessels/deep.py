"""Where the beds lie against the cuts of the slabs of plex_3mm_matched, by distance from the fovea (means over 24 directions): um."""
import sys, pickle
sys.path.insert(0,"/dev/shm/joined_frozen/src")
import numpy as np
from vivarium_eye_vessels.octa import presets, surfaces
from vivarium_eye_vessels.retina import interchange, layers, wiring, capillaries
from pathlib import Path
p=presets.preset("plex_3mm_matched"); print(p.slabs)
C=Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look")
rs=np.array([.25,.3,.35,.4,.45,.5,.55,.6,.7,.8,.9,1.0,1.2,1.4])
th=np.linspace(0,2*np.pi,24,endpoint=False)
for e in ("12","2001","6001","2006"):
    nd,seg,meta,grid=pickle.load(open(f"/dev/shm/look/w9/e{e}_net.pkl","rb")) if e!="2001" else (None,)*4
    if nd is None:
        q=C/"look3_my/eyes/eye_2001.pkl"; continue
    s=surfaces.from_layer_grid(grid); rows=[]
    xy=nd[["x","y"]].to_numpy(); r=np.hypot(*xy.T); z=1000*nd["depth"].to_numpy()
    for bed in (2,3):
        a=np.zeros(len(nd),bool); ok=(seg["bed"]==bed).to_numpy(); a[seg["a"][ok]]=True; a[seg["b"][ok]]=True
        rows.append([np.median(z[a&(abs(r-q)<.03)]) if (a&(abs(r-q)<.03)).sum()>5 else np.nan for q in rs])
    cut=np.array([s.boundary("ZEISS_IPL",q*np.cos(th),q*np.sin(th)).mean() for q in rs]); opl=np.array([s.boundary("ZEISS_OPL",q*np.cos(th),q*np.sin(th)).mean() for q in rs])
    B={n:np.array([s.boundary(n,q*np.cos(th),q*np.sin(th)).mean() for q in rs]) for n in ("IPL_INL","INL_OPL","OPL_ONL","RPE")}
    print(f"eye {e}\n r mm      "+" ".join(f"{q:6.2f}" for q in rs))
    for n,v in (("bed 2",rows[0]),("bed 3",rows[1]),("cut .7",cut),("IPL/INL",B["IPL_INL"]),("INL/OPL",B["INL_OPL"]),("OPL/ONL",B["OPL_ONL"]),("bottom",opl)): print(f" {n:9s}"+" ".join(f"{x:6.0f}" for x in v))
    a=(seg["bed"]==3).to_numpy(); m=.5*(xy[seg["a"]]+xy[seg["b"]]); long=np.hypot(*(xy[seg["b"]]-xy[seg["a"]]).T); rr=np.hypot(*m.T)
    dens=np.histogram(rr[a],np.r_[rs-.025,1.425],weights=long[a])[0]; area=np.pi*np.diff(np.r_[rs-.025,1.425]**2); print(" bed3 mm/mm2"+" ".join(f"{x:6.1f}" for x in dens/area))
