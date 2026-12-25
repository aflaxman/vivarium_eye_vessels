import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from haze_where import maps, get, C
S=C+"/controls_19/"; R=C+"/look10_reader_kit/real/"
P=[("A",R+"real_1.png",C+"/controls_deep/sacconi.png"),("B",R+"real_2.png",C+"/controls_deep/singer.png"),("C",S+"terheyden.png",C+"/controls_deep/terheyden.png"),("D",S+"zheng.png",C+"/controls_deep/zheng.png"),("sim 186 no veil","/dev/shm/look2/pk5p/pk_186.png","/dev/shm/look2/pk5p/pk_186_deep.png"),("sim 188 no veil","/dev/shm/look2/pk5p/pk_188.png","/dev/shm/look2/pk5p/pk_188_deep.png"),("sim 186 veil","/dev/shm/look2/pk5o/pk_186.png","/dev/shm/look2/pk5o/pk_186_deep.png"),("sim 188 veil","/dev/shm/look2/pk5o/pk_188.png","/dev/shm/look2/pk5o/pk_188_deep.png")]
W=300; page=Image.new("L",(4*(W+8)+8,4*(W+28)+8),255); d=ImageDraw.Draw(page); F=ImageFont.load_default(16)
for i,(n,s,dd) in enumerate(P):
    f,r,cm,c,m,fl,Z=maps(get(s),get(dd)); q=np.where(f,fl,0); x=8+(i%4)*(W+8); y=8+(i//4)*2*(W+28)
    d.text((x,y),n+": local floor",fill=0,font=F); page.paste(Image.fromarray(np.uint8(np.clip(q/.6,0,1)*255)),(x,y+20)); z=np.where(f,cm/np.median(cm[f]),0); d.text((x,y+W+28),n+": contrast",fill=0,font=F); page.paste(Image.fromarray(np.uint8(np.clip((z-.4)/1.2,0,1)*255)),(x,y+W+48))
page.save("/dev/shm/look2/floors.png"); print(page.size)
