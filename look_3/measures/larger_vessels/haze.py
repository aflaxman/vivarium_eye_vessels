"""Do the hazy places of a deep picture lie under the wide vessels of the upper picture of the same eye?  python haze.py"""
import numpy as np, sys
from PIL import Image
from scipy import ndimage as nd
C="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look"
yy,xx=np.mgrid[:300,:300]; OK=(np.hypot(yy-150,xx-150)>75)&~((yy<45)&(xx<45))
def get(p):
    im=Image.open(p).convert("L"); q=np.asarray(im if im.size==(300,300) else im.resize((300,300),Image.BICUBIC),float); return q
def smooth(a,s,k=OK):
    w=nd.gaussian_filter(k.astype(float),s); return nd.gaussian_filter(np.where(k,a,0.),s)/np.maximum(w,1e-6)
def row(up,deep):
    u,d=get(up),get(deep); top=np.percentile(u[OK],99.5); s=nd.gaussian_filter(u,2.2); wide=(s>.62*top)          # wide vessels: bright after a blur of 22 um
    lab,n=nd.label(wide,np.ones((3,3))); size=nd.sum(wide,lab,np.arange(1,n+1)); wide=np.isin(lab,1+np.flatnonzero(size>=60)); dist=10*nd.distance_transform_edt(~wide)
    q=np.minimum(d,np.percentile(d[OK],97)); m=np.maximum(smooth(q,6.),1.); v=np.sqrt(np.maximum(smooth(q**2,6.)-m**2,1e-6)); lm,lc=np.log(m),np.log(v/m)
    f=nd.gaussian_filter(d,1.0)-nd.gaussian_filter(d,4.0)
    out=[wide[OK].mean()]
    for a,b in ((0,1),(1,30),(30,60),(60,120),(120,400)):
        k=OK&(dist>=a)&(dist<b); out+= [q[k].mean()/q[OK].mean(), np.std(d[k]-nd.gaussian_filter(d,6.)[k])/d[OK].mean()]
    r=[np.corrcoef(smooth(wide.astype(float),6.)[OK],lm[OK])[0,1],np.corrcoef(smooth(wide.astype(float),6.)[OK],lc[OK])[0,1]]
    # the best shift of the two pictures against each other, as a check that they are of one eye and one scan
    a=smooth(np.minimum(u,top)/top,2.)-smooth(np.minimum(u,top)/top,8.); b=smooth(q/255.,2.)-smooth(q/255.,8.); F=np.fft.fft2(np.where(OK,a,0))*np.conj(np.fft.fft2(np.where(OK,b,0))); c=np.real(np.fft.ifft2(F)); c/=np.sqrt((np.where(OK,a,0)**2).sum()*(np.where(OK,b,0)**2).sum()); i=np.unravel_index(np.argmax(np.abs(np.roll(np.roll(c,15,0),15,1)[:31,:31])),(31,31))
    return out,r,(np.roll(np.roll(c,15,0),15,1)[i],i[0]-15,i[1]-15,c[0,0])
print("picture     share wide | mean and spread of the deep picture over its own, under wide vessels, then 10-30 30-60 60-120 120+ um from them | with the level, the contrast | best shift")
P={"sacconi":(C+"/look10_reader_kit/real/real_1.png",C+"/controls_deep/sacconi.png"),"singer":(C+"/look10_reader_kit/real/real_2.png",C+"/controls_deep/singer.png"),"terheyden":(C+"/controls_19/terheyden.png",C+"/controls_deep/terheyden.png"),"zheng":(C+"/controls_19/zheng.png",C+"/controls_deep/zheng.png"),**{f"mine {e}":(f"fin/fin_{e}.png",f"fin/fin_{e}_deep.png") for e in range(123,132)}}
for n,(u,d) in P.items():
    o,r,b=row(u,d); print(n.ljust(11),"%.3f |"%o[0]," ".join("%.2f %.2f;"%(o[i],o[i+1]) for i in range(1,11,2)),"| %+.2f %+.2f | %.2f at %d %d (%.2f unshifted)"%(*r,*b))
