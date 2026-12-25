"""Pictures of kept networks (with fillers) under other drifts of the camera: python drift_try.py OUT EYES PROCESSES"""
import sys, runpy, pickle, zlib, os; O_,E_,W_=sys.argv[1:4]; sys.argv=["fill_try.py","/dev/shm/look2/f8.json",O_,E_,"pk2/pk_",W_]
G=runpy.run_path("/dev/shm/look2/fill_try.py",run_name="m"); filled,shaped,camera_of,pictures=G["filled"],G["shaped"],G["camera_of"],G["pictures"]
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np, multiprocessing as mp
from PIL import Image
O=Path(O_); import json; V=json.load(open(os.environ["CAMS"]))
def eye(e):
    from numbers14 import as_print
    s=zlib.crc32(e.encode()); q,_,_=filled(shaped(pickle.load(open(f"/dev/shm/look2/pk2/pk_{e}.pkl","rb")),s,arms=.85,feeders=.6,risers=.6),seed=s,to=25.,lumen=.6)
    for v,c in V.items():
        if v=="dip" or (O/f"{v}_{e}_deep.png").exists(): continue
        p=pictures(q,camera_of(c),7000+int(e)); Image.fromarray(as_print(p["deep"])).save(O/f"{v}_{e}_deep.png"); Image.fromarray(as_print(p["superficial"])).save(O/f"{v}_{e}.png")
    return e
if __name__=="__main__":
    O.mkdir(exist_ok=True,parents=True)
    for e in E_.split(","): eye(e)
