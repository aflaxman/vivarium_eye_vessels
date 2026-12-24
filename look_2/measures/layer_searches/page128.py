import json, sys
from pathlib import Path
sys.path.insert(0,"/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p")
import numpy as np
from PIL import Image
from numbers14 import as_print, grey, R, strip
C=Path(str(R)); I=Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/updates/fit_progress/img")
prints=[C/"look10_reader_kit/real/real_1.png",C/"look10_reader_kit/real/real_2.png",C/"controls_19/zheng.png",C/"controls_19/terheyden.png",C/"controls_19/kawai_234um_scale.png"]
real=np.array([strip(str(p))[0] for p in prints])
before=np.array([strip(str(C/f"tiles/port/w10/e{e}_print.png"))[0] for e in (6001,11,12,2003,2004,2005,2006,2007,2008)])
def soft(p):
    x=as_print(np.asarray(Image.open(p).convert("L"))); return x
aft=[]
for e in (12,6001,2008):
    for q in (77,78):
        Image.fromarray(soft(f"/dev/shm/look2/v3/free36_{e}_{q}.png")).save("/dev/shm/look2/p.png"); aft.append(strip("/dev/shm/look2/p.png")[0])
bef=[]
for e in (12,6001,2008):
    for q in (77,78):
        Image.fromarray(soft(f"/dev/shm/look2/v1/as-it-is_{e}_{q}.png")).save("/dev/shm/look2/p.png"); bef.append(strip("/dev/shm/look2/p.png")[0])
json.dump({"at":list(range(5,75,5)),"real":real.tolist(),"before":np.array(bef).tolist(),"after":np.array(aft).tolist(),"nine":before.tolist()},open("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p/page128.json","w"))
print(np.round(real.mean(0),2)); print(np.round(np.mean(bef,0),2)); print(np.round(np.mean(aft,0),2))
# the first eight of the forty eyes, as exported
for k in range(101,109):
    Image.open(f"/dev/shm/forty/nominal/e00{k}.png").convert("L").save(I/f"v128_eye_{k}.png",optimize=True)
# squares, 0.8 mm, enlarged to 300 pixels
def sq(im,x,y,n=80): return Image.fromarray(im[y:y+n,x:x+n]).resize((300,300),Image.BICUBIC)
E=sys.argv[5]; b=soft(f"/dev/shm/look2/v1/as-it-is_{E}_77.png"); a=soft(f"/dev/shm/look2/v3/free36_{E}_77.png"); r=grey(str(prints[0]))
bx=np.asarray(Image.open(f"/dev/shm/look2/v1/as-it-is_{E}_77.png").convert("L")); ax=np.asarray(Image.open(f"/dev/shm/look2/v3/free36_{E}_77.png").convert("L"))
x,y=[int(v) for v in sys.argv[1:3]]; rx,ry=[int(v) for v in sys.argv[3:5]]
sq(b,x,y).save(I/"v128_sq_before.png",optimize=True); sq(a,x,y).save(I/"v128_sq_after.png",optimize=True); sq(r.astype(np.uint8),rx,ry).save(I/"v128_sq_real.png",optimize=True)
sq(bx,x,y).save(I/"v128_sq_before_export.png",optimize=True); sq(ax,x,y).save(I/"v128_sq_after_export.png",optimize=True)
w=Image.new("L",(5*310,300),60)
for i,n in enumerate(("before","after","real","before_export","after_export")): w.paste(Image.open(I/f"v128_sq_{n}.png"),(i*310,0))
w.save("/dev/shm/look2/squares.png")
