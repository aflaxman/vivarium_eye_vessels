"""Squares of 1 mm of the outer field, one row a picture (three corners), greys as in the kits: python squares_sheet.py OUT.jpg LABEL=PICTURE ..."""
import sys; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"; sys.path[:0]=[T,"/dev/shm/look2"]
import json, numpy as np
from PIL import Image, ImageDraw
from make_wholes import grey
from greys2 import at_the_tissue
ref=grey(json.load(open(T+"/spec_deep_6.json"))["greys"]); CO=((4,196),(196,4),(196,196)); R=[]
for a in sys.argv[2:]:
    n,p=a.split("=",1); d=at_the_tissue(grey(p),ref); row=Image.new("L",(3*304+50,300),255); ImageDraw.Draw(row).text((2,140),n,fill=0); [row.paste(Image.fromarray(np.ascontiguousarray(d[y:y+100,x:x+100])).resize((300,300),Image.BICUBIC),(50+i*304,0)) for i,(y,x) in enumerate(CO)]; R.append(row)
b=Image.new("L",(R[0].width,len(R)*304),255); [b.paste(r,(0,i*304)) for i,r in enumerate(R)]; b.save(sys.argv[1],quality=88)
