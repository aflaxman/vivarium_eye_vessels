"""How even a bed lies: the power of the map of its vessels (mm a mm2, or times the lumen) by wavelength over the square of its mean, in the outer field. python even_net.py EYES NAME=PREFIX ...   (beds 1 superficial, 2 middle, 3 deep, 23 both deeper ones)"""
import sys,pickle; import numpy as np
from scipy import ndimage as nd
ED=np.array([40,56,80,113,160,226,320]); PAD=60; n=300+2*PAD; fr=np.hypot(*np.meshgrid(np.fft.fftfreq(n),np.fft.fftfreq(n),indexing="ij")); BP=[np.exp(-.5*(np.log(np.maximum(fr,1e-9)*np.sqrt(a*b)/10)/(.5*np.log(b/a)))**2) for a,b in zip(ED,ED[1:])]; yy,xx=np.mgrid[:300,:300]
def one(net,beds,power,skip=()):
    nd_,sg,meta,grid=net; cx,cy=meta["field"]["centre"]; X,Y=(nd_.x.to_numpy()-cx+1.5)*100,(1.5-(nd_.y.to_numpy()-cy))*100; A,B=sg.a.to_numpy(),sg.b.to_numpy(); L=np.hypot(X[A]-X[B],Y[A]-Y[B])*10; mx,my=.5*(X[A]+X[B]),.5*(Y[A]+Y[B]); ok=(mx>=0)&(my>=0)&(mx<300)&(my<300)&sg.bed.isin(beds).to_numpy()&~sg.role.isin(skip).to_numpy(); r=sg.radius.to_numpy()*2e3; h=np.zeros((300,300)); np.add.at(h,(my[ok].astype(int),mx[ok].astype(int)),(L*(r/7.)**power)[ok]); f=(np.hypot(xx-150-cx*0-(-cx)*100,yy-150-cy*100)>95)&(np.minimum.reduce([yy,xx,299-yy,299-xx])>=8); g=np.where(f,h/h[f].mean()-1,0.); F=np.fft.fft2(np.pad(g,PAD)); return [h[f].mean()/.1]+[1e3*float((np.real(np.fft.ifft2(F*b))[PAD:-PAD,PAD:-PAD][f]**2).mean()) for b in BP]
if __name__=="__main__":
    E=sys.argv[1].split(","); print("x 1000, wavelengths from        mean  "+" ".join(f"{a:6d}" for a in ED[:-1]))
    for a in sys.argv[2:]:
        q,p=a.split("="); N=[pickle.load(open(f"{p}{e}.pkl","rb")) for e in E]
        for name,beds,skip in (("superficial, its lines",[1],(2,3)),("middle",[2],()),("deep, its lines",[3],(2,3)),("deep with crowns",[3],()),("deep and middle",[2,3],())):
            for power in (0,1): v=np.mean([one(x,beds,power,skip) for x in N],0); print(f"{q:5s} {name:23s} {'by lumen' if power else 'length  '} {v[0]:6.2f} "+" ".join(f"{x:6.1f}" for x in v[1:]))
