import numpy as np, sys
from skimage import io, transform
sys.path.insert(0,'/dev/shm/look2')
from grain_mid import load, middle
from scipy import ndimage as ni
C="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look"
P=[C+"/controls_deep/%s.png"%k for k in ("sacconi","singer","zheng","terheyden")]+["fin/fin_%d_deep.png"%e for e in (123,124,126,128)]
tiles=[]
for p in P:
    a=load(p); m,um=middle(a); cy,cx=ni.center_of_mass(m); half=750/um
    y0,x0=int(max(cy-half,0)),int(max(cx-half,0)); t=a[y0:int(y0+2*half),x0:int(x0+2*half)]
    t=transform.resize(t,(560,560),order=1)
    tiles.append(np.pad(np.clip(t,0,1),4,constant_values=1.))
io.imsave("mid_sheet.png",(np.vstack([np.hstack(tiles[:4]),np.hstack(tiles[4:])])*255).astype(np.uint8))
