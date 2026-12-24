"""Thickness of the deep slab and the scale of its static noise by the distance from the rim of the deep picture."""
import os,sys,json,pickle; os.environ["LOOK2_SRC"]="/dev/shm/look2/src_v"; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from pathlib import Path
from whole_camera import camera_of, scene_of
from vivarium_eye_vessels.octa import compose
from haze_get import get
from by_r2 import rings_of, B
L=Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look")
base=json.loads((L/"package_v2/instrument_3/trial/settings_2.json").read_text()); base.update(json.loads(open("final2_camera.json").read())); cam=camera_of(base)
np.set_printoptions(linewidth=200,suppress=True); print("rings from the rim",B)
for e in sys.argv[1].split(","):
    net=pickle.load(open(f"fin2/fin_{e}.pkl","rb")); s=scene_of(net,cam); q=compose._slab(s,"deep"); inner=compose._inner_surface(s); t,b=compose._tissue_between(q.top_um,q.bottom_um,inner); R=rings_of(get(f"fin2/fin_{e}_deep.png"))
    for n,(z,r) in enumerate(zip(s.zones,s.preset.noise)):
        zt,zb=compose._tissue_between(z.top_um,z.bottom_um,inner); held=np.clip(np.minimum(b,zb)-np.maximum(t,zt),0,None); print(e,"zone",n,"held um",held.shape,[round(float(np.median(held[k])),1) for k in R] if held.shape==(300,300) else held.mean(),"centre",round(float(held[140:160,140:160].mean()),1), "corners",[round(float(v),1) for v in (held[60,60],held[10,290],held[290,10],held[290,290])])
