"""Power by wavelength (fine classes) of the outer field of deep pictures, or with UP=1 of superficial ones away from their wide vessels, brought to one distribution of greys: python bands_now.py NAME:PATTERN:EYES ..."""
import sys,os; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"; sys.path[:0]=[T,"/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
from greys2 import at_the_tissue
UP=bool(os.environ.get("UP")); yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45); ED=np.array([20,24,28,34,40,48,56,67,80,95,113,134,160,190,226,270,320,450])
D="/controls_deep/"; REAL={"sacconi":C+D+"sacconi.png","singer":C+D+"singer.png","terheyden":C+D+"terheyden.png","zheng":C+D+"zheng.png"} if not UP else {"sacconi":C+"/look10_reader_kit/real/real_1.png","singer":C+"/look10_reader_kit/real/real_2.png","terheyden":C+"/controls_19/terheyden.png","zheng":C+"/controls_19/zheng.png"}
REF=np.clip(np.rint(get(REAL["terheyden"])),0,255).astype(np.uint8); PAD=60; n=300+2*PAD; fr=np.hypot(*np.meshgrid(np.fft.fftfreq(n),np.fft.fftfreq(n),indexing="ij"))
BP=[]
for a,b in zip(ED,ED[1:]): c=np.sqrt(a*b)/10; BP.append(np.exp(-.5*(np.log(np.maximum(fr,1e-9)*c)/(.5*np.log(b/a)))**2))
def row(d):
    d=at_the_tissue(np.clip(np.rint(d),0,255).astype(np.uint8),REF).astype(float); m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(r>300)&(E>=8)
    if UP: s=nd.gaussian_filter(d,1.6); wide=nd.binary_opening(s>.62*np.percentile(d,99.5),iterations=1); lab,k=nd.label(wide); big=np.isin(lab,1+np.flatnonzero(nd.sum_labels(wide,lab,range(1,k+1))>60)) if k else wide; f&=nd.distance_transform_edt(~big)>9
    w=d[f].mean(); g=np.where(f,d/w-1,0.); F=np.fft.fft2(np.pad(g,PAD)); M=np.pad(f.astype(float),PAD); 
    return [float((np.real(np.fft.ifft2(F*b))**2)[PAD:-PAD,PAD:-PAD][f].mean()) for b in BP]+[float(f.mean())]
if __name__=="__main__":
    R=[(q,row(get(p))) for q,p in REAL.items()]; P=np.mean([x[1] for x in R],0); R.append(("prints",list(P)))
    for a in sys.argv[1:]: q,p,e=a.split(":"); R.append((q,list(np.mean([row(get(p.replace("*",x))) for x in e.split(",")],0))))
    print("power in classes of wavelength over that of the prints (first line: power of the prints x 1000)"); print(" "*10+" ".join(f"{a:5d}" for a in ED[:-1])+"  field"); print("prints    "+" ".join(f"{1000*v:5.1f}" for v in P[:-1])+f"  {P[-1]:.2f}")
    for q,v in R:
        if q!="prints": print(f"{q:10s}"+" ".join(f"{x/y:5.2f}" for x,y in zip(v[:-1],P[:-1]))+f"  {v[-1]:.2f}")
