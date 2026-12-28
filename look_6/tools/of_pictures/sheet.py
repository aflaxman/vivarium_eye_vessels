"""sheet.py OUT N PICTURE... : prints side by side, enlarged to N pixels, four in a row, with a name in the corner."""
import sys
from PIL import Image, ImageDraw
out,n,ps=sys.argv[1],int(sys.argv[2]),sys.argv[3:]
cols=min(4 if n<=480 else 2,len(ps)); rows=-(-len(ps)//cols); W=Image.new("L",(cols*(n+8)-8,rows*(n+8)-8),255); d=ImageDraw.Draw(W)
for k,p in enumerate(ps):
    x,y=(k%cols)*(n+8),(k//cols)*(n+8); W.paste(Image.open(p).convert("L").resize((n,n),Image.BICUBIC),(x,y)); t="/".join(p.split("/")[-2:]).replace("_deep.png",""); d.rectangle((x,y,x+7*len(t),y+12),fill=0); d.text((x+2,y),t,fill=255)
W.save(out); print(W.size)
