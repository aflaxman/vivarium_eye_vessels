"""python sheet4.py OUT.jpg COLS SCALE NAME=PNG ... : pictures side by side, all brought to one distribution of greys"""
import sys; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"; sys.path[:0]=[T,"/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from PIL import Image, ImageDraw
from haze_get import get, C
from greys2 import at_the_tissue
REF=np.clip(np.rint(get(C+"/controls_deep/terheyden.png")),0,255).astype(np.uint8)
o,c,s=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); A=[a.split("=") for a in sys.argv[4:]]; n=int(300*s); rows=(len(A)+c-1)//c; S=Image.new("L",(c*(n+8),rows*(n+22)),255); d=ImageDraw.Draw(S)
for i,(q,p) in enumerate(A):
    im=Image.fromarray(at_the_tissue(np.clip(np.rint(get(p)),0,255).astype(np.uint8),REF)).resize((n,n),Image.BICUBIC); x,y=(i%c)*(n+8),(i//c)*(n+22); S.paste(im,(x,y+18)); d.text((x+4,y+3),q,fill=0)
S.save(o,quality=93); print(S.size)
