from base import *
from PIL import Image, ImageDraw
B=60; sel=[('real',9,51,104),('real',20,168,59),('real',20,150,150),('made',10,225,43),('made',20,96,66),('made',10,150,150)]
S=Image.new('L',(3*(B*9+6),2*(B*9+16)),90); d=ImageDraw.Draw(S)
for i,(kind,n,x,y) in enumerate(sel):
    a=load(path(kind,n)); x0,y0=x-30,y-30; gain=1.6 if i%3<2 else 4; I=Image.fromarray(np.clip(a[y0:y0+B,x0:x0+B]*gain,0,255).astype(np.uint8)).resize((B*9,B*9),Image.BICUBIC); X=(i%3)*(B*9+6); Y=(i//3)*(B*9+16); S.paste(I,(X,Y+14)); d.text((X+3,Y+1),f'{kind} {n:02d} x {x0}-{x0+B} y {y0}-{y0+B} gain {gain}',fill=255)
S.save('ex3.png')
