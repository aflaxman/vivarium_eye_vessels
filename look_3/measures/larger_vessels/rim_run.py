"""Which way the vessels of a deep picture run near the rim of its dark middle: the cosine of twice the angle between a ridge and the rim (1 along, -1 across), by the distance from the rim; and how rough the rim is."""
import sys; sys.argv, F = sys.argv[:1], sys.argv[1:]
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
B=((0,50),(50,100),(100,170),(170,260),(260,400),(400,700))
def row(p):
    d=get(p)/255.; m,um=middle(d); s=nd.gaussian_filter(d,1.0); H=[nd.gaussian_filter(d,1.3,order=o) for o in ((2,0),(1,1),(0,2))]; tr=H[0]+H[2]; df=np.sqrt((H[0]-H[2])**2+4*H[1]**2); lam=(tr-df)/2; w=np.maximum(-lam,0)
    # direction across the ridge: eigenvector of the most negative curvature
    th=0.5*np.arctan2(2*H[1],H[2]-H[0])+np.where(True,np.pi/2,0)              # direction of the largest curvature, turned to the most negative
    dist=nd.distance_transform_edt(~m)*um; g=nd.gaussian_filter(dist,4.); gy,gx=np.gradient(g); rad=np.arctan2(gy,gx)
    ok=~(( np.mgrid[:300,:300][0]<45)&(np.mgrid[:300,:300][1]<45)); r=[]
    for a,b in B:
        k=ok&(dist>a)&(dist<=b)&(w>np.percentile(w[ok],70)); r.append(float((w[k]*np.cos(2*(th[k]-rad[k]))).sum()/w[k].sum()))
    # the rim: its length over that of the circle of its area, after a blur of 30 um
    area=m.sum()*um*um; e=nd.gaussian_filter(m.astype(float),1.5); gx2,gy2=np.gradient(e); per=np.hypot(gx2,gy2).sum()*um; return r+[per/(2*np.sqrt(np.pi*area)),np.sqrt(area/np.pi)]
# check of the sign on a drawn ring and a drawn star
def test():
    yy,xx=np.mgrid[:300,:300]-150.; r=np.hypot(yy,xx); ring=np.exp(-((r%8-4)/1.2)**2)*(r>55); star=np.exp(-((((np.arctan2(yy,xx)/(2*np.pi)*48)%1)-.5)/.15)**2)*(r>55)
    for n,a in (("ring",ring),("star",star)):
        from PIL import Image; Image.fromarray((a*255).astype(np.uint8)).save(f"/dev/shm/look2/t_{n}.png"); print(n,np.round(row(f"/dev/shm/look2/t_{n}.png"),2))
test()
print("from the rim, um",B,"| rim over circle, radius um"); R=[row(C+f"/controls_deep/{n}.png") for n in ("sacconi","singer","terheyden","zheng")]
for n,o in zip(("sacconi","singer","terheyden","zheng"),R): print(n.ljust(10)," ".join("%+.2f"%v for v in o[:-2]),"| %.2f %.0f"%tuple(o[-2:]))
o=np.mean(R,0); print("PRINTS".ljust(10)," ".join("%+.2f"%v for v in o[:-2]),"| %.2f %.0f"%tuple(o[-2:]))
for f in F:
    R=[row(str(p)) for p in sorted(Path(f).glob("*_deep.png"))]; o=np.mean(R,0); print(f.ljust(10)," ".join("%+.2f"%v for v in o[:-2]),"| %.2f %.0f"%tuple(o[-2:]),"spread"," ".join("%.2f"%v for v in np.std(R,0)[:-2]))
