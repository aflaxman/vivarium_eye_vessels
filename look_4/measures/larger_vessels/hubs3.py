"""Crops of .9 mm about the strongest gathering places, published above, versions of mine below, as the kits show them, enlarged 6 times: python hubs3.py OUT.png NAME=PATTERN ..."""
import sys, glob; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from PIL import Image, ImageDraw
from haze_where import get, maps
from haze_fit import pairs
from stars_now import tensor, score, yy, xx
src=open("/dev/shm/look2/blobs.py").read(); exec(src[src.index("def tops"):src.index("def row")])
R=45; Z=5
def crops(s,d,n):
    f,r,cm,c,m,fl,_=maps(s,d); f=f&(np.minimum.reduce([yy,xx,299-yy,299-xx])>=R); g=np.asarray(d,float); q=g/g[f].mean(); l,t=tensor(q); st=score(l,t,20,160); a,b=tops(np.where(f,st,-9),f,n,60); return [np.asarray(d)[int(y)-R:int(y)+R,int(x)-R:int(x)+R] for y,x in zip(a,b)]
rows=[]
P=[c for p in pairs.values() for c in crops(get(p[0]),get(p[1]),3)][:12]; rows.append(("published",P))
for a in sys.argv[2:]:
    n,p=a.split("="); F=sorted(glob.glob(p)); C=[c for f in F[::2] for c in crops(get(f.replace("_deep","")),get(f),2)][:12]; rows.append((n,C))
W=6; per=2; H=(2*R*Z+6)
im=Image.new("L",(W*H,sum(per*H+22 for _ in rows)),40); y=0; dr=ImageDraw.Draw(im)
for n,C in rows:
    dr.text((4,y+4),n,fill=255); y+=22
    for i,c in enumerate(C[:W*per]): im.paste(Image.fromarray(np.uint8(np.clip(c,0,255))).resize((2*R*Z,2*R*Z),Image.BICUBIC),((i%W)*H,y+(i//W)*H))
    y+=per*H
im.save(sys.argv[1]); print(im.size)
