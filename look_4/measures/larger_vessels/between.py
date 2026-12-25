"""Pictures of kept networks with other lumens, patches and gaps: python between.py VARIANTS.json OUT_PREFIX EYES WORKER WORKERS   (VARIANTS {name: {"net": PATTERN, "mod": {...net_mod}, "f": lumens of the deep bed times f with a gain lower by f^1.05, "looks": times the looks of the gaps, "speckle": times its spread, "rule": {...cam_lab2.shown}}})"""
import sys, json, pickle, time, dataclasses, os; sys.path[:0]=["/dev/shm/look2"]
import numpy as np, cam_lab2, net_mod
from pathlib import Path
from PIL import Image
from vivarium_eye_vessels.octa import presets
from numbers14 import as_print
CAM=presets.PRESETS["plex_3mm_matched"]; RULE={"feet":(.021,90.),"background":(.831,14.),"loss":.47,"grey":.065,"grey_rise":80.,"noise":(.0105,.00344,.02)}
V=json.load(open(sys.argv[1])); eyes=sys.argv[3].split(","); w,n=int(sys.argv[4]),int(sys.argv[5]); jobs=[(e,k) for e in eyes for k in V]
for i,(e,k) in enumerate(jobs):
    if i%n!=w: continue
    f=Path(sys.argv[2]+k); f.mkdir(exist_ok=True)
    if (f/f"pk_{e}_deep.png").exists(): continue
    t=time.time(); v=V[k]; net=pickle.load(open(v["net"].replace("*",e),"rb")); mod=dict(v.get("mod",{})); g=float(v.get("f",1.)); cam=CAM
    if g!=1.: a=mod.get("deep_patch",[0.,.4,1.6,1.,1.]); mod["deep_patch"]=a; net=net_mod.modified(net,{"deep_patch":[0.,.4,1.6,g,g]},e)
    if "looks" in v: cam=dataclasses.replace(cam,gaps=dataclasses.replace(cam.gaps,looks=cam.gaps.looks/float(v["looks"])))
    if "speckle" in v: cam=dataclasses.replace(cam,speckle_cv=cam.speckle_cv*float(v["speckle"]))
    kept=cam_lab2.keep(net_mod.modified(net,mod,e) if mod else net,7000+int(e),cam); r={**RULE,**{a:tuple(b) if isinstance(b,list) else b for a,b in v.get("rule",{}).items()}}; r["gain"]=r.get("gain",1.)*g**-1.05; a,b=cam_lab2.shown(kept,**r); Image.fromarray(a).save(f/f"pk_{e}_deep.export.png"); Image.fromarray(b).save(f/f"pk_{e}_deep.png"); Image.fromarray(kept["sup"]).save(f/f"pk_{e}.export.png"); Image.fromarray(as_print(kept["sup"])).save(f/f"pk_{e}.png")
    if os.environ.get("KEEP_LAB"): L=Path("/dev/shm/look2/lab"+k); L.mkdir(exist_ok=True); pickle.dump(kept,open(L/f"{e}.pkl","wb"),protocol=4)
    print(k,e,round(time.time()-t,1),"s",flush=True)
