import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from PIL import Image, ImageDraw
from haze_get import get, C
out=sys.argv[1]; names=sys.argv[2:]; S=600; n=len(names); cols=2 if n<=4 else 3; rows=(n+cols-1)//cols
W=Image.new("L",(cols*S+(cols-1)*8,rows*S+(rows-1)*8),255)
for i,p in enumerate(names):
    d=get(p.replace("C/",C+"/")); im=Image.fromarray(np.clip(np.asarray(d,float),0,255).astype(np.uint8)).resize((S,S),Image.LANCZOS); W.paste(im,((i%cols)*(S+8),(i//cols)*(S+8)))
W.save(out)
