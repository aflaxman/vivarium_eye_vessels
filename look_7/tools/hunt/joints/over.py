from ridge import *
from f1 import prune
from f4 import pairs,geo
from PIL import Image, ImageDraw
def over(kind,n,box,sc=8):
    assert (kind=='real' and n<=34) or (kind=='made' and n<=24)
    a0=load(path(kind,n)); a=a0/np.maximum(nd.gaussian_filter(a0,15),5); t,d=tissue(a0,away=5,edge=3)
    x0,y0,w,h=box
    im=np.clip(a0[y0:y0+h,x0:x0+w]*1.6,0,255).astype(np.uint8); I=Image.fromarray(im).resize((w*sc,h*sc),Image.BICUBIC); R=Image.merge('RGB',(I,I,I)); R1=R.copy(); dr=ImageDraw.Draw(R1)
    y,x,an,st,m,g,_=ridges(a,1.2,0.085,t); i,j=pairs(y,x,6); al,ac,dt=geo(y,x,an,i,j); c=np.bincount(i[dt>=60],minlength=len(y))
    for yy,xx,q,k in zip(y,x,an,c):
        X=(xx-x0+.5)*sc; Y=(yy-y0+.5)*sc
        if 0<X<w*sc and 0<Y<h*sc:
            dx=np.cos(q)*3.5; dy=-np.sin(q)*3.5; dr.line([X-dx,Y-dy,X+dx,Y+dy],fill=(255,60,60) if k>=2 else (0,220,120),width=2)
    # skeleton joints
    sg,q=0.7,28; gg=nd.gaussian_filter(a0,sg); gg=gg/np.maximum(nd.gaussian_filter(a0,12),4); b=gg>np.percentile(gg[t],100-q); sk=prune(skeletonize(b),4)
    lab,nl=nd.label(sk,S8); sz=np.bincount(lab.ravel(),minlength=nl+1); keep=sz>=6; keep[0]=False; sk=keep[lab]; cc=crossing(sk); jj=cc>=3
    R2=R.copy(); dr=ImageDraw.Draw(R2)
    for yy,xx in zip(*np.nonzero(sk)):
        X=(xx-x0+.5)*sc; Y=(yy-y0+.5)*sc
        if 0<X<w*sc and 0<Y<h*sc: dr.rectangle([X-1,Y-1,X+1,Y+1],fill=(0,200,255))
    jl,nj=nd.label(nd.binary_dilation(jj,S8)&sk,S8)
    for yy,xx in nd.center_of_mass(jj,jl,range(1,nj+1)):
        X=(xx-x0+.5)*sc; Y=(yy-y0+.5)*sc
        if 0<X<w*sc and 0<Y<h*sc: dr.ellipse([X-5,Y-5,X+5,Y+5],outline=(255,220,0),width=2)
    return R,R1,R2
def sheet(items,box,out,sc=8):
    w,h=box[2]*sc,box[3]*sc; S=Image.new('RGB',(3*(w+6),len(items)*(h+16)),(90,90,90)); dr=ImageDraw.Draw(S)
    for r,(k,n,bx) in enumerate(items):
        for c,I in enumerate(over(k,n,bx,sc)): S.paste(I,(c*(w+6),r*(h+16)+14))
        dr.text((4,r*(h+16)+1),f'{k} {n:02d} box {bx}   (red: pieces with 2 or more crosswise pieces within 60 um; right: skeleton with joints)',fill=(255,255,255))
    S.save(out); print(S.size)
sheet([('real',9,(200,150,75,75)),('made',10,(200,150,75,75)),('real',20,(20,190,75,75)),('made',20,(20,190,75,75))],(0,0,75,75),'o1.png',8)
