"""crops.py OUT SIZE ZOOM PICTURE:X:Y ... : pieces of SIZE pixels of pictures, whose upper left corner is X, Y, enlarged ZOOM times, four in a row."""
import sys
from PIL import Image, ImageDraw
out,s,z,ps=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4:]
n=s*z; cols=min(4,len(ps)); rows=-(-len(ps)//cols); W=Image.new("L",(cols*(n+8)-8,rows*(n+8)-8),255); d=ImageDraw.Draw(W)
for k,p in enumerate(ps):
    f,x0,y0=p.rsplit(":",2); x0,y0=int(x0),int(y0); im=Image.open(f).convert("L")
    if im.size!=(300,300): im=im.resize((300,300),Image.BICUBIC)
    x,y=(k%cols)*(n+8),(k//cols)*(n+8); W.paste(im.crop((x0,y0,x0+s,y0+s)).resize((n,n),Image.BICUBIC),(x,y)); t="/".join(f.split("/")[-2:]).replace("_deep.png","")+f" {x0},{y0}"; d.rectangle((x,y,x+7*len(t),y+12),fill=0); d.text((x+2,y),t,fill=255)
W.save(out); print(W.size)
