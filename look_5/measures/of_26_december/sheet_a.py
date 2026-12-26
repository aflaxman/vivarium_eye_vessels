"""the published deep pictures and simulated deep prints side by side, and their dark middles enlarged: sheet_a.py OUT.png FOLDER EYE EYE ..."""
import sys; A=sys.argv[1:]; sys.path[:0]=["/dev/shm/look2"]; sys.argv=["lab4.py","show"]
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from lab4 import PAIRS,get
from lean import middle
P=[np.asarray(get(b),float) for a,b in PAIRS.values()]; S=[np.asarray(Image.open(f"{A[1]}/pk_{e}_deep.png").convert("L").resize((300,300),Image.LANCZOS) if Image.open(f"{A[1]}/pk_{e}_deep.png").size!=(300,300) else Image.open(f"{A[1]}/pk_{e}_deep.png").convert("L"),float) for e in A[2:]]
def big(p,n): return np.asarray(Image.fromarray(np.clip(p,0,255).astype(np.uint8)).resize((n,n),Image.LANCZOS))
def crop(p):
    m,um=middle(p/255.); c=nd.center_of_mass(m); y,x=int(c[0]),int(c[1]); y=min(max(y,50),250); x=min(max(x,50),250); return p[y-50:y+50,x-50:x+50]
top=np.hstack([big(p,480) for p in P]); bot=np.hstack([big(p,480) for p in S[:4]]); Image.fromarray(np.vstack([top,bot])).save(A[0])
top=np.hstack([big(np.clip(crop(p)*1.6,0,255),480) for p in P]); bot=np.hstack([big(np.clip(crop(p)*1.6,0,255),480) for p in S[:4]]); Image.fromarray(np.vstack([top,bot])).save(A[0].replace(".png","_middle.png"))
