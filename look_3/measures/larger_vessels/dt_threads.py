import json,sys; sys.path[:0]=['/dev/shm/look2']
import numpy as np
from pathlib import Path
from deep_more import targets
T=targets(); got={}; F=Path(sys.argv[1]); only=sys.argv[2].split(",")
for p in sorted(F.glob('*.json')): k,e=p.stem.rsplit("_",1); got.setdefault(k,{})[e]=json.loads(p.read_text())["numbers"]
for g in sys.argv[3].split(","):
    print(g,"prints",np.round(T[g][0],3).tolist())
    for k in only: v=got[k]; print("  ",k.ljust(6),len(v),np.round(np.nanmean([v[e][g] for e in v],0),3).tolist())
