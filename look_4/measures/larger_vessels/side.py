"""Crops of pictures side by side: python side.py OUT SIZE_PX TIMES NAME=FILE@X,Y ...  (greys brought to one distribution outside the dark centre)"""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"]
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from greys2 import at_the_tissue
C="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look"
raw=lambda f: np.asarray(Image.open(f).convert("L"))
out,s,k=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); ref=raw(C+"/controls_deep/terheyden.png"); T=[]
for a in sys.argv[4:]:
    n,f=a.split("=",1); f,at=f.split("@"); x,y=map(int,at.split(",")); p=at_the_tissue(raw(f),ref); T.append((n,Image.fromarray(p[y:y+s,x:x+s]).resize((s*k,s*k),Image.BICUBIC)))
cols=min(len(T),4 if len(T)>4 else len(T)); rows=-(-len(T)//cols); W=s*k+10; H=s*k+34; page=Image.new("L",(cols*W+10,rows*H+10),255); d=ImageDraw.Draw(page); F=ImageFont.load_default(20)
for i,(n,p) in enumerate(T): x,y=10+(i%cols)*W,6+(i//cols)*H; d.text((x,y),n,fill=0,font=F); page.paste(p,(x,y+26))
page.save(out,quality=92); print(page.size)
