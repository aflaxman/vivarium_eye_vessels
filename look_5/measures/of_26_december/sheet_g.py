"""dark middles: published (top), whole simulated prints (middle), noise alone from fits (bottom), 1 mm, greys times 1.6 : sheet_g.py OUT.png PK_FOLDER EYES FIT.json ..."""
import sys, json, runpy; A=sys.argv[1:]; sys.path[:0]=["/dev/shm/look2"]; sys.argv=["grain_fit2.py","x","1","1","1","{}"]
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import grain_fit2 as g
from lab4 import PAIRS,get
from lean import middle
def big(p,n): return np.asarray(Image.fromarray(np.clip(p,0,255).astype(np.uint8)).resize((n,n),Image.LANCZOS))
def crop(p):
    m,um=middle(p/255.); c=nd.center_of_mass(m); y,x=int(c[0]),int(c[1]); y=min(max(y,35),265); x=min(max(x,35),265); return p[y-35:y+35,x-35:x+35]
R=[np.hstack([big(crop(np.asarray(get(b),float))*2,480) for a,b in PAIRS.values()])]
R.append(np.hstack([big(crop(np.asarray(Image.open(f"{A[1]}/pk_{e}_deep.png").convert("L"),float))*2,480) for e in A[2].split(",")[:4]]))
for f in A[3:]:
    f,k=(f.split("@")+["0"])[:2]; v=json.load(open(f))[int(k)]; print(f,k,round(v["loss"],3),v["groups"]); v={**{"along":1.,"across":0.,"mix":0.},**v["v"]}; R.append(np.hstack([big(g.simulate(v,s)[100:170,100:170]*2,480) for s in (1,2,3,4)]))
Image.fromarray(np.vstack(R)).save(A[0])
