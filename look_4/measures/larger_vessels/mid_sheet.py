import sys; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"; sys.path[:0]=[T,"/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
from greys2 import at_the_tissue
REF=np.clip(np.rint(get(C+"/controls_deep/terheyden.png")),0,255).astype(np.uint8); U=6; S=90
P=[a.split("=") for a in sys.argv[2:]]; n=len(P); cols=4; rows=(n+cols-1)//cols; big=Image.new("RGB",(cols*(S*U//1+6),rows*(S*U+22)),(60,60,60)); w=ImageDraw.Draw(big)
for k,(q,p) in enumerate(P):
    d=at_the_tissue(np.clip(np.rint(get(p)),0,255).astype(np.uint8),REF); m,um=middle(d/255.); y,x=nd.center_of_mass(m); y,x=int(np.clip(y,45,255)),int(np.clip(x,45,255)); a=Image.fromarray(d[y-45:y+45,x-45:x+45]).resize((S*U,S*U),Image.BICUBIC); X,Y=(k%cols)*(S*U+6),(k//cols)*(S*U+22); big.paste(a.convert("RGB"),(X,Y+18)); w.text((X+4,Y+2),q,fill=(255,255,255))
big.save(sys.argv[1],quality=90); print(big.size)
