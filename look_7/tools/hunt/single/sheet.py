import sys, numpy as np
from PIL import Image, ImageDraw
H='/dev/shm/d/hunt/'
def load(kind,i,layer='deep'):
    return np.array(Image.open(f'{H}{kind}/{i:02d}_{layer}.png'))
def sheet(items,out,box=None,scale=3,cols=4,resample=Image.BICUBIC):
    """items: list of (kind, number, (x0,y0,w)) ; box None = whole"""
    tiles=[]
    for it in items:
        k,i=it[0],it[1]
        a=load(k,i)
        if len(it)>2 and it[2] is not None:
            x0,y0,w=it[2]; a=a[y0:y0+w,x0:x0+w]
        im=Image.fromarray(a).resize((a.shape[1]*scale,a.shape[0]*scale),resample)
        d=ImageDraw.Draw(im); 
        t=f'{k} {i:02d}'+(f' x{it[2][0]} y{it[2][1]}' if len(it)>2 and it[2] is not None else '')
        d.rectangle([0,0,7*len(t),12],fill=0); d.text((2,0),t,fill=255)
        tiles.append(np.array(im))
    h,w=tiles[0].shape
    rows=(len(tiles)+cols-1)//cols
    S=np.full((rows*(h+6),cols*(w+6)),255,np.uint8)
    for n,t in enumerate(tiles):
        r,c=divmod(n,cols); S[r*(h+6):r*(h+6)+h,c*(w+6):c*(w+6)+w]=t
    Image.fromarray(S).save(out)
if __name__=='__main__':
    O=H+'work_single/sheets/'
    sheet([('real',3),('made',3),('real',11),('made',14)],O+'w1.png',scale=3,cols=2)
    sheet([('real',20,(20,20,90)),('real',7,(180,30,90)),('made',5,(20,20,90)),('made',17,(180,30,90)),
           ('real',28,(30,190,90)),('real',15,(190,190,90)),('made',9,(30,190,90)),('made',22,(190,190,90))],O+'c1.png',scale=5,cols=4)
