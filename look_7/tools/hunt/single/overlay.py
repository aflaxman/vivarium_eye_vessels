import sys,pickle; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
import numpy as np
from PIL import Image,ImageDraw
def ov(k,i,x0,y0,w,sc):
    D=pickle.load(open(f'/dev/shm/d/hunt/work_single/cache/{k}_{i:02d}.pkl','rb')); a=D['I'][y0:y0+w,x0:x0+w]
    im=Image.fromarray(np.clip(a*1.5,0,255).astype(np.uint8)).resize((w*sc,w*sc),Image.BICUBIC).convert('RGB'); im2=im.copy(); d=ImageDraw.Draw(im2)
    for n,l in enumerate(D['lines']):
        q=l['q']; col=[(255,60,60),(60,255,60),(80,140,255),(255,255,0),(255,0,255),(0,255,255)][n%6]
        d.line([((x-x0+.5)*sc,(y-y0+.5)*sc) for y,x in q],fill=col,width=1)
    ImageDraw.Draw(im).text((2,0),f'{k}{i}',fill=(255,255,0))
    return np.concatenate([np.array(im),np.full((w*sc,4,3),255,np.uint8),np.array(im2)],1)
A=ov('real',11,190,80,80,10); B=ov('made',14,180,80,80,10)
Image.fromarray(np.concatenate([A,np.full((4,A.shape[1],3),255,np.uint8),B],0)).save('/dev/shm/d/hunt/work_single/sheets/ov1.png')
