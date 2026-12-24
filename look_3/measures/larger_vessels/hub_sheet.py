"""The strongest gathering places of deep pictures, cut out: python hub_sheet.py OUT.png PIC,PIC PIC,PIC"""
import sys
sys.path[:0]=["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p","/dev/shm/look2"]
import numpy as np
from PIL import Image
from haze_get import get
from whorls import whorls
rows=[]
for g in sys.argv[2:]:
    t=[]
    for p in g.split(","):
        d=get(p)
        S=whorls(np.asarray(d,np.uint8))[1]; from scipy import ndimage as nd; ok=(nd.maximum_filter(S,size=45)==S); ok[:41]=ok[-41:]=False; ok[:,:41]=ok[:,-41:]=False; yy,xx=np.mgrid[:300,:300]; ok&=np.hypot(yy-150,xx-150)>75; I=np.argwhere(ok); places=I[np.argsort(-S[ok])]
        k=0
        for q in places:
            y,x=int(q[0]),int(q[1])
            if min(y,x)<40 or max(y,x)>259: continue
            c=d[y-40:y+40,x-40:x+40]; t.append(np.pad(np.asarray(Image.fromarray(c.astype(np.uint8)).resize((320,320),Image.BICUBIC)),3,constant_values=255)); k+=1
            if k==2: break
    rows.append(np.hstack(t[:6]))
w=min(r.shape[1] for r in rows); Image.fromarray(np.vstack([r[:,:w] for r in rows])).save(sys.argv[1])
