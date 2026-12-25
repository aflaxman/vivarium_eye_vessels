"""python tex_top.py HOW_MANY NAME=PATTERN ... : where versions lie farthest from the prints, in units of the spread between eyes; the root mean square with single values held at 4; the same for each print against the other three"""
import sys,os; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from tex_lib import distances, spread, many, REAL
eyes=os.environ.get("EYES","2001,2005,6001").split(","); n=int(sys.argv[1]); V=dict(a.split("=") for a in sys.argv[2:]); N,Z=distances(V,eyes); r=lambda z: float(np.sqrt((np.clip(z,-4,4)**2).mean()))
print({v:round(r(z),3) for v,z in Z.items()}); M=np.mean([z for z in Z.values()],0); o=np.argsort(-np.max([np.abs(z) for z in Z.values()],0))[:n]; print(f"{'':38s}"+" ".join(f"{v:>7s}" for v in Z)); [print(f"{N[k]:38s}"+" ".join(f"{z[k]:7.1f}" for z in Z.values())) for k in o]
