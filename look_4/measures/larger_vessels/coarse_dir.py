"""Power of the coarse structure (113 to 320 um) of deep pictures by the direction of its lines: 0 = bands along the rows, 90 = along the columns. python coarse_dir.py NAME=PATTERN ..."""
import sys,os; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"; sys.path[:0]=[T,"/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
from greys2 import at_the_tissue
from bands_now import REF, yy, xx, CORNER
PAD=60; n=300+2*PAD; fy,fx=np.meshgrid(np.fft.fftfreq(n),np.fft.fftfreq(n),indexing="ij"); fr=np.hypot(fy,fx); fa=np.degrees(np.arctan2(fy,fx))%180
def row(d):
    d=at_the_tissue(np.clip(np.rint(d),0,255).astype(np.uint8),REF).astype(float); m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(r>300)&(E>=8); g=np.where(f,d/d[f].mean()-1,0.); P=np.abs(np.fft.fft2(np.pad(g,PAD)))**2; out=[]
    for lo,hi in ((113,160),(160,226),(226,320)):
        ring=(fr*lo/10<=1)&(fr*hi/10>1); 
        for a in (90,60,30,0,150,120): # wave vector along y = bands along the rows
            k=ring&(np.abs((fa-a+90)%180-90)<=15); out.append(1e3*P[k].sum()/f.sum()/n/n*300*300/1.0)
    return out
if __name__=="__main__":
    E=os.environ.get("EYES","2001,2005,6001").split(","); R=[(q,row(get(C+f"/controls_deep/{q}.png"))) for q in ("sacconi","singer","terheyden","zheng")]; R.append(("prints",list(np.mean([x[1] for x in R],0))))
    for a in sys.argv[1:]: q,p=a.split("="); R.append((q,list(np.mean([row(get(p.replace("*",x))) for x in E],0))))
    print("lines along      rows   30    60  cols  120   150 | (113-160, 160-226, 226-320 um)")
    for q,v in R: print(f"{q:12s} "+" | ".join(" ".join(f"{x:5.0f}" for x in v[6*k:6*k+6])+f" sum {sum(v[6*k:6*k+6]):5.0f}" for k in range(3)))
