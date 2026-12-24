"""Where the widest upper vessels lie: the deep picture there, enlarged; prints and mine."""
import sys; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from haze_get import get, C
from deep_more import PAIRS
S=420; yy,xx=np.mgrid[:300,:300]; OK=(np.hypot(yy-150,xx-150)>75)&~((yy<45)&(xx<45))
items=[(n,get(C+u),get(C+d)) for n,(u,d) in PAIRS.items() if n!="zheng"]+[(a.split("/")[-1],get(a+".png"),get(a+"_deep.png")) for a in sys.argv[2:]]
W=Image.new("L",(len(items)*(S+6),2*(S+6)),255)
for i,(n,u,d) in enumerate(items):
    U=nd.gaussian_filter(u/np.percentile(u[OK],99.5),2.5); U[:50,:50]=0; e=U.copy(); e[:36]=e[-36:]=0; e[:,:36]=0; e[:,-36:]=0; y,x=np.unravel_index(e.argmax(),e.shape); print(n,y,x,round(float(U.max()),2))
    for r,q in enumerate((u,d)): q=np.clip(q*255/np.percentile(q[OK],99.6),0,255); W.paste(Image.fromarray(q[y-36:y+36,x-36:x+36].astype(np.uint8)).resize((S,S),Image.BICUBIC),(i*(S+6),r*(S+6)))
W.save(sys.argv[1])
