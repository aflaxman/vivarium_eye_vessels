"""The package's own foot grey against that of the laboratory on kept networks: python feet_check.py EYES"""
import os, sys, pickle, time
WT="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"; os.environ["LOOK2_SRC"]=WT; sys.path[:0]=["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p",WT]
import numpy as np
from PIL import Image
from vivarium_eye_vessels.octa import presets, acquire, compose
from whole_camera import scene_of
cam=presets.preset("plex_3mm_matched",removal_grey=.075,removal_grey_power=2.5,foot_grey=(.028,85.0))
for e in sys.argv[1].split(","):
    net=pickle.load(open(f"/dev/shm/look2/c1/C1_{e}.pkl","rb")); t=time.time(); sc=scene_of(net,cam); a=time.time(); shot=acquire.acquire(sc,7000+int(e),slabs=("superficial","deep")); b=time.time(); g=compose.grey_at_feet(sc,"deep"); c=time.time(); d=np.asarray(shot.images["deep"],int); lab=np.asarray(Image.open(f"/dev/shm/look2/t4_F1/pk_{e}_deep.export.png").convert("L"),int); print(e,"feet",{k:len(s.feet) for k,s in sc.slabs.items()},"scene",round(a-t,1),"scan",round(b-a,1),"grey",round(c-b,3),"s; most",round(g.max(),4),"| grey levels apart: mean",np.abs(d-lab).mean().round(3),"99th",np.percentile(np.abs(d-lab),99),"most",np.abs(d-lab).max(),"mean of the two",d.mean().round(2),lab.mean().round(2),"upper the same",np.array_equal(shot.images["superficial"],np.asarray(Image.open(f"/dev/shm/look2/t4_F1/pk_{e}.export.png").convert("L"))))
