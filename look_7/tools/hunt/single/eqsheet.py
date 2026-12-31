import sys,pickle; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
import numpy as np
from PIL import Image,ImageDraw
def tile(k,i,x0,y0,w,sc,c='cache_eq'):
    a=pickle.load(open(f'/dev/shm/d/hunt/work_single/{c}/{k}_{i:02d}.pkl','rb'))['I'][y0:y0+w,x0:x0+w]
    im=Image.fromarray(np.clip(a*1.45,0,255).astype(np.uint8)).resize((w*sc,w*sc),Image.BICUBIC); d=ImageDraw.Draw(im); t=f'{k} {i} x{x0} y{y0}'; d.rectangle([0,0,6*len(t)+4,12],fill=0); d.text((2,0),t,fill=255); return np.array(im)
def sheet(items,out,cols,w,sc):
    T=[tile(k,i,x,y,w,sc) for k,i,x,y in items]; h=w*sc; rows=-(-len(T)//cols); S=np.full((rows*(h+5),cols*(h+5)),255,np.uint8)
    for n,t in enumerate(T): r,c=divmod(n,cols); S[r*(h+5):r*(h+5)+h,c*(h+5):c*(h+5)+h]=t
    Image.fromarray(S).save(out)
if __name__=='__main__':
    O='/dev/shm/d/hunt/work_single/sheets/'
    sheet([('real',4,5,5),('made',2,5,5),('real',9,5,5),('made',6,5,5),('made',8,195,5),('real',12,195,5),('made',11,195,5),('real',16,195,5),('real',19,5,195),('made',12,5,195),('real',24,5,195),('made',15,5,195)],O+'e1.png',4,100,4)
