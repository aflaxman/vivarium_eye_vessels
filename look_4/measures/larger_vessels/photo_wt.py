"""Kept networks photographed by the package as WT holds it, its own plex_3mm_matched: python photo_wt.py VARIANTS.json OUT_PREFIX EYES WORKER WORKERS   (VARIANTS as in net_mod.py)"""
import os, sys, json, pickle, time
WT="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"; os.environ["LOOK2_SRC"]=WT; sys.path[:0]=["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p",WT,"/dev/shm/look2"]
from pathlib import Path
from PIL import Image
from vivarium_eye_vessels.octa import presets, acquire
from vivarium_eye_vessels.octa.randomise import Acquisition
from whole_camera import scene_of
from numbers14 import as_print
from net_mod import modified
assert presets.__file__.startswith(WT), presets.__file__
V=json.load(open(sys.argv[1])); eyes=sys.argv[3].split(","); w,n=int(sys.argv[4]),int(sys.argv[5]); cam=presets.PRESETS["plex_3mm_matched"]
for i,(e,k) in enumerate([(e,k) for e in eyes for k in V]):
    if i%n!=w: continue
    f=Path(sys.argv[2]+k); f.mkdir(exist_ok=True)
    if (f/f"pk_{e}_deep.png").exists(): continue
    t=time.time(); v=dict(V[k]); net=pickle.load(open(v.pop("net","/dev/shm/look2/c1/C1_*.pkl").replace("*",e),"rb")); shot=acquire.acquire(scene_of(modified(net,v,e) if v else net,cam),7000+int(e),Acquisition(),slabs=("superficial","deep"))
    for s,x in (("superficial",""),("deep","_deep")): a=shot.images[s]; Image.fromarray(a).save(f/f"pk_{e}{x}.export.png"); Image.fromarray(as_print(a)).save(f/f"pk_{e}{x}.png")
    print(k,e,round(time.time()-t),"s",flush=True)
