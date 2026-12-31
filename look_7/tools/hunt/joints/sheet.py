import sys, numpy as np
from PIL import Image, ImageDraw
H='/dev/shm/d/hunt/'
def load(kind,n,layer='deep'):
    assert (kind=='real' and 1<=n<=34) or (kind=='made' and 1<=n<=24), 'first half only'
    return np.array(Image.open(f'{H}{kind}/{n:02d}_{layer}.png'))
def tile(a,scale,gain=1.0,box=None):
    if box: x0,y0,w,h=box; a=a[y0:y0+h,x0:x0+w]
    a=np.clip(a.astype(float)*gain,0,255).astype(np.uint8)
    return Image.fromarray(a).resize((a.shape[1]*scale,a.shape[0]*scale),Image.BICUBIC)
def sheet(items,cols,scale,out,gain=1.0,box=None):
    ts=[tile(load(k,n),scale,gain,box) for k,n in items]
    w,h=ts[0].size
    rows=(len(ts)+cols-1)//cols
    S=Image.new('L',(cols*(w+6),rows*(h+16)),90); d=ImageDraw.Draw(S)
    for i,(t,(k,n)) in enumerate(zip(ts,items)):
        x=(i%cols)*(w+6); y=(i//cols)*(h+16)
        S.paste(t,(x,y+14)); d.text((x+3,y+1),f'{k} {n:02d}',fill=255)
    S.save(out); print(out,S.size)
if __name__=='__main__':
    sheet([('real',1),('real',5),('made',1),('made',3)],2,3,'s1.png',1.6)
    sheet([('real',9),('real',14),('made',6),('made',10)],2,3,'s2.png',1.6)
    b=(170,20,100,100)
    sheet([('real',1),('real',5),('real',9),('made',1),('made',3),('made',6)],3,6,'c1.png',1.6,b)
    b=(20,180,100,100)
    sheet([('real',14),('real',20),('real',26),('made',10),('made',14),('made',20)],3,6,'c2.png',1.6,b)
