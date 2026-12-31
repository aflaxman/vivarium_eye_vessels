import sys, numpy as np
from common import *
from PIL import Image
tiles=[]
for p in HALF1:
    a=load(ROOT+p+'_deep.png'); d=distance(a)
    m=d<0
    y,x=np.nonzero(m)
    print(p,'area mm2 %.3f'%(m.sum()*1e-4),'centre %.0f %.0f'%(x.mean(),y.mean()), 'mean in %.1f  mean >10px %.1f sd %.1f zero-share %.3f'%(a[d<-5].mean(),a[d>10].mean(),a[d>10].std(),(a[d>10]==0).mean()))
    if p in ('real/03','real/11','real/20','made/03','made/09','made/18','made/22','real/29'):
        rgb=np.stack([a*1.5]*3,-1).clip(0,255); e=(np.abs(d)<=1); rgb[e]=[255,60,0]; tiles.append(rgb.astype(np.uint8))
S=np.concatenate([np.concatenate(tiles[:4],1),np.concatenate(tiles[4:],1)],0)
Image.fromarray(S).save('mid.png')
