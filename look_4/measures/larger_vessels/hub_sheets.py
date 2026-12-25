"""One sheet a picture of its six gathering places, for a look of my own: python hub_sheets.py OUT.jpg LABEL=PICTURE ..."""
import sys; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"; sys.path[:0]=[T,"/dev/shm/look2"]
import json, numpy as np
from PIL import Image, ImageDraw
from make_rank_hubs import squares, places, grey
ref=grey(json.load(open(T+"/spec_deep_6.json"))["greys"]); R=[]
for a in sys.argv[2:]:
    n,p=a.split("=",1); s=squares(p,ref); row=Image.new("L",(6*186+60,184),255); ImageDraw.Draw(row).text((2,80),n,fill=0); [row.paste(Image.fromarray(np.ascontiguousarray(q)).resize((180,180),Image.BICUBIC),(60+i*186,2)) for i,q in enumerate(s)]; R.append(row); print(n," ".join(f"{z:.2f}" for *_,z in places(grey(p))))
b=Image.new("L",(R[0].width,len(R)*186),255); [b.paste(r,(0,i*186)) for i,r in enumerate(R)]; b.save(sys.argv[1],quality=85)
