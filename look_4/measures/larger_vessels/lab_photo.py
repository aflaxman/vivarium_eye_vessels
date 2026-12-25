"""Deep pictures of scans taken apart, under rules of cam_lab2: python lab_photo.py RULES.json OUT_PREFIX EYES   (RULES {name: {"lab": folder, ...}})"""
import sys, json, pickle; sys.path[:0]=["/dev/shm/look2"]
from pathlib import Path
from PIL import Image
import cam_lab2
from numbers14 import as_print as cam_lab2_as_print
V=json.load(open(sys.argv[1]))
for e in sys.argv[3].split(","):
    for n,c in V.items():
        c={k:tuple(x) if isinstance(x,list) else x for k,x in c.items()}; f=Path(sys.argv[2]+n); f.mkdir(exist_ok=True); k=pickle.load(open(f"/dev/shm/look2/{c.pop('lab')}/{e}.pkl","rb")); a,b=cam_lab2.shown(k,**c); Image.fromarray(a).save(f/f"pk_{e}_deep.export.png"); Image.fromarray(b).save(f/f"pk_{e}_deep.png"); Image.fromarray(k["sup"]).save(f/f"pk_{e}.export.png"); Image.fromarray(cam_lab2_as_print(k["sup"])).save(f/f"pk_{e}.png")
