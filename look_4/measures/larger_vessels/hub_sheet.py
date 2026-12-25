"""The two strongest gathering places of four published pictures and of simulated ones, squares of .8 mm enlarged 5 times: python hub_sheet.py OUT PATTERN EYES"""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"]
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import make_rank_hubs as h
from make_wholes import grey
from haze_get import C
h.HALF=40; ref=grey(C+"/controls_deep/terheyden.png"); T=[]
for n in ("sacconi","singer","terheyden","zheng")[:int(sys.argv[4]) if len(sys.argv)>4 else 4]:
    p=C+f"/controls_deep/{n}.png"; raw=grey(p); q=h.at_the_tissue(raw,ref); T+=[("published",q[y-40:y+40,x-40:x+40]) for y,x,_ in h.places(raw)[:2]]
for e in sys.argv[3].split(","):
    raw=grey(sys.argv[2].replace("*",e)); q=h.at_the_tissue(raw,ref); T+=[("simulated "+e,q[y-40:y+40,x-40:x+40]) for y,x,_ in h.places(raw)[:2]]
S=400; page=Image.new("L",(4*(S+8)+8,-(-len(T)//4)*(S+26)+8),255); d=ImageDraw.Draw(page); F=ImageFont.load_default(15)
for i,(n,p) in enumerate(T): x,y=8+(i%4)*(S+8),4+(i//4)*(S+26); d.text((x,y),n,fill=0,font=F); page.paste(Image.fromarray(np.ascontiguousarray(p)).resize((S,S),Image.BICUBIC),(x,y+20))
page.save(sys.argv[1],quality=90); print(page.size)
