"""Whole deep pictures side by side as the kits show them (greys at the tissue brought to one distribution): python side3.py OUT.jpg EYE NAME=FOLDER ... ; the published four in the first row"""
import sys; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"; sys.path[:0]=[T,"/dev/shm/look2"]
import numpy as np
from PIL import Image, ImageDraw
from haze_fit import pairs
from haze_where import get
P=[("published",get(p[1])) for p in pairs.values()]; e=sys.argv[2]; V=[(a.split("=")[0],get(f"{a.split('=')[1]}/pk_{e}_deep.png")) for a in sys.argv[3:]]
ref=np.sort(np.concatenate([np.asarray(p,float).ravel() for _,p in P])); eq=lambda d: np.uint8(np.interp(np.argsort(np.argsort(np.asarray(d,float).ravel(),kind="stable"))/(np.size(d)-1.),np.linspace(0,1,len(ref)),ref).reshape(np.shape(d)))
S=460; im=Image.new("L",(4*(S+6),2*(S+22)),40); dr=ImageDraw.Draw(im)
for j,R in enumerate((P,V)):
    for i,(n,d) in enumerate(R[:4]): im.paste(Image.fromarray(eq(d)).resize((S,S),Image.BICUBIC),(i*(S+6),j*(S+22)+18)); dr.text((i*(S+6)+4,j*(S+22)+3),n,fill=255)
im.save(sys.argv[1],quality=90); print(im.size)
