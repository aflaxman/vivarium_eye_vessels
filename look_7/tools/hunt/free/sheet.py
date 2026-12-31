import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from load import *
from PIL import Image, ImageDraw
def crop(p,x,y,w,z,gain=1.6):
    a=read(p)[y:y+w,x:x+w]
    a=np.clip(a*gain,0,255).astype(np.uint8)
    return Image.fromarray(a).resize((w*z,w*z),Image.BICUBIC)
def sheet(items,cols,out,z,gain=1.6,gap=6):
    # items: (path,x,y,w,label)
    ims=[]
    for p,x,y,w,l in items:
        im=crop(p,x,y,w,z,gain).convert('RGB')
        d=ImageDraw.Draw(im); d.rectangle((0,0,110,12),fill=(0,0,0)); d.text((2,1),l,fill=(255,255,0) if 'real' in l else (0,255,255))
        ims.append(im)
    W=max(i.size[0] for i in ims); H=max(i.size[1] for i in ims)
    rows=(len(ims)+cols-1)//cols
    S=Image.new('RGB',(cols*(W+gap),rows*(H+gap)),(60,60,60))
    for k,i in enumerate(ims):
        S.paste(i,((k%cols)*(W+gap),(k//cols)*(H+gap)))
    S.save(out)
