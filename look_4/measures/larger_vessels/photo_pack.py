"""Kept networks photographed by the package alone as WT holds it, with other numbers of plex_3mm_matched: python photo_pack.py CAMS.json OUT_PREFIX EYES WORKER WORKERS   (CAMS {name: {"net": {..net_mod..}, field or "noise.1.scale": value}})"""
import sys, json, time; sys.path[:0]=["/dev/shm/look2"]
from photo_cam import camera, network_of, acquire, Acquisition, Image, Path
from whole_camera import scene_of
from numbers14 import as_print
V=json.load(open(sys.argv[1])); eyes=sys.argv[3].split(","); w,n=int(sys.argv[4]),int(sys.argv[5])
for i,(e,k) in enumerate([(e,k) for e in eyes for k in V]):
    if i%n!=w: continue
    f=Path(sys.argv[2]+k); f.mkdir(exist_ok=True)
    if (f/f"pk_{e}_deep.png").exists(): continue
    t=time.time(); s=acquire.acquire(scene_of(network_of(V[k],e),camera(V[k])),7000+int(e),Acquisition(),slabs=("superficial","deep"))
    for q,x in (("superficial",""),("deep","_deep")): a=s.images[q]; Image.fromarray(a).save(f/f"pk_{e}{x}.export.png"); Image.fromarray(as_print(a)).save(f/f"pk_{e}{x}.png")
    print(k,e,round(time.time()-t),"s",flush=True)
