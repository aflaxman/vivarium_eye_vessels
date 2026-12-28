"""The spectrum of the field and of the dark middle of a deep (or upper) picture: the share of the variance (of the root of the grey) at periods of 20 to 320 um, along the rows, along the columns and in all directions: python psd.py up|deep NAME=PATTERN ..."""
import sys, glob; sys.path[:0]=["SCRATCH/agents/pictures/scripts"]
import numpy as np
from scipy import ndimage as nd
from haze_where import get
from haze_fit import pairs
from stars_now import yy, xx, middle, CORNER
P=(20,23,27,32,38,46,56,70,90,120,170,320)
def spec(q,w):
    w=nd.gaussian_filter(w.astype(float),4)*(w>0); m=(q*w).sum()/w.sum(); F=np.abs(np.fft.fft2((q-m)*w))**2; f=np.fft.fftfreq(300)[:,None]; g=np.fft.fftfreq(300)[None]; r=np.hypot(f,g); a=np.degrees(np.arctan2(np.abs(f),np.abs(g))); o=[]
    for sel in (np.ones_like(r,bool),a<25,a>65):
        k=[F[(r<=10/lo)&(r>10/hi)&sel].sum() for lo,hi in zip(P[:-1],P[1:])]; o.append(np.array(k)/np.sum(k))
    return np.array(o)
def row(d):
    d=np.asarray(d,float); m,um=middle(d/255.); o=nd.distance_transform_edt(~m)*um; r=nd.distance_transform_edt(m)*um; e=np.minimum.reduce([yy,xx,299-yy,299-xx])>=6; q=np.sqrt(d); return np.array([spec(q,(o>150)&e&~CORNER),spec(q,(r>60))])
if __name__=="__main__":
    k=1 if sys.argv[1]=="deep" else 0; V={"published":[row(get(p[k])) for p in pairs.values()]}
    for a in sys.argv[2:]: n,p=a.split("="); V[n]=[row(get(f)) for f in sorted(glob.glob(p))]
    for i,w in enumerate(("field","dark middle")):
        for j,h in enumerate(("all","along rows","along columns")):
            print(f"{w}, {h}".ljust(27)," ".join(f"{a}-{b}".rjust(7) for a,b in zip(P[:-1],P[1:])))
            for n,v in V.items(): z=100*np.array(v)[:,i,j]; print("  "+n.ljust(25)," ".join(f"{x:7.2f}" for x in z.mean(0))+("\n   least-most".ljust(28)+"  "+" ".join(f"{a:.1f}-{b:.1f}".rjust(7) for a,b in zip(z.min(0),z.max(0))) if n=="published" else ""))
